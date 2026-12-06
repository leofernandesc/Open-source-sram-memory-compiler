#!/usr/bin/env python3
"""Read-only diagnostic of physical 4x8 v6 WL/sampler/tail edge ordering."""
import argparse
import json
from pathlib import Path

import numpy as np

from phase3_p5_pvt_internal_audit import SA_BITS, crossings
from phase3_rc_read_path import WORDLINES
from phase3_replay_v6_integrated import validate, sha, GDS, PEX, BINDING

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build/phase3'


def node_name(vector):
    assert vector.startswith('v(xdut.') and vector.endswith(')')
    return vector[7:-1]


def load_wave(path, names):
    names = list(dict.fromkeys(names))
    with path.open() as stream:
        header = stream.readline().split()
    assert all(header.count(name) == 1 for name in names)
    data = np.loadtxt(path, skiprows=1, usecols=[header.index(name) for name in names], ndmin=2)
    assert np.isfinite(data).all() and np.all(np.diff(data[:, 0]) > 0)
    assert abs(data[-1, 0] * 1e9 - 370) < 1e-5
    return data[:, 0] * 1e9, dict(zip(names, data.T))


def edge_table(time, wave, begin, end, vdd):
    return {str(p): crossings(time, wave, begin, end, p*vdd/100) for p in (20, 50, 80)}


def bracket(time, at):
    i = int(np.searchsorted(time, at))
    assert 0 < i < len(time)
    return [float(time[i-1]), float(time[i])]


def analyze(corner):
    run = BUILD / 'integrated_v6_idle_247p5' / corner
    raw_path = BUILD / 'p5_pvt_internal_audit_validation_20261205' / f'{corner}.json'
    raw = json.loads(raw_path.read_text())
    pre = validate(run, corner)
    receipt = json.loads((run/'simulation.json').read_text())
    assert receipt['status'] == 'COMPLETED' and receipt['returncode'] == 0 and not receipt['errors']
    assert receipt['preflight_sha256'] == raw['preflight_sha256'] == sha(run/'preflight.json')
    assert raw['receipt_sha256'] == sha(run/'simulation.json')
    assert raw['analyzer_sha256'] == sha(ROOT/'tools/phase3_p5_pvt_internal_audit.py')
    for name, key in [('waveform.dat','waveform_sha256'), ('currents.dat','currents_sha256'), ('ngspice.log','log_sha256')]:
        assert sha(run/name) == receipt[key]
    assert raw['waveform_sha256'] == receipt['waveform_sha256']
    vdd = pre['conditions']['vdd_v']
    pins = json.loads((run/'probes.json').read_text())
    cols = json.loads((run/'internals.json').read_text())['probes']['columns']
    records = json.loads((run/'fixture.json').read_text())['cycles']
    devices = [line.split()[:6] for line in (run/'binding.spice').read_text().splitlines() if line.startswith('X')]
    wl = [f'v(xdut.{pins[k]})' for k in WORDLINES]
    mapping = {}
    for bit in range(8):
        v = cols[str(bit)]['voltages']
        alias = f'v(xdut.{pins[f"SCLK_SENSE_{bit}"]})'
        tail = v['sclk']
        gates = {'legacy_alias': alias, 'tail': tail}
        if bit in SA_BITS:
            assert alias == tail == v['clk_tail']
            gates.update({k:v[k] for k in ('clk_reset_dibl','clk_reset_diblb','clk_reset_sa','clk_reset_sab')})
        else:
            assert alias == v['native_sampler_bl'] and alias != tail
            gates.update(sampler_bl=v['native_sampler_bl'], sampler_blb=v['native_sampler_blb'])
        tail_cards = [d for d in devices if len(d)==6 and d[2]==node_name(tail) and 'nfet' in d[5] and node_name(v['ntail']) in (d[1],d[3])]
        assert len(tail_cards)==1
        samplers = {k:[d for d in devices if len(d)==6 and d[2]==node_name(g) and 'pfet' in d[5]] for k,g in gates.items() if k not in ('legacy_alias','tail')}
        assert all(len(cards)==1 for cards in samplers.values())
        sense = [v['core_sa'],v['core_sab']] if bit in SA_BITS else [v['mux_sa'],v['sab']]
        mapping[bit] = dict(gates=gates, tail_device=tail_cards[0], sampler_reset_devices=samplers,
                           bl=[v['bl'],v['blb']],sense=sense,tail_current=cols[str(bit)]['currents'].get('tail'))
    names=['time','v(VDD)',*wl]
    for m in mapping.values():
        names.extend([*m['gates'].values(),*m['bl'],*m['sense']])
    time,wave = load_wave(run/'waveform.dat', names)
    assert np.max(np.abs(wave['v(VDD)'][time>=10]-vdd))<=.001*vdd
    ctime,current=load_wave(run/'currents.dat',['time',*(m['tail_current'] for m in mapping.values() if m['tail_current'])])
    lanes=[]
    for rec in records:
        if rec['operation']!='read':
            continue
        cycle=rec['cycle']; begin=rec['rise_ns']; end=rec['fall_ns']; row=rec['row']
        old=raw['cycles'][cycle]
        assert old['cycle']==cycle and old['row']==row
        wledges=edge_table(time,wave[wl[row]],begin+.025,end+.025,vdd)
        assert all(len(x)==1 for x in wledges.values())
        wl80=wledges['80'][0]
        assert abs(wl80-old['selection']['wl80_ns'])<1e-8
        for bit,m in mapping.items():
            lane=old['lanes'][bit]; expected=(rec['expected']>>bit)&1
            assert lane['bit']==bit and lane['expected']==expected
            diff=(2*expected-1)*(wave[m['bl'][0]]-wave[m['bl'][1]])
            sense=(2*expected-1)*(wave[m['sense'][0]]-wave[m['sense'][1]])
            gates={}
            for name,vector in m['gates'].items():
                edges=edge_table(time,wave[vector],begin,end,vdd)
                samples={}
                for threshold,events in edges.items():
                    samples[threshold]=[dict(time_ns=at,native_bracket_ns=bracket(time,at),
                        wl80_to_edge_ps=(at-wl80)*1000,
                        signed_bl_delta_v=float(np.interp(at,time,diff)),
                        signed_bl_delta_50ps_before_v=float(np.interp(at-.05,time,diff)),
                        signed_sense_delta_v=float(np.interp(at,time,sense)),
                        wl_v=float(np.interp(at,time,wave[wl[row]])),
                        tail_current_a=float(np.interp(at,ctime,current[m['tail_current']])) if m['tail_current'] else None) for at in events]
                gates[name]=samples
            alias20=gates['legacy_alias']['20']
            assert len(alias20)==len(lane['sclk20_ns'])==1 and abs(alias20[0]['time_ns']-lane['sclk20_ns'][0])<1e-8
            assert abs(alias20[0]['signed_bl_delta_50ps_before_v']-lane['signed_bl_delta_50ps_before_sclk20_v'])<1e-8
            lanes.append(dict(cycle=cycle,row=row,bit=bit,expected=expected,architecture=lane['architecture'],raw_status=lane['status'],
                              wl_edges_ns=wledges,gates=gates,capture50_ns=lane['capture50_ns'],
                              sense_valid_from_ns=lane['sense']['valid_from_ns'] if lane.get('sense') else None))
    assert len(lanes)==72
    return dict(corner=corner,conditions=pre['conditions'],source=dict(raw_path=str(raw_path.relative_to(ROOT)),raw_sha256=sha(raw_path),
                receipt_sha256=raw['receipt_sha256'],preflight_sha256=raw['preflight_sha256'],waveform_sha256=raw['waveform_sha256'],currents_sha256=receipt['currents_sha256']),
                mapping=mapping,lanes=lanes)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    points={corner:analyze(corner) for corner in ('TT','SS','FF')}
    result=dict(schema='phase3_nominal_sense_order_diagnostic_v1',status='DIAGNOSTIC_ONLY',qualification='PROVISIONAL',
                electrical_qualification='NOT_CHARACTERIZED',signoff_achieved=False,identity=dict(gds=GDS,pex=PEX,binding=BINDING),
                analyzer_sha256=sha(Path(__file__)),points=points,
                limits='Threshold crossings are descriptive; no new acceptance limit or physical conduction threshold is asserted. Native tail current was not saved; StrongARM current is sampled from the recorded trace.')
    with args.output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False);stream.write('\n')
    for corner,point in points.items():
        for arch in ('native','StrongARM PEX'):
            lanes=[l for l in point['lanes'] if l['architecture']==arch]
            for gate in ('legacy_alias','tail'):
                samples=[x for l in lanes for x in l['gates'][gate]['20']]
                print(corner,arch,gate,len(samples),'negative_gap',sum(x['wl80_to_edge_ps']<0 for x in samples),
                      'gap_ps',min(x['wl80_to_edge_ps'] for x in samples),max(x['wl80_to_edge_ps'] for x in samples),
                      'signed_bl_min_v',min(x['signed_bl_delta_v'] for x in samples))
    print(args.output,sha(args.output))


if __name__=='__main__':
    main()

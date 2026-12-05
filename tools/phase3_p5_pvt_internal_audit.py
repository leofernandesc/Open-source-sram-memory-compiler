#!/usr/bin/env python3
"""Explore internal selection, write, retention and read capture at explicit VDD.

This observer preserves the actual voltages and timing. Its stricter continuous
witnesses are supplemental to the historical P4 protocol. Ownership and approved
B limits are separate gates.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from phase3_p5_pvt_sweep import validate, validate_source, check_models, require, sha
from phase3_replay_v6_integrated import INPUT
from phase3_rc_read_path import LOCAL_CLOCKS, WORDLINES
from phase3_p5_pvt_public_audit import clipped, suffix, edge_times

SA_BITS = {3, 6, 7}


def crossings(time, values, begin, end, threshold, rising=True):
    t, y = clipped(time, values[:, None], begin, end)
    delta = (y[:, 0]-threshold)*(1 if rising else -1)
    hit = np.flatnonzero((delta[:-1] < 0) & (delta[1:] >= 0))
    return [float(t[i]-delta[i]*(t[i+1]-t[i])/(delta[i+1]-delta[i])) for i in hit]


def stable(time, signals, begin, end, expected, vdd):
    t, y = clipped(time, signals, begin, end)
    margins = np.column_stack([column-.8*vdd if want else .2*vdd-column
                               for column, want in zip(y.T, expected)])
    result = suffix(t, margins, time)
    if result:
        result['margin_before_end_ns'] = end-result['valid_from_ns']
    return result


def continuous(time, signals, begin, end, expected, vdd):
    """A continuous band check preserves an opposite-state sample as failure."""
    t, y = clipped(time, signals, begin, end)
    valid = np.column_stack([column >= .8*vdd if want else column <= .2*vdd
                             for column, want in zip(y.T, expected)])
    opposite = np.column_stack([column <= .2*vdd if want else column >= .8*vdd
                                for column, want in zip(y.T, expected)])
    native = int(np.count_nonzero((time >= begin)&(time <= end)))
    status = ('FAIL' if np.any(opposite) else 'PASS' if np.all(valid) and native >= 3 and end-begin >= .05
              else 'INCONCLUSIVE')
    return dict(status=status,begin_ns=begin,end_ns=end,native_samples=native,
                minimum_v=np.min(y,axis=0).tolist(),maximum_v=np.max(y,axis=0).tolist())


def selection(time, s, rec, vdd):
    begin,end = rec['rise_ns']+.025, rec['fall_ns']+.025
    op,row = rec['operation'],rec['row']
    t,y = clipped(time,s['wl'],begin,end)
    peaks=np.max(y,axis=0)
    active = np.flatnonzero(peaks >= .8*vdd).tolist()
    anchor = None
    if op == 'idle':
        wl_ok=bool(np.all(peaks <= .2*vdd))
        anchor=end-.25
    else:
        edges = crossings(time,s['wl'][:,row],begin,end,.8*vdd)
        wl_ok=active==[row] and len(edges)==1 and bool(np.all(np.delete(peaks,row)<=.2*vdd))
        anchor=edges[0] if len(edges)==1 else None
    if anchor is None:
        return dict(status='FAIL' if active!=[row] or np.any(np.delete(peaks,row)>.2*vdd) else 'INCONCLUSIVE',
                    active_rows=active,peak_v=peaks.tolist(),wl80_ns=None)
    mode=continuous(time,s['mode'],anchor,end,[op=='write',op=='read'],vdd)
    addr=None if op=='idle' else continuous(time,s['addr'],anchor,end,[row&1,(row>>1)&1],vdd)
    status=join(['PASS' if wl_ok else 'FAIL',mode['status'],addr['status'] if addr else 'PASS'])
    return dict(status=status,active_rows=active,peak_v=peaks.tolist(),wl80_ns=anchor if op!='idle' else None,mode=mode,address=addr)


def join(statuses):
    return 'FAIL' if 'FAIL' in statuses else 'INCONCLUSIVE' if 'INCONCLUSIVE' in statuses else 'PASS'


def read_lane(time, s, rec, bit, vdd, wl80):
    begin,fall,end=rec['rise_ns'],rec['fall_ns'],rec['calibration']['weak_on_ns']-.05
    expected=(rec['expected']>>bit)&1
    capture=crossings(time,s['capture'],fall+.025,rec['sample_ns'],.5*vdd)
    retained=continuous(time,s['cell'],begin-.1,begin+15.55,[expected,1-expected],vdd)
    recovery=stable(time,s['recovery'],fall,begin+19.9,[1]*s['recovery'].shape[1],vdd)
    sclk=crossings(time,s['sclk'],begin,fall,.2*vdd)
    result=dict(bit=bit,expected=expected,architecture='StrongARM PEX' if bit in SA_BITS else 'native',
                retention=retained,recovery=recovery,capture50_ns=capture,sclk20_ns=sclk)
    if len(capture)!=1:
        return dict(result,status=join([retained['status'],'INCONCLUSIVE']))
    cap=capture[0]
    sense=stable(time,s['sense'],begin,cap,[expected,1-expected],vdd)
    d=stable(time,s['d'][:,None],begin,cap,[expected],vdd)
    q=stable(time,s['q'][:,None],cap,end,[expected],vdd)
    pad=stable(time,s['pad'][:,None],cap,end,[expected],vdd)
    levels={name:float(np.interp(at,time,s[name])) for name,at in [('d',cap),('q',end),('pad',end)]}
    wrong=any(v<=.2*vdd if expected else v>=.8*vdd for v in levels.values())
    order=wl80 is not None and len(sclk)==1 and wl80<sclk[0]<cap
    delta=None if len(sclk)!=1 or sclk[0]-.05<begin else float((2*expected-1)*np.interp(sclk[0]-.05,time,s['bl'][:,0]-s['bl'][:,1]))
    status=join([retained['status'],'FAIL' if wrong else 'PASS' if all((sense,d,q,pad,recovery,order)) else 'INCONCLUSIVE'])
    return dict(result,status=status,sense=sense,d=d,q=q,pad=pad,sample_v=levels,
                wl80_to_sclk20_ns=sclk[0]-wl80 if order else None,
                signed_bl_delta_50ps_before_sclk20_v=delta,
                capture_to_pad_valid_ns=pad['valid_from_ns']-cap if pad else None)


def write_lane(time, s, rec, bit, vdd, we20, retention_end):
    expected=(rec['expected']>>bit)&1
    rise,fall=rec['rise_ns'],rec['fall_ns']
    stored=continuous(time,s['cell'],fall+.55,retention_end,[expected,1-expected],vdd)
    din=stable(time,s['din'][:,None],rise,fall-.5,[expected],vdd)
    data=float(np.interp(rise+.025,time,s['pad']))
    wrong=data<=.2*vdd if expected else data>=.8*vdd
    ready=we20 is not None and din is not None and din['valid_from_ns']<we20
    status=join([stored['status'],'FAIL' if wrong or (we20 is not None and din is not None and not ready)
                 else 'PASS' if ready and (data>=.8*vdd if expected else data<=.2*vdd) else 'INCONCLUSIVE'])
    return dict(bit=bit,expected=expected,status=status,storage=stored,din=din,public_data_at_clock_v=data,
                din_margin_before_we20_ns=we20-din['valid_from_ns'] if ready else None)


def analyze(run):
    run=run.resolve(strict=True)
    pre=json.loads((run/'preflight.json').read_text()); corner=pre['corner'].upper()
    pre=validate_source(run,corner) if run==INPUT/corner else validate(run,corner)
    receipt=json.loads((run/'simulation.json').read_text()); models=check_models(run)
    require(receipt['status']=='COMPLETED' and receipt['returncode']==0 and not receipt['errors'] and
            receipt['corner']==corner.lower() and receipt['simulation_ns']==370 and receipt['model_check']==models and
            receipt['preflight_outputs_verified'] is True and receipt['preflight_sha256']==sha(run/'preflight.json') and
            all(receipt[key]==sha(run/name) for name,key in [('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'),('ngspice.log','log_sha256')]),
            'Invalid completed simulation receipt')
    conditions=pre['conditions']; vdd=conditions['vdd_v']
    pins=json.loads((run/'probes.json').read_text()); cols=json.loads((run/'internals.json').read_text())['probes']['columns']
    require(set(cols)==set(map(str,range(8))), 'Incomplete lane map')
    def node(label): return f'v(xdut.{pins[label]})'
    common={'wl':[node(k) for k in WORDLINES], 'mode':[node('_83_.Q'),node('_84_.Q')],
            'addr':[node('_85_.Q'),node('_86_.Q')], 'we':node('macro_core.write_drive.X')}
    lane_maps=[]
    for bit in range(8):
        voltage=cols[str(bit)]['voltages']; core=bit in SA_BITS
        require(('core_sa' in voltage)==core and set(voltage['cells'])==set(map(str,range(4))), 'Unexpected sense topology')
        lane_maps.append(dict(capture=node(LOCAL_CLOCKS[bit]),d=node(f'_{75+bit}_.D'),
            q=node('_75_.Q' if bit==0 else f'_{87+bit}_.A'), din=node(f'_{67+bit}_.Q'),pad=f'v(DATA{bit})',
            sense=[voltage['core_sa'],voltage['core_sab']] if core else [voltage['mux_sa'],voltage['sab']],
            sclk=node(f'SCLK_SENSE_{bit}'),bl=[voltage['bl'],voltage['blb']],
            recovery=[voltage[k] for k in ('bl','blb','core_sa','core_sab','di_bl','di_blb') if core or k in ('bl','blb')],
            cells=[[voltage['cells'][str(row)]['q'],voltage['cells'][str(row)]['qb']] for row in range(4)]))
    def flatten(value):
        if isinstance(value,str): yield value
        elif isinstance(value,dict):
            for part in value.values(): yield from flatten(part)
        else:
            for part in value: yield from flatten(part)
    names=list(dict.fromkeys(['time','v(CLK)','v(VDD)',*flatten(common),*flatten(lane_maps)]))
    with (run/'waveform.dat').open() as stream: header=stream.readline().split()
    require(all(header.count(name)==1 for name in names),'Missing unique internal waveform probe')
    data=np.loadtxt(run/'waveform.dat',skiprows=1,usecols=[header.index(n) for n in names],ndmin=2)
    time=data[:,0]*1e9; wave={n:data[:,i] for i,n in enumerate(names)}
    require(np.isfinite(data).all() and np.all(np.diff(time)>0) and abs(time[-1]-370)<1e-5,'Invalid native waveform')
    require(np.max(np.abs(wave['v(VDD)'][time>=10]-vdd))<=.001*vdd,'Supply differs from profile')
    def signals(value):
        return wave[value] if isinstance(value,str) else np.column_stack([wave[x] for x in value])
    common={key:signals(value) for key,value in common.items()}
    records=json.loads((run/'fixture.json').read_text())['cycles']
    known={}; cycles=[]
    for rec in records:
        row=rec['row']; op=rec['operation']; cycle=rec['cycle']; rise=rec['rise_ns']; fall=rec['fall_ns']
        for at,rising in ((rise,True),(fall,False)):
            t,y=clipped(time,wave['v(CLK)'][:,None],at-.125,at+.125)
            edges,_=edge_times(t,y[:,0],vdd,rising)
            require(abs(edges[1]-(at+.025))<=.0001,'Public clock center mismatch')
        selected=selection(time,common,rec,vdd)
        result=dict(cycle=cycle,operation=op,row=row,expected=rec['expected'],selection=selected,lanes=[])
        if op=='read': require(known.get(row)==rec['expected'],'Read expectation not established by write')
        if op=='write':
            known[row]=rec['expected']
            next_write=next((r for r in records[cycle+1:] if r['operation']=='write' and r['row']==row),None)
            retention_end=next_write['rise_ns']-.1 if next_write else 370.
            edges=crossings(time,common['we'],rise,fall-.5,.2*vdd)
            we20=edges[0] if len(edges)==1 else None
        if op!='idle':
            for bit, mapping in enumerate(lane_maps):
                s={key:signals(value) for key,value in mapping.items() if key!='cells'}
                s['cell']=signals(mapping['cells'][row])
                lane=read_lane(time,s,rec,bit,vdd,selected['wl80_ns']) if op=='read' else write_lane(time,s,rec,bit,vdd,we20,retention_end)
                result['lanes'].append(lane)
        result['status']=join([selected['status'],*(lane['status'] for lane in result['lanes'])]);cycles.append(result)
    require(len(cycles)==18 and sum(len(c['lanes']) for c in cycles if c['operation']=='read')==72 and
            sum(len(c['lanes']) for c in cycles if c['operation']=='write')==48,'Incomplete cycle/lane coverage')
    return dict(scope='EXPLORATORY_INTERNAL_SELECTION_WRITE_RETENTION_READ_CAPTURE',status=join([c['status'] for c in cycles]),
                qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',signoff_achieved=False,
                conditions=conditions,cycles=cycles,cycle_status_counts=dict(Counter(c['status'] for c in cycles)),
                lane_status_counts=dict(Counter(l['status'] for c in cycles for l in c['lanes'])),
                preflight_sha256=sha(run/'preflight.json'),waveform_sha256=receipt['waveform_sha256'],
                receipt_sha256=sha(run/'simulation.json'),analyzer_sha256=sha(Path(__file__)),
                pending=['ownership/release','full internal current and precharge protocol','approved domain and limits'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('run',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args();result=analyze(args.run)
    with args.output.open('x') as stream: json.dump(result,stream,indent=2);stream.write('\n')
    print(result['status'],result['cycle_status_counts'],result['lane_status_counts'],sha(args.output))


if __name__=='__main__': main()

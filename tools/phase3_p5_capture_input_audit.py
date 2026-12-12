#!/usr/bin/env python3
"""Describe local clock, mux input and captured-mode/data voltages without qualification."""
import argparse
import json
from pathlib import Path
import numpy as np

from phase3_p5_capture_input_diagnostic import CASES, ROOT, expected, validate, voltage_vector
from phase3_p5_nominal_sense_order_diagnostic import load_wave
from phase3_p5_pvt_internal_audit import crossings
from phase3_replay_integrated_idle import sha


def analyze(case):
    corner = CASES[case][0]
    folder = ROOT/case
    pre = validate(folder, corner)
    source, _, _, _ = expected(case)
    receipt = json.loads((folder/'simulation.json').read_text())
    assert receipt['status'] == 'COMPLETED' and receipt['returncode'] == 0
    assert receipt['preflight_outputs_verified'] and receipt['model_check']['sha256_matches'] == 319
    for name, key in [('preflight.json','preflight_sha256'), ('waveform.dat','waveform_sha256'), ('currents.dat','currents_sha256'), ('ngspice.log','log_sha256')]:
        assert sha(folder/name) == receipt[key]
    groups = json.loads((ROOT/'capture-map.json').read_text())['pin_groups']
    vectors = {pin: [voltage_vector(n) for n in group['nodes'].values()] for pin, group in groups.items()}
    with (source/'waveform.dat').open() as stream:
        common = stream.readline().split()
    names = list(dict.fromkeys([*common, *(n for ns in vectors.values() for n in ns)]))
    t, wave = load_wave(folder/'waveform.dat', names)
    t0, original = load_wave(source/'waveform.dat', common)
    exact_grid = bool(np.array_equal(t,t0))
    differences = {}
    for name in common[1:]:
        reference = original[name] if exact_grid else np.interp(t,t0,original[name])
        differences[name] = float(np.max(np.abs(wave[name]-reference)))
    vdd = pre['conditions']['vdd_v']

    def samples(pin, at):
        values = {n: float(np.interp(at,t,wave[n])) for n in vectors[pin]}
        return {'min_v':min(values.values()), 'max_v':max(values.values()), 'by_node':values}

    def capture(d, clk, q, start, end, expected_bit, mux_select=None, pad=None):
        edges = {n: crossings(t,wave[n],start-.5,start+3,vdd/2) for n in vectors[clk]}
        times = sorted({value for group in edges.values() for value in group})
        bounds = [times[0],times[-1]] if times else []
        observations = [{'ns':at, 'd':samples(d,at), 'q':samples(q,at),
                         **({'select':samples(mux_select,at),'pad':samples(pad,at)} if mux_select else {})}
                        for at in sorted(set([start-.5,start+.025,*bounds,start+2,end-.5]))]
        return {'expected_bit':expected_bit,'clock50_rises_ns':edges,'clock50_span_ns':bounds,
                'observations':observations,'d_crossings50_ns':{n:{'rise':crossings(t,wave[n],start-3.1,start+3,vdd/2),
                                                                  'fall':crossings(t,wave[n],start-3.1,start+3,vdd/2,False)} for n in vectors[d]}}

    cycles = []
    for rec in json.loads((folder/'fixture.json').read_text())['cycles']:
        if rec['cycle'] not in (2,3,8,10):
            continue
        assert rec['operation'] == 'write'
        start, end = rec['rise_ns'], rec['fall_ns']
        lanes = {str(bit):capture(f'_{67+bit}_.D',f'_{67+bit}_.CLK',f'_{67+bit}_.Q',start,end,(rec['expected']>>bit)&1,
                                  f'_{45+bit}_.S',f'_{45+bit}_.A1') for bit in range(8)}
        cycles.append({'cycle':rec['cycle'],'expected':rec['expected'],'mode':capture('_83_.D','_83_.CLK','_83_.Q',start,end,1),'lanes':lanes})
    report = {'status':'DIAGNOSTIC_ONLY','case':case,'receipt_sha256':sha(folder/'simulation.json'),
              'source_receipt_sha256':sha(source/'simulation.json'),'map_sha256':sha(ROOT/'capture-map.json'),
              'analyzer_sha256':sha(Path(__file__)),'conditions':pre['conditions'],
              'reference_comparison':{'identical_time_grid':exact_grid,'exact_common_waveforms':exact_grid and all(v==0 for v in differences.values()),
                                      'max_abs_difference_by_vector':differences},
              'cycles':cycles,'electrical_qualification':'NOT_CHARACTERIZED','signoff_achieved':False}
    output = folder/'capture-audit.json'
    with output.open('x') as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print(f'{case}: {len(cycles)} cycles; audit SHA256 {sha(output)}',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',choices=CASES)
    analyze(parser.parse_args().case)

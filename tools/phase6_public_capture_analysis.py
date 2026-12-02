#!/usr/bin/env python3
"""Localize public SRAM capture failures using hash-verified RC waveforms."""
import argparse
import json
from pathlib import Path

import numpy as np

from phase3_rc_extraction import sha256
from phase6_public_internal_analysis import analyze, window
from phase6_public_internal_probe import check, load, read_wave


def edges(wave, column, start, stop):
    times = wave[:, 0] * 1e9
    values = wave[:, column]
    result = []
    for upward in (True, False):
        mask = ((values[:-1] < .9) & (values[1:] >= .9) if upward else
                (values[:-1] > .9) & (values[1:] <= .9))
        for i in np.flatnonzero(mask):
            time = times[i] + (.9-values[i]) * (times[i+1]-times[i]) / (values[i+1]-values[i])
            if start <= time <= stop:
                result.append(dict(time_ns=float(time), upward=upward))
    return sorted(result, key=lambda item: item['time_ns'])


def crossing_group(wave, columns, group, start, stop):
    return {v: edges(wave, columns[v], start, stop) for v in group['vectors']}


def bounds(wave, columns, group, start, stop):
    indices = [columns[v] for v in group['vectors']]
    native = wave[np.ix_(window(wave, start, stop), indices)]
    boundaries = [[np.interp(t*1e-9, wave[:, 0], wave[:, i]) for i in indices]
                  for t in (start, stop)]
    values = np.vstack([native, boundaries])
    return dict(min_v=float(values.min()), max_v=float(values.max()),
                logic=1 if values.min() >= 1.44 else 0 if values.max() <= .36 else None)


def capture(wave, columns, groups, clock, signals, start, stop):
    clock_edges = crossing_group(wave, columns, groups[clock], start, stop)
    rising = [item['time_ns'] for events in clock_edges.values() for item in events if item['upward']]
    covered = sum(any(item['upward'] for item in events) for events in clock_edges.values())
    result = dict(clock_edges=clock_edges, endpoints=len(clock_edges),
                  rising_endpoints=covered, rising_envelope_ns=None, signals_at_envelope={})
    if rising:
        first, last = min(rising), max(rising)
        result['rising_envelope_ns'] = [first, last]
        # A diagnostic guard interval, not a characterized setup/hold requirement.
        result['signals_at_envelope'] = {
            name: bounds(wave, columns, groups[name], first-.25, last+.25)
            for name in signals}
    return result


def report(parent, folder, output):
    # Reuse the complete replay, receipt, checkpoint and waveform verification.
    localization = analyze(parent, folder, folder/'capture_failure_localization.json')
    check(localization['public_comparison']['identical_values'], 'Capture replay differs from parent')
    probes = load(folder/'internal_probes.json')
    plan = load(folder/'plan.json')
    wave = read_wave(folder/'internal.dat', probes['vectors'])
    columns = {v:i for i,v in enumerate(probes['vectors'], 1)}
    write, = [c for c in plan['cycles'] if c['operation']=='write']
    read, = [c for c in plan['cycles'] if c['operation']=='read']
    results = []
    for bit, state in zip(probes['bits'], localization['bits'], strict=True):
        check(bit['bit'] == state['bit'], 'Bit identity mismatch')
        groups = bit['groups']
        w = capture(wave, columns, groups, 'WRITE_CAPTURE_CLK',
                    ('INPUT_PORT','WRITE_CAPTURE_D','WRITE_CAPTURE_SELECT','WRITE_DATA'),
                    write['rise_ns']-2, write['rise_ns']+8)
        r = capture(wave, columns, groups, 'READ_CAPTURE_CLK',
                    ('SENSE_OUTPUT','READ_CAPTURE_D','READ_CAPTURE_SELECT','READ_CAPTURE_Q','OUTPUT_ENABLE_B'),
                    read['rise_ns']+2, read['rise_ns']+15)
        sclk = crossing_group(wave, columns, groups['SCLK'], read['rise_ns'], read['sample_start_ns'])
        sense_times = [item['time_ns'] for events in sclk.values() for item in events if item['upward']]
        sense_at_edges = []
        for time in sorted(set(sense_times)):
            sample = {name: [float(np.interp(time*1e-9, wave[:, 0], wave[:, columns[v]]))
                             for v in groups[name]['vectors']]
                      for name in ('BL_access','BLB_access','BL_peripheral','BLB_peripheral','SENSE_OUTPUT')}
            sense_at_edges.append(dict(time_ns=time, signals={n:[min(v),max(v)] for n,v in sample.items()}))
        results.append(dict(bit=bit['bit'], expected=state['expected'], stored=state['states']['after_write']['value'],
                            public_output=state['public_output'], stage=state['stage'],
                            write_capture=w, read_capture=r, sclk_edges=sclk,
                            sense_at_edges=sense_at_edges,
                            write_q_after=bounds(wave,columns,groups['WRITE_DATA'],write['sample_start_ns'],write['sample_end_ns']),
                            read_q_after=bounds(wave,columns,groups['READ_CAPTURE_Q'],read['sample_start_ns'],read['sample_end_ns'])))
    result = dict(status='DIAGNOSTIC_ONLY', qualification='NOT_CHARACTERIZED',
                  endpoint_scope='All physical MOS terminals of each resolved RC net; clock envelope may include shared FFs',
                  guard_ns=.25, localization_sha256=sha256(folder/'capture_failure_localization.json'),
                  internal_audit_sha256=sha256(folder/'internal_audit.json'), runner_sha256=sha256(Path(__file__)), bits=results)
    with output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')
    for bit in results:
        print(bit['bit'],bit['stage'], 'write',bit['write_capture']['signals_at_envelope'],
              'read',bit['read_capture']['signals_at_envelope'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    report(args.parent,args.folder,args.output)

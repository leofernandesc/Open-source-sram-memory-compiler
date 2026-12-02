#!/usr/bin/env python3
"""Reaudit public RC internal probes and localize write, retention and read failures."""
import argparse
import json
from pathlib import Path

import numpy as np

from phase3_rc_extraction import sha256
from phase6_public_fixture import validate
from phase6_public_internal_probe import check, load, read_wave


def state(wave, columns, bit, times):
    """Observe the BL-connected storage side Q and the complementary QB."""
    def endpoints(name):
        return wave[np.ix_(times, [columns[v] for v in bit['groups'][name]['vectors']])]
    q, qb = endpoints('Q'), endpoints('QB')
    if np.min(q) >= 1.44 and np.max(qb) <= .36:
        value = 1
    elif np.max(q) <= .36 and np.min(qb) >= 1.44:
        value = 0
    else:
        value = None
    return dict(value=value, q_v=[float(q.min()), float(q.max())],
                qb_v=[float(qb.min()), float(qb.max())], samples=len(times))


def window(wave, start_ns, end_ns):
    indices = np.flatnonzero((wave[:, 0] >= start_ns*1e-9) &
                             (wave[:, 0] <= end_ns*1e-9))
    check(len(indices) >= 2, f'Missing native samples in {start_ns:g}–{end_ns:g} ns')
    return indices


def clock_edges(wave, columns, bit, start_ns, end_ns):
    times = wave[:, 0]*1e9
    edges = []
    for v in bit['groups']['SCLK']['vectors']:
        y = wave[:, columns[v]]
        indices = np.flatnonzero((y[:-1] < .9) & (y[1:] >= .9))
        edges.extend(float(times[i]+(.9-y[i])*(times[i+1]-times[i])/(y[i+1]-y[i]))
                     for i in indices if start_ns <= times[i+1] <= end_ns)
    return sorted(set(edges))


def samples_at(wave, columns, bit, instant):
    return {name: [min(values), max(values)] for name, group in bit['groups'].items()
            for values in [[float(np.interp(instant*1e-9, wave[:,0], wave[:,columns[v]]))
                            for v in group['vectors']]]}


def compare_public(parent, folder, plan):
    original = read_wave(parent/'waveform.dat', plan['vectors'])
    replay = read_wave(folder/'waveform.dat', plan['vectors'])
    same_time = np.array_equal(original[:,0], replay[:,0])
    return dict(original_samples=len(original), replay_samples=len(replay),
                identical_timebase=bool(same_time),
                identical_values=bool(same_time and np.array_equal(original, replay)),
                max_abs_difference=float(np.max(np.abs(original[:,1:]-replay[:,1:])))
                if same_time else None)


def analyze(parent, folder, output):
    info, plan = validate(folder)
    original_info, original_plan = validate(parent)
    probes = load(folder/'internal_probes.json')
    internal = load(folder/'internal_audit.json')
    receipt = load(folder/'receipt.json')
    audit = load(folder/'audit.json')
    check(info.get('internal_diagnostic') and original_plan == plan and
          info['physical_identity'] == original_info['physical_identity'], 'Fixture identity mismatch')
    for name, key in [('manifest.json','parent_manifest_sha256'), ('receipt.json','parent_receipt_sha256'),
                      ('audit.json','parent_audit_sha256')]:
        check(sha256(parent/name) == probes[key], f'Original {name} hash mismatch')
    original_receipt = load(parent/'receipt.json')
    for base, record in [(parent, original_receipt), (folder, receipt)]:
        check(record['returncode'] == 0 and record['manifest_sha256'] == sha256(base/'manifest.json') and
              record['log_sha256'] == sha256(base/'ngspice.log') and
              record['waveform_sha256'] == sha256(base/'waveform.dat'), 'Invalid simulation receipt')
        for name, digest in record['checkpoint_sha256'].items():
            check(sha256(base/name) == digest, f'Checkpoint hash mismatch {name}')
    check(internal['public_audit_sha256'] == sha256(folder/'audit.json') and
          internal['manifest_sha256'] == sha256(folder/'manifest.json') and
          audit['receipt_sha256'] == sha256(folder/'receipt.json'), 'Invalid internal audit binding')
    for name, digest in internal['artifacts'].items():
        check(sha256(folder/name) == digest, f'Internal waveform hash mismatch {name}')
    comparison = compare_public(parent, folder, plan)
    wave = read_wave(folder/'internal.dat', probes['vectors'])
    public = read_wave(folder/'waveform.dat', plan['vectors'])
    check(np.array_equal(wave[:,0], public[:,0]), 'Internal/public timebase mismatch')
    columns = {v:i for i,v in enumerate(probes['vectors'],1)}
    write, = [c for c in plan['cycles'] if c['operation']=='write']
    read, = [c for c in plan['cycles'] if c['operation']=='read']
    check(write['address']==read['address']==probes['row'] and write['expected']==read['expected'],
          'Expected single-row diagnostic sequence')
    intervals = dict(after_write=(write['sample_start_ns'],write['sample_end_ns']),
                     before_read=(read['rise_ns']-1,read['rise_ns']-.25),
                     after_read=(read['sample_start_ns'],read['sample_end_ns']))
    indices = {name:window(wave,*bounds) for name,bounds in intervals.items()}
    results = []
    for bit in probes['bits']:
        b = bit['bit']
        expected = (read['expected'] >> b) & 1
        states = {name:state(wave,columns,bit,idx) for name,idx in indices.items()}
        data = public[indices['after_read'],3+b]
        output_value = 1 if np.min(data)>=1.44 else 0 if np.max(data)<=.36 else None
        clock = clock_edges(wave,columns,bit,read['rise_ns'],read['sample_start_ns'])
        sense = [dict(time_ns=t, signals=samples_at(wave,columns,bit,t)) for t in clock]
        if states['after_write']['value'] != expected:
            stage = 'WRITE_STATE_NOT_PROVEN'
        elif states['before_read']['value'] != expected:
            stage = 'RETENTION_BEFORE_READ_NOT_PROVEN'
        elif states['after_read']['value'] != expected:
            stage = 'READ_STATE_NOT_PROVEN'
        elif output_value != expected:
            stage = 'READ_OUTPUT_MISMATCH_WITH_STORED_STATE'
        else:
            stage = 'OBSERVED_CORRECT'
        results.append(dict(bit=b,expected=expected,states=states,public_output=output_value,
                            public_output_v=[float(data.min()),float(data.max())],
                            sclk_edges=sense,stage=stage))
    report = dict(status='DIAGNOSTIC_ONLY', qualification='NOT_CHARACTERIZED',
                  public_status=audit['status'], public_comparison=comparison,
                  intervals_ns=intervals, row=probes['row'], bits=results,
                  parent_manifest_sha256=sha256(parent/'manifest.json'),
                  internal_audit_sha256=sha256(folder/'internal_audit.json'),
                  runner_sha256=sha256(Path(__file__)))
    with output.open('x') as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write('\n')
    for bit in results:
        print(bit['bit'],bit['expected'],bit['public_output'],bit['stage'])
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    analyze(args.parent,args.folder,args.output)

#!/usr/bin/env python3
"""Locate all decoder timing failures in already completed physical RC waveforms."""
import argparse
import json
import math
from pathlib import Path

from phase6_decoder_check import crossing, sha, voltage


def inspect(folder):
    audit_path = folder / 'audit.json'
    audit = json.loads(audit_path.read_text())
    manifest = folder / 'manifest.json'
    wave = folder / 'waveform.dat'
    log = folder / 'ngspice.log'
    expected = ((manifest, 'input_manifest_sha256'),
                (wave, 'waveform_sha256' if audit['status'] == 'PASS_EXPLORATORY' else 'waveform.dat_sha256'),
                (log, 'log_sha256' if audit['status'] == 'PASS_EXPLORATORY' else 'ngspice.log_sha256'))
    if any(not file.is_file() or sha(file) != audit.get(key) for file, key in expected):
        raise ValueError(f'Incomplete or changed audit evidence: {folder}')
    info = json.loads(manifest.read_text())
    if (audit['status'] not in ('PASS_EXPLORATORY', 'FAIL') or
            info['status'] != 'EXPERIMENTAL_PREPARED' or info['depth'] not in (8,16,32) or
            info['corner'] not in ('TT','SS','FF') or not info.get('physical_layout') or info['depth'] != audit['depth'] or
            info['corner'] != audit['corner'] or any(sha(folder/name) != digest
            for name, digest in info['inputs'].items())):
        raise ValueError(f'Physical experiment identity mismatch: {folder}')
    depth = info['depth']
    log_text = log.read_text(errors='replace')
    if 'ngspice-44.2 done' not in log_text or 'No. of Data Rows' not in log_text:
        raise ValueError('Incomplete simulator log')
    with wave.open() as stream:
        if stream.readline().split() != ['time', 'v(PCLK)', *[f'v(DEC{i})' for i in range(depth)]]:
            raise ValueError('Unexpected waveform columns')
        rows = [[float(value) for value in line.split()] for line in stream]
    times = [row[0] for row in rows]
    if (not rows or any(len(row) != depth+2 or not all(map(math.isfinite, row)) for row in rows)
            or any(b <= a for a, b in zip(times, times[1:])) or times[-1] < (8*depth+.8)*1e-9):
        raise ValueError('Incomplete waveform')
    results = []
    for address in range(depth):
        start = 8*address
        column = address+2
        active = [row for row in rows if (start+5.5)*1e-9 <= row[0] <= (start+7.8)*1e-9]
        idle = [row for row in rows if (start+1.5)*1e-9 <= row[0] <= (start+3.8)*1e-9]
        if not active or not idle:
            raise ValueError(f'Missing plateau samples at address {address}')
        record = dict(address=address, evaluation_samples=len(active), precharge_samples=len(idle),
                      min_selected_v=min(row[column] for row in active),
                      max_wrong_v=max(value for row in active for i,value in enumerate(row[2:]) if i != address),
                      max_precharge_v=max(value for row in idle for value in row[2:]),
                      fall_deadline_v=voltage(rows,times,start+8.8,column))
        for edge, first, last, upward in [('rise',4,7.8,True),('fall',7.95,8.8,False)]:
            try:
                record[edge+'_crossing_ns'] = crossing(rows,column,start+first,start+last,upward)
            except ValueError:
                record[edge+'_crossing_ns'] = None
        if record['fall_crossing_ns'] is None:
            # Observe late release without changing the original audit deadline.
            try:
                late = crossing(rows,column,start+8.8,min(start+10,times[-1]*1e9),False)
                record['late_fall_ns'] = late-(start+8.8)
            except ValueError:
                record['late_fall_ns'] = None
        results.append(record)
    return dict(depth=depth, corner=info['corner'], original_status=audit['status'],
                original_error=audit.get('error'), audit_sha256=sha(audit_path),
                manifest_sha256=sha(manifest), waveform_sha256=sha(wave),
                pex_manifest_sha256=info['pex_manifest_sha256'], gds_sha256=info['gds_sha256'],
                missing_rises=sum(r['rise_crossing_ns'] is None for r in results),
                missing_falls=sum(r['fall_crossing_ns'] is None for r in results),
                bad_evaluation_rows=sum(r['min_selected_v']<1.44 or r['max_wrong_v']>.36 for r in results),
                bad_precharge_rows=sum(r['max_precharge_v']>.36 for r in results),
                rows=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    cases = [inspect(args.root/f'{depth}x8'/corner)
             for depth in (8,16,32) for corner in ('TT','SS','FF')]
    report = dict(status='DIAGNOSTIC_ONLY', qualification='NOT_CHARACTERIZED',
                  runner_sha256=sha(Path(__file__)), cases=cases)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(report,stream,indent=2)
        stream.write('\n')
    for case in cases:
        print(case['depth'],case['corner'],case['original_status'],
              'missing rises/falls',case['missing_rises'],case['missing_falls'],
              'bad evaluation/precharge rows',case['bad_evaluation_rows'],case['bad_precharge_rows'])

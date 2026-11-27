#!/usr/bin/env python3
"""Check every readback bit of an isolated Phase 6 phase-port fixture."""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
from pathlib import Path
import re


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def at(rows: list[list[float]], times: list[float], instant_ns: float, bit: int) -> float:
    index = bisect.bisect_left(times, instant_ns * 1e-9)
    if index == 0 or index >= len(rows):
        raise ValueError('Incomplete waveform at read sample')
    left, right = rows[index - 1], rows[index]
    fraction = (instant_ns * 1e-9 - left[0]) / (right[0] - left[0])
    return left[bit + 1] + fraction * (right[bit + 1] - left[bit + 1])


def audit(folder: Path) -> dict:
    manifest = json.loads((folder / 'manifest.json').read_text())
    depth = manifest['depth']
    if manifest['status'] != 'PREPARED' or depth not in (8, 32):
        raise ValueError('Wrong fixture identity')
    if any(sha(folder / name) != digest for name, digest in manifest['inputs'].items()):
        raise ValueError('Input hash mismatch')
    log = (folder / 'ngspice.log').read_text(errors='replace')
    if re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)', log, re.I | re.M) or \
       'ngspice-44.2 done' not in log:
        raise ValueError('Simulator incomplete or failed')
    with (folder / 'waveform.dat').open() as stream:
        header = stream.readline().split()
        if header != ['time', *[f'v(Q{bit})' for bit in range(8)]]:
            raise ValueError('Wrong waveform columns')
        rows = [[float(value) for value in line.split()] for line in stream]
    if len(rows) < 100 or any(len(row) != 9 or not all(math.isfinite(x) for x in row) for row in rows):
        raise ValueError('Invalid waveform')
    times = [row[0] for row in rows]
    if any(right <= left for left, right in zip(times, times[1:])):
        raise ValueError('Nonmonotonic waveform')
    samples = json.loads((folder / 'samples.json').read_text())
    reads = [sample for sample in samples if sample['operation'] == 'read']
    if len(reads) != 2 * depth or {sample['row'] for sample in reads} != set(range(depth)):
        raise ValueError('Incomplete row read coverage')
    failures = []
    for sample in reads:
        for bit in range(8):
            value = at(rows, times, sample['sample_ns'], bit)
            expected = (sample['expected'] >> bit) & 1
            if (expected and value < 1.44) or (not expected and value > .36):
                failures.append({'row': sample['row'], 'bit': bit, 'expected': expected,
                                 'voltage_v': value, 'sample_ns': sample['sample_ns']})
    return {'status': 'PASS_PHASE_FIXTURE' if not failures else 'FAIL_PHASE_FIXTURE',
            'depth': depth, 'corner': manifest['corner'], 'read_bits': len(reads) * 8,
            'failures': failures[:20], 'failure_count': len(failures),
            'waveform_sha256': sha(folder / 'waveform.dat'),
            'log_sha256': sha(folder / 'ngspice.log'),
            'manifest_sha256': sha(folder / 'manifest.json'),
            'qualification': 'NOT_CHARACTERIZED', 'physical_layout': False}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    result = audit(args.folder)
    (args.folder / 'audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    if result['status'] != 'PASS_PHASE_FIXTURE':
        raise SystemExit(1)


if __name__ == '__main__':
    main()

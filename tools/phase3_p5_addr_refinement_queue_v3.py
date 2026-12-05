#!/usr/bin/env python3
"""Serial, resumable ADDR bisection using independently audited v3 observations."""
from __future__ import annotations

import argparse
from collections import Counter
import fcntl
from pathlib import Path
import time

import phase3_p5_addr_matrix_v3 as runner
from phase3_p5_addr_refinement_v3 import folder_for, plan


def main(source: Path, root: Path, reports: Path, resolution: int, timeout: int):
    runner.require(resolution > 0 and timeout > 0, 'Invalid queue options')
    runner.require(root.is_relative_to(runner.ROOT/'build') and
                   reports.is_relative_to(runner.ROOT/'build') and
                   not reports.is_relative_to(root) and
                   not reports.is_relative_to(source), 'Invalid campaign paths')
    root.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    with (root/'.campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        while True:
            report = plan(source, root, resolution, prepare=True)
            report['queue_sha256'] = runner.sha(Path(__file__))
            path = reports/f'refinement_{time.time_ns()}.json'
            runner.write_json(path, report)
            counts = Counter(entry['state'] for entry in report['arcs'].values())
            print(f'{path}: {dict(counts)}', flush=True)
            if counts == {'BRACKETED_PROVISIONAL': len(report['arcs'])}:
                return
            cases = []
            for key, entry in report['arcs'].items():
                corner, pin, direction, mode = key.split('/')
                if entry['state'] == 'AWAITING_OBSERVATIONS':
                    for offset in entry['pending_offsets_ps']:
                        cases.append(folder_for(root, corner, int(pin), direction, mode, offset))
                elif entry['state'] == 'REFINEMENT_REQUIRED':
                    cases.append(Path(entry['prepared_path']))
            runner.require(cases, f'No runnable cases; review required: {dict(counts)}')
            for case in cases:
                runner.require(case.is_relative_to(root), 'Pending source observation; inspect source campaign')
                runner.require(not any((case/name).exists() for name in
                                   ('attempt.json', 'ngspice.log', 'exitcode.txt', 'waveform.dat', 'audit.json')),
                               f'Unsettled attempt requires review: {case}')
                print(f'RUN {case}', flush=True)
                runner.run(case, timeout)
                print(f'AUDITED {case} {runner.sha(case/"audit.json")}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('refinements', type=Path)
    parser.add_argument('reports', type=Path)
    parser.add_argument('--resolution-ps', type=int, default=250)
    parser.add_argument('--timeout-s', type=int, default=14400)
    args = parser.parse_args()
    main(args.source.resolve(), args.refinements.resolve(), args.reports.resolve(),
         args.resolution_ps, args.timeout_s)

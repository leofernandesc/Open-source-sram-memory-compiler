#!/usr/bin/env python3
"""Serial, resumable refinement of the six legacy ADDR0 read arcs."""
from __future__ import annotations

import argparse
from collections import Counter
import fcntl
from pathlib import Path
import time

import phase3_p5_addr_constraint as runner
from phase3_p5_addr_legacy_refinement import case_path, plan
from phase3_p5_addr_refinement_v4 import plan as matrix_plan


def main(root: Path, reports: Path, matrix_source: Path, matrix_root: Path,
         resolution: int, timeout: int, check: bool):
    runner.require(resolution > 0 and timeout > 0, 'Invalid queue options')
    build = runner.ROOT / 'build/phase3'
    runner.require(all(p.is_relative_to(build) for p in
                       (root, reports, matrix_source, matrix_root)) and
                   not reports.is_relative_to(root) and
                   not reports.is_relative_to(matrix_root) and
                   not reports.is_relative_to(matrix_source) and
                   not root.is_relative_to(matrix_root) and
                   not root.is_relative_to(matrix_source), 'Invalid campaign paths')
    runner.require(root.is_dir() and matrix_root.is_dir(), 'Prepared campaigns required')
    if check:
        report = plan(root, resolution, prepare=False)
        counts = Counter(entry['state'] for entry in report['arcs'].values())
        runner.require(len(report['arcs']) == 6, 'Expected six legacy arcs')
        print(f'CHECK {root}: {dict(counts)}', flush=True)
        return

    reports.mkdir(parents=True, exist_ok=True)
    with (matrix_root/'.campaign.lock').open('a') as matrix_lock, \
         (root/'.campaign.lock').open('a') as lock:
        fcntl.flock(matrix_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        previous = matrix_plan(matrix_source, matrix_root, resolution, prepare=False)
        runner.require(len(previous['arcs']) == 18 and all(
            entry['state'] == 'BRACKETED_PROVISIONAL' for entry in previous['arcs'].values()),
            'M1-01 matrix refinement remains incomplete')
        while True:
            report = plan(root, resolution, prepare=True)
            runner.require(len(report['arcs']) == 6, 'Expected six legacy arcs')
            report['queue_sha256'] = runner.sha(Path(__file__))
            path = reports / f'legacy_refinement_{time.time_ns()}.json'
            runner.write_json(path, report)
            counts = Counter(entry['state'] for entry in report['arcs'].values())
            print(f'{path}: {dict(counts)}', flush=True)
            if counts == {'BRACKETED_PROVISIONAL': 6}:
                return

            cases = []
            for key, entry in report['arcs'].items():
                corner, _, _, mode = key.split('/')
                if entry['state'] == 'AWAITING_OBSERVATIONS':
                    cases.extend(case_path(root, corner, mode, offset)
                                 for offset in entry['pending_offsets_ps'])
                elif entry['state'] == 'REFINEMENT_REQUIRED':
                    cases.append(Path(entry['prepared']['path']))
            runner.require(cases, f'No runnable cases; review required: {dict(counts)}')
            for case in cases:
                runner.require(case.is_relative_to(root), 'Unexpected refinement path')
                runner.require(not any((case/name).exists() for name in
                                   ('attempt.json', 'ngspice.log', 'exitcode.txt', 'waveform.dat', 'audit.json')),
                               f'Unsettled attempt requires review: {case}')
                print(f'RUN {case}', flush=True)
                runner.run(case, timeout)
                print(f'AUDITED {case} {runner.sha(case/"audit.json")}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('reports', type=Path)
    parser.add_argument('matrix_source', type=Path)
    parser.add_argument('matrix_root', type=Path)
    parser.add_argument('--resolution-ps', type=int, default=250)
    parser.add_argument('--timeout-s', type=int, default=14400)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    main(args.root.resolve(), args.reports.resolve(), args.matrix_source.resolve(),
         args.matrix_root.resolve(), args.resolution_ps, args.timeout_s, args.check)

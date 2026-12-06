#!/usr/bin/env python3
"""Validate OpenMP across corners, then resume serial ADDR bisection."""
from __future__ import annotations

import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path
import time

import phase3_p5_addr_matrix_v3 as base
import phase3_p5_addr_openmp_v4 as omp
from phase3_p5_addr_refinement_v4 import folder_for, plan


def validate_corners(root, timeout):
    for corner in ('SS', 'FF'):
        case = folder_for(root, corner, 0, 'fall', 'setup', 1000)
        reference = base.audit_result(case)
        base.require(reference == json.loads((case / 'audit.json').read_text()) and reference['status'] == 'PASS', 'Invalid reference')
        dest = omp.variant(case)
        if not (dest / 'audit.json').exists():
            omp.run(case, timeout)
        result = omp.audit_result(dest)
        base.require(result == json.loads((dest / 'audit.json').read_text()), 'Stored OpenMP audit differs')
        base.require(result['status'] == reference['status'] and result['waveform_sha256'] == reference['waveform_sha256'],
                     f'{corner} OpenMP waveform equivalence requires review')
        elapsed = json.loads((dest / 'execution.json').read_text())['elapsed_s']
        historical = (case / 'exitcode.txt').stat().st_mtime - (case / 'attempt.json').stat().st_mtime
        base.require(historical > 0 and elapsed < historical, f'{corner} OpenMP speedup requires review')
        print(f'VALIDATED {corner}: identical waveform, {elapsed:.3f}s vs {historical:.3f}s historical', flush=True)


def main(source, root, reports, resolution, timeout, check):
    base.require(resolution > 0 and timeout > 0, 'Invalid options')
    base.require(root.is_relative_to(base.ROOT / 'build') and reports.is_relative_to(base.ROOT / 'build')
                 and not reports.is_relative_to(root) and not reports.is_relative_to(source), 'Invalid campaign paths')
    if check:
        report = plan(source, root, resolution, prepare=False)
        print(Counter(a['state'] for a in report['arcs'].values()))
        for corner in ('SS', 'FF'):
            case = folder_for(root, corner, 0, 'fall', 'setup', 1000)
            base.require(base.audit_result(case)['status'] == 'PASS', 'Invalid pilot reference')
        return
    reports.mkdir(parents=True, exist_ok=True)
    with (root / '.campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        validate_corners(root, timeout)
        while True:
            report = plan(source, root, resolution, prepare=True)
            report['queue_sha256'] = base.sha(Path(__file__))
            report['openmp_executor_sha256'] = base.sha(Path(omp.__file__))
            base.write_json(reports / f'refinement_v4_{time.time_ns()}.json', report)
            counts = Counter(a['state'] for a in report['arcs'].values())
            print(dict(counts), flush=True)
            if counts == {'BRACKETED_PROVISIONAL': 18}:
                return
            cases = []
            for key, entry in report['arcs'].items():
                corner, pin, direction, mode = key.split('/')
                if entry['state'] == 'AWAITING_OBSERVATIONS':
                    cases.extend(folder_for(root, corner, int(pin), direction, mode, offset)
                                 for offset in entry['pending_offsets_ps'])
                elif entry['state'] == 'REFINEMENT_REQUIRED':
                    cases.append(Path(entry['prepared_path']))
            base.require(cases, f'No runnable cases: {dict(counts)}')
            for case in cases:
                base.require(case.is_relative_to(root) and not any((case / name).exists() for name in omp.ARTIFACTS), 'Unsettled original attempt')
                omp.run(case, timeout)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('refinements', type=Path)
    parser.add_argument('reports', type=Path)
    parser.add_argument('--resolution-ps', type=int, default=250)
    parser.add_argument('--timeout-s', type=int, default=14400)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    main(args.source.resolve(), args.refinements.resolve(), args.reports.resolve(), args.resolution_ps, args.timeout_s, args.check)

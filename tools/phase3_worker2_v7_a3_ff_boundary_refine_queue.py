#!/usr/bin/env python3
"""Execute the independently admitted FF A3 tLOW/period allocation."""
import argparse
from pathlib import Path
import subprocess

import phase3_worker2_v7_a3_ff_width_queue as queue

BUNDLE = queue.EXCHANGE / 'v7_a3_ff_boundary_refine_20261217'
RESULTS = queue.EXCHANGE / 'v7_a3_ff_boundary_refine_results_20261217'
ERROR = queue.BASE / 'phase3-worker2-a3-boundary-refine-error.json'


def status():
    return {
        case: queue.read(RESULTS / case / 'receipt.json')['status']
        if (RESULTS / case / 'receipt.json').is_file() else 'PENDING'
        for case in queue.read(BUNDLE / 'handoff.json')['cases']
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check', 'run', 'collect'))
    parser.add_argument('--target', type=Path)
    args = parser.parse_args()
    queue.BUNDLE = BUNDLE
    queue.RESULTS = RESULTS
    queue.WORK = queue.BASE / 'v7_m2_a3_ff_boundary_refine_worker_20261217'
    queue.REL_BATCH = Path('build/phase3/v7_m2_a3_ff_boundary_refine_20261217')
    queue.HANDOFF_SHA = '841fbef717dea4632d9f03a3b000e24b188c4c645d23726098ed6aa493e478c7'
    data = queue.allocation()
    if args.action == 'check':
        queue.check(data)
    elif args.action == 'run':
        try:
            queue.run_one(data)
        except (OSError, RuntimeError, subprocess.SubprocessError) as error:
            queue.write(ERROR, {'error': str(error)})
            raise
    else:
        if args.target is None:
            parser.error('collect requires --target')
        queue.collect(data, args.target.resolve())


if __name__ == '__main__':
    main()

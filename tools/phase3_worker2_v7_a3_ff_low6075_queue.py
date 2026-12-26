#!/usr/bin/env python3
"""Execute the independently admitted FF A3 tLOW/period allocation."""
import argparse
from pathlib import Path
import subprocess

import phase3_worker2_v7_a3_ff_width_queue as queue

BUNDLE = queue.EXCHANGE / 'v7_a3_ff_low6075_20261225'
RESULTS = queue.EXCHANGE / 'v7_a3_ff_low6075_results_20261225'
ERROR = queue.BASE / 'phase3-worker2-a3-low6075-error.json'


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
    queue.WORK = queue.BASE / 'v7_m2_a3_ff_low6075_worker_20261225'
    queue.REL_BATCH = Path('build/phase3/v7_m2_a3_ff_low6075_20261225')
    queue.HANDOFF_SHA = '8bced2ab6fc16404a62d4856fc5cdb69a9c668c582f6c5e1fb3d04d3d1796fae'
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

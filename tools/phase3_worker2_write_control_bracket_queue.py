#!/usr/bin/env python3
"""Publish the three write-control setup bracket diagnostics independently of the sealed queue."""
from pathlib import Path
import sys

import phase3_worker2_queue as queue


def main():
    # Reuse the existing receipt, archive, collection and publication protocol.
    # Keep the first five diagnostics and the sealed official manifest intact.
    queue.JOBS = ('write-csb-setup1250', 'write-csb-setup1500', 'write-csb-setup2000')
    queue.ADAPTER = 'tools/phase3_worker2_write_control_bracket.py'
    queue.OUT = Path('build/phase3/worker2_write_control_bracket_20261207')
    queue.DIAGNOSTICS = queue.EXCHANGE / 'write_control_bracket_20261207'
    if len(sys.argv) > 1 and sys.argv[1] == 'run':
        scope = str(Path(__file__).resolve().relative_to(queue.ROOT))
        queue.require(not queue.worker.git('status', '--porcelain', '--', scope, capture=True).strip(),
                      f'Uncommitted queue: {scope}')
        queue.require(not queue.worker.git('status', '--porcelain', '--', queue.ADAPTER, capture=True).strip(),
                      f'Uncommitted adapter: {queue.ADAPTER}')
        queue.require(queue.worker.git('ls-files', '--', scope, queue.ADAPTER, capture=True).splitlines()
                      == sorted([scope, queue.ADAPTER]), 'Recovery tools must be tracked')
    queue.main()


if __name__ == '__main__':
    main()

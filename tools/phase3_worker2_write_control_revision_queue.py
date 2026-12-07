#!/usr/bin/env python3
"""Publish the two write-control revision diagnostics independently of the original queue."""
from pathlib import Path
import sys

import phase3_worker2_queue as queue


def main():
    # Reuse the existing receipt, archive, collection and publication protocol.
    # Keep the first five diagnostics and the sealed official manifest intact.
    queue.JOBS = ('write-csb-positive-precharge', 'write-csb-negative-precharge')
    queue.ADAPTER = 'tools/phase3_worker2_write_control_revision.py'
    queue.OUT = Path('build/phase3/worker2_write_control_revision_20261206')
    queue.DIAGNOSTICS = queue.EXCHANGE / 'write_control_revision_20261206'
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

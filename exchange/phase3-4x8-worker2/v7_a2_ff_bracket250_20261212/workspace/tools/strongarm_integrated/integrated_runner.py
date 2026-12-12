"""Reuse the sealed C250 monitor with the integrated fixture's 370 ns horizon."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'strongarm_uniform'))
import run_once


def phase(log, progress):
    if progress is None:
        return run_once_phase(log, progress)
    if progress >= 369.99 or b'No. of Data Rows' in log:
        return 'EXPORT_OR_COMPLETION'
    return 'TRANSIENT'


run_once_phase = run_once.phase

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('--timeout', type=float, default=7200)
    parser.add_argument('--stall', type=float, default=1200)
    args = parser.parse_args()
    target = args.run.resolve()
    assert run_once.load(target/'preflight.json')['stop_ns'] == 370
    run_once.phase = phase
    run_once.simulate(target, args.timeout, args.stall)

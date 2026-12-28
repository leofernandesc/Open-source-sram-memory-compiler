"""Apply characterization resource limits and reuse the sealed ngspice monitor."""
import json
import os
from pathlib import Path
import resource
import sys

tools=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(tools/'strongarm_uniform'))
import run_once


def main(run):
    run=run.resolve()
    config=json.loads((run/'config.json').read_text())
    pre=json.loads((run/'preflight.json').read_text())
    timeout=config['timeout_s']
    mem=int(config['memory_mb']*2**20)
    resource.setrlimit(resource.RLIMIT_AS,(mem,mem))
    cpu=int(timeout)+1
    resource.setrlimit(resource.RLIMIT_CPU,(cpu,cpu))
    resource.setrlimit(resource.RLIMIT_FSIZE,(512*2**20,512*2**20))
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    inherited=run_once.phase
    def phase(log,progress):
        if progress is None:
            return inherited(log,progress)
        if progress>=pre['stop_ns']-.01 or b'No. of Data Rows' in log:
            return 'EXPORT_OR_COMPLETION'
        return 'TRANSIENT'
    run_once.phase=phase
    run_once.simulate(run,timeout,1200)


if __name__=='__main__':
    main(Path(sys.argv[1]))

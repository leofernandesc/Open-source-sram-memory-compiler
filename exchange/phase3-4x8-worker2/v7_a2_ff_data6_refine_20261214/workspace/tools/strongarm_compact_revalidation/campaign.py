"""Run only explicitly authorized candidate_480_v7 transients, in gated order."""
import argparse
import fcntl
from pathlib import Path
import shutil
import subprocess
import sys

from compact_prepare import OUT, REF, ROOT, PEX, GEO, ORDER, STAGES, DIGEST, receipt_check, load, sha
import importlib.util

from prepare_integrated import BRANCH, IMAGE, git

spec = importlib.util.spec_from_file_location('archived_campaign', ROOT/'tools/strongarm_integrated/campaign.py')
archived = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archived)
docker, atomic_json, now = archived.docker, archived.atomic_json, archived.now
SCRIPT = Path(__file__).resolve().parent
MONITORS = {
    'c250': 'tools/strongarm_uniform/run_once.py',
    'integrated': 'tools/strongarm_integrated/integrated_runner.py',
}


def verify_case(run):
    manifest = load(OUT/'manifest.json')
    key = str((run/'preflight.json').relative_to(OUT))
    assert sha(run/'preflight.json') == manifest['files'][key]
    state = load(run/'preflight.json')
    assert state['gate']=='READY' and state['corner']==run.name.lower()
    assert state['pinned']==manifest['identity'] and state['physical_pex_sha256']==DIGEST
    assert all(sha(run/name)==value for name,value in state['outputs'].items())
    return state


def verify():
    manifest = load(OUT/'manifest.json')
    assert manifest['branch']==git('branch','--show-current')==BRANCH
    assert manifest['identity']==receipt_check() and manifest['eda_image']==IMAGE
    assert manifest['order']==list(ORDER)
    assert all(sha(OUT/name)==value for name,value in manifest['files'].items())
    assert all(sha(ROOT/name)==value for name,value in manifest['runtime_sources'].items())
    assert all(sha(REF/'build/phase3'/name)==value for name,value in manifest['observer_sources'].items())
    models = set()
    for stage in STAGES:
        for corner in ORDER:
            run = OUT/stage/corner
            case = verify_case(run)
            assert case['stop_ns'] == (250 if stage=='c250' else 370)
            models.add(sha(run/'model_hashes.json'))
    assert len(models)==1
    docker('image','inspect',IMAGE,check=True,stdout=subprocess.DEVNULL)
    code = '''import hashlib, json, pathlib, sys
models=json.loads(pathlib.Path(sys.argv[1]).read_text())
assert len(models)==319
for p,h in models.items():
    assert hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h,p
assert pathlib.Path('/opt/ngspice/ngspice-44.2/bin/ngspice').is_file()
print('319 modelos SKY130A conferidos')
'''
    docker('run','--rm',*archived.image_args(),'-B','-c',code,
           str((OUT/'c250/SS/model_hashes.json').relative_to(ROOT)),check=True)
    subprocess.run([sys.executable,'-B','-c','import numpy'],check=True)
    print('OFFLINE_READY | C250 SS TT FF | integrada SS TT FF',flush=True)


def run_one(run, stage):
    verify_case(run)
    name = f'sram-480-v7-{stage}-{run.name.lower()}'
    request = run/'launch.json'
    state = archived.container_state(name)
    if not request.exists():
        if state is not None or (run/'attempt.json').exists() or (run/'simulation.json').exists():
            raise RuntimeError(f'Execução preexistente sem lançamento registrado: {run}')
        if subprocess.run(['pgrep','-x','ngspice'],stdout=subprocess.DEVNULL).returncode != 1:
            raise RuntimeError('Há outro processo ngspice ativo')
        if shutil.disk_usage(OUT).free < archived.DISC_SPACE:
            raise RuntimeError('Menos de 1 GiB livre para ondas e logs')
        command = ['run','-d','--init','--name',name,*archived.image_args(),'-B',
                   MONITORS[stage],str(run.relative_to(ROOT)),'--timeout','7200','--stall','1200']
        atomic_json(request,dict(command=['docker',*command],utc=now(),preflight_sha256=sha(run/'preflight.json')))
        with (run/'launcher.log').open('x') as log:
            docker(*command,stdout=log,stderr=subprocess.STDOUT,check=True)
    else:
        assert load(request)['preflight_sha256']==sha(run/'preflight.json')
    state = archived.container_state(name)
    if state is not None:
        with (run/'container_wait.log').open('a') as log:
            docker('wait',name,stdout=log,stderr=subprocess.STDOUT,check=True)
        with (run/'container.log').open('w') as log:
            docker('logs',name,stdout=log,stderr=subprocess.STDOUT,check=True)
        atomic_json(run/'container_state.json',archived.container_state(name))
    if not (run/'simulation.json').exists():
        atomic_json(run/'simulation.json',dict(status='INCONCLUSIVE',termination='INTERRUPTED_NO_RUNNER_RECEIPT'))
    with (run/'analysis.log').open('a') as log:
        # An analysis crash leaves the completed transient available on resume.
        subprocess.run([sys.executable,'-B',str(SCRIPT/'analysis.py'),stage,str(run)],
                       cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
    result = load(run/'decision.json')
    receipt = dict(stage=stage,corner=run.name,utc=now(),physical_pex_sha256=DIGEST,result=result,
                   files={p.name:sha(p) for p in sorted(run.iterdir()) if p.is_file() and p.name!='receipt.json'})
    atomic_json(run/'receipt.json',receipt)
    return receipt


def campaign():
    with (OUT/'.campaign.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        verify()
        results = {}
        queue = [(stage,corner) for stage in STAGES for corner in ORDER]
        for index,(stage,corner) in enumerate(queue):
            run = OUT/stage/corner
            key = f'{stage}/{corner}'
            print(now(), key, flush=True)
            if (run/'receipt.json').exists():
                receipt = load(run/'receipt.json')
                assert receipt['physical_pex_sha256']==DIGEST and receipt['corner']==corner and receipt['stage']==stage
                assert all(sha(run/name)==digest for name,digest in receipt['files'].items())
            else:
                receipt = run_one(run,stage)
            verdict = receipt['result']['gate']
            results[key] = verdict
            atomic_json(OUT/'campaign.json',dict(order=[f'{s}/{c}' for s,c in queue],results=results,
                 pending=[f'{s}/{c}' for s,c in queue[index+1:]], last=key, utc=now(),
                 status=('HALTED_'+verdict if verdict!='PASS' else 'COMPLETE' if index==5 else 'RUNNING')))
            print(now(),key,verdict,flush=True)
            if verdict!='PASS':
                return 1
    return 0


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--check',action='store_true')
    action.add_argument('--run',action='store_true')
    if parser.parse_args().check:
        verify()
    else:
        sys.exit(campaign())

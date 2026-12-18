"""Supervise three sequential nominal transients and package verified results."""
import argparse
import fcntl
import hashlib
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

from nominal_prepare import BASE, BRANCH, CORNERS, DIGEST, HERE, IMAGE, OUT, PEX, ROOT, git, load, sha

spec=spec_from_file_location('nominal_archived_supervisor',ROOT/'tools/strongarm_integrated/campaign.py')
archived=module_from_spec(spec)
spec.loader.exec_module(archived)
docker,save,now=archived.docker,archived.atomic_json,archived.now
GIB=2**30
RUN_DISK_RESERVE=3*GIB


def preflight(models=False):
    m=load(OUT/'manifest.json')
    assert git('branch','--show-current')==m['branch']==BRANCH
    assert git('merge-base','--is-ancestor',BASE,'HEAD')==''
    assert m['pex_sha256']==sha(PEX)==DIGEST and IMAGE==m['image']
    assert m['status']=='OFFLINE_READY'
    for folder,key in ((OUT,'files'),(ROOT,'runtime')):
        for name,h in m[key].items():
            assert sha(folder/name)==h,(key,name)
    if models:
        docker('image','inspect',IMAGE,check=True,stdout=subprocess.DEVNULL)
        code='''import hashlib,json,pathlib,sys
models=json.loads(pathlib.Path(sys.argv[1]).read_text())
assert len(models)==319
assert pathlib.Path('/opt/ngspice/ngspice-44.2/bin/ngspice').is_file()
for n,h in models.items():
    assert hashlib.sha256(pathlib.Path(n).read_bytes()).hexdigest()==h,n
alias=pathlib.Path('/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice')
assert str(alias.resolve()) in models
print('319 modelos SKY130A conferidos')
'''
        hashes={sha(OUT/c/'model_hashes.json') for c in CORNERS}
        assert len(hashes)==1
        docker('run','--rm',*archived.image_args(),'-B','-c',code,
               str((OUT/'TT/model_hashes.json').relative_to(ROOT)),check=True)
        subprocess.run([sys.executable,'-B','-c','import numpy'],check=True)
    print('OFFLINE_READY | TT → SS → FF | nenhum SPICE no preflight',flush=True)


def active_attempts():
    file=OUT/'attempts.json'
    mapping=load(file) if file.exists() else dict.fromkeys(CORNERS,1)
    assert set(mapping)==set(CORNERS) and all(type(v) is int and v>=1 for v in mapping.values())
    return mapping


def attempt(corner, n):
    return OUT/corner if n==1 else OUT/f'attempt_{n:02}'/corner


def verify_case(run):
    primary=OUT/run.name
    for p in ('preflight.json',*load(primary/'preflight.json')['outputs']):
        assert sha(run/p)==sha(primary/p),run/p


def retry(corner):
    mapping=active_attempts()
    previous=attempt(corner,mapping[corner])
    assert (previous/'receipt.json').is_file(), 'Exigido recibo da tentativa anterior.'
    report=load(previous/'receipt.json')
    assert report['simulator_status']!='COMPLETED','Onda completa disponível. Use análise offline.'
    n=mapping[corner]+1
    run=attempt(corner,n)
    run.mkdir(parents=True)
    primary=OUT/corner
    for p in ('preflight.json',*load(primary/'preflight.json')['outputs']):
        shutil.copyfile(primary/p,run/p)
    verify_case(run)
    mapping[corner]=n
    save(OUT/'attempts.json',mapping)
    print(f'{corner} tentativa {n} preparada; execute --run para iniciar, sem repetir os outros corners.')


def receipt(run):
    q=load(run/'qualification.json')
    record=dict(corner=run.name,status=q['status'],physical_pex_sha256=DIGEST,utc=now(),
        simulator_status=q['simulation']['status'],functional_validation=q['functional_validation']['status'],
        files={p.name:sha(p) for p in sorted(run.iterdir()) if p.is_file() and p.name!='receipt.json'})
    save(run/'receipt.json',record)
    return record


def run_one(run, n):
    verify_case(run)
    signed=run/'receipt.json'
    if signed.exists():
        r=load(signed)
        assert r['physical_pex_sha256']==DIGEST
        assert all(sha(run/p)==h for p,h in r['files'].items())
        return r
    name=f'sram-480-nominal-{run.name.lower()}-{n:02}'
    launch,sim=run/'launch.json',run/'simulation.json'
    if not launch.exists():
        assert not sim.exists() and not (run/'attempt.json').exists()
        assert archived.container_state(name) is None
        assert subprocess.run(['pgrep','-x','ngspice'],stdout=subprocess.DEVNULL).returncode==1
        if shutil.disk_usage(OUT).free < RUN_DISK_RESERVE:
            raise RuntimeError('A campanha exige 3 GiB livres antes de cada novo transiente.')
        cmd=['run','-d','--init','--name',name,*archived.image_args(),'-B',
             str((HERE/'monitor.py').relative_to(ROOT)),str(run.relative_to(ROOT))]
        save(launch,dict(command=['docker',*cmd],utc=now(),preflight_sha256=sha(run/'preflight.json')))
        with (run/'launcher.log').open('x') as log:
            docker(*cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
    else:
        assert load(launch)['preflight_sha256']==sha(run/'preflight.json')
    state=archived.container_state(name)
    if state is not None and not sim.exists():
        with (run/'container_wait.log').open('a') as log:
            docker('wait',name,stdout=log,stderr=subprocess.STDOUT,check=True)
        state=archived.container_state(name)
    if state is not None:
        save(run/'container_state.json',state)
    if not sim.exists():
        save(sim,dict(status='INCONCLUSIVE',termination='INTERRUPTED_NO_RUNNER_RECEIPT',
                      container_state=state))
    with (run/'analysis.log').open('a') as log:
        subprocess.run([sys.executable,'-B',str(HERE/'analyze.py'),str(run)],
                       stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,check=True)
    return receipt(run)


def package(mapping):
    master=load(OUT/'campaign.json')
    assert master['state'] in ('CLOSED','HALTED') and master['attempts']==mapping
    data=load(OUT/'manifest.json')
    files={n:OUT/n for n in ('manifest.json','campaign.json','historical_access.json')}
    if (OUT/'attempts.json').exists():
        files['attempts.json']=OUT/'attempts.json'
    for path in data['runtime']:
        files[path]=ROOT/path
    for path in data['files']:
        if path.startswith('source/'):
            files[path]=OUT/path
    for name,n in mapping.items():
        run=attempt(name,n)
        if (run/'receipt.json').exists():
            r=load(run/'receipt.json')
            assert all(sha(run/p)==h for p,h in r['files'].items())
        for p in run.iterdir():
            if p.is_file() and p.suffix!='.tmp':
                files[str(p.relative_to(OUT))]=p
        for i in range(1,n):
            old=attempt(name,i)
            for n0 in ('receipt.json','simulation.json','attempt.json','launch.json','ngspice.log','progress.jsonl'):
                p=old/n0
                if p.is_file():
                    files[str(p.relative_to(OUT))]=p
    # A failed pack can be restarted with --zip. Keep waveforms on disk.
    dest=Path.home()/'Downloads'
    dest.mkdir(exist_ok=True)
    assert shutil.disk_usage(dest).free > sum(p.stat().st_size for p in files.values()) + 128*2**20, (
        'Espaço insuficiente para o limite superior do ZIP')
    output=dest/'phase3_candidate_480_v7_nominal_acesso_io_potencia.zip'
    temp=output.with_suffix('.tmp')
    checks={n:sha(p) for n,p in sorted(files.items())}
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for n,p in sorted(files.items()):
            z.write(p,n)
        z.writestr('SHA256SUMS',''.join(f'{h}  {n}\n' for n,h in checks.items()))
    with zipfile.ZipFile(temp) as z:
        for n,h in checks.items():
            with z.open(n) as stream:
                assert hashlib.file_digest(stream,'sha256').hexdigest()==h,n
    temp.replace(output)
    output.with_suffix('.zip.sha256').write_text(f'{sha(output)}  {output.name}\n')
    print(output,flush=True)


def execute():
    preflight(models=True)
    mapping=active_attempts()
    results={}
    halted=False
    for corner in CORNERS:
        n=mapping[corner]
        print(now(),corner,'tentativa',n,flush=True)
        r=run_one(attempt(corner,n),n)
        results[corner]={k:r[k] for k in ('status','simulator_status','functional_validation')}
        halted=r['simulator_status']!='COMPLETED' or r['status']=='ERROR'
        state='HALTED' if halted else 'CLOSED' if corner==CORNERS[-1] else 'RUNNING'
        save(OUT/'campaign.json',dict(state=state,attempts=mapping,results=results))
        print(corner,r['status'],flush=True)
        if halted:
            break
    package(mapping)
    return 0 if len(results)==len(CORNERS) and all(x['status']=='PASS' for x in results.values()) else 1


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    x=p.add_mutually_exclusive_group(required=True)
    x.add_argument('--check',action='store_true')
    x.add_argument('--run',action='store_true')
    x.add_argument('--retry',choices=CORNERS)
    x.add_argument('--zip',action='store_true')
    args=p.parse_args()
    if args.check:
        preflight(models=True)
    else:
        with (OUT/'.campaign.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if args.run:
                sys.exit(execute())
            preflight()
            if args.retry:
                retry(args.retry)
            else:
                package(active_attempts())

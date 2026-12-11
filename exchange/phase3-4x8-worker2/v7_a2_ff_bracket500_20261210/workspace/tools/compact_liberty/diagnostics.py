"""Supervise diagnostics through the existing nominal Docker monitor."""
import argparse
import csv
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import zipfile

from analyze_diag import analyze, failed_simulation
from build import CORNERS, PEX, dump, require
from prepare import INPUT_FILES, PILOT_STOP, PORTS, STOP, V4, V4_SHIFT, V4_STATIC, VERSION
from prepare_v4 import RECOVERY, recovery_values

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
DEFAULT=ROOT/'build/liberty4x8_diagnostics_v4'
LOCK=ROOT/'build/.liberty4x8_diagnostics.lock'
IMAGE='isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8'
MONITOR='tools/strongarm_nominal/monitor.py'
RUNNER='tools/strongarm_uniform/run_once.py'
RUNTIME=(MONITOR, RUNNER, 'tools/strongarm_uniform/build_variant.py')
FREE=3*2**30


def load(p):
    return json.loads(p.read_text())


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def save(p,data):
    tmp=p.with_suffix('.tmp')
    dump(tmp,data)
    tmp.replace(p)


def docker(*args,**kwargs):
    return subprocess.run(['docker',*args],text=True,**kwargs)


def image_args():
    return ['--network','none','--user',f'{ROOT.stat().st_uid}:{ROOT.stat().st_gid}',
            '--mount',f'type=bind,src={ROOT},dst=/work','-w','/work',
            '--entrypoint','python3',IMAGE]


def idle(*, allow_parallel=False):
    names=docker('ps','--format','{{.Names}}',capture_output=True,check=True).stdout.splitlines()
    require(not any(n.startswith('sram-compact-diag-') for n in names),
            'Outro diagnóstico compacto já está ativo.')
    if not allow_parallel:
        require(not any(n.startswith(('sram8','sram-','strongarm')) for n in names),
                'Outra campanha SRAM está ativa.')
        require(subprocess.run(['pgrep','-x','ngspice'],capture_output=True).returncode==1,
                'ngspice ativo ou consulta indisponível.')
    require(shutil.disk_usage(ROOT).free>=FREE,'Reserve 3 GiB de disco.')


def planned_corners(root):
    plan=load(root/'TT/plan.json')
    require((plan.get('version')==VERSION and plan['kind'] in ('pilot','full'))
            or (plan.get('version')==V4 and plan['kind']=='complement'),
            'Use a prepared v3 or v4 directory.')
    return ('TT',) if plan['kind']=='pilot' else CORNERS


def verify_receipt(case):
    receipt=load(case/'receipt.json')
    require(all(digest(case/n)==h for n,h in receipt['files'].items()),'receipt mismatch')
    return receipt


def check(root):
    require(subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
            =='feature/phase3-infra-leonardo','branch')
    corners=planned_corners(root)
    version=load(root/'TT/plan.json')['version']
    pilot=len(corners)==1
    model_hashes=set()
    for c in corners:
        case=root/c
        plan=load(case/'plan.json')
        kind='pilot' if pilot else 'full'
        horizon=PILOT_STOP if pilot else STOP
        pins=set(PORTS)
        if version==V4:
            kind='complement' if c=='TT' else 'full'
            horizon=306.5+V4_SHIFT[kind]
            if c=='TT':
                pins={'CLK'}
                require(digest(root/RECOVERY)==plan['recovery_sha256'],'TT recovery hash')
                recovered=load(root/RECOVERY)
                require(recovered['functional_status']=='PASS' and
                        set(recovery_values(recovered))=={(p,e) for p in PORTS[1:] for e in ('rise','fall')},
                        'TT recovery coverage')
            require(tuple(plan['static_ns'])==V4_STATIC
                    and plan['history_shift_ns']==V4_SHIFT[kind]
                    and plan['pulse_windows']['CLK']['post_baseline_ns']==[10,11]
                    and plan['pulse_windows']['CLK']['extended_charge_ns']==11,'v4 windows')
        require(plan['physical_pex_sha256']==PEX and plan['version']==version
                and set(plan['files'])==set(INPUT_FILES)
                and plan['kind']==kind and plan['horizon_ns']==horizon,'plan schema')
        if not pilot:
            require(set(plan['pulse_windows'])==pins and
                    [(r['address'],r['word']) for r in plan['readback']]==list(enumerate((255,0,255,0))),
                    'windows/readbacks')
        require(len(load(case/'model_hashes.json'))==319,'model count')
        for n,h in plan['files'].items():
            require(digest(case/n)==h,n)
        model_hashes.add(digest(case/'model_hashes.json'))
    require(len(model_hashes)==1,'model sets differ')
    return corners


def check_models(root, corner='TT'):
    code="""import hashlib,json,os,pathlib,sys
models=json.loads(pathlib.Path(sys.argv[1]).read_text())
assert len(models)==319
assert all(hashlib.sha256(pathlib.Path(n).read_bytes()).hexdigest()==h for n,h in models.items())
assert os.access('/opt/ngspice/ngspice-44.2/bin/ngspice',os.X_OK)
print('READY | 319 hashes de modelos conferidos')
"""
    docker('run','--rm','--memory=256m',*image_args(),'-B','-c',code,
               str((root/corner/'model_hashes.json').relative_to(ROOT)),check=True)


def pilot_gate(root):
    case=root.with_name(root.name+'_pilot')/'TT'
    require((case/'receipt.json').is_file(), f'Expected a sealed TT pilot in {case}')
    receipt=verify_receipt(case)
    require(receipt['status']=='PASS' and {'analysis.json','plan.json',*INPUT_FILES} <= receipt['files'].keys(),
            'TT pilot gate did not pass')
    analysis=load(case/'analysis.json')
    require(analysis['status']=='PASS' and analysis['kind']=='pilot'
            and abs(analysis['end_ns']-PILOT_STOP)<=1e-5 and analysis['electrical_measurements']==0,
            'TT pilot analysis is not a completed convergence check')
    pilot=load(case/'plan.json')
    full=load(root/'TT/plan.json')
    require(pilot['kind']=='pilot' and pilot['version']==VERSION and pilot['horizon_ns']==PILOT_STOP
            and all(pilot[k]==full[k] for k in ('vectors','nominal_deck_sha256','input_archive_sha256',
                                               'physical_pex_sha256'))
            and all(pilot['files'][n]==full['files'][n] for n in INPUT_FILES[1:]),
            'TT pilot inputs differ')
    pilot_deck=(case/'bench.spice').read_bytes()
    old=f'\ntran 10p {PILOT_STOP:g}n 0 25p\n'.encode()
    new=f'\ntran 10p {STOP:g}n 0 25p\n'.encode()
    require(pilot_deck.count(old)==1 and pilot_deck.replace(old,new)==(root/'TT/bench.spice').read_bytes(),
            'TT pilot deck differs beyond tran stop')
    return dict(pilot_receipt_sha256=digest(case/'receipt.json'), pilot_analysis_sha256=digest(case/'analysis.json'))



def run_case(case, *, allow_parallel=False, analyst=None):
    signed, launch, sim = (case/n for n in ('receipt.json','launch.json','simulation.json'))
    if signed.exists():
        return verify_receipt(case)['status']
    if not launch.exists():
        idle(allow_parallel=allow_parallel)
        require(not any((case/n).exists() for n in ('attempt.json','ngspice.log','simulation.json','waveform.dat')),
                'Saída sem registro de lançamento.')
        m=load(case/'plan.json')
        save(case/'preflight.json',dict(gate='READY',active_strongarm=8,stop_ns=m['horizon_ns'],
                                       outputs=m['files']))
        save(case/'config.json',dict(timeout_s=600 if m.get('kind')=='pilot' else 4500,memory_mb=3072))
        name=f'sram-compact-diag-{case.name.lower()}-{time.time_ns()}'
        cmd=['run','-d','--init','--memory=3g','--memory-swap=3584m','--cpus=1',
             '--name',name,*image_args(),'-B',MONITOR,str(case.relative_to(ROOT))]
        save(launch,dict(container=name,command=cmd,allow_parallel=allow_parallel,plan_sha256=digest(case/'plan.json'),
                         inputs={n:digest(case/n) for n in ('preflight.json','config.json')},
                         runtime={n:digest(ROOT/n) for n in RUNTIME}))
        with (case/'launcher.log').open('x') as out:
            docker(*cmd,check=True,stdout=out,stderr=subprocess.STDOUT)
    attempt=load(launch)
    require(digest(case/'plan.json')==attempt['plan_sha256'],'launch plan drift')
    require(all(digest(ROOT/n)==h for n,h in attempt['runtime'].items()),'runtime drift')
    require(all(digest(case/n)==h for n,h in attempt['inputs'].items()),'launch inputs drift')
    timeout=load(case/'config.json')['timeout_s']
    name=attempt['container']
    active=docker('ps','--format','{{.Names}}',capture_output=True,check=True).stdout.splitlines()
    if name in active:
        with (case/'container_wait.log').open('a') as out:
            docker('wait',name,check=True,stdout=out,timeout=timeout+150)
    if not sim.exists():
        return 'INTERRUPTED'
    try:
        result=(analyst or analyze)(case)
    except (ValueError,KeyError,OSError) as exc:
        result=dict(status='INVALID_EVIDENCE',error=str(exc))
    save(case/'analysis.json',result)
    record=dict(status=result['status'],corner=case.name,physical_pex_sha256=PEX,
                files={p.name:digest(p) for p in case.iterdir() if p.is_file() and p!=signed})
    save(signed,record)
    return result['status']


def package(root):
    table=[]
    version=load(root/'TT/plan.json')['version']
    recovered=recovery_values(load(root/RECOVERY)) if version==V4 else {}
    for c in planned_corners(root):
        case=root/c
        if load(case/'plan.json')['kind']=='pilot':
            continue
        r=load(case/'analysis.json') if (case/'receipt.json').is_file() else {}
        default=r.get('status','PENDING')
        power=r.get('static',{}).get('power_w')
        source=f'v{version}:{c}'
        table.append([c,'P_STATIC','',power,'W','PASS' if power is not None else default,source])
        for pin in PORTS:
            for edge in ('rise','fall'):
                if c=='TT' and (pin,edge) in recovered:
                    table.append([c,pin,edge,recovered[pin,edge],'F','PASS','v3:TT:offline_reanalysis'])
                else:
                    value=r.get('pins',{}).get(pin,{}).get(edge,{}).get('effective_f')
                    table.append([c,pin,edge,value,'F','PASS' if value is not None else default,source])
    with (root/'measurements.tmp').open('w',newline='') as f:
        csv.writer(f).writerows([['corner','metric_or_pin','edge','value','unit','status','source'],*table])
    (root/'measurements.tmp').replace(root/'measurements.csv')
    archive_run(root)


def archive_run(root, extra=()):
    dest=Path.home()/'Downloads'/f'{root.name}_{time.time_ns()}.zip'
    dest.parent.mkdir(exist_ok=True)
    files={str(p.relative_to(root)):p for p in root.rglob('*')
           if p.is_file() and p.name not in ('supervisor.lock','campaign.log','.uniform_simulator.lock')}
    for p in HERE.iterdir():
        if p.is_file():
            files[str(p.relative_to(ROOT))]=p
    for n in (*RUNTIME,*extra):
        files[n]=ROOT/n
    with tempfile.TemporaryDirectory(dir=dest.parent) as work:
        tmp=Path(work)/dest.name
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            for n,p in sorted(files.items()):
                z.write(p,n)
            z.writestr('SHA256SUMS',''.join(f'{digest(p)}  {n}\n' for n,p in sorted(files.items())))
        with zipfile.ZipFile(tmp) as z:
            hashes=z.read('SHA256SUMS').decode().splitlines()
            for line in hashes:
                expected,n=line.split('  ',1)
                with z.open(n) as f:
                    require(hashlib.file_digest(f,'sha256').hexdigest()==expected,n)
        tmp.rename(dest)
    dest.with_suffix('.zip.sha256').write_text(f'{digest(dest)}  {dest.name}\n')
    print(dest,flush=True)


def execute(root, *, allow_parallel=False):
    corners=check(root)
    require(not allow_parallel or corners==('TT',), '--allow-parallel-pilot é exclusivo do piloto TT.')
    with LOCK.open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        corner=None
        try:
            v4=load(root/'TT/plan.json')['version']==V4
            if len(corners)>1 and not v4:
                save(root/'pilot_gate.json',pilot_gate(root))
            check_models(root)
            results={}
            for corner in corners:
                save(root/'status.json',dict(corner=corner,status='RUNNING'))
                status=run_case(root/corner,allow_parallel=allow_parallel)
                results[corner]=status
                save(root/'status.json',dict(corner=corner,status=status,results=results))
                if status!='PASS' and not (v4 and status=='CHARACTERIZATION_GAPS'):
                    return 1
            gaps=any(status=='CHARACTERIZATION_GAPS' for status in results.values())
            save(root/'status.json',dict(status='PARTIAL' if gaps else 'PASS',corners=corners,results=results))
            return 2 if gaps else 0
        except Exception as exc:
            save(root/'status.json',dict(status='STOP',corner=corner,error=str(exc)))
            raise
        finally:
            package(root)


def retry(root,corner):
    """Explicitly rearm only an interrupted/incomplete corner, preserving its archive."""
    require(corner in check(root),'retry requires a prepared --corner')
    with LOCK.open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        retry_case(root,corner)


def retry_case(root,corner):
    idle()
    case=root/corner
    require((case/'launch.json').exists(),'No launch to archive.')
    signed=case/'receipt.json'
    if signed.exists():
        require(verify_receipt(case)['status']=='INCOMPLETE',
                'Only interrupted or incomplete transients are eligible for retry.')
    sim=case/'simulation.json'
    if sim.exists():
        record=load(sim)
        require(record.get('status')!='COMPLETED','Completed exports can be analyzed by run.')
        require(not failed_simulation(record),'Review simulator errors offline before preparing another deck.')
    archive=root.parent/f'{root.name}_{corner}_interrupted_{time.time_ns()}'
    names=(*load(case/'plan.json')['files'],'plan.json')
    with tempfile.TemporaryDirectory(dir=root) as temp:
        staged=Path(temp)/corner
        staged.mkdir()
        for n in names:
            shutil.copy2(case/n,staged/n)
        case.rename(archive)
        try:
            staged.rename(case)
        except OSError:
            archive.rename(case)
            raise
    save(root/'status.json',dict(corner=corner,status='PENDING',archived=str(archive)))
    print(archive,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('check','run','status','retry'))
    parser.add_argument('--root',type=Path,default=DEFAULT)
    parser.add_argument('--corner',choices=CORNERS)
    parser.add_argument('--allow-parallel-pilot', action='store_true')
    a=parser.parse_args()
    root=a.root.resolve()
    root.relative_to(ROOT)
    if (a.action=='retry') != (a.corner is not None):
        parser.error('--corner is required for retry and applies only to retry')
    if a.allow_parallel_pilot and a.action!='run':
        parser.error('--allow-parallel-pilot applies only to run')
    if a.action=='run':
        return execute(root,allow_parallel=a.allow_parallel_pilot)
    if a.action=='retry':
        retry(root,a.corner)
    elif a.action=='check':
        print('READY OFFLINE | ' + ', '.join(check(root)))
    else:
        status=root/'status.json'
        if status.exists():
            print(status.read_text().strip())
        for c in CORNERS:
            p=root/c/'progress.jsonl'
            if p.exists():
                lines=p.read_text().splitlines()
                if lines:
                    print(c,lines[-1])
        if not status.exists():
            plan=root/'TT/plan.json'
            if plan.is_file() and load(plan).get('version') in (VERSION,V4):
                print('PREPARED OFFLINE | ' + ', '.join(planned_corners(root)))
            else:
                print('NO DIAGNOSTIC STATUS')
    return 0


if __name__=='__main__':
    raise SystemExit(main())

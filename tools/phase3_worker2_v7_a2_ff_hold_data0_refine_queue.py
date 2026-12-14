#!/usr/bin/env python3
"""Run one allocated v7 A2 FF case and exchange sealed evidence at a time."""
import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'build/phase3'
EXCHANGE = ROOT / 'exchange/phase3-4x8-worker2'
BUNDLE = EXCHANGE / 'v7_a2_ff_hold_data0_refine_20261214'
RESULTS = EXCHANGE / 'v7_a2_ff_hold_data0_refine_results_20261214'
WORK = BASE / 'v7_m2_a2_ff_hold_data0_refine_20261214'
REL_BATCH = Path('build/phase3/v7_a2_hold_ff_data0_refine_m2_20261214')
BRANCH = 'integration/phase3-4x8-worker2'
HANDOFF_SHA = '63b707661b2a78ce3204307d76eb7972185d7c94cbd1c7c7c9fa443883ff7721'
CHUNK = 32 * 2**20


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def command(*args, capture=False):
    return subprocess.run([str(a) for a in args], cwd=ROOT, check=True, text=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def allocation():
    require(sha(BUNDLE / 'handoff.json') == HANDOFF_SHA, 'Allocation identity')
    data = read(BUNDLE / 'handoff.json')
    for name, digest in data['files'].items():
        require(sha(BUNDLE / 'workspace' / name) == digest, f'Bundle input {name}')
    require(sha(BUNDLE / 'workspace' / REL_BATCH / 'manifest.json') == data['manifest_sha256'], 'Manifest identity')
    for case, proof in data['prior_receipts'].items():
        receipt = EXCHANGE / 'v7_a2_ff_hold_data0_results_20261214' / case / 'receipt.json'
        require(sha(receipt) == proof['receipt_sha256'], 'Prior pilot identity')
        item = read(receipt)
        require(item['case'] == case and item['pex_sha256'] == data['pex_sha256'] and item['status'] == proof['status'] and item['actual_hold_ps'] == proof['actual_hold_ps'], 'Prior pilot verdict')
    return data


def prepare(data):
    BASE.mkdir(parents=True, exist_ok=True)
    if not WORK.exists():
        with tempfile.TemporaryDirectory(dir=BASE) as temp:
            stage = Path(temp) / 'workspace'
            shutil.copytree(BUNDLE / 'workspace', stage)
            stage.rename(WORK)
    for name, digest in data['files'].items():
        require(sha(WORK / name) == digest, f'Local input {name}')


def docker(data, *args, heavy=False):
    cmd = ['docker', 'run', '--rm', '--pull', 'never', '--network', 'none', '--mount',
           f'type=bind,source={WORK},target=/work', '-w', '/work', '--user', f'{os.getuid()}:{os.getgid()}']
    if heavy:
        cmd += ['--init', '--cpus', '1', '--memory', '3g', '--memory-swap', '3584m']
    command(*cmd, '--entrypoint', 'python3', data['image'], '-B', *args)


OBSERVER = Path('tools/phase3_4x8_v7_hold_observer_v2.py')
OUTPUTS = ('attempt.json', 'simulation.json', 'waveform.dat', 'currents.dat',
           'ngspice.log', 'progress.jsonl', 'a2-observation.json')


def check(data):
    prepare(data)
    command('docker', 'image', 'inspect', data['image'], capture=True)
    code = "import sys; from pathlib import Path; sys.path.insert(0,'/work/tools/phase3'); import compact_sweep as c; [c.model_check(Path(x)) for x in sys.argv[1:]]; print('319 models verified per case')"
    docker(data, '-c', code, *['/work/' + str(REL_BATCH / case / 'FF') for case in data['cases']])


def choose(points, candidates):
    # points: programmed offset -> (electrical verdict, measured hold in ps)
    for offset, (verdict, measured) in points.items():
        require(verdict in ('PASS','FAIL') and isinstance(measured,(int,float)) and math.isfinite(measured) and abs(measured-offset)<=1, 'Invalid hold evidence')
    require(points.get(2000, ('',0))[0]=='PASS', 'Safe anchor invalid')
    fails=[(n,v) for n,(st,v) in points.items() if st=='FAIL']
    passes=[(n,v) for n,(st,v) in points.items() if st=='PASS']
    require(fails and passes, 'Missing electrical bounds')
    lo=max(fails); hi=min(passes)
    require(lo[0]<hi[0] and max(v for _,v in fails)<min(v for _,v in passes), 'Nonmonotonic hold evidence')
    if hi[1]-lo[1]<=50:
        return None
    mid=(lo[0]+hi[0])//2
    require(mid in candidates and mid not in points, 'Missing or repeated midpoint')
    return mid


def published(data):
    result={}
    for case in data['cases']:
        path=RESULTS/case/'receipt.json'
        if path.exists():
            r=read(path)
            require(r['case']==case and r['allocation_sha256']==HANDOFF_SHA and r['manifest_sha256']==data['manifest_sha256'] and r['pex_sha256']==data['pex_sha256'], 'Receipt identity')
            result[case]=r
    return result


def decision(data):
    manifest=read(BUNDLE/'workspace'/REL_BATCH/'manifest.json')
    offsets={manifest['cases'][case]['programmed_hold_ps']:case for case in data['cases']}
    receipts=published(data)
    points={p['programmed_hold_ps']:(p['status'],p['actual_hold_ps']) for p in data['prior_receipts'].values()}
    for offset,case in offsets.items():
        if case in receipts:
            r=receipts[case];points[offset]=(r['status'],r['actual_hold_ps'])
    states={case:receipts[case]['status'] if case in receipts else 'SKIPPED' for case in data['cases']}
    try:
        mid=choose(points,offsets)
    except RuntimeError:
        states.update({case:'BLOCKED_REVIEW' for case in data['cases'] if case not in receipts})
        return states
    if mid is not None:
        states[offsets[mid]]='PENDING'
    return states


def status():
    return decision(read(BUNDLE/'handoff.json'))


def audit(work, run, output):
    code = "import sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); import phase3_4x8_v7_hold_observer_v2 as o; o.write(Path(sys.argv[3]),o.audit(Path(sys.argv[2])))"
    require(not output.exists(), 'Preserve existing observation')
    command(sys.executable, '-B', '-c', code, work / 'tools', run, output)
    return read(output)


def verify_observation(data, run, observation):
    item = read(observation)
    require(item['candidate'] == data['pex_sha256'] and item['observer_sha256'] == data['observer_sha256'], 'Observer identity')
    require(item['simulation_sha256'] == sha(run/'simulation.json') and item['preflight_sha256'] == sha(run/'preflight.json'), 'Observation identity')
    require(item['waveform_sha256'] == sha(run/'waveform.dat') and item['currents_sha256'] == sha(run/'currents.dat'), 'Wave identity')
    require(item['status'] in ('PASS','FAIL','INCONCLUSIVE') and not item['signoff_achieved'], 'Observation verdict')
    if item['status'] in ('PASS','FAIL'):
        require(len(item['gates'])==16 and all(item['gates'].values()), 'Electrical validity gates')
    return item


def publish(data, case, run):
    result = RESULTS / case
    RESULTS.mkdir(parents=True, exist_ok=True)
    require(not result.exists(), 'Published case already exists')
    item = verify_observation(data, run, run/'a2-observation.json')
    with tempfile.TemporaryDirectory(dir=RESULTS) as temp:
        temp = Path(temp)
        stage = temp/'result'
        stage.mkdir()
        archive = temp/'evidence.tar.gz'
        with tarfile.open(archive, 'w:gz', compresslevel=1) as tar:
            for name in OUTPUTS:
                tar.add(run/name, arcname=name, recursive=False)
        chunks = {}
        with archive.open('rb') as stream:
            for index in range((archive.stat().st_size + CHUNK - 1)//CHUNK):
                name = f'evidence.{index:04d}.part'
                payload = stream.read(CHUNK)
                (stage/name).write_bytes(payload)
                chunks[name] = hashlib.sha256(payload).hexdigest()
        write(stage/'receipt.json', dict(case=case, allocation_sha256=HANDOFF_SHA,
            manifest_sha256=data['manifest_sha256'], pex_sha256=data['pex_sha256'],
            status=item['status'], actual_hold_ps=item['actual_hold_ps'],
            elapsed_s=item['elapsed_s'], archive_sha256=sha(archive), chunks=chunks,
            artifacts={name:sha(run/name) for name in OUTPUTS}))
        stage.rename(result)
    command('git','add','--',result.relative_to(ROOT))
    command('git','commit','--only','-m',f'evidence(phase3): worker2 A2 {case}','--',result.relative_to(ROOT))
    command('git','push','origin',f'HEAD:refs/heads/{BRANCH}')


def run_one(data):
    require(socket.gethostname() == data['host'], 'Wrong worker host')
    require(command('git','branch','--show-current',capture=True).strip()==BRANCH, 'Wrong worker branch')
    require(not command('git','status','--porcelain',capture=True).strip(), 'Dirty worker checkout')
    BASE.mkdir(parents=True, exist_ok=True)
    with (BASE/'.worker2.lock').open('a') as worker, (BASE/'.eco_simulator.lock').open('a') as eda:
        fcntl.flock(worker,fcntl.LOCK_EX|fcntl.LOCK_NB)
        fcntl.flock(eda,fcntl.LOCK_EX|fcntl.LOCK_NB)
        require(not any(p.strip() in ('ngspice','magic','netgen') for p in command('ps','-eo','comm',capture=True).splitlines()), 'EDA process active')
        check(data)
        states=decision(data)
        require('BLOCKED_REVIEW' not in states.values(), 'Hold refinement requires review')
        for case,state in states.items():
            if state!='PENDING':
                continue
            run=WORK/REL_BATCH/case/'FF'
            if not (run/'simulation.json').exists():
                require(not any((run/n).exists() for n in OUTPUTS), 'Interrupted attempt requires review')
                require(shutil.disk_usage(WORK).free>=24*2**30,'Disk reserve')
                available=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))
                require(available>=4*2**20,'RAM reserve')
                docker(data,'tools/strongarm_nominal/monitor.py','/work/'+str(REL_BATCH/case/'FF'),heavy=True)
            if not (run/'a2-observation.json').exists():
                audit(WORK,run,run/'a2-observation.json')
            publish(data,case,run)
            return True
    return False


def collect(data,target):
    for case,published_receipt in published(data).items():
        state=published_receipt['status']
        result=RESULTS/case
        receipt=read(result/'receipt.json')
        require(receipt['case']==case and receipt['allocation_sha256']==HANDOFF_SHA and receipt['manifest_sha256']==data['manifest_sha256'] and receipt['pex_sha256']==data['pex_sha256'],'Exchange identity')
        require(set(receipt['artifacts'])==set(OUTPUTS),'Artifact inventory')
        dest=target/REL_BATCH/case/'FF'
        require(sha(dest/'preflight.json')==sha(BUNDLE/'workspace'/REL_BATCH/case/'FF/preflight.json'),'M1 case identity')
        with tempfile.TemporaryDirectory(dir=dest) as temporary:
            temp=Path(temporary)
            archive=temp/'archive.tar.gz'
            with archive.open('wb') as out:
                for index,(name,digest) in enumerate(sorted(receipt['chunks'].items())):
                    require(name==f'evidence.{index:04d}.part' and sha(result/name)==digest,'Chunk identity')
                    with (result/name).open('rb') as stream:
                        shutil.copyfileobj(stream,out)
            require(sha(archive)==receipt['archive_sha256'],'Archive identity')
            with tarfile.open(archive) as tar:
                members=tar.getmembers()
                require(len(members)==len(OUTPUTS) and {m.name for m in members}==set(OUTPUTS) and all(m.isfile() for m in members),'Unexpected archive entries')
                for member in members:
                    with tar.extractfile(member) as stream,(temp/member.name).open('wb') as out:
                        shutil.copyfileobj(stream,out)
            for name,digest in receipt['artifacts'].items():
                require(sha(temp/name)==digest,'Artifact identity '+name)
                if (dest/name).exists():
                    require(sha(dest/name)==digest,'Existing artifact differs '+name)
            for name in OUTPUTS:
                if not (dest/name).exists():
                    shutil.copy2(temp/name,dest/name)
            item=verify_observation(data,dest,dest/'a2-observation.json')
            require(item['status']==state and item['actual_hold_ps']==receipt['actual_hold_ps'],'Receipt verdict')
            # Independently replay the sealed observer against the collected waves.
            independent=temp/'independent.json'
            audit(BUNDLE/'workspace',dest,independent)
            require(read(independent)==item,'Independent M1 replay differs')
            output=dest/'m1-independent-receipt.json'
            proof=dict(status=state,receipt_sha256=sha(result/'receipt.json'),observation_sha256=sha(dest/'a2-observation.json'),actual_hold_ps=item['actual_hold_ps'],elapsed_s=item['elapsed_s'])
            if output.exists():
                require(read(output)==proof,'Independent receipt differs')
            else:
                write(output,proof)
        print(f'M1 reaudited {case}: {state}',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('check','run','status','collect'))
    parser.add_argument('--target',type=Path)
    args=parser.parse_args()
    data=allocation()
    if args.action=='status':
        print(json.dumps(status(),indent=2))
    elif args.action=='check':
        check(data)
    elif args.action=='run':
        run_one(data)
    else:
        require(args.target is not None,'M1 target required')
        collect(data,args.target.resolve())

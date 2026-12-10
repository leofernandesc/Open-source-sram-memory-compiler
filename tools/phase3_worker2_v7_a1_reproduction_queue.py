#!/usr/bin/env python3
"""Run one allocated v7 TT case and exchange sealed evidence at a time."""
import argparse
import fcntl
import hashlib
import json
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
BUNDLE = EXCHANGE / 'v7_a1_reproduction_20261209'
RESULTS = EXCHANGE / 'v7_a1_reproduction_results_20261209'
WORK = BASE / 'v7_m2_a1_reproduction_20261209'
REL_BATCH = Path('build/phase3/compact_sweep_v7_20261208')
BRANCH = 'integration/phase3-4x8-worker2'
HANDOFF_SHA = '0b35ddbb951a5099836162b2f9148ef3fea66fa99be7ddccfd477428fd6a7544'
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


def check(data):
    prepare(data)
    command('docker', 'image', 'inspect', data['image'], capture=True)
    for case in data['cases']:
        docker(data, 'tools/phase3/compact_sweep.py', 'check', '/work/' + str(REL_BATCH), '--case', case)


def status():
    data = read(BUNDLE / 'handoff.json')
    return {case: read(RESULTS / case / 'receipt.json')['status'] if (RESULTS / case / 'receipt.json').is_file() else 'PENDING' for case in data['cases']}


def review(work, case, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    command(sys.executable, work / 'tools/phase3/review_compact_sweep.py', '--batch', work / REL_BATCH, '--case', case, '--out', output)
    return read(output)


def verify_result(data, work, case):
    run = work / REL_BATCH / case / 'TT'
    receipt = read(run / 'receipt.json')
    simulation = read(run / 'simulation.json')
    require(receipt['candidate'] == data['pex_sha256'], 'PEX identity')
    require(simulation['status'] == 'COMPLETED' and simulation['returncode'] == 0, 'Simulation incomplete')
    for name, digest in receipt['files'].items():
        require(Path(name).name == name and sha(run / name) == digest, f'Sealed file {name}')
    require(sha(run / 'waveform.dat') == simulation['waveform_sha256'], 'Waveform identity')
    require(sha(run / 'currents.dat') == simulation['currents_sha256'], 'Currents identity')
    bundle = run.parent / 'audit.zip'
    require(sha(bundle) == bundle.with_suffix('.zip.sha256').read_text().split()[0], 'Audit ZIP identity')
    return run, receipt


def publish(data, case):
    run, receipt = verify_result(data, WORK, case)
    RESULTS.mkdir(parents=True, exist_ok=True)
    result = RESULTS / case
    require(not result.exists(), 'Published case already exists')
    with tempfile.TemporaryDirectory(dir=RESULTS) as temp:
        temp = Path(temp)
        stage = temp / 'result'
        stage.mkdir()
        report = review(WORK, case, stage / 'review.json')
        names = [*sorted(receipt['files']), 'receipt.json']
        archive = temp / 'evidence.tar.gz'
        with tarfile.open(archive, 'w:gz', compresslevel=1) as tar:
            for name in names:
                tar.add(run / name, arcname='TT/' + name, recursive=False)
            for name in ('audit.zip', 'audit.zip.sha256'):
                tar.add(run.parent / name, arcname=name, recursive=False)
        chunks = {}
        with archive.open('rb') as stream:
            for index in range((archive.stat().st_size + CHUNK - 1) // CHUNK):
                name = f'evidence.{index:04d}.part'
                payload = stream.read(CHUNK)
                (stage / name).write_bytes(payload)
                chunks[name] = hashlib.sha256(payload).hexdigest()
        write(stage / 'receipt.json', dict(case=case, allocation_sha256=HANDOFF_SHA,
            manifest_sha256=data['manifest_sha256'], pex_sha256=data['pex_sha256'], status=receipt['status'],
            review_coverage=report['coverage'], review_sha256=sha(stage / 'review.json'),
            archive_sha256=sha(archive), chunks=chunks,
            artifacts={**{'TT/' + name: sha(run / name) for name in names}, **{name: sha(run.parent / name) for name in ('audit.zip', 'audit.zip.sha256')}}))
        stage.rename(result)
    command('git', 'add', '--', result.relative_to(ROOT))
    command('git', 'commit', '--only', '-m', f'evidence(phase3): worker2 v7 {case}', '--', result.relative_to(ROOT))
    command('git', 'push', 'origin', f'HEAD:refs/heads/{BRANCH}')
    print(f'Published {case}: {receipt["status"]}', flush=True)


def run_one(data):
    require(socket.gethostname() == data['host'], 'Wrong worker host')
    require(command('git', 'branch', '--show-current', capture=True).strip() == BRANCH, 'Wrong worker branch')
    require(not command('git', 'status', '--porcelain', capture=True).strip(), 'Dirty worker2 checkout')
    BASE.mkdir(parents=True, exist_ok=True)
    with (BASE / '.worker2.lock').open('a') as worker, (BASE / '.eco_simulator.lock').open('a') as eda:
        fcntl.flock(worker, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(eda, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not any(p.strip() in ('ngspice', 'magic', 'netgen') for p in command('ps', '-eo', 'comm', capture=True).splitlines()), 'EDA process active')
        check(data)
        for case, state in status().items():
            if state != 'PENDING':
                continue
            run = WORK / REL_BATCH / case / 'TT'
            if not (run / 'simulation.json').exists():
                require(not any((run / name).exists() for name in ('attempt.json', 'waveform.dat', 'currents.dat', 'ngspice.log')), 'Partial simulation requires review')
                require(shutil.disk_usage(WORK).free >= 24 * 2**30, 'Disk reserve')
                available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))
                require(available >= 4 * 2**20, 'RAM reserve')
                docker(data, 'tools/strongarm_nominal/monitor.py', '/work/' + str(REL_BATCH / case / 'TT'), heavy=True)
            if not (run.parent / 'audit.zip').exists():
                docker(data, 'tools/phase3/compact_sweep.py', 'analyze', '/work/' + str(REL_BATCH), '--case', case)
            publish(data, case)
            return True
    return False


def collect(data, target):
    work = target / 'build/phase3/leonardo_v7_execution_20261208'
    reviews = target / 'build/phase3/leonardo_review_20261208/compact_reaudit_20261208'
    for case, state in status().items():
        if state == 'PENDING':
            continue
        result = RESULTS / case
        receipt = read(result / 'receipt.json')
        require(receipt['case'] == case and receipt['allocation_sha256'] == HANDOFF_SHA and receipt['manifest_sha256'] == data['manifest_sha256'] and receipt['pex_sha256'] == data['pex_sha256'], 'Exchange identity')
        dest = work / REL_BATCH / case
        require(sha(dest / 'TT/preflight.json') == read(work / REL_BATCH / 'manifest.json')['cases'][case]['preflight_sha256'], 'M1 case identity')
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            temp = Path(temp)
            archive = temp / 'archive.tar.gz'
            with archive.open('wb') as output:
                for index, (name, digest) in enumerate(sorted(receipt['chunks'].items())):
                    require(name == f'evidence.{index:04d}.part' and sha(result / name) == digest, 'Chunk identity')
                    with (result / name).open('rb') as stream:
                        shutil.copyfileobj(stream, output)
            require(sha(archive) == receipt['archive_sha256'], 'Archive identity')
            with tarfile.open(archive) as tar:
                members = tar.getmembers()
                require(len(members) == len(receipt['artifacts']) and {m.name for m in members} == set(receipt['artifacts']) and all(m.isfile() and (m.name in ('audit.zip', 'audit.zip.sha256') or (Path(m.name).parent == Path('TT') and Path(m.name).name not in ('.','..'))) for m in members), 'Unexpected archive entries')
                for m in members:
                    path = temp / m.name
                    path.parent.mkdir(exist_ok=True)
                    with tar.extractfile(m) as stream, path.open('wb') as output:
                        shutil.copyfileobj(stream, output)
            for name, digest in receipt['artifacts'].items():
                require(sha(temp / name) == digest, f'Artifact {name}')
                if (dest / name).exists():
                    require(sha(dest / name) == digest, f'Existing M1 artifact differs {name}')
            for name in receipt['artifacts']:
                if not (dest / name).exists():
                    shutil.copy2(temp / name, dest / name)
        verify_result(data, work, case)
        out = reviews / f'{case}.json'
        if not out.exists():
            review(work, case, out)
        require(sha(result / 'review.json') == receipt['review_sha256'] and read(out) == read(result / 'review.json'), 'Independent M1 review differs')
        print(f'M1 reaudited {case}: {state}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check', 'run', 'status', 'collect'))
    parser.add_argument('--target', type=Path)
    args = parser.parse_args()
    if args.action == 'status':
        print(json.dumps(status(), indent=2))
    else:
        data = allocation()
        if args.action == 'check':
            check(data)
        elif args.action == 'run':
            run_one(data)
        else:
            require(args.target is not None, 'M1 target required')
            collect(data, args.target.resolve())

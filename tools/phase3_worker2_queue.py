#!/usr/bin/env python3
"""Resume, audit and publish the diagnostic queue on worker2."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

import phase3_worker2 as worker

ROOT = worker.ROOT
EXCHANGE = worker.EXCHANGE
DIAGNOSTICS = EXCHANGE / 'diagnostics'
BASE = Path('build/phase3')
MANUAL = BASE / 'p5_write_addr_precharge_v2_20261205/TT/ADDR0_rise_setup_+1000ps'
OUT = BASE / 'worker2_diagnostics_20261206'
JOBS = ('addr-existing', 'csb-setup2000', 'addr-omp1', 'addr-omp4', 'addr-omp8')
ADAPTER = 'tools/phase3_worker2_diagnostic.py'
GENERATOR = 'tools/phase3_p5_write_addr_precharge_v2.py'
ARTIFACTS = (*worker.ARTIFACTS, 'diagnostic_audit.json', 'preflight.json', 'bench.spice')
require, sha = worker.require, worker.sha
read, write = worker.read_json, worker.write_json


def relative(job):
    require(job in JOBS, 'Unknown diagnostic job')
    return MANUAL if job == 'addr-existing' else OUT / job


def evidence(job):
    return DIAGNOSTICS / job


def invoke(action, job, root=ROOT, container=worker.CONTAINER):
    return worker.eda('python3', ADAPTER, action, job, root=root, container=container,
                      capture=action == 'audit')


def verify_audit(job, source):
    audit = read(source / 'diagnostic_audit.json')
    raw = audit['original_criteria_audit']
    require(audit['status'] in ('PASS_DIAGNOSTIC','FAIL_DIAGNOSTIC','INCONCLUSIVE_DIAGNOSTIC')
            and audit['qualification'] == 'DIAGNOSTIC_ONLY' and not audit['signoff_achieved']
            and audit['electrical_qualification'] == 'NOT_CHARACTERIZED', 'Invalid diagnostic status')
    require(raw == read(source / 'audit.json'), 'Base audit differs')
    require((source / 'exitcode.txt').read_text().strip() == '0', 'Simulator failed')
    for name, key in [('preflight.json','preflight_sha256'),('waveform.dat','waveform_sha256'),
                      ('ngspice.log','log_sha256')]:
        require(raw[key] == sha(source / name), f'Audit hash mismatch: {name}')
    attempt = read(source / 'attempt.json')
    require(attempt['preflight_sha256'] == sha(source / 'preflight.json')
            and attempt['simulator_sha256'] == read(worker.MANIFEST)['simulator_sha256'], 'Attempt mismatch')
    require(read(source / 'preflight.json')['input_hashes']['bench.spice'] == sha(source / 'bench.spice'),
            'Deck hash mismatch')
    if job != 'addr-existing':
        require(attempt['omp_threads'] == (int(job[-1]) if job.startswith('addr-omp') else 1),
                'Thread configuration mismatch')
    return audit


def duration(job, source):
    if (source / 'execution.json').exists():
        run = read(source / 'execution.json')
        require(run['exitcode'] == 0 and run['threads'] == read(source / 'attempt.json')['omp_threads']
                and run['elapsed_s'] > 0, 'Invalid execution receipt')
        return dict(seconds=run['elapsed_s'], method='monotonic')
    return dict(seconds=max(0, (source / 'exitcode.txt').stat().st_mtime -
                            read(source / 'attempt.json')['started_unix_s']), method='approximate_mtime')


def package(job):
    source, result = ROOT / relative(job), evidence(job)
    audit = verify_audit(job, source)
    names = ARTIFACTS + (('execution.json',) if (source / 'execution.json').exists() else ())
    require(job == 'addr-existing' or 'execution.json' in names, 'Missing execution receipt')
    hashes = {name: sha(source / name) for name in names}
    DIAGNOSTICS.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DIAGNOSTICS) as temp:
        temp = Path(temp)
        staging = temp / 'result'
        staging.mkdir()
        archive = temp / 'archive.tar.gz'
        with tarfile.open(archive, 'w:gz', compresslevel=1) as tar:
            for name in names:
                tar.add(source / name, arcname=name, recursive=False)
        chunks = {}
        with archive.open('rb') as stream:
            index = 0
            while data := stream.read(worker.CHUNK):
                name = f'evidence.{index:04d}.part'
                (staging / name).write_bytes(data)
                chunks[name] = hashlib.sha256(data).hexdigest()
                index += 1
        receipt = dict(job=job, path=str(relative(job)), manifest_sha256=sha(worker.MANIFEST),
                       adapter_sha256=sha(ROOT / ADAPTER), generator_sha256=sha(ROOT / GENERATOR),
                       qualification='DIAGNOSTIC_ONLY', status=audit['status'], duration=duration(job, source),
                       started_unix_s=read(source / 'attempt.json')['started_unix_s'],
                       artifacts=hashes, archive_sha256=sha(archive), chunks=chunks)
        shutil.copyfile(source / 'diagnostic_audit.json', staging / 'diagnostic_audit.json')
        write(staging / 'receipt.json', receipt)
        staging.rename(result)


def receipt_for(job):
    result = evidence(job)
    receipt = read(result / 'receipt.json')
    require(receipt['job'] == job and receipt['path'] == str(relative(job))
            and receipt['manifest_sha256'] == sha(worker.MANIFEST)
            and receipt['adapter_sha256'] == sha(ROOT / ADAPTER)
            and receipt['generator_sha256'] == sha(ROOT / GENERATOR)
            and receipt['qualification'] == 'DIAGNOSTIC_ONLY', 'Receipt identity mismatch')
    names = set(ARTIFACTS)
    if job != 'addr-existing':
        names.add('execution.json')
    require(set(receipt['artifacts']) == names, 'Unexpected artifact list')
    require(sha(result / 'diagnostic_audit.json') == receipt['artifacts']['diagnostic_audit.json']
            and read(result / 'diagnostic_audit.json')['status'] == receipt['status'], 'Published audit mismatch')
    return receipt


def unpack(job, temp):
    receipt = receipt_for(job)
    result = evidence(job)
    archive = temp / 'archive.tar.gz'
    with archive.open('wb') as stream:
        require(bool(receipt['chunks']), 'Empty archive')
        for index, (name, digest) in enumerate(sorted(receipt['chunks'].items())):
            require(name == f'evidence.{index:04d}.part', 'Unexpected chunk')
            data = (result / name).read_bytes()
            require(hashlib.sha256(data).hexdigest() == digest, 'Chunk mismatch')
            stream.write(data)
    require(sha(archive) == receipt['archive_sha256'], 'Archive mismatch')
    with tarfile.open(archive) as tar:
        members = tar.getmembers()
        require(len(members) == len(receipt['artifacts']) and
                {m.name for m in members} == set(receipt['artifacts']) and
                all(m.isfile() for m in members), 'Unexpected archive members')
        for member in members:
            with tar.extractfile(member) as stream, (temp / member.name).open('wb') as output:
                shutil.copyfileobj(stream, output)
    for name, digest in receipt['artifacts'].items():
        require(sha(temp / name) == digest, f'Artifact mismatch: {name}')
    verify_audit(job, temp)
    return receipt


def compare():
    baseline = evidence('addr-omp1')
    if not baseline.exists():
        return
    reference = receipt_for('addr-omp1')
    base_audit = read(baseline / 'diagnostic_audit.json')
    for job in ('addr-omp4','addr-omp8'):
        if not evidence(job).exists():
            continue
        receipt = receipt_for(job)
        audit = read(evidence(job) / 'diagnostic_audit.json')
        same = (receipt['artifacts']['waveform.dat'] == reference['artifacts']['waveform.dat']
                and audit['status'] == base_audit['status'] and audit['witness'] == base_audit['witness'])
        speed = reference['duration']['seconds'] / receipt['duration']['seconds']
        print(f'{job}: waveform/status/witness identical={same}, speedup={speed:.3f}x', flush=True)


def publish(job):
    result = evidence(job)
    if not result.exists():
        package(job)
    with tempfile.TemporaryDirectory() as temp:
        receipt = unpack(job, Path(temp))
        source = ROOT / relative(job)
        for name, digest in receipt['artifacts'].items():
            require(sha(source / name) == digest, f'Local evidence differs: {name}')
    # Explicit pathspec prevents pre-existing staged changes joining the commit.
    ledger = DIAGNOSTICS / 'progress.md'
    ledger.write_text(diagnostic_progress())
    scope = [str(result.relative_to(ROOT)), str(ledger.relative_to(ROOT))]
    worker.git('add', '--', *scope)
    if worker.git('status','--porcelain','--',*scope,capture=True).strip():
        worker.git('commit','--only','-m',f'evidence(phase3): worker2 diagnostic {job}','--',*scope)
    worker.git('push','origin',f'HEAD:refs/heads/{worker.BRANCH}')
    print(f'Published {job}: {receipt["status"]}', flush=True)


def run_queue(manifest, jobs):
    require(worker.git('branch','--show-current',capture=True).strip() == worker.BRANCH, 'Wrong branch')
    # Reject unpublished source changes: audit provenance must be reproducible.
    for name in (ADAPTER, GENERATOR, 'tools/phase3_worker2_queue.py'):
        require(not worker.git('status','--porcelain','--',name,capture=True).strip(), f'Uncommitted runner: {name}')
    worker.install_inputs(manifest, ROOT)
    worker.check_other_simulators()
    worker.check_environment(manifest)
    for job in jobs:
        source = ROOT / relative(job)
        if not evidence(job).exists():
            if not source.exists():
                invoke('prepare', job)
            invoke('validate', job)
            if not any((source / n).exists() for n in worker.ARTIFACTS):
                worker.check_other_simulators()
                print(f'Running {job}', flush=True)
                invoke('run', job)
            require(all((source / n).is_file() for n in worker.ARTIFACTS[:-1])
                    and (source / 'exitcode.txt').read_text().strip() == '0', f'Incomplete attempt: {source}')
            audited = json.loads(invoke('audit', job))
            for name, value in [('audit.json',audited['original_criteria_audit']),
                                ('diagnostic_audit.json',audited)]:
                if (source / name).exists():
                    require(read(source / name) == value, f'Existing audit differs: {name}')
                else:
                    write(source / name, value)
        publish(job)
    compare()


def collect(manifest, target):
    require(target != ROOT, 'Specify primary checkout')
    worker.install_inputs(manifest, target)
    for name in (ADAPTER, GENERATOR):
        destination = target / name
        if destination.exists():
            require(sha(destination) == sha(ROOT / name), f'Local runner differs: {name}')
        else:
            shutil.copyfile(ROOT / name, destination)
    for job in JOBS:
        if not evidence(job).exists():
            continue
        dest = target / relative(job)
        if not dest.exists():
            invoke('prepare', job, target, 'sram-xschem')
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            temp = Path(temp)
            receipt = unpack(job, temp)
            for name, digest in receipt['artifacts'].items():
                if (dest / name).exists():
                    require(sha(dest / name) == digest, f'Local evidence differs: {name}')
            for name in receipt['artifacts']:
                if not (dest / name).exists():
                    shutil.copyfile(temp / name, dest / name)
        require(json.loads(invoke('audit', job, target, 'sram-xschem')) == read(dest / 'diagnostic_audit.json'),
                f'Independent diagnostic audit differs: {job}')
        print(f'Independent diagnostic audit: {job} {receipt["status"]}', flush=True)
    compare()


def diagnostic_progress():
    lines = ['# Worker2 — fila de diagnósticos SRAM 4×8', '',
             'DIAGNOSTIC_ONLY | NOT_CHARACTERIZED | signoff_achieved=false', '',
             '| Job | Estado | Duração (s) | Medição | SHA256 do recibo |',
             '|---|---|---:|---|---|']
    for job in JOBS:
        if evidence(job).exists():
            receipt = receipt_for(job)
            elapsed = receipt['duration']
            lines.append(f"| {job} | {receipt['status']} | {elapsed['seconds']:.3f} | "
                         f"{elapsed['method']} | {sha(evidence(job) / 'receipt.json')} |")
        else:
            lines.append(f'| {job} | PENDENTE | — | — | — |')
    return '\n'.join(lines) + '\n'


def status():
    print(worker.progress_text(read(worker.MANIFEST)), end='')
    for job in JOBS:
        source = ROOT / relative(job)
        if evidence(job).exists():
            receipt = receipt_for(job)
            state = f'{receipt["status"]}, {receipt["duration"]["seconds"]:.1f}s ({receipt["duration"]["method"]})'
        elif (source / 'exitcode.txt').exists():
            state = 'awaiting audit/publication, exit=' + (source / 'exitcode.txt').read_text().strip()
        elif (source / 'attempt.json').exists():
            state = 'attempt started; verify process below'
        elif source.exists():
            state = 'prepared'
        else:
            state = 'pending'
        print(f'{job}: {state}')
    print(worker.git('status', '-sb', capture=True).splitlines()[0], flush=True)
    subprocess.run(['ps','-C','ngspice,magic','-o','pid,etime,pcpu,pmem,rss,nlwp,stat'], check=False)
    compare()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('run','status','collect'))
    parser.add_argument('--target', type=Path)
    parser.add_argument('--jobs', nargs='+', choices=JOBS, default=JOBS)
    args = parser.parse_args()
    manifest = read(worker.MANIFEST)
    require(manifest['version'] == 1 and len(manifest['cases']) == 384, 'Unexpected manifest')
    if args.action == 'status':
        status()
        return
    lock = ROOT / BASE / '.worker2.lock'
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.action == 'collect':
            require(args.target is not None, 'Specify --target')
            collect(manifest, args.target.resolve())
        else:
            run_queue(manifest, args.jobs)


if __name__ == '__main__':
    main()

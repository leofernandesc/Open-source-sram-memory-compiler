#!/usr/bin/env python3
"""Run and exchange one revised ADDR case per tick, preserving the sealed ledger."""
from __future__ import annotations

import argparse
from collections import Counter
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import tarfile
import tempfile

import phase3_worker2 as worker
import phase3_p5_addr_revision_cases as cases

ROOT = worker.ROOT
EXCHANGE = worker.EXCHANGE
RELEASE = EXCHANGE/'addr_fixture_revision_v1'
RESULTS = RELEASE/'results'
ARTIFACTS = (*worker.ARTIFACTS, 'revision-audit.json')
MODULES = ('phase3_p5_addr_control_revision.py', 'phase3_p5_addr_control_revision_runner.py',
           'phase3_p5_addr_revision_cases.py')
require, sha, read, write = worker.require, worker.sha, worker.read_json, worker.write_json


def result_path(case):
    return RESULTS/Path(case['source_case']['path']).relative_to('build/phase3')


def install_file(destination, content):
    if destination.exists():
        require(destination.read_bytes() == content, f'Existing revision file differs: {destination}')
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
        stream.write(content)
        temp = Path(stream.name)
    try:
        try:
            os.link(temp, destination)
        except FileExistsError:
            require(destination.read_bytes() == content, f'Concurrent revision differs: {destination}')
    finally:
        temp.unlink(missing_ok=True)


def install_package(target, blobs):
    package = target/cases.PACKAGE.relative_to(ROOT)
    for name in ('manifest.json', 'representative-preflight-receipt.json', 'addr_gate_revision_v1.json',
                 *(f'replay/{job}.json' for job in cases.ANCHORS)):
        install_file(package/name, (RELEASE/name).read_bytes())
    for digest, content in blobs.items():
        require(hashlib.sha256(content).hexdigest() == digest, 'Invalid regenerated blob')
        install_file(package/'inputs'/digest, content)
    for name in MODULES:
        install_file(target/'tools'/name, (ROOT/'tools'/name).read_bytes())


def verify_revision_audit(case, audit):
    raw = audit['original_criteria_audit']
    require(audit['case'] == case and audit['qualification'] == 'PROVISIONAL'
            and audit['revision_manifest_sha256'] == cases.pilots.MANIFEST_SHA
            and audit['gate_sha256'] == cases.GATE_SHA
            and audit['runner_sha256'] == sha(Path(cases.__file__))
            and audit['electrical_qualification'] == 'NOT_CHARACTERIZED' and not audit['signoff_achieved']
            and raw['preflight_sha256'] == case['revised_preflight_sha256']
            and raw['qualification'] == 'PROVISIONAL'
            and audit['status'] == cases.pilots.classify(raw, audit['witness']), 'Revision audit differs')
    return raw


def verify_artifacts(case, source):
    audit = read(source/'revision-audit.json')
    raw = verify_revision_audit(case, audit)
    attempt = read(source/'attempt.json')
    require(raw == read(source/'audit.json') and (source/'exitcode.txt').read_text().strip() == '0'
            and attempt['preflight_sha256'] == case['revised_preflight_sha256']
            and attempt['simulator_sha256'] == read(worker.MANIFEST)['simulator_sha256']
            and raw['waveform_sha256'] == sha(source/'waveform.dat')
            and raw['log_sha256'] == sha(source/'ngspice.log'), 'Revised attempt evidence differs')
    return audit


def receipt_for(case):
    result = result_path(case)
    receipt = read(result/'receipt.json')
    audit = read(result/'revision-audit.json')
    raw = verify_revision_audit(case, audit)
    require(receipt['case'] == case and receipt['gate_sha256'] == cases.GATE_SHA
            and receipt['revision_manifest_sha256'] == cases.pilots.MANIFEST_SHA
            and receipt['qualification'] == 'PROVISIONAL' and receipt['status'] == audit['status']
            and set(receipt['artifacts']) == set(ARTIFACTS)
            and receipt['artifacts']['revision-audit.json'] == sha(result/'revision-audit.json')
            and receipt['artifacts']['waveform.dat'] == raw['waveform_sha256']
            and receipt['artifacts']['ngspice.log'] == raw['log_sha256'], 'Revised receipt differs')
    return receipt


def pending():
    candidates, blobs = cases.gate(EXCHANGE, RELEASE)
    counts = Counter()
    remaining = []
    for case in candidates:
        if result_path(case).exists():
            counts[receipt_for(case)['status']] += 1
        else:
            remaining.append(case)
    require(not counts['INCONCLUSIVE'], 'Revised ADDR fixture needs review; inconclusive receipt preserved')
    return remaining, blobs, counts


def status():
    remaining, _, counts = pending()
    return dict(historical_anchors=4, revised_pending_eligible=len(remaining),
                revised_pass=counts['PASS'], revised_fail=counts['FAIL'],
                revised_inconclusive=counts['INCONCLUSIVE'])


def package(case, source):
    audit = verify_artifacts(case, source)
    result = result_path(case)
    require(not result.exists(), f'Revised result already exists: {result}')
    result.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=result.parent) as temp:
        temp = Path(temp)
        stage = temp/'result'
        stage.mkdir()
        archive = temp/'archive.tar.gz'
        with tarfile.open(archive, 'w:gz', compresslevel=1) as tar:
            for name in ARTIFACTS:
                tar.add(source/name, arcname=name, recursive=False)
        chunks = {}
        with archive.open('rb') as stream:
            while data := stream.read(worker.CHUNK):
                name = f'evidence.{len(chunks):04d}.part'
                (stage/name).write_bytes(data)
                chunks[name] = hashlib.sha256(data).hexdigest()
        receipt = dict(case=case, qualification='PROVISIONAL', status=audit['status'],
                       gate_sha256=cases.GATE_SHA, revision_manifest_sha256=cases.pilots.MANIFEST_SHA,
                       archive_sha256=sha(archive), chunks=chunks,
                       artifacts={name:sha(source/name) for name in ARTIFACTS})
        shutil.copyfile(source/'revision-audit.json', stage/'revision-audit.json')
        write(stage/'receipt.json', receipt)
        stage.rename(result)


def unpack(case, temp):
    receipt = receipt_for(case)
    result = result_path(case)
    archive = temp/'archive.tar.gz'
    with archive.open('wb') as stream:
        require(bool(receipt['chunks']), 'Empty revised archive')
        for index,(name,digest) in enumerate(sorted(receipt['chunks'].items())):
            require(name == f'evidence.{index:04d}.part', 'Unexpected revised chunk')
            data = (result/name).read_bytes()
            require(hashlib.sha256(data).hexdigest() == digest, 'Revised chunk mismatch')
            stream.write(data)
    require(sha(archive) == receipt['archive_sha256'], 'Revised archive mismatch')
    with tarfile.open(archive) as tar:
        members = tar.getmembers()
        require(len(members) == len(ARTIFACTS) and {m.name for m in members} == set(ARTIFACTS)
                and all(m.isfile() for m in members), 'Unexpected revised archive members')
        for member in members:
            with tar.extractfile(member) as source, (temp/member.name).open('wb') as dest:
                shutil.copyfileobj(source, dest)
    for name,digest in receipt['artifacts'].items():
        require(sha(temp/name) == digest, f'Revised artifact mismatch: {name}')
    verify_artifacts(case, temp)
    return receipt


def audit_in_eda(case, target=ROOT, container=worker.CONTAINER):
    return json.loads(worker.eda('python3','tools/phase3_p5_addr_revision_cases.py','audit-prepared',
                                '--case',case['source_case']['path'], root=target, container=container, capture=True))


def run_one():
    require(worker.git('branch','--show-current',capture=True).strip() == worker.BRANCH, 'Wrong worker branch')
    require(not worker.git('status','--porcelain',capture=True).strip(), 'Dirty worker checkout')
    remaining, blobs, _ = pending()
    if not remaining:
        return
    worker.install_inputs(read(worker.MANIFEST), ROOT)
    install_package(ROOT, blobs)
    worker.check_environment(read(worker.MANIFEST))
    case = remaining[0]
    dest = cases.prepare(case, blobs)
    if not any((dest/name).exists() for name in ARTIFACTS):
        worker.check_other_simulators()
        print(f'Running revised ADDR {case["source_case"]["path"]}', flush=True)
        worker.eda('python3','tools/phase3_p5_write_addr.py','run',str(dest.relative_to(ROOT)),'--timeout-s','14400')
    require(all((dest/name).is_file() for name in worker.ARTIFACTS[:-1])
            and (dest/'exitcode.txt').read_text().strip() == '0', f'Partial revised attempt: {dest}')
    audited = audit_in_eda(case)
    for name,value in [('audit.json', audited['original_criteria_audit']), ('revision-audit.json',audited)]:
        if (dest/name).exists():
            require(read(dest/name) == value, f'Existing revised audit differs: {name}')
        else:
            write(dest/name, value)
    package(case, dest)
    with tempfile.TemporaryDirectory() as temp:
        receipt = unpack(case, Path(temp))
        for name,digest in receipt['artifacts'].items():
            require(sha(dest/name) == digest, f'Local revised evidence differs: {name}')
    scope = str(result_path(case).relative_to(ROOT))
    worker.git('add','--',scope)
    worker.git('commit','--only','-m',f'evidence(phase3): revised ADDR {dest.name}','--',scope)
    worker.git('push','origin',f'HEAD:refs/heads/{worker.BRANCH}')
    print(f'Published revised ADDR {dest.name}: {receipt["status"]}', flush=True)


def collect(target):
    require(target != ROOT, 'Specify primary checkout')
    candidates, blobs = cases.gate(EXCHANGE, RELEASE)
    worker.install_inputs(read(worker.MANIFEST), target)
    install_package(target, blobs)
    for case in candidates:
        if not result_path(case).exists():
            continue
        dest = cases.prepare(case, blobs, target)
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            temp = Path(temp)
            receipt = unpack(case, temp)
            for name,digest in receipt['artifacts'].items():
                if (dest/name).exists():
                    require(sha(dest/name) == digest, f'Local revised evidence differs: {dest/name}')
            for name in ARTIFACTS:
                if not (dest/name).exists():
                    shutil.copyfile(temp/name, dest/name)
        require(audit_in_eda(case,target,'sram-xschem') == read(dest/'revision-audit.json'),
                f'Independent revised audit differs: {dest}')
        print(f'Independent revised ADDR audit: {dest.name} {receipt["status"]}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('status','run','collect'))
    parser.add_argument('--target', type=Path)
    args = parser.parse_args()
    if args.action == 'status':
        print(json.dumps(status(), sort_keys=True))
        return
    lock = ROOT/'build/phase3/.worker2.lock'
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX|fcntl.LOCK_NB)
        if args.action == 'collect':
            require(args.target is not None, 'Specify --target')
            collect(args.target.resolve())
        else:
            run_one()


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Distribute sealed SRAM 4x8 cases and return independently auditable evidence."""
import argparse
from collections import Counter
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
EXCHANGE = ROOT / 'exchange/phase3-4x8-worker2'
MANIFEST = EXCHANGE / 'manifest.json'
BRANCH = 'integration/phase3-4x8-worker2'
CONTAINER = 'sram-xschem-worker2'
ARTIFACTS = ('attempt.json', 'exitcode.txt', 'ngspice.log', 'waveform.dat', 'audit.json')
CHUNK = 32 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def command(*args, cwd=ROOT, capture=False, env=None):
    return subprocess.run(args, cwd=cwd, check=True, text=True,
                          stdout=subprocess.PIPE if capture else None, env=env).stdout


def git(*args, capture=False):
    return command('git', *args, capture=capture)


def read_json(path):
    return json.loads(path.read_text())


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def install_inputs(manifest, target):
    for name, digest in manifest['runner_files'].items():
        require(sha(target / name) == digest, f'Runner mismatch: {name}')
    for digest in set(manifest['files'].values()):
        require(sha(EXCHANGE / 'inputs' / digest) == digest, f'Blob mismatch: {digest}')
    for name, digest in manifest['files'].items():
        path = target / name
        if path.exists():
            require(sha(path) == digest, f'Existing input differs: {path}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(EXCHANGE / 'inputs' / digest, path)
    print(f"Verified {len(manifest['files'])} inputs and {len(manifest['cases'])} cases", flush=True)


def eda(*args, root=ROOT, container=CONTAINER, capture=False):
    return command(str(root / 'tools/sram-eda'), *args, cwd=root, capture=capture,
                   env={**os.environ, 'SRAM_EDA_CONTAINER': container})


def check_environment(manifest):
    containers = command('docker', 'ps', '-a', '--format', '{{.Names}}', capture=True).splitlines()
    if CONTAINER not in containers:
        command('docker', 'image', 'inspect', manifest['image'], capture=True)
        command('docker', 'run', '-d', '--name', CONTAINER, '--mount',
                f'type=bind,src={ROOT},dst=/work', '--entrypoint', '/bin/sleep',
                manifest['image'], 'infinity')
    info = json.loads(command('docker', 'inspect', CONTAINER, capture=True))[0]
    require(info['Image'] == manifest['image'], 'Container image differs')
    require(any(m['Destination'] == '/work' and Path(m['Source']).resolve() == ROOT
                and m['RW'] for m in info['Mounts']), 'Container mount differs')
    eda('--check')
    digest = eda('sha256sum', '/opt/ngspice/ngspice-44.2/bin/ngspice', capture=True).split()[0]
    require(digest == manifest['simulator_sha256'], 'Simulator hash differs')
    eda('python3', '-c', "import sys; sys.path.insert(0, 'tools'); from pathlib import Path; from phase3_replay_integrated_idle import check_models; from phase3_p5_power_quiet import SOURCE; [print(c, check_models(SOURCE/c)) for c in ('TT','SS','FF')]")


def case_result(case):
    return EXCHANGE / 'results' / Path(case['path']).relative_to('build/phase3')


def progress_text(manifest):
    """Derive the worker ledger exclusively from receipts, without running EDA."""
    families = {}
    completed = []
    digest = sha(MANIFEST)
    for case in manifest['cases']:
        family = Path(case['path']).parts[2]
        counts = families.setdefault(family, Counter())
        counts['total'] += 1
        receipt_path = case_result(case) / 'receipt.json'
        if not receipt_path.is_file():
            counts['pending'] += 1
            continue
        receipt = read_json(receipt_path)
        require(receipt['case'] == case and receipt['manifest_sha256'] == digest,
                f'Wrong receipt identity: {receipt_path}')
        status = receipt['status']
        require(status in ('PASS', 'FAIL', 'INCONCLUSIVE'), 'Unknown receipt status')
        counts[status] += 1
        completed.append((case['path'], status, sha(receipt_path)))
    totals = sum(families.values(), Counter())
    lines = [
        '# Worker2 — ledger de resultados SRAM 4×8',
        '',
        f"Atualizado em {datetime.now(ZoneInfo('America/Manaus')).isoformat(timespec='seconds')}.",
        f'Manifesto SHA256: `{digest}`.',
        '',
        'Gerado dos recibos locais. O commit e push do caso tornam este ledger visível',
        'à máquina principal. A coleta e reauditoria independente são registradas pela M1.',
        'Pendente significa ausência de recibo; não determina se existe simulação ativa.',
        '',
        '| Família | Total | PASS | FAIL | INCONCLUSIVE | Pendente |',
        '|---|---:|---:|---:|---:|---:|',
    ]
    for family, counts in [*families.items(), ('Total', totals)]:
        lines.append(f"| {family} | {counts['total']} | {counts['PASS']} | "
                     f"{counts['FAIL']} | {counts['INCONCLUSIVE']} | {counts['pending']} |")
    lines.extend(['', '## Recibos', ''])
    if completed:
        lines.extend(['| Caso | Estado | SHA256 do recibo |', '|---|---|---|'])
        for path, status, receipt_sha in completed:
            lines.append(f'| `{path}` | {status} | `{receipt_sha}` |')
    else:
        lines.append('Nenhum recibo disponível neste checkout.')
    lines.extend(['', 'Qualificação elétrica: NOT_CHARACTERIZED; signoff_achieved=false.', ''])
    return '\n'.join(lines)


def publish(case, manifest):
    source = ROOT / case['path']
    result = case_result(case)
    require(not result.exists(), f'Result already exists: {result}')
    require(all((source / name).is_file() for name in ARTIFACTS), 'Incomplete attempt')
    require((source / 'exitcode.txt').read_text().strip() == '0', 'Simulator failed')
    audit = read_json(source / 'audit.json')
    require(audit['status'] in ('PASS', 'FAIL', 'INCONCLUSIVE'), 'Unknown audit status')
    require(audit['preflight_sha256'] == manifest['files'][case['path'] + '/preflight.json'], 'Wrong preflight')
    require(audit['waveform_sha256'] == sha(source / 'waveform.dat') and audit['log_sha256'] == sha(source / 'ngspice.log'), 'Evidence hash mismatch')
    with tempfile.TemporaryDirectory(dir=EXCHANGE) as temp:
        staging = Path(temp) / 'result'
        staging.mkdir()
        archive = Path(temp) / 'evidence.tar.gz'
        with tarfile.open(archive, 'w:gz', compresslevel=1) as tar:
            for name in ARTIFACTS:
                tar.add(source / name, arcname=name, recursive=False)
        chunks = {}
        with archive.open('rb') as stream:
            index = 0
            while data := stream.read(CHUNK):
                name = f'evidence.{index:04d}.part'
                (staging / name).write_bytes(data)
                chunks[name] = hashlib.sha256(data).hexdigest()
                index += 1
        receipt = dict(case=case, manifest_sha256=sha(MANIFEST), status=audit['status'],
                       archive_sha256=sha(archive), chunks=chunks,
                       artifacts={name: sha(source / name) for name in ARTIFACTS})
        shutil.copyfile(source / 'audit.json', staging / 'audit.json')
        write_json(staging / 'receipt.json', receipt)
        result.parent.mkdir(parents=True, exist_ok=True)
        staging.rename(result)
    progress = EXCHANGE / 'progress.md'
    progress.write_text(progress_text(manifest))
    git('add', '--', str(result.relative_to(ROOT)), str(progress.relative_to(ROOT)))
    git('commit', '--only', '-m', f'evidence(phase3): worker2 {case["path"].split("/", 2)[-1]}',
        '--', str(result.relative_to(ROOT)), str(progress.relative_to(ROOT)))
    git('push', 'origin', f'HEAD:refs/heads/{BRANCH}')
    print(f'Published {case["path"]}: {audit["status"]}', flush=True)


def check_other_simulators():
    # Only running containers have processes to inspect. A service may restart
    # between the listing and docker top; recheck its state before skipping it.
    containers = command('docker', 'ps', '--filter', 'status=running',
                         '--format', '{{.ID}} {{.Names}}', capture=True).splitlines()
    for entry in containers:
        container_id, name = entry.split(maxsplit=1)
        try:
            processes = command('docker', 'top', container_id, '-eo', 'pid,comm',
                                capture=True).splitlines()
        except subprocess.CalledProcessError:
            state = json.loads(command('docker', 'inspect', '--format', '{{json .State}}',
                                       container_id, capture=True))
            if state['Status'] in ('restarting', 'exited', 'dead', 'created') and state['Pid'] == 0:
                print(f'Skipping inactive container {name} ({state["Status"]})', flush=True)
                continue
            raise
        require(bool(processes) and processes[0].split() == ['PID', 'COMMAND'],
                f'Unexpected process listing in container {name}')
        names = [line.split(maxsplit=1)[1] for line in processes[1:] if line.strip()]
        require(not any(Path(process).name in ('ngspice', 'magic') for process in names),
                f'EDA already active in container {name}')
    proc = subprocess.run(['pgrep', '-x', 'ngspice|magic'], capture_output=True)
    require(proc.returncode == 1, 'EDA already active on this host or pgrep failed')


def data_gate(manifest):
    """Check versioned DATA-only release without changing the global gate."""
    revision = read_json(EXCHANGE / 'data_gate_revision_v1.json')
    require(revision['version'] == 1 and revision['manifest_sha256'] == sha(MANIFEST)
            and revision['campaign'] == 'data' and revision['decision'] == 'ALLOW_DATA_ONLY'
            and revision['qualification'] == 'PROVISIONAL'
            and revision['blocked_campaigns'] == ['addr', 'control']
            and revision['stop_on_inconclusive'] is True, 'Invalid DATA gate revision')
    require(revision['evidence_base_commit'] == 'fa2ecb3e344a5a854db222d1dd0f5a2db8fd70e7',
            'Unexpected DATA evidence base')
    pilots = [c for c in manifest['cases'] if c['pilot'] and c['campaign'] == 'data']
    anchors = revision['pilot_anchors']
    require(len(pilots) == len(anchors) == 2 and [a['case'] for a in anchors] == pilots,
            'DATA pilot coverage differs')
    for anchor in anchors:
        case = anchor['case']
        result = case_result(case)
        receipt_path, audit_path = result / 'receipt.json', result / 'audit.json'
        receipt, audit = read_json(receipt_path), read_json(audit_path)
        expected = 'PASS' if case['path'].endswith('+1000ps') else 'FAIL'
        require(anchor['expected_status'] == expected and sha(receipt_path) == anchor['receipt_sha256']
                and sha(audit_path) == anchor['audit_sha256'] == receipt['artifacts']['audit.json']
                and receipt['case'] == case and receipt['manifest_sha256'] == sha(MANIFEST)
                and receipt['status'] == audit['status'] == expected
                and audit['fixture_valid'] is True and audit['ownership']['isolated'] is True
                and audit['preflight_sha256'] == manifest['files'][case['path'] + '/preflight.json']
                and audit['qualification'] == 'PROVISIONAL', 'DATA pilot evidence differs')
    cases = [c for c in manifest['cases'] if c['campaign'] == 'data']
    require(len(cases) == 192 and all(c['runner'] == 'phase3_p5_write_data' for c in cases),
            'DATA campaign identity differs')
    for case in cases:
        result = case_result(case)
        if not result.exists():
            continue
        receipt, audit = read_json(result / 'receipt.json'), read_json(result / 'audit.json')
        require(receipt['case'] == case and receipt['manifest_sha256'] == sha(MANIFEST)
                and sha(result / 'audit.json') == receipt['artifacts']['audit.json']
                and set(receipt['artifacts']) == set(ARTIFACTS)
                and receipt['status'] == audit['status']
                and audit['qualification'] == 'PROVISIONAL'
                and audit['preflight_sha256'] == manifest['files'][case['path'] + '/preflight.json']
                and audit['waveform_sha256'] == receipt['artifacts']['waveform.dat']
                and audit['log_sha256'] == receipt['artifacts']['ngspice.log'],
                'DATA receipt identity differs')
        require(audit['status'] in ('PASS', 'FAIL') and audit['fixture_valid'] is True
                and audit['ownership']['isolated'] is True,
                f'DATA fixture needs review: {case["path"]}')
    pending = [c for c in cases if not case_result(c).exists()]
    return sorted(pending, key=lambda c: (('TT', 'SS', 'FF').index(Path(c['path']).parts[3]), c['path']))


def run_cases(manifest, all_cases, data_only=False):
    require(git('branch', '--show-current', capture=True).strip() == BRANCH, 'Wrong worker branch')
    require(not git('status', '--porcelain', capture=True).strip(), 'Worker checkout has changes; inspect before running')
    git('push', 'origin', f'HEAD:refs/heads/{BRANCH}')
    cases = manifest['cases']
    pilots = [c for c in cases if c['pilot']]
    queue = data_gate(manifest)[:1] if data_only else pilots + ([c for c in cases if not c['pilot']] if all_cases else [])
    for case in queue:
        if not case['pilot'] and not data_only:
            for pilot in pilots:
                receipt = read_json(case_result(pilot) / 'receipt.json')
                require(receipt['status'] != 'INCONCLUSIVE' and
                        (not pilot['path'].endswith('+1000ps') or receipt['status'] == 'PASS'),
                        f'Pilot needs review: {pilot["path"]}')
        result = case_result(case)
        if result.exists():
            require(read_json(result / 'receipt.json')['manifest_sha256'] == sha(MANIFEST), 'Wrong published manifest')
            continue
        if case['campaign'] == 'data' and (EXCHANGE / 'data_gate_revision_v1.json').exists():
            require(case in data_gate(manifest), 'DATA case is not eligible')
        source = ROOT / case['path']
        if any((source / name).exists() for name in ARTIFACTS):
            require(all((source / name).is_file() for name in ARTIFACTS[:-1]) and
                    (source / 'exitcode.txt').read_text().strip() == '0', f'Partial attempt, inspect: {source}')
            audit = eda('python3', f'tools/{case["runner"]}.py', 'audit', case['path'], capture=True)
            if (source / 'audit.json').exists():
                require(json.loads(audit) == read_json(source / 'audit.json'), 'Existing audit differs')
            else:
                write_json(source / 'audit.json', json.loads(audit))
        else:
            check_other_simulators()
            print(f'Running {case["path"]}', flush=True)
            eda('python3', f'tools/{case["runner"]}.py', 'run', case['path'], '--timeout-s', '14400')
        publish(case, manifest)


def collect(manifest, target):
    install_inputs(manifest, target)
    imported = 0
    for case in manifest['cases']:
        result = case_result(case)
        if not result.exists():
            continue
        receipt = read_json(result / 'receipt.json')
        require(receipt['case'] == case and receipt['manifest_sha256'] == sha(MANIFEST), 'Receipt identity differs')
        require(set(receipt['artifacts']) == set(ARTIFACTS), 'Unexpected artifact list')
        dest = target / case['path']
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            temp = Path(temp)
            archive = temp / 'evidence.tar.gz'
            with archive.open('wb') as stream:
                for index, (name, digest) in enumerate(sorted(receipt['chunks'].items())):
                    require(name == f'evidence.{index:04d}.part', 'Unexpected chunk name')
                    data = (result / name).read_bytes()
                    require(hashlib.sha256(data).hexdigest() == digest, 'Chunk mismatch')
                    stream.write(data)
            require(sha(archive) == receipt['archive_sha256'], 'Archive mismatch')
            with tarfile.open(archive) as tar:
                members = tar.getmembers()
                require(len(members) == len(ARTIFACTS) and {m.name for m in members} == set(ARTIFACTS)
                        and all(m.isfile() for m in members), 'Unexpected archive entries')
                for member in members:
                    with tar.extractfile(member) as stream, (temp / member.name).open('wb') as output:
                        shutil.copyfileobj(stream, output)
            for name, digest in receipt['artifacts'].items():
                require(sha(temp / name) == digest, f'Artifact mismatch: {name}')
                if (dest / name).exists():
                    require(sha(dest / name) == digest, f'Local result differs: {dest / name}')
            require(sha(result / 'audit.json') == receipt['artifacts']['audit.json'], 'Published audit mismatch')
            for name in ARTIFACTS:
                if not (dest / name).exists():
                    shutil.copyfile(temp / name, dest / name)
        audit = eda('python3', f'tools/{case["runner"]}.py', 'audit', case['path'], root=target,
                    container='sram-xschem', capture=True)
        require(json.loads(audit) == read_json(dest / 'audit.json'), f'Independent audit differs: {dest}')
        imported += 1
        print(f'Independent audit: {case["path"]} {receipt["status"]}', flush=True)
    print(f'{imported} cases independently audited', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check', 'pilot', 'run', 'run-data', 'collect', 'progress'))
    parser.add_argument('--target', type=Path)
    args = parser.parse_args()
    manifest = read_json(MANIFEST)
    require(manifest['version'] == 1 and len(manifest['cases']) == 384, 'Unexpected manifest')
    if args.action == 'progress':
        print(progress_text(manifest), end='')
        return
    lock = ROOT / 'build/phase3/.worker2.lock'
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.action == 'collect':
            require(args.target is not None and args.target.resolve() != ROOT, 'Specify primary checkout with --target')
            collect(manifest, args.target.resolve())
        else:
            install_inputs(manifest, ROOT)
            check_environment(manifest)
            if args.action != 'check':
                run_cases(manifest, args.action == 'run', data_only=args.action == 'run-data')


if __name__ == '__main__':
    main()

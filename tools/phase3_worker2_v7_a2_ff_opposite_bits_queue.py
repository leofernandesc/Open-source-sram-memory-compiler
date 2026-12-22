#!/usr/bin/env python3
"""Run one allocated v7 A2 FF DATA1-7 case and exchange sealed evidence."""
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

import phase3_a2_opposite_select as selection

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'build/phase3'
EXCHANGE = ROOT / 'exchange/phase3-4x8-worker2'
BUNDLE = EXCHANGE / 'v7_a2_ff_opposite_bits_20261222'
RESULTS = EXCHANGE / 'v7_a2_ff_opposite_bits_results_20261222'
WORK = BASE / 'v7_m2_a2_ff_opposite_bits_20261222'
REL_BATCH = Path('build/phase3/v7_a2_opposite_20261221')
BRANCH = 'integration/phase3-4x8-worker2'
HANDOFF_SHA = '803adbfe3d6fe1a749c30961e7c21a2576c6a9096f649b39bd8792aaa0463660'
CHUNK = 32 * 2**20
OBSERVER = Path('tools/phase3_4x8_v7_a2_opposite_observer.py')
OUTPUTS = ('attempt.json', 'simulation.json', 'waveform.dat', 'currents.dat',
           'ngspice.log', 'progress.jsonl', 'opposite-polarity-observation.json')
BITS = tuple(range(1, 8))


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


def bit_of(key):
    require(key.startswith('FF-DATA') and key.split('DATA', 1)[1].isdigit(), 'Manifest key '+key)
    return int(key.split('DATA', 1)[1])


def allocation():
    require(sha(BUNDLE/'handoff.json') == HANDOFF_SHA, 'Allocation identity')
    data = read(BUNDLE/'handoff.json')
    for name, digest in data['files'].items():
        require(sha(BUNDLE/'workspace'/name) == digest, f'Bundle input {name}')
    require(data['host'] == 'DESKTOP-P4UHIV5' and data['candidate'] == 'candidate_480_v7'
            and data['threads'] == 1 and data['qualification'] == 'DIAGNOSTIC_ONLY'
            and data['signoff_achieved'] is False, 'Allocation metadata')
    require(list(data['bits']) == list(BITS), 'Allocation bits')
    require(set(data['manifests']) == {f'FF-DATA{bit}' for bit in BITS}, 'Allocation manifests')
    observer = sha(BUNDLE/'workspace'/OBSERVER)
    require(data['observer_sha256'] == observer, 'Observer identity')
    for key, entry in data['manifests'].items():
        bit = bit_of(key)
        rel = REL_BATCH/key
        require(sha(BUNDLE/'workspace'/rel/'manifest.json') == entry['manifest_sha256'],
                'Manifest identity '+key)
        require(sha(BUNDLE/'workspace'/rel/'precheck.json') == entry['precheck_sha256'],
                'Precheck identity '+key)
        pre = read(BUNDLE/'workspace'/rel/'precheck.json')
        require(pre['status'] == 'READY_FOR_M2_CHECK'
                and pre['manifest_sha256'] == entry['manifest_sha256']
                and pre['models_per_case'] == 319 and pre['owner'] == 'M2'
                and pre['threads'] == 1 and pre['signoff_achieved'] is False,
                'FF precheck mismatch '+key)
        manifest = read(BUNDLE/'workspace'/rel/'manifest.json')
        require(manifest['scripts']['phase3_a2_opposite_select.py'] == sha(Path(selection.__file__))
                and manifest['observer_sha256'] == observer and manifest['candidate'] == data['pex_sha256']
                and manifest['target_bit'] == bit and entry['target_bit'] == bit
                and manifest['corner'] == 'FF' and manifest['threads'] == 1
                and list(manifest['cases']) == entry['cases'], 'FF allocation or observer mismatch '+key)
    return data


def prepare(data):
    BASE.mkdir(parents=True, exist_ok=True)
    if not WORK.exists():
        with tempfile.TemporaryDirectory(dir=BASE) as temp:
            stage = Path(temp)/'workspace'
            shutil.copytree(BUNDLE/'workspace', stage)
            stage.rename(WORK)
    for name, digest in data['files'].items():
        require(sha(WORK/name) == digest, f'Local input {name}')


def docker(data, *args, heavy=False):
    cmd = ['docker', 'run', '--rm', '--pull', 'never', '--network', 'none', '--mount',
           f'type=bind,source={WORK},target=/work', '-w', '/work',
           '--user', f'{os.getuid()}:{os.getgid()}']
    if heavy:
        cmd += ['--init', '--cpus', '1', '--memory', '3g', '--memory-swap', '3584m']
    command(*cmd, '--entrypoint', 'python3', data['image'], '-B', *args)


def observe_command(work, code, *args):
    prefix = ("import sys; from pathlib import Path; root=Path(sys.argv[1]); "
              "sys.path[:0]=[str(root/'tools'),str(root/'build/phase3/compact_sweep_v7_20261208/source/integrated/reference/tools')]; "
              "import phase3_4x8_v7_a2_opposite_observer as o; ")
    command(sys.executable, '-B', '-c', prefix + code, work, *args)


def check(data):
    prepare(data)
    observe_command(WORK, "o.regression()")
    command('docker', 'image', 'inspect', data['image'], capture=True)
    code = ("import sys; from pathlib import Path; sys.path.insert(0,'/work/tools/phase3'); "
            "import compact_sweep as c; [c.model_check(Path(x)) for x in sys.argv[1:]]; "
            "print('319 models verified per case',len(sys.argv)-1)")
    paths = []
    for key, entry in data['manifests'].items():
        paths += ['/work/' + str(REL_BATCH/key/case/'FF') for case in entry['cases']]
    docker(data, '-c', code, *paths)


def status():
    states = {}
    for key, entry in data_manifests().items():
        bit = bit_of(key)
        manifest = read(BUNDLE/'workspace'/REL_BATCH/key/'manifest.json')
        observations = {}
        for case in manifest['cases']:
            p = RESULTS/case/'receipt.json'
            if p.is_file():
                item = read(p)
                require(item['allocation_sha256'] == HANDOFF_SHA and item['case'] == case
                        and item.get('manifest_sha256') == entry['manifest_sha256']
                        and item.get('target_bit') == bit, 'Wrong receipt')
                observations[case] = item
                states[case] = item['status']
        pending, decision = selection.select(manifest['cases'], observations)
        if pending:
            states[pending] = 'PENDING'
        else:
            states['_decision_'+key] = decision['status']
    return states


def data_manifests():
    return read(BUNDLE/'handoff.json')['manifests']


def audit(work, run, output, bit):
    require(not output.exists(), 'Preserve existing observation')
    observe_command(work,
                    "o.s.write(Path(sys.argv[3]),o.audit(Path(sys.argv[2]),'FF',%d))" % bit,
                    run, output)
    return read(output)


def verify_observation(data, run, observation):
    item = read(observation)
    require(item['candidate'] == data['pex_sha256']
            and item['observer_sha256'] == data['observer_sha256'], 'Observer identity')
    require(item['simulation_sha256'] == sha(run/'simulation.json')
            and item['preflight_sha256'] == sha(run/'preflight.json'), 'Observation identity')
    require(item['waveform_sha256'] == sha(run/'waveform.dat')
            and item['currents_sha256'] == sha(run/'currents.dat'), 'Wave identity')
    require(item['status'] in ('PASS', 'FAIL', 'INCONCLUSIVE')
            and not item['signoff_achieved'], 'Observation verdict')
    case = run.parent.name
    key = run.parent.parent.name
    entry = data['manifests'][key]
    bit = entry['target_bit']
    spec = read(BUNDLE/'workspace'/REL_BATCH/key/'manifest.json')['cases'][case]
    require(item['corner'] == 'FF' and item['target_bit'] == bit
            and item['qualification'] == 'DIAGNOSTIC_ONLY'
            and all(item[k] == spec[k] for k in
                    ('preflight_sha256', 'timing_kind', 'programmed_offset_ps')),
            'Incorrect FF case')
    return item


def publish(data, case, run, key, bit, entry):
    result = RESULTS/case
    RESULTS.mkdir(parents=True, exist_ok=True)
    require(not result.exists(), 'Published case already exists')
    item = verify_observation(data, run, run/'opposite-polarity-observation.json')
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
            manifest_sha256=entry['manifest_sha256'], pex_sha256=data['pex_sha256'],
            target_bit=bit, status=item['status'], crossings=item['crossings'],
            gates=item['gates'], elapsed_s=item['elapsed_s'], archive_sha256=sha(archive),
            chunks=chunks, artifacts={name: sha(run/name) for name in OUTPUTS}))
        stage.rename(result)
    command('git', 'add', '--', result.relative_to(ROOT))
    command('git', 'commit', '--only', '-m', f'evidence(phase3): worker2 A2 {case}', '--',
            result.relative_to(ROOT))
    command('git', 'push', 'origin', f'HEAD:refs/heads/{BRANCH}')


def run_one(data):
    require(socket.gethostname() == data['host'], 'Wrong worker host')
    require(command('git', 'branch', '--show-current', capture=True).strip() == BRANCH,
            'Wrong worker branch')
    require(not command('git', 'status', '--porcelain', capture=True).strip(), 'Dirty worker checkout')
    BASE.mkdir(parents=True, exist_ok=True)
    with (BASE/'.worker2.lock').open('a') as worker, (BASE/'.eco_simulator.lock').open('a') as eda:
        fcntl.flock(worker, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(eda, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not any(p.strip() in ('ngspice', 'magic', 'netgen')
                        for p in command('ps', '-eo', 'comm', capture=True).splitlines()),
                'EDA process active')
        check(data)
        states = status()
        pending = [case for case, state in states.items() if state == 'PENDING']
        if not pending:
            return False
        case = pending[0]
        key = next(key for key, entry in data['manifests'].items() if case in entry['cases'])
        entry = data['manifests'][key]
        bit = entry['target_bit']
        run = WORK/REL_BATCH/key/case/'FF'
        if not (run/'simulation.json').exists():
            require(not any((run/n).exists() for n in OUTPUTS), 'Interrupted attempt requires review')
            require(shutil.disk_usage(WORK).free >= 24*2**30, 'Disk reserve')
            available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines()
                                 if line.startswith('MemAvailable:')))
            require(available >= 4*2**20, 'RAM reserve')
            docker(data, 'tools/strongarm_nominal/monitor.py',
                   '/work/' + str(REL_BATCH/key/case/'FF'), heavy=True)
        if not (run/'opposite-polarity-observation.json').exists():
            audit(WORK, run, run/'opposite-polarity-observation.json', bit)
        verify_observation(data, run, run/'opposite-polarity-observation.json')
        publish(data, case, run, key, bit, entry)
        return True


def collect(data, target):
    for key, entry in data['manifests'].items():
        bit = bit_of(key)
        manifest = read(BUNDLE/'workspace'/REL_BATCH/key/'manifest.json')
        for case in manifest['cases']:
            result = RESULTS/case
            if not (result/'receipt.json').is_file():
                continue
            receipt = read(result/'receipt.json')
            require(receipt['case'] == case and receipt['allocation_sha256'] == HANDOFF_SHA
                    and receipt['manifest_sha256'] == entry['manifest_sha256']
                    and receipt.get('target_bit') == bit
                    and receipt['pex_sha256'] == data['pex_sha256'], 'Exchange identity')
            require(set(receipt['artifacts']) == set(OUTPUTS), 'Artifact inventory')
            dest = target/REL_BATCH/key/case/'FF'
            require(sha(dest/'preflight.json') ==
                    sha(BUNDLE/'workspace'/REL_BATCH/key/case/'FF/preflight.json'), 'M1 case identity')
            with tempfile.TemporaryDirectory(dir=dest) as temporary:
                temp = Path(temporary)
                archive = temp/'archive.tar.gz'
                with archive.open('wb') as out:
                    for index, (name, digest) in enumerate(sorted(receipt['chunks'].items())):
                        require(name == f'evidence.{index:04d}.part' and sha(result/name) == digest,
                                'Chunk identity')
                        with (result/name).open('rb') as stream:
                            shutil.copyfileobj(stream, out)
                require(sha(archive) == receipt['archive_sha256'], 'Archive identity')
                with tarfile.open(archive) as tar:
                    members = tar.getmembers()
                    require(len(members) == len(OUTPUTS)
                            and {m.name for m in members} == set(OUTPUTS)
                            and all(m.isfile() for m in members), 'Unexpected archive entries')
                    for member in members:
                        with tar.extractfile(member) as stream, (temp/member.name).open('wb') as out:
                            shutil.copyfileobj(stream, out)
                for name, digest in receipt['artifacts'].items():
                    require(sha(temp/name) == digest, 'Artifact identity '+name)
                    if (dest/name).exists():
                        require(sha(dest/name) == digest, 'Existing artifact differs '+name)
                for name in OUTPUTS:
                    if not (dest/name).exists():
                        shutil.copy2(temp/name, dest/name)
                item = verify_observation(data, dest, dest/'opposite-polarity-observation.json')
                require(item['status'] == receipt['status']
                        and item['crossings'] == receipt['crossings']
                        and item['gates'] == receipt['gates']
                        and item['elapsed_s'] == receipt['elapsed_s'], 'Receipt verdict')
                independent = temp/'independent.json'
                audit(BUNDLE/'workspace', dest, independent, bit)
                require(read(independent) == item, 'Independent M1 replay differs')
                output = dest/'m1-independent-receipt.json'
                proof = dict(status=receipt['status'],
                             receipt_sha256=sha(result/'receipt.json'),
                             observation_sha256=sha(dest/'opposite-polarity-observation.json'),
                             crossings=item['crossings'], gates=item['gates'],
                             elapsed_s=item['elapsed_s'])
                if output.exists():
                    require(read(output) == proof, 'Independent receipt differs')
                else:
                    write(output, proof)
            print(f'M1 reaudited {case}: {item["status"]}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check', 'run', 'status', 'collect'))
    parser.add_argument('--target', type=Path)
    args = parser.parse_args()
    data = allocation()
    if args.action == 'status':
        print(json.dumps(status(), indent=2))
    elif args.action == 'check':
        check(data)
    elif args.action == 'run':
        run_one(data)
    else:
        require(args.target is not None, 'M1 target required')
        collect(data, args.target.resolve())

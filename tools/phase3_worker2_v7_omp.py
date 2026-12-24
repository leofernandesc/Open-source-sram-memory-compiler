"""Worker2 v7 FF benchmark. Isolated replays, one per supervisor tick."""
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import shutil
import socket
import sys

import phase3_worker2_v7_a2_ff_opposite_bits_queue as q
from phase3_worker2_v7_a2_ff_opposite_bits_queue import read, require, sha, write

CASE = 'FF-DATA7-setup-fall--1000ps'
REL = q.REL_BATCH / 'FF-DATA7' / CASE / 'FF'
REFERENCE = q.RESULTS / CASE / 'receipt.json'
PIN = '46a6bae91a18c2fbc31ad000e9be611fe34660e655db899d582b97243567591a'
ROOT = q.WORK / 'omp_benchmark_20261224'
ORDER = (4, 2, 6, 8)
MIN_GAIN = 1.15
RUN_DIR = 'run'
ARCHIVE_DIR = 'interrupted'
STARTED = ('attempt.json', 'simulation.json', 'ngspice.log', 'waveform.dat',
           'currents.dat', 'progress.jsonl', '.uniform_simulator.lock')


def digest_tree(root, skip=()):
    files = {}
    for directory, dirs, names in os.walk(root):
        dirs.sort()
        for name in sorted(names):
            path = Path(directory) / name
            rel = path.relative_to(root).as_posix()
            if rel not in skip:
                files[rel] = sha(path)
    return files


def legacy_incomplete(dest):
    return ((not (dest / 'benchmark.json').is_file())
            and (dest / 'preflight.json').is_file()
            and (dest / 'monitor.py').is_file()
            and not (dest / RUN_DIR).exists()
            and not any((dest / name).exists() for name in STARTED))


def archive_legacy(dest, n):
    require(legacy_incomplete(dest), 'Unexpected incomplete OMP attempt')
    root = ROOT / ARCHIVE_DIR
    root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    target = root / f'{n}-pre-simulation-{stamp}'
    require(not target.exists(), 'Archive collision')
    files = digest_tree(dest)
    dest.rename(target)
    manifest = dict(threads=n,
                    archived_at=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                    reason='Incomplete pre-simulation attempt preserved before retry',
                    archive=target.relative_to(ROOT).as_posix(), files=files)
    write(root / (target.name + '.json'), manifest)
    return manifest


def ready(states):
    return all(states.get('_decision_FF-DATA%d' % bit) == 'BRACKET_OBSERVED'
               for bit in q.BITS) and 'PENDING' not in states.values()


def reference():
    require(sha(REFERENCE) == PIN, 'OMP1 receipt drift')
    ref = read(REFERENCE)
    require(ref['status'] == 'PASS' and ref['allocation_sha256'] == q.HANDOFF_SHA
            and all(ref['gates'].values()), 'Invalid OMP1 reference')
    return ref


def prepare(work, dest, n):
    require(n in ORDER, 'Invalid thread count')
    src = work / REL
    pre = read(src / 'preflight.json')
    dest.mkdir(parents=True, exist_ok=False)
    run = dest / RUN_DIR
    run.mkdir()
    for name, digest in pre['outputs'].items():
        require(sha(src / name) == digest, name)
        shutil.copyfile(src / name, run / name)
    deck = run / 'bench.spice'
    old = deck.read_bytes()
    require(old.count(b'set num_threads=1') == 1, 'Unexpected OMP1 deck')
    deck.write_bytes(old.replace(b'set num_threads=1', f'set num_threads={n}'.encode()))
    pre['outputs']['bench.spice'] = sha(deck)
    write(run / 'preflight.json', pre)
    # Keep the sealed run_once monitor and its wall, memory and file limits.
    code = (work / 'tools/strongarm_nominal/monitor.py').read_text()
    for old, new in [('cpu=int(timeout)+1', f'cpu=int(timeout)*{n}+1'),
                     ('os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})',
                      f'cores=sorted(os.sched_getaffinity(0))[:{n}]\n    if len(cores)!={n}: raise RuntimeError("CPU affinity")\n    os.sched_setaffinity(0,set(cores))'),
                     ("OMP_NUM_THREADS='1'", f"OMP_NUM_THREADS='{n}',OMP_DYNAMIC='FALSE'"),
                     ('Path(__file__).resolve().parents[1]', "Path('/work/tools')")]:
        require(code.count(old) == 1, 'Monitor drift')
        code = code.replace(old, new)
    compile(code, 'monitor.py', 'exec')
    (dest / 'monitor.py').write_text(code)


def compare(ref, sim, obs):
    require(sim['status'] == 'COMPLETED' and sim['returncode'] == 0 and not sim['errors']
            and sim['model_files_verified'] == 319 and sim['elapsed_s'] > 0, 'Invalid run')
    exact = all(sim[key + '_sha256'] == ref['artifacts'][key + '.dat']
                for key in ('waveform', 'currents'))
    equivalent = exact and all(obs[k] == ref[k] for k in ('status', 'crossings', 'gates'))
    gain = ref['elapsed_s'] / sim['elapsed_s']
    return dict(equivalent=equivalent, speedup=gain, elapsed_s=sim['elapsed_s'],
                eligible_for_review=equivalent and gain >= MIN_GAIN,
                status=obs['status'], crossings=obs['crossings'], gates=obs['gates'],
                returncode=sim['returncode'], model_files_verified=sim['model_files_verified'],
                errors=sim['errors'])


def progress():
    reports = []
    for n in ORDER:
        dest = ROOT / str(n)
        if not dest.exists():
            return n, reports
        receipt = dest / 'benchmark.json'
        if not receipt.is_file():
            if legacy_incomplete(dest):
                return n, reports
            raise RuntimeError('Interrupted OMP attempt, preserve for review')
        result = read(receipt)
        run = dest / RUN_DIR
        require(result['threads'] == n and result['baseline'] == PIN
                and result['runner'] == sha(Path(__file__))
                and result['files'] == digest_tree(dest, skip={'benchmark.json'}), 'OMP drift')
        require(result['metrics'] == compare(reference(), read(run / 'simulation.json'),
                                             read(dest / 'observation.json')), 'Metrics drift')
        reports.append(dict(threads=n, receipt=sha(receipt), **result['metrics']))
    return None, reports


def step():
    require(socket.gethostname() == 'DESKTOP-P4UHIV5' and
            q.command('git','branch','--show-current',capture=True).strip() == q.BRANCH,
            'Worker2 only')
    with (q.BASE/'.worker2.lock').open('a') as worker, (q.BASE/'.eco_simulator.lock').open('a') as eda:
        for lock in (worker, eda):
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(ready(q.status()) and not q.command('git','status','--porcelain',capture=True).strip(),
                'Pending DATA7 or dirty worker')
        require(not {'ngspice','magic','netgen'}.intersection(
            q.command('ps','-eo','comm',capture=True).split()), 'EDA active')
        n, _ = progress()
        require(n is not None, 'Benchmark complete')
        dest = ROOT / str(n)
        if dest.exists():
            archive_legacy(dest, n)
        data = q.allocation()
        ref = reference()
        mem = int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])
        require(mem >= 4*2**20 and shutil.disk_usage(q.BASE).free >= 24*2**30,
                'RAM/disk reserve')
        work = q.BUNDLE / 'workspace'
        prepare(work, dest, n)
        run = dest / RUN_DIR
        q.command('docker','run','--rm','--pull','never','--network','none','--init',
                  '--cpus',str(n),'--memory','3g','--memory-swap','3584m',
                  '--user',f'{os.getuid()}:{os.getgid()}',
                  '--mount',f'type=bind,source={work},target=/work,readonly',
                  '--mount',f'type=bind,source={dest},target=/case',
                  '-w','/work','--entrypoint','python3',data['image'],'-B','/case/monitor.py',
                  '/case/' + RUN_DIR)
        obs = q.audit(work, run, dest/'observation.json', 7)
        sim = read(run/'simulation.json')
        require(obs['candidate'] == ref['pex_sha256'] and obs['observer_sha256'] == data['observer_sha256'],
                'Observer identity')
        metrics = compare(ref, sim, obs)
        files = digest_tree(dest, skip={'benchmark.json'})
        write(dest/'benchmark.json', dict(threads=n, baseline=PIN, image=data['image'],
              runner=sha(Path(__file__)), files=files, metrics=metrics,
              qualification='DIAGNOSTIC_ONLY', signoff_achieved=False))


if __name__ == '__main__':
    step()

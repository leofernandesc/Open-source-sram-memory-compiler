#!/usr/bin/env python3
"""Run the prepared 370 ns TT, SS and FF campaign, once per corner."""
import argparse
import fcntl
from datetime import datetime, timezone
import json
import shutil
import subprocess
import sys

from prepare_integrated import CORNERS, IMAGE, OUT, ROOT, load, save, sha, verify

MONITOR = 'tools/strongarm_integrated/integrated_runner.py'
ANALYSIS = 'tools/strongarm_integrated/integrated_analyzer.py'
DISC_SPACE = 1 << 30


def now():
    return datetime.now(timezone.utc).isoformat()


def docker(*args, **kwargs):
    return subprocess.run(['docker', *args], cwd=ROOT, text=True, **kwargs)


def image_args():
    return ['--network', 'none', '--user', f'{ROOT.stat().st_uid}:{ROOT.stat().st_gid}',
            '--mount', f'type=bind,src={ROOT},dst=/work', '-w', '/work',
            '--entrypoint', 'python3', IMAGE]


def check():
    verify(OUT)
    # Verify the actual image and models without launching ngspice.
    docker('image', 'inspect', IMAGE, check=True, stdout=subprocess.DEVNULL)
    code = (
        "import hashlib,json,pathlib,sys;"
        "m=json.loads(pathlib.Path(sys.argv[1]).read_text());"
        "assert len(m)==319;"
        "assert all(hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h for p,h in m.items());"
        "assert pathlib.Path('/opt/ngspice/ngspice-44.2/bin/ngspice').is_file();"
        "print('319 SKY130A model hashes verified in the pinned EDA image')"
    )
    docker('run', '--rm', *image_args(), '-B', '-c', code,
           str((OUT/'TT/model_hashes.json').relative_to(ROOT)), check=True)
    subprocess.run([sys.executable, '-B', '-c', 'import numpy'], check=True)
    print('TT/SS/FF preflight READY. No SPICE launched by this check.', flush=True)


def atomic_json(path, data):
    tmp = path.with_suffix('.tmp')
    save(tmp, data)
    tmp.replace(path)


def container_state(name):
    process = docker('inspect', '--type', 'container', name, capture_output=True)
    if process.returncode:
        if 'No such' in process.stderr:
            return None
        raise RuntimeError(process.stderr.strip())
    return json.loads(process.stdout)[0]['State']


def run_corner(run):
    corner = run.name
    name = f'sram-r05-integrated-20261202-{corner.lower()}'
    request = run/'launch.json'
    before = container_state(name)
    if not request.exists():
        if before is not None:
            raise RuntimeError(f'Container name already in use: {name}')
        if subprocess.run(['pgrep', '-x', 'ngspice'], stdout=subprocess.DEVNULL).returncode != 1:
            raise RuntimeError('Another ngspice process is active')
        if shutil.disk_usage(OUT).free < DISC_SPACE:
            raise RuntimeError('At least 1 GiB free is required for waveform and logs')
        command = ['run', '-d', '--init', '--name', name, *image_args(), '-B', MONITOR,
                   str(run.relative_to(ROOT)), '--timeout', '7200', '--stall', '1200']
        atomic_json(request, dict(corner=corner, utc=now(), command=['docker', *command],
                                  preflight_sha256=sha(run/'preflight.json')))
        with (run/'launcher.log').open('x') as stream:
            docker(*command, stdout=stream, stderr=subprocess.STDOUT, check=True)
    else:
        assert load(request)['preflight_sha256'] == sha(run/'preflight.json')

    state = container_state(name)
    if state is not None:
        with (run/'container_wait.log').open('a') as stream:
            docker('wait', name, stdout=stream, stderr=subprocess.STDOUT, check=True)
        with (run/'container.log').open('w') as stream:
            docker('logs', name, stdout=stream, stderr=subprocess.STDOUT, check=True)
        atomic_json(run/'container_state.json', container_state(name))

    sim = run/'simulation.json'
    if not sim.exists():
        available = {p.name: sha(p) for p in run.iterdir() if p.name in (
            'ngspice.log','progress.jsonl','waveform.dat','currents.dat')}
        atomic_json(sim, dict(status='INCONCLUSIVE', termination='INTERRUPTED_NO_RUNNER_RECEIPT',
                              container_state=state, available_hashes=available))
    # An incomplete run retains any partial files. The original observer returns
    # INCONCLUSIVO without treating them as a 370 ns waveform.
    with (run/'analysis.log').open('a') as stream:
        result = subprocess.run([sys.executable, '-B', ANALYSIS, corner], cwd=ROOT,
                                stdout=stream, stderr=subprocess.STDOUT)
    verdict = load(run/'qualification.json') if result.returncode == 0 else {
        'verdict':'INCONCLUSIVO', 'reason':'observer error', 'analysis_returncode':result.returncode}
    verify(OUT)
    receipt = dict(corner=corner, utc=now(), result=verdict, physical_pex_sha256=load(run/'preflight.json')['pinned']['pex'],
                   files={p.name:sha(p) for p in sorted(run.iterdir()) if p.is_file() and p.name != 'receipt.json'})
    atomic_json(run/'receipt.json', receipt)
    return receipt


def campaign():
    verify(OUT)
    with (OUT/'.campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        receipts = {}
        for corner in CORNERS:
            run = OUT/corner
            print(f'{now()} {corner}', flush=True)
            if (run/'receipt.json').exists():
                receipt = load(run/'receipt.json')
                assert all(sha(run/name)==digest for name,digest in receipt['files'].items())
            else:
                receipt = run_corner(run)
            receipts[corner] = receipt['result']
            atomic_json(OUT/'campaign.json', dict(order=list(CORNERS), results=receipts,
                        pending=[c for c in CORNERS if c not in receipts], electrical_qualification='NOT_CHARACTERIZED'))
            print(receipts[corner], flush=True)
        return 0 if all(r['verdict']=='PASS' for r in receipts.values()) else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='validate inputs only, without SPICE')
    if parser.parse_args().check:
        check()
    else:
        sys.exit(campaign())

#!/usr/bin/env python3
"""Execute one sealed experiment. Use the pinned ngspice 44.2 EDA image."""
import argparse
from datetime import datetime, timezone
import fcntl
import json
import math
from pathlib import Path
import re
import resource
import signal
import subprocess
import time

from build_variant import load, save, sha


NGSPICE = '/opt/ngspice/ngspice-44.2/bin/ngspice'
REFERENCE = re.compile(rb'Reference value\s*:\s*(\S+)')
ERROR = re.compile(
    rb'(?:^|(?<=\r))[ \t]*(?:Error(?:[ \t]+[^:\r\n]+)?:|Fatal:|'
    rb'doAnalyses:[^\r\n]*Timestep too small|'
    rb'[^\r\n]*\b(?:analysis|simulations?|simulation\(s\))[ \t]+aborted\b)[^\r\n]*',
    re.I | re.M,
)


def terminate(proc):
    proc.send_signal(signal.SIGTERM)
    try:
        return proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        return proc.wait()


def phase(log, progress):
    if progress is not None:
        return 'EXPORT_OR_COMPLETION' if (progress >= 249.99 or b'No. of Data Rows' in log) else 'TRANSIENT'
    if b'Doing analysis at TEMP' in log:
        return 'INITIAL_SOLUTION'
    return 'DECK_AND_MODEL_PREPARATION'


def last_time(waveform):
    if not waveform.is_file():
        return None
    with waveform.open('rb') as stream:
        stream.seek(max(0, waveform.stat().st_size - 65536))
        rows = stream.read().splitlines()
    try:
        return float(rows[-1].split()[0]) * 1e9
    except (ValueError, IndexError):
        return None


def simulate(run, timeout, stall):
    preflight = load(run/'preflight.json')
    assert preflight['gate'] == 'READY' and preflight['active_strongarm'] == 8
    for name, checksum in preflight['outputs'].items():
        assert sha(run/name) == checksum, name
    models = load(run/'model_hashes.json')
    for path, checksum in models.items():
        assert sha(Path(path)) == checksum, path
    command = ['stdbuf', '-o0', '-e0', NGSPICE, '-n', '-b', 'bench.spice']
    receipt = dict(command=command, start_utc=datetime.now(timezone.utc).isoformat(), timeout_s=timeout,
                   no_progress_limit_s=stall, model_files_verified=len(models),
                   preflight_sha256=sha(run/'preflight.json'))
    log_path = run/'ngspice.log'
    start = time.monotonic()
    previous, last_advance = None, start
    termination = 'PROCESS_EXIT'
    with (run.parent/'.uniform_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with (run/'attempt.json').open('x') as stream:
            json.dump(receipt, stream, indent=2)
        with log_path.open('xb') as log, (run/'progress.jsonl').open('x') as monitor:
            with subprocess.Popen(command, cwd=run, stdin=subprocess.DEVNULL, stdout=log,
                                  stderr=subprocess.STDOUT) as proc:
                while True:
                    elapsed = time.monotonic() - start
                    data = log_path.read_bytes()
                    ticks = REFERENCE.findall(data)
                    progress = float(ticks[-1]) * 1e9 if ticks else None
                    failed = bool(ERROR.search(data))
                    stage = 'SIMULATOR_ERROR' if failed else phase(data, progress)
                    status = (stage, progress)
                    if status != previous:
                        previous, last_advance = status, time.monotonic()
                    record = dict(elapsed_s=round(elapsed, 2), stage=stage, simulated_ns=progress,
                                  waveform_bytes=(run/'waveform.dat').stat().st_size if (run/'waveform.dat').exists() else 0,
                                  quiet_s=round(time.monotonic()-last_advance, 2))
                    monitor.write(json.dumps(record) + '\n')
                    monitor.flush()
                    if proc.poll() is not None:
                        code = proc.returncode
                        break
                    if elapsed >= timeout or (record['quiet_s'] >= stall and stage not in ('EXPORT_OR_COMPLETION', 'SIMULATOR_ERROR')):
                        termination = 'WALL_TIMEOUT' if elapsed >= timeout else 'NO_PROGRESS_LIMIT'
                        code = terminate(proc)
                        break
                    try:
                        proc.wait(timeout=min(30, max(1, timeout-elapsed)))
                    except subprocess.TimeoutExpired:
                        pass
    checksum = lambda name: sha(run/name) if (run/name).is_file() else None
    end = last_time(run/'waveform.dat')
    end_curr = last_time(run/'currents.dat')
    data = log_path.read_bytes()
    errors = [line.decode(errors='replace').strip() for line in ERROR.findall(data)[:12]]
    ticks = REFERENCE.findall(data)
    progress = float(ticks[-1]) * 1e9 if ticks else None
    stage = 'SIMULATOR_ERROR' if errors else phase(data, progress)
    if errors and termination == 'PROCESS_EXIT':
        termination = 'SIMULATOR_ERROR'
    qualified = (code == 0 and termination == 'PROCESS_EXIT' and not errors and end is not None and end_curr is not None
                 and all(math.isclose(x, preflight['stop_ns'], abs_tol=1e-5) for x in (end, end_curr)))
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    result = dict(status='COMPLETED' if qualified else 'INCONCLUSIVE', returncode=code,
                  termination=termination, elapsed_s=time.monotonic()-start, last_stage=stage,
                  last_progress_ns=progress, simulation_ns=end, currents_end_ns=end_curr, errors=errors,
                  cpu_user_s=children.ru_utime, peak_rss_kib=children.ru_maxrss,
                  log_sha256=checksum('ngspice.log'), waveform_sha256=checksum('waveform.dat'),
                  currents_sha256=checksum('currents.dat'), model_files_verified=len(models))
    save(run/'simulation.json', result)
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('--timeout', type=float, default=6900)
    parser.add_argument('--stall', type=float, default=1200)
    options = parser.parse_args()
    simulate(options.run.resolve(), options.timeout, options.stall)

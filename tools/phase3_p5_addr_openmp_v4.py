#!/usr/bin/env python3
"""Versioned ADDR OpenMP attempts; original v3 cases remain immutable."""
from __future__ import annotations

import fcntl
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import time

import phase3_p5_addr_matrix_v3 as base

THREADS = 8
ARTIFACTS = ('attempt.json', 'ngspice.log', 'exitcode.txt', 'waveform.dat', 'audit.json')


def variant(case):
    return case / 'openmp8_v4'


def deck(case):
    text = (case / 'bench.spice').read_text()
    base.require(text.count('\nset num_threads=1\n') == 1, 'Unexpected original deck')
    return text.replace('\nset num_threads=1\n', '\nset num_threads=8\n')


def prepare(case):
    pre = base.validate(case)
    dest = variant(case)
    if not dest.exists():
        dest.mkdir()
        for name in pre['input_hashes']:
            if name != 'bench.spice':
                shutil.copyfile(case / name, dest / name)
        (dest / 'bench.spice').write_text(deck(case))
        pre['input_hashes']['bench.spice'] = base.sha(dest / 'bench.spice')
        pre['openmp'] = {'threads': THREADS, 'source_preflight_sha256': base.sha(case / 'preflight.json'),
                         'executor_sha256': base.sha(Path(__file__))}
        base.write_json(dest / 'preflight.json', pre)
    validate(dest)
    return dest


def validate(dest):
    base.require(dest == variant(dest.parent), 'Unexpected OpenMP path')
    pre = base.validate(dest)
    original = base.validate(dest.parent)
    base.require(pre['openmp'] == {'threads': THREADS, 'source_preflight_sha256': base.sha(dest.parent / 'preflight.json'),
                 'executor_sha256': base.sha(Path(__file__))}, 'OpenMP provenance mismatch')
    base.require((dest / 'bench.spice').read_text() == deck(dest.parent), 'Changed OpenMP deck')
    expected = dict(original)
    expected['input_hashes'] = {**original['input_hashes'], 'bench.spice': base.sha(dest / 'bench.spice')}
    expected['openmp'] = pre['openmp']
    base.require(pre == expected, 'OpenMP preflight differs from source')
    return pre


def audit_result(dest):
    pre = validate(dest)
    attempt = json.loads((dest / 'attempt.json').read_text())
    base.require(attempt['threads'] == THREADS and attempt['executor_sha256'] == pre['openmp']['executor_sha256'],
                 'OpenMP attempt identity mismatch')
    return base.audit_result(dest, validator=validate)


def observation(case):
    dest = variant(case)
    if any((case / name).exists() for name in ARTIFACTS):
        return case, base.audit_result
    if dest.exists():
        validate(dest)
        return dest, audit_result
    return case, base.audit_result


def run(case, timeout):
    base.require(timeout > 0, 'Invalid timeout')
    with (base.ROOT / 'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        dest = prepare(case)
        base.require(not any((dest / name).exists() for name in ARTIFACTS), 'Existing OpenMP attempt')
        command = [base.NGSPICE, '-n', '-b', 'bench.spice']
        base.write_json(dest / 'attempt.json', dict(command=command, timeout_s=timeout,
            preflight_sha256=base.sha(dest / 'preflight.json'), simulator_sha256=base.sha(Path(base.NGSPICE)),
            started_unix_s=time.time(), threads=THREADS, executor_sha256=base.sha(Path(__file__))))
        started = time.monotonic()
        with (dest / 'ngspice.log').open('xb') as log:
            try:
                code = subprocess.run(command, cwd=dest, stdin=subprocess.DEVNULL, stdout=log,
                    stderr=subprocess.STDOUT, timeout=timeout,
                    env={**os.environ, 'OMP_NUM_THREADS': str(THREADS), 'OPENBLAS_NUM_THREADS': '1'}).returncode
            except subprocess.TimeoutExpired:
                code = 124
        elapsed = time.monotonic() - started
        (dest / 'exitcode.txt').write_text(f'{code}\n')
        base.write_json(dest / 'execution.json', {'elapsed_s': elapsed, 'exit_code': code,
            'peak_children_rss_kib': resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss})
        base.require(code == 0, f'Simulator exit code {code}')
        result = audit_result(dest)
        base.write_json(dest / 'audit.json', result)
        print(f'AUDITED {dest}: {result["status"]}, {elapsed:.3f}s', flush=True)
        return result

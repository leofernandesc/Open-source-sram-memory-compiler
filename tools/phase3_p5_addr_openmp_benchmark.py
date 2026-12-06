#!/usr/bin/env python3
"""Isolated OpenMP benchmark of an audited 4x8 physical ADDR transient."""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import time

import numpy as np
import phase3_p5_addr_matrix_v3 as runner

ROOT = runner.ROOT / 'build/phase3'
CAMPAIGN = ROOT / 'p5_addr_refinement_20261205'
SOURCE = CAMPAIGN / 'TT/ADDR0_fall_setup_+1000ps'
OUTPUT = ROOT / 'p5_addr_openmp_benchmark_20261205'
THREADS = (1, 2, 4, 8)


def source_audit():
    result = runner.audit_result(SOURCE)
    runner.require(result == json.loads((SOURCE/'audit.json').read_text()) and result['status'] == 'PASS', 'Source audit mismatch')
    return result


def variant(threads):
    return OUTPUT / f'threads{threads}'


def expected_deck(threads):
    original = (SOURCE/'bench.spice').read_text()
    runner.require(original.count('\nset num_threads=1\n') == 1, 'Unexpected source thread setting')
    return original.replace('\nset num_threads=1\n', f'\nset num_threads={threads}\n')


def prepare():
    source_audit()
    for threads in THREADS:
        dest = variant(threads)
        dest.mkdir(parents=True, exist_ok=False)
        pre = runner.validate(SOURCE)
        for name in pre['input_hashes']:
            if name != 'bench.spice':
                shutil.copyfile(SOURCE/name, dest/name)
        (dest/'bench.spice').write_text(expected_deck(threads))
        pre['input_hashes']['bench.spice'] = runner.sha(dest/'bench.spice')
        pre['benchmark'] = {'threads': threads, 'source_preflight_sha256': runner.sha(SOURCE/'preflight.json'),
                            'source_audit_sha256': runner.sha(SOURCE/'audit.json'), 'scope': 'DIAGNOSTIC_ONLY'}
        runner.write_json(dest/'preflight.json', pre)
    check()


def validate(threads):
    dest = variant(threads)
    pre = runner.validate(dest)
    reference = runner.validate(SOURCE)
    runner.require(pre['benchmark'] == {'threads': threads, 'source_preflight_sha256': runner.sha(SOURCE/'preflight.json'),
                   'source_audit_sha256': runner.sha(SOURCE/'audit.json'), 'scope': 'DIAGNOSTIC_ONLY'}, 'Benchmark provenance mismatch')
    runner.require((dest/'bench.spice').read_text() == expected_deck(threads), 'Unexpected deck change')
    runner.require(all(pre['input_hashes'][name] == digest for name, digest in reference['input_hashes'].items() if name != 'bench.spice'), 'Changed physical/model input')
    return pre


def check():
    source_audit()
    for threads in THREADS:
        validate(threads)
        print(f'VERIFIED {threads} threads: {runner.sha(variant(threads)/"preflight.json")}', flush=True)


def compare_waveforms(reference, candidate):
    with reference.open() as stream:
        names = stream.readline().split()
    with candidate.open() as stream:
        runner.require(stream.readline().split() == names, 'Different waveform vectors')
    left = np.loadtxt(reference, skiprows=1)
    right = np.loadtxt(candidate, skiprows=1)
    runner.require(np.isfinite(left).all() and np.isfinite(right).all(), 'Nonfinite waveform')
    runner.require(np.all(np.diff(left[:, 0]) > 0) and np.all(np.diff(right[:, 0]) > 0), 'Nonmonotonic waveform')
    start = max(left[0, 0], right[0, 0])
    end = min(left[-1, 0], right[-1, 0])
    grid = np.unique(np.concatenate((left[:, 0], right[:, 0])))
    grid = grid[(grid >= start) & (grid <= end)]
    return {'reference_rows': len(left), 'candidate_rows': len(right), 'same_time_grid': bool(np.array_equal(left[:, 0], right[:, 0])),
            'overlap_ns': [start*1e9, end*1e9], 'max_abs_voltage_delta_v': {name: float(np.max(np.abs(np.interp(grid, left[:, 0], left[:, i])-np.interp(grid, right[:, 0], right[:, i])))) for i, name in enumerate(names[1:], 1)}}


def execute(threads, timeout):
    dest = variant(threads)
    validate(threads)
    runner.require(not any((dest/name).exists() for name in ('attempt.json', 'ngspice.log', 'exitcode.txt', 'waveform.dat', 'audit.json', 'benchmark.json')), 'Existing benchmark attempt')
    command = [runner.NGSPICE, '-n', '-b', 'bench.spice']
    runner.write_json(dest/'attempt.json', {'command': command, 'timeout_s': timeout, 'preflight_sha256': runner.sha(dest/'preflight.json'),
                      'simulator_sha256': runner.sha(Path(runner.NGSPICE)), 'started_unix_s': time.time(), 'threads': threads})
    started = time.monotonic()
    with (dest/'ngspice.log').open('xb') as log:
        try:
            code = subprocess.run(command, cwd=dest, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                  timeout=timeout, env={**os.environ, 'OMP_NUM_THREADS': str(threads), 'OPENBLAS_NUM_THREADS': '1'}).returncode
        except subprocess.TimeoutExpired:
            code = 124
    elapsed = time.monotonic()-started
    (dest/'exitcode.txt').write_text(f'{code}\n')
    report = {'threads': threads, 'elapsed_s': elapsed, 'exit_code': code, 'log_sha256': runner.sha(dest/'ngspice.log'),
              'peak_children_rss_kib': resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, 'status': 'INCONCLUSIVE', 'scope': 'DIAGNOSTIC_ONLY'}
    try:
        result = runner.audit_result(dest)
        runner.write_json(dest/'audit.json', result)
        reference = source_audit()
        report.update(status='AUDITED', electrical_result=result['status'], source_result=reference['status'],
                      measured_offset_ps=result['measured_offset_ps'], source_offset_ps=reference['measured_offset_ps'],
                      audit_sha256=runner.sha(dest/'audit.json'), waveform_comparison=compare_waveforms(SOURCE/'waveform.dat', dest/'waveform.dat'))
        if threads != 1 and (variant(1)/'benchmark.json').exists():
            baseline = json.loads((variant(1)/'benchmark.json').read_text())
            if baseline['status'] == 'AUDITED':
                report['speedup_vs_fresh_single_thread'] = baseline['elapsed_s']/elapsed
    except (OSError, ValueError, AssertionError, KeyError) as exc:
        report['error'] = str(exc)
    runner.write_json(dest/'benchmark.json', report)
    print(json.dumps(report, indent=2), flush=True)
    runner.require(report['status'] == 'AUDITED', 'Benchmark requires review')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'check', 'run'))
    parser.add_argument('--threads', type=int, choices=THREADS)
    parser.add_argument('--timeout-s', type=int, default=14400)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare()
    elif args.action == 'check':
        check()
    else:
        runner.require(args.threads is not None and args.timeout_s > 0, 'Specify threads and positive timeout')
        with (CAMPAIGN/'.campaign.lock').open('a') as campaign, (ROOT/'.eco_simulator.lock').open('a') as eda:
            try:
                fcntl.flock(campaign, fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(eda, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise SystemExit('WAITING_FOR_EDA: active campaign or EDA lock; no benchmark started')
            execute(args.threads, args.timeout_s)


if __name__ == '__main__':
    main()

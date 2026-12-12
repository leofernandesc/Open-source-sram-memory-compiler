#!/usr/bin/env python3
"""Offline comparison of the sealed v7 startup CPU and GPU samples."""
import re
from pathlib import Path

import numpy as np

from phase3_4x8_v7_gpu_startup import OUT, RECEIPT, STOP, prepare
from phase3_4x8_supervisor import read, require, sha, write


def compare(name):
    paths = [OUT / mode / name for mode in ('cpu', 'gpu')]
    headers = [p.open().readline().split() for p in paths]
    require(headers[0] == headers[1] and headers[0][0] == 'time', 'Signal columns differ')
    cpu, gpu = [np.loadtxt(p, skiprows=1, ndmin=2) for p in paths]
    for data in (cpu, gpu):
        require(data.shape[1] == len(headers[0]) and np.isfinite(data).all(), 'Invalid samples')
        require(np.all(np.diff(data[:, 0]) > 0) and data[0, 0] == 0 and abs(data[-1, 0] - STOP) < 1e-15, 'Incomplete grid')
    atol = np.array([1e-12 if s.lower().startswith('i(') else 1e-8 for s in headers[0][1:]])
    results = {}
    for label, reference, other in (('gpu_on_cpu', cpu, gpu), ('cpu_on_gpu', gpu, cpu)):
        mask = (reference[:, 0] >= other[0, 0]) & (reference[:, 0] <= other[-1, 0])
        require(mask.all(), 'Grid would require extrapolation')
        interp = np.column_stack([np.interp(reference[:, 0], other[:, 0], other[:, j]) for j in range(1, other.shape[1])])
        ref = reference[:, 1:]
        error = np.abs(interp - ref)
        scaled = error / (atol + 1e-4 * np.abs(ref))
        row, col = np.unravel_index(scaled.argmax(), scaled.shape)
        results[label] = dict(samples=len(ref), max_scaled_error=float(scaled[row, col]), worst_signal=headers[0][col + 1], worst_time_ns=float(reference[row, 0] * 1e9), signals=[dict(signal=s, max_abs=float(e), max_scaled=float(q)) for s, e, q in zip(headers[0][1:], error.max(axis=0), scaled.max(axis=0))])
    return dict(native_grid_equal=bool(np.array_equal(cpu[:, 0], gpu[:, 0])), rows=[len(cpu), len(gpu)], grid_max_step_ns=[float(np.diff(a[:, 0]).max()*1e9) for a in (cpu, gpu)], paired_index_max_delta_ns=float(np.max(np.abs(cpu[:, 0]-gpu[:, 0]))*1e9) if len(cpu)==len(gpu) else None, comparisons=results)


def profile():
    log = (OUT / 'gpu/ngspice.log').read_text()
    rows = re.findall(r'^PROFILE solve=(\d+) phase=(\d+) prepare_s=(\S+) factor_s=(\S+) solve_copy_s=(\S+)', log, re.M)
    optimized = re.findall(r'^OPTIMIZED solve=(\d+) solve_transfer_s=(\S+) residual_s=(\S+)', log, re.M)
    require(rows and optimized, 'Missing GPU profiling data')
    return dict(profile_records=len(rows), optimized_records=len(optimized), profile_s={name:sum(float(row[i]) for row in rows) for i,name in enumerate(('prepare','factor','solve_copy'),2)}, optimized_s={name:sum(float(row[i]) for row in optimized) for i,name in enumerate(('solve_transfer','residual'),1)}, note='Profile and optimized timings overlap; do not add the two groups.')


def main():
    pre = prepare()
    receipt = read(RECEIPT)
    require(receipt['preflight_sha256'] == sha(OUT / 'diagnostic_preflight.json'), 'Preflight mismatch')
    require(pre['model_count'] == 319 and receipt['candidate'] == pre['candidate'], 'Model or candidate mismatch')
    env = read(OUT / 'environment-check.json')
    require(env['preflight_sha256'] == receipt['preflight_sha256'] and env['models_verified'] == 319 and env['status'] == 'PASS', 'Environment mismatch')
    for mode in ('cpu','gpu'):
        require(all(sha(OUT / mode / n) == h for n,h in receipt[mode]['hashes'].items()), f'{mode} receipt hash mismatch')
        require((OUT / mode / 'exitcode.txt').read_text().strip() == '0', 'Simulation failed')
        lines = (OUT / mode / 'model-check.log').read_text().splitlines()
        require(len(lines)==319 and all(line.endswith(': OK') for line in lines), 'Model check failed')
    result = dict(status='DIAGNOSTIC_ONLY', gpu_official_weight=0, signoff_achieved=False, source_receipt_sha256=sha(RECEIPT), preflight_sha256=receipt['preflight_sha256'], environment_sha256=sha(OUT / 'environment-check.json'), model_count=319, candidate=pre['candidate'], tolerances=dict(reltol=1e-4, voltage_atol=1e-8, current_atol=1e-12), cpu_over_gpu=receipt['cpu_over_gpu'], files={name:compare(name) for name in ('waveform.dat','currents.dat')}, profile=profile(), native_equivalence=receipt['status'])
    target = OUT / 'offline-grid-audit.json'
    if target.exists():
        require(read(target)==result, 'Existing diagnostic differs')
    else:
        write(target,result)
    print(target, sha(target))
    for name, data in result['files'].items():
        print(name, 'grid delta ns',data['paired_index_max_delta_ns'], [(k,v['max_scaled_error'],v['worst_signal'],v['worst_time_ns']) for k,v in data['comparisons'].items()])
    print(result['profile'])


if __name__ == '__main__':
    main()

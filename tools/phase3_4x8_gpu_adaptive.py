#!/usr/bin/env python3
"""Validate adaptive cuDSS refinement on the frozen 2 ns startup."""
import argparse
import fcntl
import importlib.util
import math
from pathlib import Path
import re
import shutil
import subprocess

from phase3_4x8_supervisor import BASE, GPU, now, read, require, sha, write

CANDIDATE = GPU / 'residual-recovery-20261206'
GPU_REF = GPU / 'sram4x8-ss-startup-recovery-gpu-20261206'
CPU_REF = GPU / 'sram4x8-ss-startup-recovery-cpu-20261206'
OUT = GPU / 'sram4x8-ss-startup-adaptive-20261207'
ADAPTIVE = GPU / 'adaptive-recovery-20261207'
PATCH = Path(__file__).with_suffix('.patch')
COMPARE = GPU / 'sram4x8-ss-startup-residual-20261206/audit.py'
RUNNER = Path(__file__).resolve()
OUTPUTS = ('attempt.json', 'exitcode.txt', 'model-check.log', 'ngspice.log', 'waveform.dat', 'wall_s.txt')


def prepare():
    original = read(GPU_REF / 'diagnostic_preflight.json')
    cpu = read(CPU_REF / 'diagnostic_preflight.json')
    require(all(original[k] == cpu[k] for k in ('inputs', 'candidate_hashes', 'image', 'resources', 'timeout_s')), 'Reference environments differ')
    for folder, status in ((GPU_REF, 'PASS_STARTUP_RECOVERY_DIAGNOSTIC'), (CPU_REF, 'PASS_CONTROLLED_STARTUP_RECOVERY_COMPARISON')):
        receipt = read(folder / 'comparison-receipt.json')
        require(receipt['status'] == status and all(sha(folder / n) == h for n, h in receipt['hashes'].items()), 'Reference receipt invalid')
        require(all(sha(folder / n) == h for n, h in original['inputs'].items()), 'Reference input changed')
    require(original['residual_limit'] == 1e-10 and original['resources'] == {'cpus': 2, 'memory': '4g', 'threads': 1}, 'Reference criteria changed')
    require(all(sha(CANDIDATE / n) == h for n, h in original['candidate_hashes'].items()), 'Candidate changed')
    require(sha(GPU / 'frozen-models.sha256') == original['frozen_model_manifest_sha256'], 'Model manifest changed')
    pre = dict(original, ir=1, adaptive_ir=[1, 2, 4], adaptive_hashes={n: sha(ADAPTIVE / n) for n in ('solver.c', 'libsolver_adaptive.so')}, patch_sha256=sha(PATCH), stop_ns=2, runner_sha256=sha(RUNNER), comparator_sha256=sha(COMPARE), cpu_receipt_sha256=sha(CPU_REF / 'comparison-receipt.json'), gpu_ir2_receipt_sha256=sha(GPU_REF / 'comparison-receipt.json'))
    if not OUT.exists():
        OUT.mkdir()
        for name in pre['inputs']:
            shutil.copyfile(GPU_REF / name, OUT / name)
        write(OUT / 'diagnostic_preflight.json', pre)
    require(read(OUT / 'diagnostic_preflight.json') == pre and all(sha(OUT / n) == h for n, h in pre['inputs'].items()), 'Prepared experiment changed')
    return pre


def run(pre):
    with (BASE / '.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not any((OUT / name).exists() for name in OUTPUTS), 'Existing attempt; preserve for review')
        write(OUT / 'attempt.json', {'started': now(), 'preflight_sha256': sha(OUT / 'diagnostic_preflight.json'), 'runner_sha256': sha(RUNNER), 'ir': 1})
        script = r'''set -e
sha256sum -c ../frozen-models.sha256 >model-check.log
export OMP_NUM_THREADS=1 LD_LIBRARY_PATH=/experiment/cuda-12.5.1/lib:/experiment/ngspice44-gpu/cudss/lib:/experiment/ngspice44-gpu/cublas/lib:/usr/lib/wsl/lib
unset SRAM_CUDSS_CAPTURE
export SRAM_CUDSS_DIAGNOSTIC=/experiment/ngspice44-gpu/adaptive-recovery-20261207/libsolver_adaptive.so SRAM_CUDSS_USE_GPU=1 SRAM_ALG=1 SRAM_REFACTOR=1 SRAM_CUDSS_RESIDUAL_ONLY=1 SRAM_IR=1
set +e
/usr/bin/time -f %e -o wall_s.txt timeout "$1" /experiment/ngspice44-gpu/residual-recovery-20261206/compile/src/ngspice -n -b bench.spice >ngspice.log 2>&1
rc=$?
echo "$rc" >exitcode.txt
exit "$rc"'''
        result = subprocess.run(['docker', 'run', '--rm', '--cpus=2', '--memory=4g', '--device', '/dev/dxg', '-v', '/usr/lib/wsl/lib:/usr/lib/wsl/lib:ro', '-v', '/usr/lib/wsl/drivers:/usr/lib/wsl/drivers:ro', '-v', f'{GPU.parent}:/experiment', '-w', f'/experiment/ngspice44-gpu/{OUT.name}', '--entrypoint', 'bash', pre['image'], '-c', script, 'bash', str(pre['timeout_s'])])
        if result.returncode != 0:
            print(f'Adaptive startup exit {result.returncode}; attempt preserved', flush=True)


def audit(pre):
    attempt = read(OUT / 'attempt.json')
    require(attempt['preflight_sha256'] == sha(OUT / 'diagnostic_preflight.json') and attempt['runner_sha256'] == sha(RUNNER) and attempt['ir'] == 1, 'Attempt identity changed')
    rc = int((OUT / 'exitcode.txt').read_text().strip())
    if rc != 0:
        result = {'qualification': 'DIAGNOSTIC_ONLY', 'status': 'FAIL_ADAPTIVE_STARTUP', 'exitcode': rc,
                  'wall_s': float((OUT / 'wall_s.txt').read_text()), 'gpu_official_weight': 0,
                  'hashes': {n: sha(OUT / n) for n in (*OUTPUTS, 'diagnostic_preflight.json') if (OUT / n).is_file()}}
        require(not (OUT / 'comparison-receipt.json').exists(), 'Existing comparison receipt')
        write(OUT / 'comparison-receipt.json', result)
        print(result['status'], sha(OUT / 'comparison-receipt.json'), flush=True)
        return
    models = (OUT / 'model-check.log').read_text().splitlines()
    require(len(models) == 319 and all(line.endswith(': OK') for line in models), 'Model verification incomplete')
    log = (OUT / 'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and re.search(r'candidate .* IR=1\b', log) and not re.search(r'(?im)^\s*(?:Error:|Fatal:|.*analysis aborted|.*residual rejected)', log), 'Incomplete adaptive simulation')
    wall = float((OUT / 'wall_s.txt').read_text())
    require(math.isfinite(wall) and wall > 0, 'Invalid duration')
    rows = re.findall(r'SRAM_CUDSS residual accepted=(\d+) error=(\S+) worst=(\S+) retries=(\d+) recovered=(\d+) fallbacks=(\d+) retry_s=(\S+) fallback_s=(\S+)', log)
    require(bool(rows), 'No accepted solves')
    previous = (0, 0, 0, 0., 0.)
    worst = 0.
    for i, row in enumerate(rows, 1):
        index, error, maximum, retries, recovered, fallbacks, retry_s, fallback_s = row
        error, maximum = float(error), float(maximum)
        counts = (int(retries), int(recovered), int(fallbacks), float(retry_s), float(fallback_s))
        require(int(index) == i and all(math.isfinite(v) for v in (error, maximum, *counts)) and 0 <= error <= maximum <= pre['residual_limit'] and maximum >= worst and all(a >= b for a, b in zip(counts, previous)) and counts[0] == counts[1] + counts[2] <= i and counts[0] - previous[0] <= 1, 'Residual evidence invalid')
        previous, worst = counts, maximum
    require(len(re.findall(r'SRAM_CUDSS retry solve=', log)) == previous[0] and previous[3] + previous[4] <= wall, 'Recovery evidence invalid')
    spec = importlib.util.spec_from_file_location('startup_comparator', COMPARE)
    comparator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(comparator)
    try:
        metrics = comparator.compare(CPU_REF / 'waveform.dat', OUT / 'waveform.dat')
        equivalent = all(m['max_scaled'] <= 1 for m in metrics.values())
        comparison = {'status': 'PASS' if equivalent else 'FAIL', 'metrics': metrics}
    except AssertionError as error:
        equivalent = False
        comparison = {'status': 'INCONCLUSIVE_NATIVE_WAVEFORM', 'detail': str(error)}
    adaptive_rows = re.findall(r'ADAPTIVE solve=(\d+) force=([01]) IR=([124]) error=(\S+)', log)
    require(bool(adaptive_rows), 'Missing adaptive solver evidence')
    histogram = {str(ir): sum(int(row[2]) == ir for row in adaptive_rows) for ir in (1, 2, 4)}
    cpu = read(CPU_REF / 'comparison-receipt.json')['wall_s']
    gpu_ir2 = read(GPU_REF / 'comparison-receipt.json')['wall_s']
    result = {'qualification': 'DIAGNOSTIC_ONLY', 'status': 'PASS_ADAPTIVE_STARTUP_DIAGNOSTIC' if equivalent else 'INCONCLUSIVE_OR_FAILED_STARTUP_EQUIVALENCE', 'ir': 1, 'model_files_verified': 319, 'solves': len(rows), 'adaptive_calls_by_ir': histogram, 'max_backward_error': worst, 'retries': previous[0], 'recovered': previous[1], 'fallbacks': previous[2], 'comparison': comparison, 'wall_s': wall, 'cpu_wall_s': cpu, 'gpu_ir2_wall_s': gpu_ir2, 'cpu_over_gpu': cpu / wall, 'gpu_ir2_over_adaptive': gpu_ir2 / wall, 'campaign_speedup_valid': False, 'gpu_official_weight': 0, 'hashes': {n: sha(OUT / n) for n in (*OUTPUTS, 'diagnostic_preflight.json')}}
    require(not (OUT / 'comparison-receipt.json').exists(), 'Existing comparison receipt')
    write(OUT / 'comparison-receipt.json', result)
    print(result['status'], sha(OUT / 'comparison-receipt.json'), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    pre = prepare()
    if args.prepare_only:
        print('PREPARED', OUT, sha(OUT / 'diagnostic_preflight.json'))
    else:
        if not (OUT / 'exitcode.txt').exists():
            run(pre)
        audit(pre)

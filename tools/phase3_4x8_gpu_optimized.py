#!/usr/bin/env python3
"""Compare the optimized cuDSS solver on captured matrices and the frozen 2 ns startup."""
import argparse
import fcntl
import importlib.util
import math
from pathlib import Path
import re
import shutil
import statistics
import subprocess

from phase3_4x8_supervisor import BASE, GPU, now, read, require, sha, write

CANDIDATE = GPU / 'residual-recovery-20261206'
GPU_REF = GPU / 'sram4x8-ss-startup-recovery-gpu-20261206'
CPU_REF = GPU / 'sram4x8-ss-startup-recovery-cpu-20261206'
OUT = GPU / 'sram4x8-ss-startup-optimized-20261207'
ADAPTIVE_OUT = GPU / 'sram4x8-ss-startup-adaptive-20261207'
REPLAY = GPU / 'rejected-trajectory-replay-20261206'
CAPTURE = GPU / 'sram4x8-ss-startup-capture-20261206'
OPTIMIZED = GPU / 'optimized-recovery-20261207'
ADAPTIVE = GPU / 'adaptive-recovery-20261207'
PATCH = Path(__file__).with_suffix('.patch')
COMPARE = GPU / 'sram4x8-ss-startup-residual-20261206/audit.py'
RUNNER = Path(__file__).resolve()
OUTPUTS = ('attempt.json', 'docker-exitcode.txt', 'exitcode.txt', 'model-check.log', 'ngspice.log', 'waveform.dat', 'wall_s.txt')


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
    adaptive_pre = read(ADAPTIVE_OUT / 'diagnostic_preflight.json')
    adaptive = read(ADAPTIVE_OUT / 'comparison-receipt.json')
    require(adaptive['status'] == 'PASS_ADAPTIVE_STARTUP_DIAGNOSTIC' and
            all(sha(ADAPTIVE_OUT / n) == h for n, h in adaptive['hashes'].items()), 'Adaptive reference invalid')
    require(all(sha(ADAPTIVE / n) == h for n, h in adaptive_pre['adaptive_hashes'].items()), 'Adaptive plugin changed')
    replay = read(REPLAY / 'receipt.json')
    require(sha(REPLAY / 'receipt.json') == original['replay_receipt_sha256'], 'Replay receipt changed')
    replay_files = {'replay': replay['replay_binary_sha256'], 'replay.c': replay['replay_source_sha256'], 'audit.py': replay['source_sha256']}
    require(all(sha(REPLAY / n) == h for n, h in replay_files.items()), 'Replay tooling changed')
    capture_files = {}
    require(len(replay['steps']) == 20, 'Missing capture provenance')
    for step in replay['steps']:
        name = f"solve-{step['index']:06d}"
        capture_files[name + '.bin'] = step['capture_sha256']
        capture_files[name + '.txt'] = step['meta_sha256']
    require(all(sha(CAPTURE / n) == h for n, h in capture_files.items()), 'Captured matrix changed')
    require((CAPTURE / 'exitcode.txt').read_text().strip() == '94' and
            sha(CAPTURE / 'ngspice.log') == replay['capture_log_sha256'], 'Capture identity changed')
    pre = dict(original, ir=0, adaptive_ir=[0, 1, 2, 4], cooldown_solves=16,
               adaptive_hashes=adaptive_pre['adaptive_hashes'],
               optimized_hashes={n: sha(OPTIMIZED / n) for n in ('solver.c', 'libsolver_optimized.so', 'build.log')},
               patch_sha256=sha(PATCH), stop_ns=2, runner_sha256=sha(RUNNER),
               comparator_sha256=sha(COMPARE), cpu_receipt_sha256=sha(CPU_REF / 'comparison-receipt.json'),
               gpu_ir2_receipt_sha256=sha(GPU_REF / 'comparison-receipt.json'),
               adaptive_receipt_sha256=sha(ADAPTIVE_OUT / 'comparison-receipt.json'),
               replay_files=replay_files, capture_files=capture_files,
               replay_modes=['adaptive', 'optimized-ir1', 'optimized-ir0', 'klu-refactor'], replay_repetitions=3)
    if not OUT.exists():
        OUT.mkdir()
        for name in pre['inputs']:
            shutil.copyfile(GPU_REF / name, OUT / name)
        (OUT / 'replay').mkdir()
        for name in replay_files:
            shutil.copy2(REPLAY / name, OUT / 'replay' / name)
        write(OUT / 'diagnostic_preflight.json', pre)
    require(read(OUT / 'diagnostic_preflight.json') == pre and all(sha(OUT / n) == h for n, h in pre['inputs'].items()), 'Prepared experiment changed')
    require(all(sha(OUT / 'replay' / n) == h for n, h in replay_files.items()), 'Prepared replay changed')
    return pre


def container_command(pre, folder, script, *args):
    return ['docker', 'run', '--rm', '--cpus=2', '--memory=4g', '--device', '/dev/dxg',
            '-v', '/usr/lib/wsl/lib:/usr/lib/wsl/lib:ro', '-v', '/usr/lib/wsl/drivers:/usr/lib/wsl/drivers:ro',
            '-v', f'{GPU.parent}:/experiment', '-w', f'/experiment/ngspice44-gpu/{folder.relative_to(GPU)}',
            '--entrypoint', 'bash', pre['image'], '-c', script, 'bash', *args]


def replay_matrices(pre):
    out = OUT / 'replay'
    script = r'''set -euo pipefail
export OMP_NUM_THREADS=1 LD_LIBRARY_PATH=/experiment/cuda-12.5.1/lib:/experiment/ngspice44-gpu/cudss/lib:/experiment/ngspice44-gpu/cublas/lib:/usr/lib/wsl/lib SRAM_ALG=1 SRAM_REFACTOR=1
inputs=(../../sram4x8-ss-startup-capture-20261206/solve-*.bin)
[[ ${#inputs[@]} = 20 ]]
for rep in 1 2 3; do
  case $rep in
    1) modes=(adaptive optimized-ir1 optimized-ir0 klu-refactor);;
    2) modes=(optimized-ir0 klu-refactor adaptive optimized-ir1);;
    3) modes=(klu-refactor optimized-ir1 optimized-ir0 adaptive);;
  esac
  for mode in "${modes[@]}"; do
    backend=gpu
    case $mode in
      adaptive) export SRAM_IR=1 SRAM_CUDSS_DIAGNOSTIC=/experiment/ngspice44-gpu/adaptive-recovery-20261207/libsolver_adaptive.so;;
      optimized-ir1) export SRAM_IR=1 SRAM_CUDSS_DIAGNOSTIC=/experiment/ngspice44-gpu/optimized-recovery-20261207/libsolver_optimized.so;;
      optimized-ir0) export SRAM_IR=0 SRAM_CUDSS_DIAGNOSTIC=/experiment/ngspice44-gpu/optimized-recovery-20261207/libsolver_optimized.so;;
      klu-refactor) backend=klu-refactor;;
    esac
    timeout 120 ./replay "$backend" "$mode-$rep.vectors" "${inputs[@]}" >"$mode-$rep.log" 2>&1
  done
done'''
    with (out / 'run.log').open('x') as log:
        result = subprocess.run(container_command(pre, out, script), stdout=log, stderr=subprocess.STDOUT)
    (out / 'exitcode.txt').write_text(f'{result.returncode}\n')
    require(result.returncode == 0, f'Replay exit {result.returncode}; preserved in {out}')
    with (out / 'audit.log').open('x') as log:
        subprocess.run(['python3', str(out / 'audit.py'), str(CAPTURE), str(out)],
                       env=dict(__import__('os').environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'),
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    audited = read(out / 'receipt.json')
    timings = {}
    for mode in pre['replay_modes']:
        repeats = []
        for rep in range(1, pre['replay_repetitions'] + 1):
            name = f'{mode}-{rep}'
            log = (out / f'{name}.log').read_text()
            rows = re.findall(r'^step=(\d+) n=\d+ nz=\d+ time_s=(\S+) error=(\S+)', log, re.M)
            require(len(rows) == 20 and [int(row[0]) for row in rows] == list(range(20)), 'Incomplete replay timing')
            times = [float(row[1]) for row in rows]
            require(all(math.isfinite(t) and t > 0 for t in times), 'Invalid replay duration')
            repeats.append({'total_s': sum(times), 'steady_median_s': statistics.median(times[1:]),
                            'residual_pass_count': audited['summary'][name]['pass_count'],
                            'max_residual': audited['summary'][name]['max_residual']})
        timings[mode] = {'repetitions': repeats, 'median_total_s': statistics.median(r['total_s'] for r in repeats),
                         'median_steady_s': statistics.median(r['steady_median_s'] for r in repeats)}
    record = {'qualification': 'DIAGNOSTIC_ONLY', 'timings': timings,
              'direct_solve_only': True, 'residual_limit': pre['residual_limit'],
              'audit_sha256': sha(out / 'receipt.json'),
              'hashes': {p.name: sha(p) for p in sorted(out.iterdir()) if p.is_file()}}
    write(out / 'timing-receipt.json', record)
    print('Replay timings', timings, flush=True)


def run(pre):
    with (BASE / '.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not any((OUT / name).exists() for name in OUTPUTS), 'Existing attempt; preserve for review')
        write(OUT / 'attempt.json', {'started': now(), 'preflight_sha256': sha(OUT / 'diagnostic_preflight.json'), 'runner_sha256': sha(RUNNER), 'ir': 0})
        try:
            replay_matrices(pre)
        except (RuntimeError, subprocess.SubprocessError, OSError) as error:
            write(OUT / 'comparison-receipt.json', {'qualification': 'DIAGNOSTIC_ONLY', 'status': 'FAIL_OPTIMIZED_REPLAY', 'error': str(error), 'wall_s': None, 'gpu_official_weight': 0, 'hashes': {n: sha(OUT / n) for n in ('attempt.json', 'diagnostic_preflight.json')}, 'replay_hashes': {p.name: sha(p) for p in sorted((OUT / 'replay').iterdir()) if p.is_file()}})
            return
        script = r'''set -e
sha256sum -c ../frozen-models.sha256 >model-check.log
export OMP_NUM_THREADS=1 LD_LIBRARY_PATH=/experiment/cuda-12.5.1/lib:/experiment/ngspice44-gpu/cudss/lib:/experiment/ngspice44-gpu/cublas/lib:/usr/lib/wsl/lib
unset SRAM_CUDSS_CAPTURE
export SRAM_CUDSS_DIAGNOSTIC=/experiment/ngspice44-gpu/optimized-recovery-20261207/libsolver_optimized.so SRAM_CUDSS_USE_GPU=1 SRAM_ALG=1 SRAM_REFACTOR=1 SRAM_CUDSS_RESIDUAL_ONLY=1 SRAM_IR=0
set +e
/usr/bin/time -f %e -o wall_s.txt timeout "$1" /experiment/ngspice44-gpu/residual-recovery-20261206/compile/src/ngspice -n -b bench.spice >ngspice.log 2>&1
rc=$?
echo "$rc" >exitcode.txt
exit "$rc"'''
        result = subprocess.run(container_command(pre, OUT, script, str(pre['timeout_s'])))
        (OUT / 'docker-exitcode.txt').write_text(f'{result.returncode}\n')
        if result.returncode != 0:
            print(f'Optimized startup exit {result.returncode}; attempt preserved', flush=True)


def audit(pre):
    attempt = read(OUT / 'attempt.json')
    require(attempt['preflight_sha256'] == sha(OUT / 'diagnostic_preflight.json') and attempt['runner_sha256'] == sha(RUNNER) and attempt['ir'] == 0, 'Attempt identity changed')
    docker_rc = int((OUT / 'docker-exitcode.txt').read_text().strip())
    rc = int((OUT / 'exitcode.txt').read_text().strip()) if (OUT / 'exitcode.txt').exists() else docker_rc
    if rc != 0 or docker_rc != 0:
        result = {'qualification': 'DIAGNOSTIC_ONLY', 'status': 'FAIL_OPTIMIZED_STARTUP', 'exitcode': rc, 'docker_exitcode': docker_rc,
                  'wall_s': float((OUT / 'wall_s.txt').read_text()) if (OUT / 'wall_s.txt').exists() else None, 'gpu_official_weight': 0,
                  'hashes': {n: sha(OUT / n) for n in (*OUTPUTS, 'diagnostic_preflight.json') if (OUT / n).is_file()}}
        require(not (OUT / 'comparison-receipt.json').exists(), 'Existing comparison receipt')
        write(OUT / 'comparison-receipt.json', result)
        print(result['status'], sha(OUT / 'comparison-receipt.json'), flush=True)
        return
    models = (OUT / 'model-check.log').read_text().splitlines()
    require(len(models) == 319 and all(line.endswith(': OK') for line in models), 'Model verification incomplete')
    log = (OUT / 'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and re.search(r'candidate .* IR=0\b', log) and not re.search(r'(?im)^\s*(?:Error:|Fatal:|.*analysis aborted|.*residual rejected)', log), 'Incomplete optimized simulation')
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
    adaptive_rows = re.findall(r'ADAPTIVE solve=(\d+) force=([01]) IR=([0124]) error=(\S+)', log)
    require(bool(adaptive_rows), 'Missing adaptive solver evidence')
    histogram = {str(ir): sum(int(row[2]) == ir for row in adaptive_rows) for ir in (0, 1, 2, 4)}
    cpu = read(CPU_REF / 'comparison-receipt.json')['wall_s']
    gpu_ir2 = read(GPU_REF / 'comparison-receipt.json')['wall_s']
    profiles = re.findall(r'PROFILE solve=(\d+) phase=(\d+) prepare_s=(\S+) factor_s=(\S+) solve_copy_s=(\S+)', log)
    detailed = re.findall(r'OPTIMIZED solve=(\d+) solve_transfer_s=(\S+) residual_s=(\S+)', log)
    require(len(profiles) == len(detailed) and len(profiles) >= len(rows), 'Incomplete timing profile')
    require(all(a[0] == b[0] for a, b in zip(profiles, detailed)), 'Timing profile mismatch')
    profile = {}
    for key, values in (('prepare_s', [float(r[2]) for r in profiles]), ('factor_s', [float(r[3]) for r in profiles]), ('solve_transfer_s', [float(r[1]) for r in detailed]), ('residual_s', [float(r[2]) for r in detailed])):
        require(all(math.isfinite(v) and v >= 0 for v in values), 'Invalid stage time')
        profile[key] = {'total': sum(values), 'median': statistics.median(values)}
    adaptive_wall = read(ADAPTIVE_OUT / 'comparison-receipt.json')['wall_s']
    replay_receipt = OUT / 'replay/timing-receipt.json'
    require(replay_receipt.exists(), 'Missing replay timing receipt')
    result = {'qualification': 'DIAGNOSTIC_ONLY', 'status': 'PASS_OPTIMIZED_STARTUP_DIAGNOSTIC' if equivalent else 'INCONCLUSIVE_OR_FAILED_STARTUP_EQUIVALENCE', 'ir': 0, 'model_files_verified': 319, 'solves': len(rows), 'adaptive_calls_by_ir': histogram, 'max_backward_error': worst, 'retries': previous[0], 'recovered': previous[1], 'fallbacks': previous[2], 'comparison': comparison, 'wall_s': wall, 'cpu_wall_s': cpu, 'gpu_ir2_wall_s': gpu_ir2, 'cpu_over_gpu': cpu / wall, 'gpu_ir2_over_optimized': gpu_ir2 / wall, 'adaptive_wall_s': adaptive_wall, 'adaptive_over_optimized': adaptive_wall / wall, 'profile': profile, 'replay_timing_receipt_sha256': sha(replay_receipt), 'campaign_speedup_valid': False, 'gpu_official_weight': 0, 'hashes': {n: sha(OUT / n) for n in (*OUTPUTS, 'diagnostic_preflight.json')}}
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
        if not (OUT / 'attempt.json').exists():
            run(pre)
        if not (OUT / 'comparison-receipt.json').exists():
            require((OUT / 'docker-exitcode.txt').is_file(), 'Incomplete attempt; preserve for review')
            audit(pre)

#!/usr/bin/env python3
"""Screen smaller cuDSS pivot thresholds against KLU and the validated 0.01 baseline."""
import argparse
import fcntl
import math
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess

from phase3_4x8_supervisor import BASE, GPU, now, read, require, sha, write
import phase3_4x8_gpu_optimized as optimized

OUT = GPU / 'sram4x8-matrix-pivot-refine-20261208'
PRIOR = GPU / 'sram4x8-matrix-pivot-20261208'
ORDERING = GPU / 'sram4x8-matrix-ordering-20261208'
MODES = ('klu-refactor', 'pivot001', 'pivot0001', 'pivot00001', 'pivot000001')
THRESHOLDS = {'pivot001': 0.01, 'pivot0001': 0.001, 'pivot00001': 0.0001, 'pivot000001': 0.00001}
RUNNER = Path(__file__).resolve()


def prepare():
    reference = optimized.prepare()
    receipt_path = optimized.OUT / 'comparison-receipt.json'
    receipt = read(receipt_path)
    require(receipt['status'] == 'PASS_OPTIMIZED_STARTUP_DIAGNOSTIC', 'Optimized reference not validated')
    require(all(sha(optimized.OUT / name) == digest for name, digest in receipt['hashes'].items()), 'Optimized reference changed')
    ordering_path = ORDERING / 'comparison-receipt.json'
    ordering = read(ordering_path)
    require(ordering['status'] == 'COMPLETE_ORDERING_REPLAY', 'Ordering reference not complete')
    require(all(sha(ORDERING / name) == digest for name, digest in ordering['hashes'].items()), 'Ordering reference changed')
    prior_path = PRIOR / 'comparison-receipt.json'
    prior = read(prior_path)
    require(prior['status'] == 'COMPLETE_PIVOT_REPLAY' and prior['timings']['pivot001']['all_residuals_pass'], 'Baseline pivot not validated')
    require(all(sha(PRIOR / name) == digest for name, digest in prior['hashes'].items()), 'Baseline pivot evidence changed')
    pre = {'prior_pivot_receipt_sha256': sha(prior_path), 'qualification': 'DIAGNOSTIC_ONLY', 'runner_sha256': sha(RUNNER),
           'reference_sha256': sha(receipt_path), 'ordering_receipt_sha256': sha(ordering_path),
           'thresholds': THRESHOLDS, 'algorithm': 1, 'pivot_epsilon': 'default', 'image': reference['image'],
           'resources': reference['resources'], 'residual_limit': reference['residual_limit'],
           'frozen_model_manifest_sha256': reference['frozen_model_manifest_sha256'],
           'optimized_hashes': reference['optimized_hashes'], 'capture_files': reference['capture_files'],
           'replay_files': reference['replay_files'], 'modes': list(MODES), 'repetitions': 3}
    if not OUT.exists():
        OUT.mkdir()
        for name in pre['replay_files']:
            shutil.copy2(optimized.REPLAY / name, OUT / name)
        write(OUT / 'diagnostic_preflight.json', pre)
    require(read(OUT / 'diagnostic_preflight.json') == pre, 'Pivot preflight changed')
    require(all(sha(OUT / name) == digest for name, digest in pre['replay_files'].items()), 'Replay tooling changed')
    return pre


def run(pre):
    with (BASE / '.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not (OUT / 'attempt.json').exists(), 'Existing pivot attempt; preserve for review')
        write(OUT / 'attempt.json', {'started': now(), 'preflight_sha256': sha(OUT / 'diagnostic_preflight.json')})
        script = r'''set -euo pipefail
sha256sum -c ../frozen-models.sha256 >model-check.log
export OMP_NUM_THREADS=1 LD_LIBRARY_PATH=/experiment/cuda-12.5.1/lib:/experiment/ngspice44-gpu/cudss/lib:/experiment/ngspice44-gpu/cublas/lib:/usr/lib/wsl/lib SRAM_REFACTOR=1 SRAM_IR=0 SRAM_ALG=1
unset SRAM_EPS SRAM_THRESHOLD
export SRAM_CUDSS_DIAGNOSTIC=/experiment/ngspice44-gpu/optimized-recovery-20261207/libsolver_optimized.so
inputs=(../sram4x8-ss-startup-capture-20261206/solve-*.bin)
[[ ${#inputs[@]} = 20 ]]
for rep in 1 2 3; do
  case $rep in
    1) modes=(klu-refactor pivot001 pivot0001 pivot00001 pivot000001);;
    2) modes=(pivot000001 pivot00001 pivot0001 pivot001 klu-refactor);;
    3) modes=(pivot0001 klu-refactor pivot000001 pivot001 pivot00001);;
  esac
  for mode in "${modes[@]}"; do
    backend=gpu
    case $mode in
      klu-refactor) backend=klu-refactor; unset SRAM_THRESHOLD;;
      pivot001) export SRAM_THRESHOLD=0.01;;
      pivot0001) export SRAM_THRESHOLD=0.001;;
      pivot00001) export SRAM_THRESHOLD=0.0001;;
      pivot000001) export SRAM_THRESHOLD=0.00001;;
    esac
    name="$mode-$rep"
    rc=0
    timeout 120 ./replay "$backend" "$name.vectors" "${inputs[@]}" >"$name.log" 2>&1 || rc=$?
    echo "$rc" >"$name.exit"
    if [[ $rc != 0 && -e "$name.vectors" ]]; then mv "$name.vectors" "$name.vectors.partial"; fi
  done
done'''
        with (OUT / 'run.log').open('x') as log:
            result = subprocess.run(optimized.container_command(pre, OUT, script), stdout=log, stderr=subprocess.STDOUT)
        (OUT / 'exitcode.txt').write_text(f'{result.returncode}\n')
        timings = {}
        error = None
        try:
            require(result.returncode == 0, f'Pivot container exit {result.returncode}')
            models = (OUT / 'model-check.log').read_text().splitlines()
            require(len(models) == 319 and all(line.endswith(': OK') for line in models), 'Model closure mismatch')
            with (OUT / 'audit.log').open('x') as log:
                subprocess.run(['python3', str(OUT / 'audit.py'), str(optimized.CAPTURE), str(OUT)],
                               env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'),
                               stdout=log, stderr=subprocess.STDOUT, check=True)
            audited = read(OUT / 'receipt.json')
            for mode in MODES:
                repeats = []
                for rep in range(1, 4):
                    name = f'{mode}-{rep}'
                    code = int((OUT / f'{name}.exit').read_text())
                    row = {'exitcode': code}
                    if code == 0:
                        matches = re.findall(r'^step=(\d+) n=\d+ nz=\d+ time_s=(\S+) error=(\S+)', (OUT / f'{name}.log').read_text(), re.M)
                        require([int(r[0]) for r in matches] == list(range(20)), 'Incomplete replay timing')
                        times = [float(r[1]) for r in matches]
                        require(all(math.isfinite(t) and t > 0 for t in times), 'Invalid replay time')
                        row.update(total_s=sum(times), steady_median_s=statistics.median(times[1:]),
                                   residual_pass_count=audited['summary'][name]['pass_count'],
                                   max_residual=audited['summary'][name]['max_residual'])
                    repeats.append(row)
                complete = all(r['exitcode'] == 0 for r in repeats)
                timings[mode] = {'repetitions': repeats, 'all_residuals_pass': complete and all(r['residual_pass_count'] == 20 for r in repeats),
                                 'median_steady_s': statistics.median(r['steady_median_s'] for r in repeats) if complete else None}
        except (RuntimeError, subprocess.SubprocessError, OSError, ValueError, KeyError) as exc:
            error = str(exc)
        eligible = [mode for mode in THRESHOLDS if timings.get(mode, {}).get('all_residuals_pass') and timings.get('klu-refactor', {}).get('all_residuals_pass') and timings[mode]['median_steady_s'] < timings['klu-refactor']['median_steady_s']]
        summary = {'faster_residual_passing_modes': eligible, 'qualification': 'DIAGNOSTIC_ONLY', 'status': 'FAIL_PIVOT_REPLAY' if error else 'COMPLETE_PIVOT_REPLAY',
                   'error': error, 'timings': timings, 'thresholds': THRESHOLDS, 'direct_solve_only': True, 'gpu_official_weight': 0,
                   'campaign_speedup_valid': False, 'electrical_qualification': 'NOT_CHARACTERIZED', 'signoff_achieved': False,
                   'hashes': {p.name: sha(p) for p in sorted(OUT.iterdir()) if p.is_file()}}
        write(OUT / 'comparison-receipt.json', summary)
        print(summary['status'], sha(OUT / 'comparison-receipt.json'), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    preflight = prepare()
    if args.prepare_only:
        print('PREPARED', OUT, sha(OUT / 'diagnostic_preflight.json'))
    else:
        run(preflight)

#!/usr/bin/env python3
"""Test pivot threshold 0.01 on the same frozen 2 ns startup as the CPU comparator."""
import argparse
import fcntl
from pathlib import Path
import re
import shutil
import subprocess

import phase3_4x8_gpu_optimized as opt
from phase3_4x8_supervisor import BASE, GPU, now, read, require, sha, write

OUT = GPU / 'sram4x8-ss-startup-pivot001-20261208'
PIVOT = GPU / 'sram4x8-matrix-pivot-20261208'
RUNNER = Path(__file__).resolve()
REFERENCE = opt.OUT


def prepare():
    reference = opt.prepare()
    receipt_path = REFERENCE / 'comparison-receipt.json'
    receipt = read(receipt_path)
    require(receipt['status'] == 'PASS_OPTIMIZED_STARTUP_DIAGNOSTIC', 'Startup reference not validated')
    require(all(sha(REFERENCE / n) == h for n, h in receipt['hashes'].items()), 'Startup reference changed')
    pivot_path = PIVOT / 'comparison-receipt.json'
    pivot = read(pivot_path)
    require(pivot['status'] == 'COMPLETE_PIVOT_REPLAY' and pivot['timings']['pivot001']['all_residuals_pass'], 'Pivot replay not validated')
    require(all(sha(PIVOT / n) == h for n, h in pivot['hashes'].items()), 'Pivot replay changed')
    pivot_pre = read(PIVOT / 'diagnostic_preflight.json')
    for key in ('image', 'resources', 'residual_limit', 'frozen_model_manifest_sha256', 'optimized_hashes', 'capture_files'):
        require(pivot_pre[key] == reference[key], f'Pivot and startup differ: {key}')
    replay = REFERENCE / 'replay/timing-receipt.json'
    require(sha(replay) == receipt['replay_timing_receipt_sha256'], 'Reference replay receipt changed')
    pre = dict(reference, runner_sha256=sha(RUNNER), optimized_auditor_sha256=sha(opt.RUNNER),
               threshold=0.01, pivot_receipt_sha256=sha(pivot_path),
               startup_reference_sha256=sha(receipt_path), reused_replay_sha256=sha(replay))
    if not OUT.exists():
        OUT.mkdir()
        for name in pre['inputs']:
            shutil.copyfile(REFERENCE / name, OUT / name)
        (OUT / 'replay').mkdir()
        shutil.copyfile(replay, OUT / 'replay/timing-receipt.json')
        write(OUT / 'diagnostic_preflight.json', pre)
    require(read(OUT / 'diagnostic_preflight.json') == pre, 'Pivot startup preflight changed')
    require(all(sha(OUT / n) == h for n, h in pre['inputs'].items()), 'Pivot startup inputs changed')
    require(sha(OUT / 'replay/timing-receipt.json') == pre['reused_replay_sha256'], 'Reused replay changed')
    return pre


def run(pre):
    with (BASE / '.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not any((OUT / name).exists() for name in opt.OUTPUTS), 'Existing attempt; preserve for review')
        write(OUT / 'attempt.json', {'started': now(), 'preflight_sha256': sha(OUT / 'diagnostic_preflight.json'),
                                    'runner_sha256': sha(RUNNER), 'ir': 0, 'threshold': 0.01})
        script = r'''set -e
sha256sum -c ../frozen-models.sha256 >model-check.log
export OMP_NUM_THREADS=1 LD_LIBRARY_PATH=/experiment/cuda-12.5.1/lib:/experiment/ngspice44-gpu/cudss/lib:/experiment/ngspice44-gpu/cublas/lib:/usr/lib/wsl/lib
unset SRAM_CUDSS_CAPTURE SRAM_EPS
export SRAM_CUDSS_DIAGNOSTIC=/experiment/ngspice44-gpu/optimized-recovery-20261207/libsolver_optimized.so SRAM_CUDSS_USE_GPU=1 SRAM_ALG=1 SRAM_REFACTOR=1 SRAM_CUDSS_RESIDUAL_ONLY=1 SRAM_IR=0 SRAM_THRESHOLD=0.01
set +e
/usr/bin/time -f %e -o wall_s.txt timeout "$1" /experiment/ngspice44-gpu/residual-recovery-20261206/compile/src/ngspice -n -b bench.spice >ngspice.log 2>&1
rc=$?
echo "$rc" >exitcode.txt
exit "$rc"'''
        result = subprocess.run(opt.container_command(pre, OUT, script, str(pre['timeout_s'])))
        (OUT / 'docker-exitcode.txt').write_text(f'{result.returncode}\n')


def audit(pre):
    attempt = read(OUT / 'attempt.json')
    require(attempt['threshold'] == pre['threshold'], 'Pivot attempt identity changed')
    if int((OUT / 'docker-exitcode.txt').read_text()) == 0:
        log = (OUT / 'ngspice.log').read_text(errors='replace')
        require(re.search(r'candidate epsilon=-1 threshold=0\.01 IR=0\b', log), 'Missing actual pivot threshold')
    # Reuse the frozen residual, native waveform and timing audit.
    opt.OUT, opt.RUNNER = OUT, RUNNER
    opt.audit(pre)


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
            require((OUT / 'docker-exitcode.txt').is_file(), 'Incomplete pivot startup attempt')
            audit(pre)

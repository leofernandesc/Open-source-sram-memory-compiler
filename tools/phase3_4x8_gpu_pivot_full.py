#!/usr/bin/env python3
"""Full CSb SS diagnostic using the validated pivot 0.01 candidate."""
import argparse
import fcntl
import math
from pathlib import Path
import re
import shutil
import subprocess

import phase3_4x8_gpu_full as full
import phase3_4x8_gpu_optimized as opt
import phase3_4x8_gpu_pivot_startup as startup
from phase3_4x8_supervisor import BASE, GPU, now, read, require, sha, write

OUT = GPU / 'sram4x8-ss-full-pivot001-20261208'
RUNNER = Path(__file__).resolve()
CPU = GPU / 'sram4x8-ss-full-recovery-cpu-20261206'
RECEIPT = 'comparison-receipt.json'


def prepare():
    cpu_folder, cpu = full.prepare('cpu')
    require(cpu_folder == CPU, 'Unexpected CPU comparator')
    reference = read(CPU / RECEIPT)
    require(reference['status'] == 'PASS_CSB_DIAGNOSTIC' and reference['reference_comparison']['status'] == 'PASS', 'CPU reference invalid')
    require(all(sha(CPU / n) == h for n, h in reference['hashes'].items()), 'CPU receipt hashes changed')
    pivot = startup.prepare()
    gate = read(startup.OUT / RECEIPT)
    require(gate['status'] == 'PASS_OPTIMIZED_STARTUP_DIAGNOSTIC' and gate['cpu_over_gpu'] > 1, 'Pivot startup gate not satisfied')
    require(all(sha(startup.OUT / n) == h for n, h in gate['hashes'].items()), 'Pivot receipt hashes changed')
    for key in ('candidate_hashes', 'image', 'resources', 'residual_limit', 'frozen_model_manifest_sha256'):
        require(cpu[key] == pivot[key], f'CPU and GPU environment differs: {key}')
    require(all(sha(opt.OPTIMIZED / n) == h for n, h in pivot['optimized_hashes'].items()), 'Optimized solver changed')
    require(all(cpu['inputs'][n] == h for n, h in pivot['inputs'].items() if n != 'bench.spice'), 'Startup inputs differ')
    pre = dict(cpu, mode='gpu', threshold=0.01, ir=0, optimized_hashes=pivot['optimized_hashes'],
               pivot_startup_receipt_sha256=sha(startup.OUT / RECEIPT), cpu_receipt_sha256=sha(CPU / RECEIPT),
               runner_sha256=sha(RUNNER), full_auditor_sha256=sha(Path(full.__file__)), optimized_auditor_sha256=sha(opt.RUNNER))
    if not OUT.exists():
        OUT.mkdir()
        for n in pre['inputs']:
            shutil.copyfile(CPU / n, OUT / n)
        write(OUT / 'diagnostic_preflight.json', pre)
    require(read(OUT / 'diagnostic_preflight.json') == pre, 'Full pivot preflight changed')
    full.verify_inputs(OUT, pre)
    return pre


def run(pre):
    with (BASE / '.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(prepare() == pre, 'Preflight changed')
        require(not any((OUT / n).exists() for n in opt.OUTPUTS), 'Existing attempt; preserve for review')
        write(OUT / 'attempt.json', {'started': now(), 'preflight_sha256': sha(OUT / 'diagnostic_preflight.json'), 'runner_sha256': sha(RUNNER), 'mode': 'gpu', 'threshold': 0.01, 'ir': 0})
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
    require(prepare() == pre, 'Preflight changed')
    attempt = read(OUT / 'attempt.json')
    require(attempt['runner_sha256'] == sha(RUNNER) and attempt['preflight_sha256'] == sha(OUT / 'diagnostic_preflight.json') and attempt['threshold'] == 0.01 and attempt['ir'] == 0, 'Attempt identity changed')
    result = {'qualification': 'DIAGNOSTIC_ONLY', 'electrical_qualification': 'NOT_CHARACTERIZED', 'signoff_achieved': False, 'gpu_official_weight': 0, 'campaign_speedup_valid': False}
    try:
        require((OUT / 'docker-exitcode.txt').read_text().strip() == '0' and (OUT / 'exitcode.txt').read_text().strip() == '0', 'Simulation failed')
        models = (OUT / 'model-check.log').read_text().splitlines()
        require(len(models) == 319 and all(line.endswith(': OK') for line in models), 'Model verification incomplete')
        log = (OUT / 'ngspice.log').read_text(errors='replace')
        require('ngspice-44.2 done' in log and not re.search(r'(?im)^\s*(?:Error:|Fatal:|.*analysis aborted|.*residual rejected)', log), 'Incomplete simulation')
        require(re.search(r'candidate epsilon=-1 threshold=0\.01 IR=0\b', log), 'Actual pivot threshold not verified')
        wall = float((OUT / 'wall_s.txt').read_text())
        require(math.isfinite(wall) and wall > 0, 'Invalid duration')
        rows = re.findall(r'SRAM_CUDSS residual accepted=(\d+) error=(\S+) worst=(\S+) retries=(\d+) recovered=(\d+) fallbacks=(\d+) retry_s=(\S+) fallback_s=(\S+)', log)
        require(bool(rows), 'No GPU solve evidence')
        previous = (0, 0, 0, 0., 0.)
        worst_previous = 0.
        for i, row in enumerate(rows, 1):
            index, error, worst, retries, recovered, fallbacks, retry_s, fallback_s = row
            error, worst = float(error), float(worst)
            counts = (int(retries), int(recovered), int(fallbacks), float(retry_s), float(fallback_s))
            require(int(index) == i and all(math.isfinite(x) for x in (error, worst, *counts)) and 0 <= error <= worst <= pre['residual_limit'] and worst >= worst_previous and all(a >= b for a, b in zip(counts, previous)) and counts[0] == counts[1] + counts[2] <= i and counts[0] - previous[0] <= 1, 'GPU residual evidence invalid')
            previous, worst_previous = counts, worst
        require(len(re.findall(r'SRAM_CUDSS retry solve=', log)) == previous[0] and previous[3] + previous[4] <= wall, 'GPU recovery evidence invalid')
        events = full.measure_waveform(OUT / 'waveform.dat', read(OUT / 'probes.json'), read(OUT / 'events.json'), 'CSb', 166.95)
        bits = [b for e in events for b in e['bits']]
        electrical = len(bits) == 16 and all(b['host_quiet'] and all(b[k] is not None for k in ('tdis_upper_ps', 'ten_upper_ps', 'drive_before', 'release', 'drive_after')) for b in bits)
        reference = full.waveform_compare(full.SOURCE / 'waveform.dat', OUT / 'waveform.dat')
        comparison = full.waveform_compare(CPU / 'waveform.dat', OUT / 'waveform.dat')
        cpu = read(CPU / RECEIPT)
        equivalent = electrical and cpu['csb_readback_ownership_pass'] and comparison['status'] == 'PASS' and reference['status'] == 'PASS'
        result.update(status='PASS_FULL_PIVOT_DIAGNOSTIC' if equivalent else 'INCONCLUSIVE_OR_FAILED_FULL_EQUIVALENCE', wall_s=wall, cpu_wall_s=cpu['wall_s'], cpu_over_gpu=cpu['wall_s']/wall, model_files_verified=319, csb_readback_ownership_pass=electrical, events=events, reference_comparison=reference, controlled_comparison=comparison, controlled_electrical_equivalence=equivalent, solves=len(rows), max_backward_error=worst_previous, retries=previous[0], recovered=previous[1], fallbacks=previous[2])
    except (ValueError, RuntimeError, OSError) as error:
        result.update(status='FAILED_FULL_PIVOT_DIAGNOSTIC', error=str(error))
    result['hashes'] = {n: sha(OUT / n) for n in (*opt.OUTPUTS, 'diagnostic_preflight.json') if (OUT / n).is_file()}
    write(OUT / RECEIPT, result)
    print(result['status'], OUT, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    pre = prepare()
    if args.prepare_only:
        print('PREPARED', OUT, sha(OUT / 'diagnostic_preflight.json'))
    elif not (OUT / RECEIPT).exists():
        if not (OUT / 'attempt.json').exists():
            run(pre)
        require((OUT / 'docker-exitcode.txt').is_file(), 'Incomplete attempt; preserve for review')
        audit(pre)

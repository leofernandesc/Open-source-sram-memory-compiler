#!/usr/bin/env python3
"""Paired KLU/cuDSS startup diagnostic on the sealed V7 PEX; no qualification promotion."""
import argparse
import fcntl
import math
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
from phase3_4x8_supervisor import BASE, GPU, V7_PROBE_BATCH, V7_PEX_SHA, V7_PROBE_MANIFEST_SHA, now, read, require, sha, write

OUT = GPU / 'v7-ss-startup-pair-20261209'
SOURCE = V7_PROBE_BATCH / 'SS-50ps-10ff/SS'
CANDIDATE = GPU / 'residual-recovery-20261206'
OPTIMIZED = GPU / 'optimized-recovery-20261207'
REFERENCE = GPU / 'sram4x8-ss-full-pivot001-20261208/diagnostic_preflight.json'
RECEIPT = OUT / 'comparison-receipt.json'
INPUTS = ('bench.spice', 'binding.spice', 'fabric.spice', 'model_hashes.json')
OUTPUTS = ('waveform.dat', 'currents.dat', 'ngspice.log', 'model-check.log', 'wall_s.txt', 'exitcode.txt', 'attempt.json')
STOP = 2e-9


def prepare():
    require(sha(V7_PROBE_BATCH / 'manifest.json') == V7_PROBE_MANIFEST_SHA, 'V7 manifest changed')
    source = read(SOURCE / 'receipt.json')
    require(source['candidate'] == V7_PEX_SHA and source['status'] == 'OBSERVED', 'V7 pilot identity')
    require(sha(SOURCE / 'receipt.json') == 'd5fbc60ba20507315971e101fe82a8b274a6dcbc7cd38256f1231494457cdb1d', 'V7 pilot receipt changed')
    preflight = read(SOURCE / 'preflight.json')
    for name in INPUTS:
        require(sha(SOURCE / name) == preflight['outputs'][name], f'V7 input changed: {name}')
    models = read(SOURCE / 'model_hashes.json')
    frozen = dict((line.split()[1], line.split()[0]) for line in (GPU / 'frozen-models.sha256').read_text().splitlines())
    require(len(models) == 319 and models == frozen, 'Model identity changed')
    reference = read(REFERENCE)
    for folder, hashes in ((CANDIDATE, reference['candidate_hashes']), (OPTIMIZED, reference['optimized_hashes'])):
        require(all(sha(folder / n) == h for n, h in hashes.items()), 'GPU solver identity changed')
    deck, count = re.subn(r'^tran 10p 884\.5n 0 25p$', 'tran 10p 2n 0 25p', (SOURCE / 'bench.spice').read_text(), flags=re.M)
    require(count == 1, 'Unexpected transient statement')
    if not OUT.exists():
        OUT.mkdir()
        for mode in ('cpu', 'gpu'):
            folder = OUT / mode
            folder.mkdir()
            for name in INPUTS:
                if name == 'bench.spice':
                    (folder / name).write_text(deck)
                else:
                    shutil.copyfile(SOURCE / name, folder / name)
        pre = dict(candidate=V7_PEX_SHA, source_receipt_sha256=sha(SOURCE / 'receipt.json'), source_preflight_sha256=sha(SOURCE / 'preflight.json'), manifest_sha256=V7_PROBE_MANIFEST_SHA, runner_sha256=sha(Path(__file__)), reference_sha256=sha(REFERENCE), image=reference['image'], model_count=319, model_manifest_sha256=sha(GPU / 'frozen-models.sha256'), inputs={n: sha(OUT / 'cpu' / n) for n in INPUTS}, stop_ns=2, threads=1, timeout_s=900, threshold=0.01, residual_limit=1e-10, qualification='DIAGNOSTIC_ONLY', gpu_official_weight=0)
        write(OUT / 'diagnostic_preflight.json', pre)
    pre = read(OUT / 'diagnostic_preflight.json')
    require(pre['runner_sha256'] == sha(Path(__file__)) and pre['reference_sha256'] == sha(REFERENCE) and pre['source_receipt_sha256'] == sha(SOURCE / 'receipt.json') and pre['model_manifest_sha256'] == sha(GPU / 'frozen-models.sha256'), 'Diagnostic identity changed')
    for mode in ('cpu', 'gpu'):
        folder = OUT / mode
        require(all(sha(folder / n) == h for n, h in pre['inputs'].items()), 'Paired input identity changed')
        require((folder / 'bench.spice').read_text() == deck and all(sha(folder / n) == sha(SOURCE / n) for n in INPUTS if n != 'bench.spice'), 'V7 source identity changed')
    return pre


def container(pre, mode, script):
    return subprocess.run(['docker', 'run', '--rm', '--pull', 'never', '--network', 'none', '--cpus=1', '--memory=4g', '--device', '/dev/dxg', '-v', '/usr/lib/wsl/lib:/usr/lib/wsl/lib:ro', '-v', '/usr/lib/wsl/drivers:/usr/lib/wsl/drivers:ro', '-v', f'{GPU.parent}:/experiment', '-w', f'/experiment/ngspice44-gpu/{OUT.name}/{mode}', '--user', f'{OUT.stat().st_uid}:{OUT.stat().st_gid}', '--entrypoint', 'bash', pre['image'], '-c', script, 'bash', mode, str(pre['timeout_s'])]).returncode


ENVIRONMENT = r'''set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LD_LIBRARY_PATH=/experiment/cuda-12.5.1/lib:/experiment/ngspice44-gpu/cudss/lib:/experiment/ngspice44-gpu/cublas/lib:/usr/lib/wsl/lib
solver=/experiment/ngspice44-gpu/residual-recovery-20261206/compile/src/ngspice
plugin=/experiment/ngspice44-gpu/optimized-recovery-20261207/libsolver_optimized.so
sha256sum -c ../../frozen-models.sha256 >model-check.log
[[ $(wc -l <model-check.log) == 319 ]]
'''


def smoke(pre):
    # Check the actual model tree and linked binaries, without running an EDA simulation.
    script = ENVIRONMENT.replace('>model-check.log', '> /tmp/v7-model-check.log').replace('<model-check.log', '</tmp/v7-model-check.log') + r'''
[[ $(readlink -f /opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice) == $(head -1 ../../frozen-models.sha256 | awk '{print $2}') ]]
"$solver" --version
for binary in "$solver" "$plugin"; do
    ldd "$binary" > /tmp/v7-ldd.txt
    if grep -q 'not found' /tmp/v7-ldd.txt; then cat /tmp/v7-ldd.txt; exit 1; fi
done
'''
    require(container(pre, 'cpu', script) == 0, 'Container dependency/model smoke failed')
    write(OUT / 'environment-check.json', {'at': now(), 'preflight_sha256': sha(OUT / 'diagnostic_preflight.json'), 'status': 'PASS', 'models_verified': 319})


def simulate(pre, mode):
    folder = OUT / mode
    require(not any((folder / n).exists() for n in OUTPUTS), f'Existing attempt: {mode}')
    write(folder / 'attempt.json', {'at': now(), 'preflight_sha256': sha(OUT / 'diagnostic_preflight.json'), 'mode': mode})
    script = ENVIRONMENT + r'''
unset SRAM_CUDSS_DIAGNOSTIC SRAM_CUDSS_USE_GPU SRAM_CUDSS_RESIDUAL_ONLY SRAM_ALG SRAM_REFACTOR SRAM_IR SRAM_CUDSS_CAPTURE SRAM_EPS SRAM_THRESHOLD
if [[ $1 == gpu ]]; then
    export SRAM_CUDSS_DIAGNOSTIC="$plugin" SRAM_CUDSS_USE_GPU=1 SRAM_ALG=1 SRAM_REFACTOR=1 SRAM_CUDSS_RESIDUAL_ONLY=1 SRAM_IR=0 SRAM_THRESHOLD=0.01
fi
set +e
/usr/bin/time -f %e -o wall_s.txt timeout "$2" "$solver" -n -b bench.spice >ngspice.log 2>&1
rc=$?
echo "$rc" >exitcode.txt
exit "$rc"
'''
    rc = container(pre, mode, script)
    require(rc == 0 and (folder / 'exitcode.txt').read_text().strip() == '0', f'{mode} exit {rc}')


def audit_mode(folder, mode):
    require((folder / 'exitcode.txt').read_text().strip() == '0', 'Nonzero simulator exit')
    checks = (folder / 'model-check.log').read_text().splitlines()
    require(len(checks) == 319 and all(line.endswith(': OK') for line in checks), 'Model checks incomplete')
    log = (folder / 'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and not re.search(r'(?im)^\s*(?:Error:|Fatal:|.*analysis aborted|.*residual rejected)', log), 'Simulation incomplete')
    wall = float((folder / 'wall_s.txt').read_text())
    require(math.isfinite(wall) and wall > 0, 'Invalid wall time')
    result = {'wall_s': wall, 'hashes': {n: sha(folder / n) for n in OUTPUTS}}
    if mode == 'gpu':
        require('candidate epsilon=-1 threshold=0.01 IR=0' in log, 'GPU configuration not observed')
        rows = re.findall(r'SRAM_CUDSS residual accepted=(\d+) error=(\S+) worst=(\S+)', log)
        require(rows and all(int(i) == n and 0 <= float(err) <= float(worst) <= 1e-10 for n, (i, err, worst) in enumerate(rows, 1)), 'GPU residual rejected')
        result.update(solves=len(rows), max_backward_error=max(float(row[2]) for row in rows))
    return result


def compare(name):
    paths = [OUT / mode / name for mode in ('cpu', 'gpu')]
    headers = [p.open().readline().split() for p in paths]
    require(headers[0] == headers[1], 'Signal columns differ')
    cpu, gpu = [np.loadtxt(p, skiprows=1, ndmin=2) for p in paths]
    for data in (cpu, gpu):
        require(data.shape[1] == len(headers[0]) and np.isfinite(data).all() and np.all(np.diff(data[:, 0]) > 0) and abs(data[-1, 0] - STOP) < 1e-15, 'Incomplete waveform')
    if cpu.shape != gpu.shape or not np.array_equal(cpu[:, 0], gpu[:, 0]):
        return {'status': 'INCONCLUSIVE_NATIVE_GRID_DIFFERS', 'cpu_rows': len(cpu), 'gpu_rows': len(gpu)}
    atol = np.array([1e-12 if s.lower().startswith('i(') else 1e-8 for s in headers[0][1:]])
    scaled = float(np.max(np.abs(gpu[:, 1:] - cpu[:, 1:]) / (atol + 1e-4 * np.abs(cpu[:, 1:]))))
    return {'status': 'PASS' if scaled <= 1 else 'FAIL', 'max_scaled_error': scaled, 'rows': len(cpu)}


def run(pre):
    require(not RECEIPT.exists(), 'Comparison already sealed')
    require(read(OUT / 'environment-check.json')['preflight_sha256'] == sha(OUT / 'diagnostic_preflight.json'), 'Environment check missing or stale')
    with (BASE / '.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = {'at': now(), 'candidate': V7_PEX_SHA, 'preflight_sha256': sha(OUT / 'diagnostic_preflight.json'), 'gpu_official_weight': 0, 'qualification': 'DIAGNOSTIC_ONLY', 'signoff_achieved': False}
        try:
            for mode in ('cpu', 'gpu'):
                simulate(pre, mode)
                result[mode] = audit_mode(OUT / mode, mode)
            result['comparisons'] = {name: compare(name) for name in ('waveform.dat', 'currents.dat')}
            result['cpu_over_gpu'] = result['cpu']['wall_s'] / result['gpu']['wall_s']
            result['status'] = 'PASS_STARTUP_DIAGNOSTIC' if all(c['status'] == 'PASS' for c in result['comparisons'].values()) else 'INCONCLUSIVE_OR_FAILED_STARTUP_EQUIVALENCE'
        except (RuntimeError, OSError, ValueError) as error:
            result.update(status='FAILED_STARTUP_DIAGNOSTIC', error=str(error))
        write(RECEIPT, result)
        print(result['status'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'smoke', 'run'))
    args = parser.parse_args()
    pre = prepare()
    if args.action == 'smoke':
        smoke(pre)
    elif args.action == 'run':
        run(pre)
    print(OUT, sha(OUT / 'diagnostic_preflight.json'))

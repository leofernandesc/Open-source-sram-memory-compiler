#!/usr/bin/env python3
"""Versioned OMP8 full-deck benchmark using the completed revised SS pilot as reference."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'build/phase3/leonardo_v7_execution_20261208/build/phase3'
PILOT = BASE / 'compact_sweep_v7_ss_probe_revision_20261208'
GRID = BASE / 'compact_sweep_v7_ss_probe_grid_20261208'
ORIGINAL = BASE / 'compact_sweep_v7_20261208'
BENCH = BASE / 'compact_sweep_v7_omp8_benchmark_retry_20261209'
TARGET = BASE / 'compact_sweep_v7_omp8_grid_retry_20261209'
CASE = 'SS-50ps-10ff'
SOURCES = {
    PILOT: 'c061782c13bccee4caa41aa0e5ffd3875cb0362d83ca14fde236f8922292e493',
    GRID: '6cf009281de0cc9c3bd01f42647e1b9ab0735949e936c6b65147aa00ace473b0',
    ORIGINAL: '482be7850936b30d6be5386a5f9970b6ef763c7f2d557883a3ae95cf26e92911',
}


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def source_manifest(batch):
    require(sha(batch / 'manifest.json') == SOURCES[batch], f'Source manifest: {batch}')
    return read(batch / 'manifest.json')


def prepare(target, cases, qualification=None):
    require(not target.exists(), f'Existing batch: {target}')
    common = source_manifest(PILOT)
    manifest = dict(common, cases={})
    manifest['openmp'] = dict(threads=8, monitor_sha256=sha(Path(__file__)),
        source_manifests={batch.name: SOURCES[batch] for batch, _ in cases},
        benchmark_qualification_sha256=qualification)
    with tempfile.TemporaryDirectory(dir=BASE, prefix='.omp8_') as temp:
        stage = Path(temp) / target.name
        shutil.copytree(PILOT / 'source/integrated/reference', stage / 'source/integrated/reference')
        for batch, case in cases:
            data = source_manifest(batch)
            require(all(data[key] == common[key] for key in ('image', 'physical_pex_sha256', 'runtime', 'observers')), 'Runtime or PEX identity')
            entry = data['cases'][case]
            original = batch / case / entry['corner']
            if target == TARGET:
                require(not any((original / name).exists() for name in ('attempt.json','simulation.json','waveform.dat','ngspice.log')), f'Existing attempt: {case}')
            require(sha(original / 'preflight.json') == entry['preflight_sha256'], f'Preflight: {case}')
            pre = read(original / 'preflight.json')
            run = stage / case / entry['corner']
            run.mkdir(parents=True)
            for name, digest in pre['outputs'].items():
                require(sha(original / name) == digest, f'Source input: {name}')
                shutil.copyfile(original / name, run / name)
            deck = run / 'bench.spice'
            text = deck.read_text()
            require(text.splitlines().count('set num_threads=1') == 1, 'Unexpected thread card')
            deck.write_text(text.replace('set num_threads=1\n', 'set num_threads=8\n'))
            require(deck.read_text().replace('set num_threads=8\n','set num_threads=1\n') == text, 'Electrical deck changed')
            pre['outputs']['bench.spice'] = sha(deck)
            write(run / 'preflight.json', pre)
            manifest['cases'][case] = dict(entry, preflight_sha256=sha(run / 'preflight.json'))
        write(stage / 'manifest.json', manifest)
        stage.rename(target)
    print(sha(target / 'manifest.json'))


def monitor(run):
    sys.path.insert(0, '/work/tools/strongarm_uniform')
    import run_once
    config = read(run / 'config.json')
    pre = read(run / 'preflight.json')
    timeout = config['timeout_s']
    memory = int(config['memory_mb'] * 2**20)
    resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
    cpu = int(timeout) * 8 + 1
    resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
    resource.setrlimit(resource.RLIMIT_FSIZE, (512*2**20, 512*2**20))
    cores = sorted(os.sched_getaffinity(0))[:8]
    require(len(cores) == 8, 'Eight CPUs required')
    os.sched_setaffinity(0, set(cores))
    os.environ.update(OMP_NUM_THREADS='8', OPENBLAS_NUM_THREADS='1')
    inherited = run_once.phase
    def phase(log, progress):
        if progress is None:
            return inherited(log, progress)
        return 'EXPORT_OR_COMPLETION' if progress >= pre['stop_ns']-.01 or b'No. of Data Rows' in log else 'TRANSIENT'
    run_once.phase = phase
    run_once.simulate(run.resolve(), timeout, 1200)


def sealed(batch):
    run = batch / CASE / 'SS'
    receipt = read(run / 'receipt.json')
    simulation = read(run / 'simulation.json')
    require(simulation['status'] == 'COMPLETED' and simulation['returncode'] == 0 and simulation['model_files_verified'] == 319, 'Simulation incomplete')
    require(all(sha(run / name) == digest for name, digest in receipt['files'].items()), 'Receipt identity')
    require(all(sha(run / name) == simulation[key] for name, key in (('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'))), 'Waveform identity')
    return run, simulation


def qualify():
    output = BENCH / 'qualification.json'
    if not output.exists():
        baseline, one = sealed(PILOT)
        variant, eight = sealed(BENCH)
        pre_one, pre_eight = read(baseline/'preflight.json'), read(variant/'preflight.json')
        require({k:v for k,v in pre_one['outputs'].items() if k!='bench.spice'} == {k:v for k,v in pre_eight['outputs'].items() if k!='bench.spice'}, 'Input identity')
        require((variant/'bench.spice').read_text().replace('set num_threads=8\n','set num_threads=1\n') == (baseline/'bench.spice').read_text(), 'Deck identity')
        review_dir = ROOT / 'build/phase3/leonardo_review_20261208/compact_reaudit_20261208'
        reviews = [review_dir / f'{CASE}-probe-revision.json', review_dir / f'{CASE}-omp8-benchmark.json']
        first, second = map(read, reviews)
        fields = ('conditions','functional_checks','measurements','status','coverage','slews','waveform_samples')
        electrical = (one['waveform_sha256'] == eight['waveform_sha256'] and one['currents_sha256'] == eight['currents_sha256']
                      and all(first[key] == second[key] for key in fields) and first['status'] == 'OBSERVED')
        speedup = one['elapsed_s'] / eight['elapsed_s']
        result = dict(status='QUALIFIED_OMP8' if electrical and speedup >= 1.15 else 'KEEP_OMP1',
            controlled_electrical_equivalence=electrical, speedup=speedup, minimum_speedup=1.15,
            baseline_wall_s=one['elapsed_s'], benchmark_wall_s=eight['elapsed_s'],
            baseline_receipt_sha256=sha(baseline/'receipt.json'), benchmark_receipt_sha256=sha(variant/'receipt.json'),
            baseline_review_sha256=sha(reviews[0]), benchmark_review_sha256=sha(reviews[1]))
        write(output, result)
    result = read(output)
    if result['status'] == 'QUALIFIED_OMP8' and not TARGET.exists():
        cases = [(GRID, case) for case in source_manifest(GRID)['cases']]
        cases += [(ORIGINAL, case) for case, entry in source_manifest(ORIGINAL)['cases'].items() if entry['corner']=='FF']
        pending = []
        for batch, case in cases:
            entry = source_manifest(batch)['cases'][case]
            run = batch / case / entry['corner']
            if (run.parent / 'audit.zip').is_file():
                receipt = read(run / 'receipt.json')
                simulation = read(run / 'simulation.json')
                require(simulation['status'] == 'COMPLETED' and simulation['returncode'] == 0,
                        f'Existing incomplete OMP1 case: {case}')
                require(receipt['candidate'] == source_manifest(batch)['physical_pex_sha256'], f'Existing candidate: {case}')
                require(all(sha(run / name) == digest for name, digest in receipt['files'].items()), f'Existing receipt: {case}')
                continue
            pending.append((batch, case))
        require(pending, 'No remaining cases for OMP8 grid')
        prepare(TARGET, pending, sha(output))
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare','monitor','qualify'))
    parser.add_argument('run', type=Path, nargs='?')
    args = parser.parse_args()
    if args.action == 'monitor':
        monitor(args.run)
    elif args.action == 'prepare':
        prepare(BENCH, [(PILOT, CASE)])
    else:
        qualify()

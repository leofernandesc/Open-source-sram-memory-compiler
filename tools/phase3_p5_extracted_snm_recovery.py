#!/usr/bin/env python3
"""Audit an interrupted extracted-device SNM campaign and retry missing DC cases."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
from pathlib import Path
import subprocess

from phase3_p5_extracted_snm import extract, make_deck, run_case
from run_phase3_snm import (ROOT, sha256, pinned, model_config, read_vtc,
                            butterfly, statistics, reported_seed)


def audit_case(directory, case, manifest_path, cell):
    path = directory / 'result.json'
    if not path.exists():
        return None
    result = json.loads(path.read_text())
    if any(result.get(key) != value for key, value in case.items()):
        raise ValueError(f'Case identity mismatch: {path}')
    if result['manifest_sha256'] != sha256(manifest_path):
        raise ValueError(f'Case manifest mismatch: {path}')
    for name, digest in result['artifacts'].items():
        pinned(directory / name, digest)
    if (directory / 'bench.spice').read_text() != make_deck(
            cell, case['mode'], case['corner'], case['seed']):
        raise ValueError(f'Deck mismatch: {path}')
    if result['status'] == 'MEASURED':
        log = (directory / 'ngspice.log').read_text()
        if (result.get('returncode') != 0 or reported_seed(log) != case['seed'] or
                'ngspice-44.2 done' not in log):
            raise ValueError(f'Incomplete simulation: {path}')
        curves = read_vtc(directory / 'vtc.dat', 1.8, .001)
        measured = butterfly(*curves.T)
        if any(result[key] != value for key, value in measured.items()):
            raise ValueError(f'Remeasurement mismatch: {path}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--workers', type=int, default=2, choices=range(1, 5))
    args = parser.parse_args()
    source, output = args.source.resolve(), args.output.resolve()
    with (source / '.run.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        original_manifest = source / 'manifest.json'
        manifest = json.loads(original_manifest.read_text())
        pinned(source / 'source.py', manifest['source_sha256'])
        pinned(Path(__file__).with_name('phase3_p5_extracted_snm.py'), manifest['source_sha256'])
        pinned(Path(__file__).with_name('phase3_snm_measure.py'), manifest['measurement_sha256'])
        pinned(ROOT / 'sims/run_bitcell_snm_mismatch.py', manifest['deck_template_sha256'])
        pinned(source / 'extraction.json', manifest['extraction_sha256'])
        extraction = extract()
        if extraction != json.loads((source / 'extraction.json').read_text()):
            raise ValueError('Physical extraction changed')
        if model_config(manifest) != manifest['model_config']:
            raise ValueError('Model closure changed')
        if subprocess.run(['ngspice', '--version'], capture_output=True, text=True,
                          check=True).stdout != manifest['ngspice_version']:
            raise ValueError('Simulator version changed')
        cell = extraction['cells'][0]
        original = {}
        retry = []
        for case in manifest['cases']:
            key = (case['mode'], case['seed'])
            row = audit_case(source / key[0] / str(key[1]), case, original_manifest, cell)
            original[key] = row
            if row is None or row['status'] != 'MEASURED':
                retry.append(case)
        recovery = dict(manifest, cases=retry, original_manifest_sha256=sha256(original_manifest),
                        recovery_source_sha256=sha256(Path(__file__)))
        output.mkdir(parents=True, exist_ok=True)
        recovery_manifest = output / 'manifest.json'
        if recovery_manifest.exists():
            if json.loads(recovery_manifest.read_text()) != recovery:
                raise ValueError('Recovery identity changed')
        else:
            recovery_manifest.write_text(json.dumps(recovery, indent=2) + '\n')
        with (output / '.run.lock').open('a') as recovery_lock:
            fcntl.flock(recovery_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with ThreadPoolExecutor(max_workers=args.workers) as executor:
                list(executor.map(lambda case: run_case(output, cell, case), retry))
            recovered = {}
            for case in retry:
                key = (case['mode'], case['seed'])
                recovered[key] = audit_case(output / key[0] / str(key[1]), case,
                                            recovery_manifest, cell)
            summary = dict(status='PROVISIONAL', electrical_qualification='NOT_CHARACTERIZED',
                           original_manifest_sha256=sha256(original_manifest),
                           recovery_manifest_sha256=sha256(recovery_manifest),
                           limitation=manifest['limitation'], modes={})
            for mode in ('hold', 'read'):
                keys = [key for key in original if key[0] == mode]
                chosen = [recovered.get(key) or original[key] for key in keys]
                values = [r['snm_v'] for r in chosen if r and r['status'] == 'MEASURED']
                summary['modes'][mode] = dict(expected=len(keys), valid=len(values),
                    invalid=len(keys)-len(values), original_valid=sum(bool(original[key] and
                    original[key]['status']=='MEASURED') for key in keys),
                    recovery_attempts=sum(key in recovered for key in keys),
                    statistics=statistics(values) if values else None)
            (output / 'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
            print(json.dumps(summary, indent=2), flush=True)
    return int(any(row['valid'] < 200 for row in summary['modes'].values()))


if __name__ == '__main__':
    raise SystemExit(main())

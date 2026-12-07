#!/usr/bin/env python3
"""Prepare and verify a separate, electrically unqualified write-fixture revision."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import tempfile

import phase3_p5_write_addr_precharge_v2 as precharge

ROOT = Path(__file__).resolve().parents[1]
SOURCE_MANIFEST_SHA = '4a9c942546b4713bcc22e51e7b389c67c2221bd750f3b5ba8281d1c90b9a93aa'
DEFAULT_OUTPUT = ROOT / 'build/phase3/p5_write_fixture_revision_20261207'
MODEL_SHA = '3145e3762bf282bb0428afb9f28ef1710bb40c11447442d93b206c43369249b6'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def candidate(exchange):
    source = (exchange / 'manifest.json').read_bytes()
    require(digest(source) == SOURCE_MANIFEST_SHA, 'Original manifest differs')
    sealed = json.loads(source)
    require(len(sealed['cases']) == 384 and len(sealed['files']) == 2328, 'Original campaign coverage differs')
    for name, expected in sealed['runner_files'].items():
        require(digest((ROOT / name).read_bytes()) == expected, f'Frozen runner differs: {name}')
    blobs = {}
    verified = set()
    cases = []
    revision = dict(qualification='PREPARED_CANDIDATE', electrical_qualification='NOT_CHARACTERIZED',
                    signoff_achieved=False, source_manifest_sha256=SOURCE_MANIFEST_SHA,
                    generator_sha256=digest(Path(__file__).read_bytes()),
                    precharge_generator_sha256=digest(Path(precharge.__file__).read_bytes()),
                    precharge_word=precharge.PRECHARGE_WORD,
                    window_ns=[precharge.START, precharge.SETTLED_REQUEST, precharge.WEAK_OPEN,
                               precharge.RESTORE_START, precharge.RESTORE_END])

    def read_blob(expected):
        data = (exchange / 'inputs' / expected).read_bytes()
        if expected not in verified:
            require(digest(data) == expected, f'Sealed input differs: {expected}')
            verified.add(expected)
        return data

    for case in sealed['cases']:
        if case['campaign'] not in ('addr', 'control'):
            continue
        source_path = case['path']
        original_preflight = sealed['files'][source_path + '/preflight.json']
        original = json.loads(read_blob(original_preflight))
        if original.get('operation', 'write') != 'write':
            continue
        inputs = original['input_hashes']
        require(original['qualification'] == 'PROVISIONAL' and original['model_check'] ==
                {'sha256_matches': 319, 'manifest_sha256': MODEL_SHA}, 'Source conditions differ')
        for name, expected in inputs.items():
            require(sealed['files'][source_path + '/' + name] == expected, 'Input mapping differs')
            if expected not in verified:
                read_blob(expected)
        before = read_blob(inputs['bench.spice']).decode()
        after = precharge.change_deck(before)
        original_lines, revised_lines = before.splitlines(), after.splitlines()
        require(len(original_lines) == len(revised_lines), 'Deck line count changed')
        changed = [(a.split()[0], b.split()[0]) for a, b in zip(original_lines, revised_lines) if a != b]
        require(len(changed) == 8 and set(changed) == {(f'V_WPAY{i}', f'V_WPAY{i}') for i in range(8)},
                f'Unexpected deck changes: {source_path}')
        bench = after.encode()
        bench_sha = digest(bench)
        revised = {**original, 'input_hashes': {**inputs, 'bench.spice': bench_sha},
                   'revision': {**revision, 'source_case': case, 'source_preflight_sha256': original_preflight,
                                'source_bench_sha256': inputs['bench.spice']}}
        preflight = encode(revised)
        preflight_sha = digest(preflight)
        blobs[bench_sha] = bench
        blobs[preflight_sha] = preflight
        cases.append(dict(source_case=case, source_preflight_sha256=original_preflight,
                          revised_preflight_sha256=preflight_sha, revised_bench_sha256=bench_sha,
                          unchanged_inputs={name: sha for name, sha in inputs.items() if name != 'bench.spice'},
                          changed_sources=[f'V_WPAY{i}' for i in range(8)]))
    require(len(cases) == 120 and sum(c['source_case']['campaign'] == 'addr' for c in cases) == 48,
            'Revised write coverage differs')
    manifest = {**revision, 'version': 1, 'cases': cases,
                'source_image': sealed['image'], 'source_simulator_sha256': sealed['simulator_sha256'],
                'source_runner_files': sealed['runner_files'], 'electrical_validation': 'PENDING',
                'execution_authorized': False, 'read_control_cases_excluded': 72, 'data_cases_excluded': 192}
    return encode(manifest), blobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'check'))
    parser.add_argument('exchange', type=Path)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    output = args.output.resolve()
    require(output.is_relative_to(ROOT / 'build/phase3'), 'Output must be inside Phase 3 build')
    manifest, blobs = candidate(args.exchange.resolve())
    if args.action == 'prepare':
        require(not output.exists(), f'Existing revision: {output}')
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as temp:
            stage = Path(temp) / 'revision'
            (stage / 'inputs').mkdir(parents=True)
            for sha, data in blobs.items():
                (stage / 'inputs' / sha).write_bytes(data)
            (stage / 'manifest.json').write_bytes(manifest)
            stage.rename(output)
    require((output / 'manifest.json').read_bytes() == manifest, 'Candidate manifest differs')
    require({p.name for p in (output / 'inputs').iterdir()} == set(blobs), 'Candidate blob set differs')
    for sha, data in blobs.items():
        require((output / 'inputs' / sha).read_bytes() == data, f'Candidate blob differs: {sha}')
    print(f'PREPARED_CANDIDATE 120 cases (48 ADDR, 72 write control); {len(blobs)} blobs; manifest SHA256 {digest(manifest)}')


if __name__ == '__main__':
    main()

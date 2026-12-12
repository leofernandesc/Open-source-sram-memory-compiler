#!/usr/bin/env python3
"""Prepare a sealed compact-sweep SS pilot with extended low-word probe windows."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
V7 = ROOT / 'build/phase3/leonardo_v7_execution_20261208/build/phase3'
SOURCE = V7 / 'compact_sweep_v7_ss_nominal_recovery_20261208'
TARGET = V7 / 'compact_sweep_v7_ss_probe_revision_20261208'
CASE = 'SS-50ps-10ff'
SOURCE_SHA = '1cebc0a1d78934a007099138cef0906c18cb9c02ed0d4e9b46f6a3b9c16f13c3'
PEX = 'ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9'
REPLAY = ROOT / 'build/phase3/leonardo_review_20261208/compact_reaudit_20261208/SS-followup-replay.json'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    assert not TARGET.exists(), TARGET
    assert sha(SOURCE / 'manifest.json') == SOURCE_SHA
    replay = load(REPLAY)
    assert replay['status'] == 'PASS_DIAGNOSTIC' and replay['physical_pex_sha256'] == PEX
    assert len(replay['gates']) == 3 and all(g['pass_'] for g in replay['gates'])
    assert sum(m['metric'] == 'tDATA_ENABLE' and m['status'] == 'PASS' for m in replay['measurements']) == 24
    manifest = load(SOURCE / 'manifest.json')
    assert manifest['physical_pex_sha256'] == PEX
    original = SOURCE / CASE / 'SS'
    pre = load(original / 'preflight.json')
    assert sha(original / 'preflight.json') == manifest['cases'][CASE]['preflight_sha256']
    assert all(sha(original / name) == digest for name, digest in pre['outputs'].items())
    with tempfile.TemporaryDirectory(dir=V7, prefix='.probe_revision_') as temp:
        stage = Path(temp) / TARGET.name
        run = stage / CASE / 'SS'
        run.mkdir(parents=True)
        shutil.copytree(SOURCE / 'source/integrated/reference', stage / 'source/integrated/reference')
        for name in pre['outputs']:
            shutil.copyfile(original / name, run / name)
        plan = load(run / 'schedule.json')
        text = (run / 'bench.spice').read_text()
        pattern = r'(?m)^V_HOST_WEAK_EN[^\n]*(?:\n\+[^\n]*)*'
        blocks = list(re.finditer(pattern, text))
        assert len(blocks) == 1
        block = blocks[0].group()
        changed = []
        for cycle in plan['cycles']:
            if cycle['kind'] != 'output' or cycle['expected'] != 0:
                continue
            old = cycle['probe_off_ns']
            new = cycle['rise_ns'] + 9.7
            assert abs(old - cycle['rise_ns'] - 8.5) < 1e-9
            assert new + .05 < cycle['fall_ns']
            for offset in (0, .05):
                block, count = re.subn(r'(?<!\S)' + re.escape(f'{old+offset:.5f}n') + r'(?=\s)', f'{new+offset:.5f}n', block)
                assert count == 1
            cycle['probe_off_ns'] = new
            changed.append(cycle['cycle'])
        assert changed == [15, 16, 17]
        (run / 'bench.spice').write_text(text[:blocks[0].start()] + block + text[blocks[0].end():])
        save(run / 'schedule.json', plan)
        pre['outputs'] = {name: sha(run / name) for name in pre['outputs']}
        save(run / 'preflight.json', pre)
        manifest['cases'][CASE]['preflight_sha256'] = sha(run / 'preflight.json')
        manifest['probe_revision'] = dict(source_manifest_sha256=SOURCE_SHA,
            source_preflight_sha256=sha(original / 'preflight.json'), source_replay_sha256=sha(REPLAY),
            preparation_sha256=sha(Path(__file__)), changed_cycles=changed,
            previous_off_offset_ns=8.5, revised_off_offset_ns=9.7,
            scope='SS nominal pilot; unchanged PEX, model hashes, operation sequence and metric thresholds')
        save(stage / 'manifest.json', manifest)
        stage.rename(TARGET)
    print(sha(TARGET / 'manifest.json'))


if __name__ == '__main__':
    main()

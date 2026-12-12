#!/usr/bin/env python3
"""Prepare a separate SS grid with the exact pilot probe revision; execution is gated."""
from pathlib import Path
import re
import shutil
import tempfile
import phase3_4x8_v7_probe_revision as pilot

SOURCE = pilot.V7 / 'compact_sweep_v7_20261208'
TARGET = pilot.V7 / 'compact_sweep_v7_ss_probe_grid_20261208'
SOURCE_SHA = '482be7850936b30d6be5386a5f9970b6ef763c7f2d557883a3ae95cf26e92911'
PILOT_SHA = 'c061782c13bccee4caa41aa0e5ffd3875cb0362d83ca14fde236f8922292e493'


def main():
    assert not TARGET.exists(), TARGET
    assert pilot.sha(SOURCE / 'manifest.json') == SOURCE_SHA
    assert pilot.sha(pilot.TARGET / 'manifest.json') == PILOT_SHA
    source = pilot.load(SOURCE / 'manifest.json')
    assert source['physical_pex_sha256'] == pilot.PEX
    manifest = dict(source, cases={})
    manifest['probe_revision'] = dict(source_manifest_sha256=SOURCE_SHA,
        prerequisite_pilot_manifest_sha256=PILOT_SHA,
        preparation_sha256=pilot.sha(Path(__file__)), changed_cycles=[15, 16, 17],
        previous_off_offset_ns=8.5, revised_off_offset_ns=9.7,
        scope='SS grid; execution gated by the full revised SS nominal pilot; original evidence preserved')
    with tempfile.TemporaryDirectory(dir=pilot.V7, prefix='.probe_grid_') as temp:
        stage = Path(temp) / TARGET.name
        shutil.copytree(SOURCE / 'source/integrated/reference', stage / 'source/integrated/reference')
        for case, entry in source['cases'].items():
            if entry['corner'] != 'SS':
                continue
            original = SOURCE / case / 'SS'
            pre = pilot.load(original / 'preflight.json')
            assert pilot.sha(original / 'preflight.json') == entry['preflight_sha256']
            assert all(pilot.sha(original / name) == digest for name, digest in pre['outputs'].items())
            run = stage / case / 'SS'
            run.mkdir(parents=True)
            for name in pre['outputs']:
                shutil.copyfile(original / name, run / name)
            plan = pilot.load(run / 'schedule.json')
            text = (run / 'bench.spice').read_text()
            blocks = list(re.finditer(r'(?m)^V_HOST_WEAK_EN[^\n]*(?:\n\+[^\n]*)*', text))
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
            pilot.save(run / 'schedule.json', plan)
            pre['outputs'] = {name: pilot.sha(run / name) for name in pre['outputs']}
            pilot.save(run / 'preflight.json', pre)
            manifest['cases'][case] = dict(entry, preflight_sha256=pilot.sha(run / 'preflight.json'))
        assert len(manifest['cases']) == 8
        pilot.save(stage / 'manifest.json', manifest)
        stage.rename(TARGET)
    print(pilot.sha(TARGET / 'manifest.json'))


if __name__ == '__main__':
    main()

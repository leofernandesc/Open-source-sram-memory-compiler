"""Seal the historical 370 ns fixture for the uniform macro_r05."""
from collections import Counter
import importlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'build/phase3/strongarm_uniform_integrated_20261202'
PHYSICAL = ROOT / 'build/phase3/strongarm_uniform_physical_20261202'
C250 = ROOT / 'build/phase3/strongarm_uniform_physical_ss_20261202/SS'
HIST = Path('build/phase3/integrated_ss_20261119_preflight')
CLOSURE = Path('build/phase3/strongarm_functional_closure_20261122')
CAPTURE = Path('build/phase3/strongarm_physical_sclk_campaign_20261121/A_capture')
BRANCH = 'feature/phase3-infra-leonardo'
sys.path.insert(0, str(ROOT / 'tools/strongarm_physical_c250'))
from prepare_c250 import CORNERS, IDENTITY, PINNED, SELECTOR, reverify
from prepare_ss import compare_rc_cards, imports
from build_variant import node, signals, load, save, sha

IMAGE = 'isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8'
IDLE_SOURCES = {'V_CSb', 'V_OEb', 'V_WEb', 'V_ADDR0', 'V_ADDR1'}
HISTORICAL_HASHES = {
    'bench.spice': '479badbdbd89213c6a3dfd50c0c930afedea280bc20702966727bf54775609e6',
    'probes.json': '7a9fd7f6e61a553e4e8e1e160930d6317e34b749a68defbb92ab329e35675612',
    'fixture.json': 'f92bfbadd3c7af8ef4309884613258608657b00f5fa9a8ce371f0c4d4c00533d',
    'model_hashes.json': '3145e3762bf282bb0428afb9f28ef1710bb40c11447442d93b206c43369249b6',
}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def shifted_idle(deck, fixture):
    records = fixture['cycles']
    assert [record['cycle'] for record in records] == list(range(18))
    assert Counter(r['operation'] for r in records) == {'read': 9, 'write': 6, 'idle': 3}
    assert records[12]['operation'] == 'idle' and records[12]['control_start_ns'] == 247
    records[12]['control_start_ns'] = 247.5
    moved = set()
    lines = []
    for line in deck.splitlines():
        if line.split() and line.split()[0] in IDLE_SOURCES:
            assert line.count(' 247n ') == line.count(' 247.05n ') == 1
            moved.add(line.split()[0])
            line = line.replace(' 247n ', ' 247.5n ').replace(' 247.05n ', ' 247.55n ')
        lines.append(line)
    assert moved == IDLE_SOURCES
    return '\n'.join(lines) + '\n'


def historical_modules(ref):
    sys.path[:0] = [str(ref / p) for p in (CLOSURE, Path('tools'), CAPTURE)]
    os.chdir(ref)
    importlib.import_module('run_phase2_startup_review')  # Imported inside protocol_checks.
    return importlib.import_module('integrated_review'), importlib.import_module('integrated_deck')


def freeze_observers(ref, destination):
    """Copy only the imported historical Python source, at its original relative path."""
    found = set()
    for module in tuple(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            original = Path(filename).resolve()
            if original.suffix == '.py' and original.is_relative_to(ref):
                found.add(original.relative_to(ref))
    for name in sorted(found):
        dest = destination / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ref / name, dest)
    return {str(name): sha(destination/name) for name in sorted(found)}


def prepare(ref, out):
    assert git('branch', '--show-current') == BRANCH
    ss = reverify(PHYSICAL, C250)
    qualification = ROOT / 'build/phase3/strongarm_uniform_physical_ff_20261202_tentativa2/consolidated.json'
    consolidated = load(qualification)
    assert consolidated['identity'] == PINNED
    assert consolidated['verdict'] == 'PHYSICAL_UNIFORM_C250_PASS_TT_SS_FF'
    archive = ref / HIST
    for name, checksum in HISTORICAL_HASHES.items():
        assert sha(archive/name) == checksum, name
    prep = load(archive/'preparation.json')
    assert prep['guard_ns'] == 1.5 and prep['current_limit_a'] == 50e-6
    assert sha(C250/'model_hashes.json') == HISTORICAL_HASHES['model_hashes.json']
    assert len(load(C250/'model_hashes.json')) == 319
    archive_manifest = load(ref/CLOSURE/'artifact_manifest.json')
    sealed_observers = archive_manifest['files'] | archive_manifest['historical_references']
    for name in ('tools/analyze_phase3_integrated_ss.py', 'tools/review_phase3_bus_ss.py',
                 str(CLOSURE/'integrated_review.py')):
        assert sha(ref/name) == sealed_observers[name], name
    _, old_deck = historical_modules(ref)
    pex = PHYSICAL / 'pex_verified'
    physical_map, *_ = imports(ref)
    raw = (pex/'extracted_rc.spice').read_text()
    ext = (pex/'phase3_rc_flat.ext').read_text()
    promap = physical_map(raw, ext)
    body = compare_rc_cards(raw, promap)
    assert promap.binding == (C250/'binding.spice').read_text()
    assert '.sense_amp_' not in ext
    mapping = load(C250/'map.json')['probes']
    archived_map = load(pex/'physical_probes.json')['probes']
    assert mapping['columns'] == archived_map['columns']
    topology = load(C250/'topology.json')['columns']
    cores = [name.lower() for lane in topology.values() for name in lane['roles'].values()]
    assert len(set(cores)) == len(cores) == 88 and set(cores) <= body.keys()
    assert set(mapping['columns']) == {str(i) for i in range(8)}

    aliases = load(archive/'probes.json')
    from phase3_rc_read_path import ARRAY, LOCAL_CLOCKS, OUTPUT_ENABLES
    for bit, col in mapping['columns'].items():
        voltages = col['voltages']
        aliases.update({
            f'{ARRAY}.write_driver_{bit}.BL': node(voltages['bl']),
            f'{ARRAY}.write_driver_{bit}.BLB': node(voltages['blb']),
            f'{ARRAY}.sense_amp_{bit}.SA_OUTB': node(voltages['core_sab']),
            f'SCLK_SENSE_{bit}': node(voltages['sclk']),
        })
    original = load(archive/'probes.json')
    assert aliases.keys() == original.keys()
    remapped = {label: value if value.startswith('pnode') else promap.known(value)
                for label, value in aliases.items()}
    for bit, lane in load(C250/'topology.json')['columns'].items():
        i = int(bit)
        expected = {LOCAL_CLOCKS[i]: 'clk', f'_{75+i}_.D': 'd',
                    '_75_.Q' if i == 0 else f'_{87+i}_.A': 'q'}
        for label, role in expected.items():
            assert remapped[label] == node(lane['capture'][role]), (bit, role)
        assert promap.graph.group(remapped[f'_{43-i}_.A1']) == promap.graph.group(
            node(mapping['columns'][bit]['voltages']['mux_sa']))
    assert len({remapped[key] for key in OUTPUT_ENABLES}) == 8

    vectors = set(signals(mapping))
    currents = sorted(v for v in vectors if v.startswith('@'))
    nodes = sorted(set(remapped.values()) | {node(v) for v in vectors if not v.startswith('@')})
    assert all(promap.graph.group(n) for n in nodes)
    assert len(currents) >= 8 * 8
    fixture = load(archive/'fixture.json')
    old_text = (archive/'bench.spice').read_text()
    revised = shifted_idle(old_text, fixture)
    assert len([l for l in revised.splitlines() if l.startswith('.include ')]) == 2
    assert '.temp 27' in revised.splitlines() and 'VDD_SRC VDD 0 PWL(0 0 1n 1.8)' in revised
    assert all(f'C_PHASE3_LOAD{i} DATA{i} 0 10f' in revised.splitlines() for i in range(8))

    out.mkdir(parents=True)
    reference = out/'reference'
    observer_hashes = freeze_observers(ref, reference)
    for name in ('bench.spice', 'fixture.json', 'probes.json', 'preparation.json'):
        shutil.copyfile(archive/name, reference/name)
    analysis_fixture = reference / HIST / 'fixture.json'
    analysis_fixture.parent.mkdir(parents=True)
    save(analysis_fixture, fixture)
    shutil.copyfile(ref/CLOSURE/'CRITERIOS.md', reference/'CRITERIOS_HISTORICOS.md')
    common = dict(gate='READY', stop_ns=370, guard_ns=1.5, active_strongarm=8, native_sense=0,
                  pinned=PINNED, conditions=prep['conditions'], c12_idle_request_ns=247.5,
                  physical_c250_ss_preflight_sha256=sha(C250/'preflight.json'),
                  c250_binding_sha256=ss['outputs']['binding.spice'],
                  historical=HISTORICAL_HASHES)
    cases = {}
    for corner in CORNERS:
        target = out/corner
        target.mkdir()
        text = old_deck.instrument(revised, nodes, currents, corner)
        assert SELECTOR.findall(text) == [corner.lower()]
        assert old_deck.electrical_lines(SELECTOR.sub('', text)) == old_deck.electrical_lines(SELECTOR.sub('', revised))
        (target/'bench.spice').write_text(text)
        for name in ('binding.spice', 'fabric.spice', 'model_hashes.json'):
            shutil.copyfile(C250/name, target/name)
        shutil.copyfile(analysis_fixture, target/'fixture.json')
        save(target/'probes.json', remapped)
        save(target/'internals.json', dict(probes=mapping, voltage_nodes=nodes))
        save(target/'preflight.json', common | dict(corner=corner.lower(),
             conditions=prep['conditions'] | {'corner': corner.lower()},
             outputs={p.name: sha(p) for p in sorted(target.iterdir())}))
        cases[corner] = sha(target/'preflight.json')
    from difflib import unified_diff
    electrical_diff = '\n'.join(unified_diff(old_deck.electrical_lines(old_text),
        old_deck.electrical_lines(revised), fromfile='historical', tofile='c12_247p5', lineterm=''))
    (out/'stimuli.diff').write_text(electrical_diff + '\n')
    save(out/'manifest.json', dict(status='OFFLINE_READY', branch=BRANCH, head=git('rev-parse','HEAD'),
         physical=PINNED, c250_consolidated_sha256=sha(qualification), source_reference=str(ref),
         eda_image=IMAGE, coverage=dict(reads=9,writes=6,read_paths=72,cycles=18,idle=3),
         case_preflights=cases, historical_python=observer_hashes,
         reference_inputs={str(p.relative_to(reference)): sha(p) for p in (*reference.iterdir(), analysis_fixture)
                           if p.is_file()},
         campaign_sources={str(p.relative_to(ROOT)): sha(p) for p in (
             HERE/'prepare_integrated.py', HERE/'campaign.py', HERE/'integrated_analyzer.py',
             HERE/'integrated_runner.py', HERE/'test_preflight.py',
             ROOT/'tools/strongarm_uniform/run_once.py', ROOT/'tools/strongarm_uniform/build_variant.py')}))
    print(f'{out}: {len(nodes)} local voltages and {len(currents)} MOS currents; {len(observer_hashes)} frozen modules')


def verify(out):
    manifest = load(out/'manifest.json')
    assert git('branch','--show-current') == BRANCH == manifest['branch']
    assert git('rev-parse','HEAD') == manifest['head']
    assert {k:sha(PHYSICAL/v) for k,v in IDENTITY.items()} == PINNED == manifest['physical']
    assert manifest['eda_image'] == IMAGE
    for base, hashes in ((out/'reference', manifest['historical_python']),
                         (out/'reference', manifest['reference_inputs']),
                         (ROOT, manifest['campaign_sources'])):
        for name, checksum in hashes.items():
            assert sha(base/name) == checksum, name
    normalized = set()
    for corner in CORNERS:
        run = out/corner
        assert sha(run/'preflight.json') == manifest['case_preflights'][corner]
        p = load(run/'preflight.json')
        assert p['gate'] == 'READY' and p['corner'] == corner.lower() and p['pinned'] == PINNED
        for name, checksum in p['outputs'].items():
            assert sha(run/name) == checksum, (corner,name)
        assert sha(run/'binding.spice') == p['c250_binding_sha256']
        deck = (run/'bench.spice').read_text()
        assert SELECTOR.findall(deck) == [corner.lower()]
        normalized.add(SELECTOR.sub('', deck))
    assert len(normalized) == 1


if __name__ == '__main__':
    if sys.argv[1:] == ['verify']:
        verify(OUT)
        print('TT/SS/FF: offline preflights verified')
    else:
        assert len(sys.argv) == 2, 'Specify the historical checkout as a read-only source'
        prepare(Path(sys.argv[1]).resolve(), OUT)

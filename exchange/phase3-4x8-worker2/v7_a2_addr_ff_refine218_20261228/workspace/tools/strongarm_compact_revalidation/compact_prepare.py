"""Prepare both historical fixtures for the signed candidate_480_v7 PEX."""
import copy
from collections import Counter
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
for name in ('strongarm_integrated', 'strongarm_physical_c250'):
    sys.path.insert(0, str(ROOT/'tools'/name))

import prepare_integrated as integrated
from prepare_c250 import SELECTOR, normalized_fixture
from prepare_ss import Circuit, cards, check_receipt, imports, load, node, save, sha, signals, strongarm, v
from analyze_variant import LEGACY

PHASE = ROOT/'build/phase3'
REF = ROOT.parent/'Open-source-sram-memory-compiler'
OUT = PHASE/'strongarm_compact_revalidation_20261203'
AREA = PHASE/'strongarm_area_l1_20261203'
GEO = AREA/'candidate_480_v7'
PEX = AREA/'pex_480_v7/verified'
DIGEST = 'ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9'
COUNTS = {'x': 1845, 'r': 13329, 'c': 12314}
ORDER = ('SS', 'TT', 'FF')
BASE_C250 = PHASE/'strongarm_uniform_physical_ff_20261202_tentativa2'
STAGES = ('c250', 'integrated')


def baseline(stage, corner):
    if stage == 'integrated':
        return integrated.OUT/corner
    return BASE_C250/('SS_replay/SS' if corner == 'SS' else corner)


def receipt_check():
    dist = check_receipt(PEX, 'manifest.json')
    geometry = load(GEO/'results.json')
    assert geometry['outline_um'] == [480, 270] and geometry['status'] == 'PASS_GEOMETRY_LVS'
    assert dist['status'] == 'PASS_RC_STRUCTURE_DC_LVS'
    assert dist['gds_sha256'] == sha(GEO/'sram_4x8.gds')
    assert dist['lef_sha256'] == sha(GEO/'sram_4x8.lef')
    assert dist['geometry_receipt_sha256'] == sha(GEO/'results.json')
    assert sha(PEX/'extracted_rc.spice') == DIGEST
    return dict(gds=dist['gds_sha256'], lef=dist['lef_sha256'], pex=DIGEST)


def prepare():
    assert integrated.git('branch', '--show-current') == integrated.BRANCH
    integrated.verify(integrated.OUT)
    identity = receipt_check()
    physical_map, *_ = imports(REF)
    from phase3_rc_extraction import logical_cards
    from prepare_triple import WL
    from compare_ff import D_PINS, Q_PINS, CAPTURE_PINS
    from phase3_rc_read_path import ARRAY, LOCAL_CLOCKS, OUTPUT_ENABLES

    raw = (PEX/'extracted_rc.spice').read_text()
    pm = physical_map(raw, (PEX/'phase3_rc_flat.ext').read_text())
    unbound = cards('\n'.join(logical_cards(raw)))
    bound = cards('\n'.join(logical_cards(pm.binding)))
    assert Counter(key[0] for key in bound) == COUNTS and bound.keys() == unbound.keys()
    assert pm.binding.splitlines()[0] == (baseline('c250','SS')/'binding.spice').read_text().splitlines()[0]
    for key, args in unbound.items():
        n = 4 if key.startswith('x') else 2
        assert bound[key] == [*(pm.rename(x) for x in args[:n]), *args[n:]], key
    sealed = load(PEX/'physical_probes.json')
    probes, aliases = copy.deepcopy((sealed['probes'], sealed['aliases']))
    from prepare_ss import compare_clock_points, instrument
    clock = compare_clock_points(pm, PEX, REF)
    assert pm.graph.group(node(clock['physical_trunk'])) == pm.graph.group(node(probes['control']['trunk']))
    probes['control'].update(trunk=clock['physical_trunk'], driver_terminal=clock['driver_terminal'])
    aliases[v('rc8562')] = clock['physical_trunk']
    electrical = Circuit(bound)
    topology = {}
    for bit, column in probes['columns'].items():
        pins = column['voltages']
        roles = strongarm(electrical, [node(pins[key]) for key in
                         ('bl','blb','clk_tail','vdd','vss','core_sa','core_sab')])
        i = int(bit)
        topology[bit] = dict(roles=roles, voltages=pins, capture={
            key: aliases[v(labels[i])] for key, labels in [('d',D_PINS),('q',Q_PINS),('clk',CAPTURE_PINS)]})
    assert len({x for col in topology.values() for x in col['roles'].values()}) == 88
    valid_nodes = {pm.rename(x) for x in pm.names}
    valid_currents = {f'@m.xdut.{dev}.m{card[4]}[id]' for dev,card in electrical.mos.items()}
    assert all(s in valid_currents if s.startswith('@') else node(s) in valid_nodes
               for s in set(signals(probes)) | set(aliases.values()))

    wl_alias = [f'{ARRAY}.wl_driver_{i}.WL' for i in range(3)] + [f'{ARRAY}.bitcell_6t_24.WL']
    original = load(integrated.OUT/'reference/probes.json')
    remap = {}
    for bit, col in probes['columns'].items():
        volt = col['voltages']
        for label, key in [(f'{ARRAY}.write_driver_{bit}.BL','bl'),
                           (f'{ARRAY}.write_driver_{bit}.BLB','blb'),
                           (f'{ARRAY}.sense_amp_{bit}.SA_OUTB','core_sab'),
                           (f'SCLK_SENSE_{bit}','sclk')]:
            assert label in original
            remap[label] = node(volt[key])
    for label, code in original.items():
        if label not in remap:
            remap[label] = node(aliases[v(code)]) if v(code) in aliases else pm.known(code)
    for bit, lane in topology.items():
        i = int(bit)
        for label, role in ((LOCAL_CLOCKS[i], 'clk'), (f'_{75+i}_.D','d'),
                            ('_75_.Q' if i == 0 else f'_{87+i}_.A','q')):
            assert remap[label] == node(lane['capture'][role]), (bit, role)
    assert len({remap[key] for key in OUTPUT_ENABLES}) == 8
    # These are the historical matrix-side WL witnesses; add the physical
    # input-gate taps on the same qualified ROW nets for local propagation.
    diagnostics = {f'wl{i}': aliases[v(code)] for i, code in enumerate(WL)}
    for i, label in enumerate(wl_alias):
        assert electrical.group(remap[label]) == electrical.group(node(diagnostics[f'wl{i}']))
        raw_label = f'macro_core.qualify_row\\[{i}\\].qualify.X.t3'
        gate = pm.rename(raw_label)
        assert any(card[1] == gate for card in electrical.mos.values()), raw_label
        diagnostics[f'wl_in{i}'] = v(gate)

    _, deck_tools = integrated.historical_modules(REF)
    mapping = dict(probes=probes, analysis_aliases=aliases, physical_pex_sha256=DIGEST,
                   gds_sha256=identity['gds'], scope='candidate_480_v7')
    OUT.mkdir()
    shutil.copytree(integrated.OUT/'reference', OUT/'integrated/reference')
    shutil.copyfile(PEX/'comparison.json', OUT/'extracted_comparison.json')
    baseline_integrated_manifest = load(integrated.OUT/'manifest.json')
    files = {'extracted_comparison.json': sha(OUT/'extracted_comparison.json')}
    for section in ('historical_python','reference_inputs'):
        for name, digest in baseline_integrated_manifest[section].items():
            files[f'integrated/reference/{name}'] = digest
    comparisons = {}
    for stage in STAGES:
        for corner in ORDER:
            source = baseline(stage, corner)
            historical = load(source/'preflight.json')
            assert historical['pinned']==integrated.PINNED
            if stage=='c250':
                assert load(source/'qualification.json')['verdict']==f'PHYSICAL_UNIFORM_C250_PASS_{corner}'
            assert all(sha(source/name)==digest for name,digest in historical['outputs'].items())
            target = OUT/stage/corner
            target.mkdir(parents=True)
            text = (source/'bench.spice').read_text()
            assert SELECTOR.findall(text) == [corner.lower()]
            for name in ('fabric.spice','model_hashes.json'):
                shutil.copyfile(source/name, target/name)
            (target/'binding.spice').write_text(pm.binding)
            if stage == 'c250':
                new = instrument(text, mapping | {'analysis_aliases': aliases | diagnostics})
                assert normalized_fixture(new) == normalized_fixture(text)
                save(target/'map.json', mapping)
                save(target/'topology.json', dict(columns=topology, clock=clock))
            else:
                vectors = set(signals(probes))
                currents = sorted(x for x in vectors if x.startswith('@'))
                nodes = sorted(set(remap.values()) | {node(x) for x in vectors if not x.startswith('@')}
                               | {node(x) for x in diagnostics.values()})
                assert set(nodes) <= valid_nodes
                ss = SELECTOR.sub(lambda m: m[0][:-2]+'ss', text)
                ss = '\n'.join(l for l in ss.splitlines() if not l.startswith('wrdata currents.dat '))+'\n'
                new = deck_tools.instrument(ss, nodes, currents, corner)
                assert deck_tools.electrical_lines(new) == deck_tools.electrical_lines(text)
                shutil.copyfile(source/'fixture.json', target/'fixture.json')
                save(target/'probes.json', remap)
                save(target/'internals.json', dict(probes=probes, voltage_nodes=nodes))
            (target/'bench.spice').write_text(new)
            stage_diagnostics = diagnostics.copy()
            if stage == 'integrated':
                stage_diagnostics.update({f'wl{i}':v(remap[label]) for i,label in enumerate(wl_alias)})
            save(target/'diagnostics.json', stage_diagnostics)
            preflight = historical | dict(pinned=identity, physical_pex_sha256=DIGEST,
                         baseline_preflight_sha256=sha(source/'preflight.json'),
                         outputs={p.name: sha(p) for p in target.iterdir()})
            preflight.pop('input_hashes', None)
            preflight.pop('preparer_sha256', None)
            preflight['binding_sha256'] = sha(target/'binding.spice')
            if stage == 'integrated':
                preflight.update(c250_binding_sha256=sha(target/'binding.spice'),
                    physical_c250_ss_preflight_sha256=sha(OUT/'c250/SS/preflight.json'))
            save(target/'preflight.json', preflight)
            files[str((target/'preflight.json').relative_to(OUT))] = sha(target/'preflight.json')
            comparisons[f'{stage}/{corner}'] = {name:sha(source/name) for name in
                 ('analysis.json','qualification.json','simulation.json',
                  'map.json' if stage == 'c250' else 'internals.json')
                 if (source/name).is_file()}
    code = ROOT/'tools'
    runtime = [*Path(__file__).parent.glob('*.py'), code/'strongarm_uniform/run_once.py',
               code/'strongarm_uniform/build_variant.py', code/'strongarm_uniform/analyze_variant.py',
               code/'strongarm_physical_ss/analyze_ss.py', code/'strongarm_physical_c250/analyze_c250.py',
               *[code/'strongarm_integrated'/name for name in
                 ('campaign.py','prepare_integrated.py','integrated_runner.py','integrated_analyzer.py')]]
    save(OUT/'manifest.json', dict(identity=identity, branch=integrated.BRANCH, order=ORDER,
         status='OFFLINE_READY', files=files, comparisons=comparisons,
         runtime_sources={str(p.relative_to(ROOT)):sha(p) for p in sorted(runtime)},
         observer_sources={p:sha(REF/'build/phase3'/p) for p in LEGACY},
         eda_image=integrated.IMAGE))


if __name__ == '__main__':
    prepare()

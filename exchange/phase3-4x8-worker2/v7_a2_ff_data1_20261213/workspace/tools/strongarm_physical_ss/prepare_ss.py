"""Bind the frozen uniform PEX to the unchanged historical SS fixture."""
import argparse
from collections import Counter
from copy import deepcopy
from difflib import unified_diff
from pathlib import Path
import json
import re
import sys

TOOLS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOOLS / 'strongarm_uniform'), str(TOOLS / 'strongarm_uniform_physical')]
from build_variant import CLOSURE, TRIPLE, PORTS, Circuit, cards, load, node, save, sha, signals, strongarm, v
from audit_pex import imports

PINNED = {
    'gds': '05196357a3e19f8f5548a06e2d7e16b5081f6e7a776c839a6e6891af512eb91f',
    'lef': 'c4361617edb9ae967985d4c16883d6791bd00bc5fdb98f46e19a7adff3d38814',
    'pex': '431dc268ed230373408c6b5ebfb950fec9657267b42d46e1bd90f58a6c01e36a',
}
OBSERVATIONS = ('.save ', 'wrdata ')
STUB = '.include "fabric.spice"'


def check_receipt(directory, receipt, key='artifacts'):
    manifest = load(directory/receipt)
    for name, digest in manifest[key].items():
        assert sha(directory/name) == digest, (receipt, name)
    return manifest


def compare_rc_cards(raw, mapping):
    from phase3_rc_extraction import logical_cards

    def compare(lines):
        return cards('\n'.join(logical_cards(lines)))

    original, renamed = compare(raw), compare(mapping.binding)
    assert original.keys() == renamed.keys()
    for name, args in original.items():
        width = 4 if name.startswith('x') else 2
        assert renamed[name] == [*(mapping.rename(net) for net in args[:width]), *args[width:]], name
    assert '.subckt sram_4x8_wrapper ' + PORTS in mapping.binding.splitlines()
    assert Counter(name[0] for name in renamed) == {'x': 1845, 'r': 16900, 'c': 13065}
    return renamed


def compare_clock_points(pmap, pex, ref):
    """Find the historical trunk point by extracted coordinates, not .n index."""
    from phase3_rc_probe import rc_node_map

    def coords(ext):
        return {name: (int(x), int(y)) for name, x, y in re.findall(
            r'^rnode "(macro_core\.sense_drive\.X\.[^"]+)" \S+ \S+ (-?\d+) (-?\d+) ',
            ext.read_text(), re.M)}

    old_pex = ref/'build/phase3'/TRIPLE/'physical/pex_verified'
    names = rc_node_map((old_pex/'extracted_rc.spice').read_text())
    old_map = load(ref/'build/phase3'/CLOSURE/'c250/SS/map.json')
    virtual_point = node(old_map['probes']['control']['trunk']).replace('pnode','rc')
    old_label, = (name for name, label in names.items() if label == virtual_point)
    old_coordinate = coords(old_pex/'phase3_rc_flat.res.ext')[old_label]
    new_coords = coords(pex/'phase3_rc_flat.res.ext')
    new_label, = (name for name, xy in new_coords.items() if xy == old_coordinate)
    driver = 'macro_core.sense_drive.X.t7'
    assert new_coords[driver] == coords(old_pex/'phase3_rc_flat.res.ext')[driver] == (64465, 14256)
    return dict(legacy_name=old_label, physical_name=new_label, coordinates_5nm=old_coordinate,
                physical_trunk=v(pmap.rename(new_label)), driver_terminal=v(pmap.rename(driver)))


def instrument(bench, mapping):
    sensors = set(signals(mapping['probes'])) | set(mapping['analysis_aliases'].values())
    currents = {sig for sig in sensors if sig.startswith('@')}
    lines = []
    for line in bench.splitlines():
        if line.startswith(OBSERVATIONS):
            words = [word for word in line.split() if not word.lower().startswith(('v(xdut.', '@m.xdut.'))]
            if line.startswith('wrdata currents.dat '):
                vectors = currents
            else:
                vectors = sensors if line.startswith('.save ') else sensors - currents
            line = ' '.join(words + sorted(vectors - set(words)))
        lines.append(line)
    return '\n'.join(lines) + '\n'


def prepare(ref, physical, virtual, out):
    geo, pex = physical/'macro_r05', physical/'pex_verified'
    identity = dict(gds=sha(geo/'sram_4x8.gds'), lef=sha(geo/'sram_4x8.lef'), pex=sha(pex/'extracted_rc.spice'))
    assert identity == PINNED, identity
    layout = check_receipt(geo, 'results.json')
    dist = check_receipt(pex, 'manifest.json')
    assert layout['status'] == 'PASS_GEOMETRY_LVS' and layout['drc'] == 0 and layout['lvs'] == 'UNIQUE_MATCH'
    assert dist['status'] == 'PASS_RC_STRUCTURE_DC_LVS'
    assert dist['gds_sha256'] == identity['gds'] and dist['lef_sha256'] == identity['lef']
    assert dist['geometry_receipt_sha256'] == sha(geo/'results.json')
    assert dist['reference_sha256'] == sha(geo/'macro_reference.spice')
    assert dist['stats']['netlist_sha256'] == identity['pex']
    assert (dist['capacitance_audit']['pairs'], dist['capacitance_audit']['different']) == (5494, 0)
    assert 'Circuits match uniquely.' in (pex/'dc_lvs.log').read_text()
    scope = load(physical/'scope.json')
    assert scope['status'] == 'PASS_SCOPE_COMPARISON'
    assert [scope['counts'][name] for name in ('bitcell_6t','sky130_fd_sc_hd__buf_1','strongarm_tt_v0')] == [32,16,8]
    reference = (geo/'macro_reference.spice').read_text()
    assert len(re.findall(r'^Xsense\d .* strongarm_tt_v0$',reference,re.M)) == 8
    assert not re.search(r'^Xsense\d .* sense_amp$',reference,re.M)
    archived = load(pex/'physical_probes.json')
    PhysicalMap, trace, *_ = imports(ref)
    from compare_ff import CAPTURE_PINS, D_PINS, Q_PINS, ROW_WL
    text = (pex/'extracted_rc.spice').read_text()
    ext = (pex/'phase3_rc_flat.ext').read_text()
    assert '.sense_amp_' not in ext
    pm = PhysicalMap(text, ext)
    trace.__globals__['BITS'] = tuple(range(8))
    probes, aliases = trace(pm)
    assert json.loads(json.dumps({'probes':probes, 'aliases':aliases})) == archived
    body = compare_rc_cards(text, pm)
    electrical = Circuit(body)
    groups = electrical.group
    audit = {}
    found_cores = set()
    found_storage = set()
    found_bitlines = set()
    raw_names = {pm.rename(name):name for name in pm.names}
    for bit, column in probes['columns'].items():
        i = int(bit)
        pins = column['voltages']
        to_net = {name:node(value) for name,value in pins.items() if isinstance(value,str)}
        terminal_names = ('bl','blb','clk_tail','vdd','vss','core_sa','core_sab')
        transistors = strongarm(electrical, [to_net[key] for key in terminal_names])
        assert found_cores.isdisjoint(transistors.values())
        found_cores.update(transistors.values())
        assert electrical.mos[transistors['in_bl']][1] == to_net['bl']
        assert electrical.mos[transistors['in_blb']][1] == to_net['blb']
        assert groups(to_net['vdd']) == groups('VDD') and groups(to_net['vss']) == groups('VSS')
        assert groups(to_net['di_bl']) == groups(next(iter({electrical.mos[transistors['in_bl']][j] for j in (0,2)} - groups(to_net['ntail']))))
        assert groups(to_net['di_blb']) == groups(next(iter({electrical.mos[transistors['in_blb']][j] for j in (0,2)} - groups(to_net['ntail']))))
        for role,label in zip(('tail','reset0','reset1','reset2','reset3'),
                             ('clk_tail','clk_reset_dibl','clk_reset_diblb','clk_reset_sa','clk_reset_sab')):
            card = electrical.mos[transistors[role]]
            assert card[1] == to_net[label]
            assert column['currents'][role] == f'@m.xdut.{transistors[role]}.m{card[4]}[id]'
        assert groups(to_net['out_sa']) == groups(to_net['mux_sa'])
        assert groups(to_net['out_sab']).isdisjoint(groups(to_net['out_sa']))
        bitlines = {groups(to_net[name]) for name in ('bl','blb')}
        assert len(bitlines) == 2 and found_bitlines.isdisjoint(bitlines)
        found_bitlines.update(bitlines)
        for row, pair in pins['cells'].items():
            gate = groups(node(aliases[v(ROW_WL[int(row)])]))
            for state, line in (('q','bl'),('qb','blb')):
                q = node(pair[state])
                g_q = groups(q)
                assert g_q not in found_storage and g_q not in bitlines
                found_storage.add(g_q)
                access = electrical.transistor(groups(to_net[line]),gate,'n',g_q)
                assert q in {electrical.mos[access][j] for j in (0,2)}
        cap = {role: aliases[v(mark[i])] for role,mark in [('d',D_PINS),('q',Q_PINS),('clk',CAPTURE_PINS)]}
        for role, vec in cap.items():
            assert raw_names[node(vec)] == pm.inverse[{'d':D_PINS,'q':Q_PINS,'clk':CAPTURE_PINS}[role][i]], (bit,cap)
        audit[bit] = dict(roles=transistors, capture=cap, voltages=pins,
                          raw={role:raw_names[net] for role,net in to_net.items()})
    assert len(found_cores) == 88 and len(found_storage) == 64 and len(found_bitlines) == 16
    known_currents = {f'@m.xdut.{dev}.m{card[4]}[id]' for dev,card in electrical.mos.items()}
    for sig in set(signals(probes)) | set(aliases.values()):
        assert sig in known_currents if sig.startswith('@') else node(sig) in raw_names, sig
    clock = compare_clock_points(pm, pex, ref)
    assert groups(node(clock['physical_trunk'])) == groups(node(probes['control']['trunk']))
    probes = deepcopy(probes)
    probes['control'].update(trunk=clock['physical_trunk'], driver_terminal=clock['driver_terminal'])
    aliases[v('rc8562')] = clock['physical_trunk']
    mapping = dict(probes=probes, analysis_aliases=aliases, physical_pex_sha256=identity['pex'],
                   gds_sha256=identity['gds'], scope='flat physical macro_r05 RC, one-to-one node renaming')
    history = ref/'build/phase3'/CLOSURE/'c250/SS'
    old_receipt = check_receipt(history, 'preflight.json', 'outputs')
    assert (old_receipt['corner'],old_receipt['nominal_v'],old_receipt['temp_c'],
            old_receipt['max_step_ps'],old_receipt['stop_ns']) == ('ss',1.8,27,25,250)
    virtual_receipt = load(virtual/'preflight.json')
    assert virtual_receipt['outputs']['bench.spice'] == sha(virtual/'bench.spice')
    assert virtual_receipt['outputs']['model_hashes.json'] == sha(virtual/'model_hashes.json') == sha(history/'model_hashes.json')
    base = (history/'bench.spice').read_text()
    deck = instrument(base,mapping)
    def stimulus(bench):
        return [line for line in bench.splitlines() if not line.startswith(
            (*OBSERVATIONS,'.include "strongarm_pex.spice"', '.include "buf_1.spice"'))]
    assert stimulus(deck) == stimulus(base) == stimulus((virtual/'bench.spice').read_text())
    assert 'tran 10p 250n 0 25p' in deck.splitlines()
    assert '.include "binding.spice"' in deck.splitlines() and STUB in deck.splitlines()
    assert all(f'v(data{i})' in deck.lower() for i in range(8))
    models = load(history/'model_hashes.json')
    for filename,digest in models.items():
        assert sha(Path(filename)) == digest, filename
    assert deck.splitlines().count('.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" ss') == 1
    assert (history/'fabric.spice').read_text().strip() == '* Fabric included in flat PEX'
    out.mkdir()
    (out/'bench.spice').write_text(deck)
    (out/'binding.spice').write_text(pm.binding)
    for name in ('model_hashes.json','fabric.spice'):
        (out/name).write_bytes((history/name).read_bytes())
    (out/'bench.diff').write_text(''.join(unified_diff(base.splitlines(True),deck.splitlines(True),fromfile='v6',tofile='r05')))
    save(out/'map.json',mapping)
    save(out/'topology.json',dict(columns=audit, strongarm_mos=len(found_cores),storage_nodes=len(found_storage),
                                  bitline_groups=len(found_bitlines),clock=clock,
                                  deck_delta='Only save and export vectors; fixture and loads identical to v6 and uniform virtual SS'))
    save(out/'preflight.json',dict(gate='READY',active_strongarm=8,native_sense=0,corner='ss',stop_ns=250,
         nominal_v=1.8,temp_c=27,max_step_ps=25,pinned=identity,model_files=len(models),
         historical_bench_sha256=sha(history/'bench.spice'),virtual_bench_sha256=sha(virtual/'bench.spice'),
         input_hashes={str(path.relative_to(physical)):sha(path) for path in (
             geo/'results.json',pex/'manifest.json',pex/'physical_probes.json',physical/'scope.json',
             pex/'parasites.json',pex/'phase3_rc_flat.ext',pex/'phase3_rc_flat.res.ext')},
         preparer_sha256=sha(Path(__file__)),
         outputs={path.name:sha(path) for path in out.iterdir()}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference',type=Path)
    parser.add_argument('physical',type=Path)
    parser.add_argument('virtual',type=Path)
    parser.add_argument('run',type=Path)
    a = parser.parse_args()
    prepare(*(p.resolve() for p in (a.reference,a.physical,a.virtual,a.run)))

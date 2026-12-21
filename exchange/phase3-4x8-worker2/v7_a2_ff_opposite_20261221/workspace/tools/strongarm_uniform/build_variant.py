#!/usr/bin/env python3
"""Generate a sealed virtual eight-StrongARM experiment from the verified v6."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from decimal import Decimal
from difflib import unified_diff
import hashlib
import json
from pathlib import Path
import re

REPLACE = (0, 1, 2, 4, 5)
PHYSICAL = (3, 6, 7)
PORTS = 'ADDR0 ADDR1 CLK CSb DATA0 DATA1 DATA2 DATA3 DATA4 DATA5 DATA6 DATA7 OEb VDD VSS WEb'
LEAF = 'strongarm_tt_v0'
BUF = 'sky130_fd_sc_hd__buf_1'
TRIPLE = 'strongarm_triple_20261122'
CLOSURE = 'strongarm_functional_closure_20261122'
ISOLATED = 'strongarm_isolated_and_native_ff_20261122'
PINNED = {
    'gds': '315c2ebceb2bc4cf258fa63be2279843805db3010637d0c273aea9db12813e37',
    'lef': '39f09e853f89e7693523588c5c2d28fb217c8c9710fd18cd09b2bd813be0d5c7',
    'pex': 'a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f',
    'binding': '3b6f7205476b79d02754ba081a7d2eb2ef9d372670daf26067d3d0cb5745e76d',
    'leaf': '98af564ffed93c22360ff10a78944021bc9962900d754c246c659a193a9af29d',
    'sch': '3b9a1b55f81072638cf51fdc382d19205352778f9c3a9600039548cb1c2e7ea9',
    'buf': 'a483108082c19d98eb026799607e0c36655761d6e0ebcb01249c29da13d7267a',
}


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def only(items):
    values = list(items)
    assert len(values) == 1, values
    return values[0]


def cards(text):
    result = {}
    for line in text.splitlines():
        fields = line.split(';', 1)[0].split()
        if not fields or fields[0].startswith(('*', '.')):
            continue
        name, *args = fields
        assert name[0] in 'XRC' and name.lower() not in result, name
        result[name.lower()] = args
    return result


def pins(card):
    return card[:4]


def ends(card):
    return {card[0], card[2]}


def node(vector):
    return re.fullmatch(r'v\(xdut\.(.*)\)', vector)[1]


def v(net):
    return f'v(xdut.{net.lower()})'


def current(device, model):
    return f'@m.xdut.{device.lower()}.m{model}[id]'


def role_model(card, polarity):
    return card[4] == f'sky130_fd_pr__{polarity}fet_01v8'


class Circuit:
    def __init__(self, body):
        self.body = body
        self.mos = {name: args for name, args in body.items() if name.startswith('x')}
        self.edges = defaultdict(set)
        self.components = {}
        self.channels_by_node = defaultdict(set)
        for name, args in body.items():
            if name.startswith('r'):
                a, b = args[:2]
                self.edges[a].add(b)
                self.edges[b].add(a)
            elif name.startswith('x'):
                for name_node in ends(args):
                    self.channels_by_node[name_node].add(name)

    def group(self, net):
        if net not in self.components:
            visited, pending = {net}, [net]
            while pending:
                for adjacent in self.edges[pending.pop()] - visited:
                    visited.add(adjacent)
                    pending.append(adjacent)
            component = frozenset(visited)
            self.components.update(dict.fromkeys(visited, component))
        return self.components[net]

    def channels(self, group):
        names = set().union(*(self.channels_by_node[n] for n in group))
        return {name: self.mos[name] for name in sorted(names)}

    def transistor(self, channel, gate, polarity, other=None):
        return only(name for name, device in self.channels(channel).items()
                    if role_model(device, polarity) and device[1] in gate
                    and (other is None or ends(device) & other))


def dimensions(card):
    args = dict(arg.split('=', 1) for arg in card[5:])
    return Decimal(args['w']), Decimal(args['l'])


def strongarm(circuit, terminals):
    g = circuit.group
    bl, blb, sclk, vdd, vss, sa, sab = (g(p) for p in terminals)
    assert len({bl, blb, sclk, vdd, vss, sa, sab}) == 7
    mos = circuit.mos
    n_sa = circuit.transistor(sa, sab, 'n')
    n_sab = circuit.transistor(sab, sa, 'n')
    di_blb = g(only(ends(mos[n_sa]) - sa))
    di_bl = g(only(ends(mos[n_sab]) - sab))
    in_bl = circuit.transistor(di_bl, bl, 'n')
    in_blb = circuit.transistor(di_blb, blb, 'n')
    tail_group = g(only(ends(mos[in_bl]) - di_bl))
    assert tail_group == g(only(ends(mos[in_blb]) - di_blb))
    assert len({bl, blb, sclk, vdd, vss, sa, sab, di_bl, di_blb, tail_group}) == 10
    roles = dict(in_bl=in_bl, in_blb=in_blb, tail=circuit.transistor(tail_group, sclk, 'n', vss),
                 n_sa=n_sa, n_sab=n_sab, p_sa=circuit.transistor(sa, sab, 'p', vdd),
                 p_sab=circuit.transistor(sab, sa, 'p', vdd))
    for label, group in zip(('reset0', 'reset1', 'reset2', 'reset3'), (di_bl, di_blb, sa, sab)):
        roles[label] = circuit.transistor(group, sclk, 'p', vdd)
    assert len(set(roles.values())) == 11
    assert set(circuit.channels(tail_group)) == {in_bl, in_blb, roles['tail']}
    assert set(circuit.channels(sa)) == {n_sa, roles['p_sa'], roles['reset2']}
    assert set(circuit.channels(sab)) == {n_sab, roles['p_sab'], roles['reset3']}
    for role, name in roles.items():
        device = mos[name]
        assert device[3] in (vss if role_model(device, 'n') else vdd), (role, device)
        w = ('.65' if role.startswith('in_') else '1.89' if role.startswith('p_')
             else '.84' if role.startswith('reset') else '.98')
        assert dimensions(device) == (Decimal(w), Decimal('.15')), (role, device)
    return roles


def native(circuit, raw, mapping, trunk, bit):
    p = mapping['voltages']
    g, mos = circuit.group, circuit.mos
    bl, blb, sa, sab, tail = (g(node(p[k])) for k in ('bl', 'blb', 'mux_sa', 'sab', 'ntail'))
    clk, vdd, vss = map(g, (trunk, 'VDD', 'VSS'))
    assert len({bl, blb, sa, sab, tail, clk, vdd, vss}) == 8
    role = dict(n_sa=circuit.transistor(sa, sab, 'n', tail),
                n_sab=circuit.transistor(sab, sa, 'n', tail),
                p_sa=circuit.transistor(sa, sab, 'p', vdd),
                p_sab=circuit.transistor(sab, sa, 'p', vdd),
                sample_bl=circuit.transistor(sa, clk, 'p', bl),
                sample_blb=circuit.transistor(sab, clk, 'p', blb),
                tail=circuit.transistor(tail, clk, 'n', vss))
    selected = set(role.values())
    assert len(selected) == 7
    assert selected == set(circuit.channels(sa)) | set(circuit.channels(sab)) | set(circuit.channels(tail))
    assert all(mos[n][3] in (vss if role_model(mos[n], 'n') else vdd) for n in selected)
    assert not any({d[1], d[3]} & tail for d in mos.values())
    # The five original sense instance suffixes are compressed in the v6 GDS.
    # The mux A1 identity and four access devices establish the column index.
    assert all(re.search(rf'\.{pin}\.t\d+', ' '.join(raw[role[f'sample_{pin.lower()}']][:4]))
               for pin in ('BL', 'BLB')), (bit, role)
    mux_load = [n for n, d in mos.items() if d[1] in sa and n not in selected]
    assert len(mux_load) == 2
    assert all(f'_{43-bit}_.A1.' in raw[n][1] for n in mux_load), (bit, mux_load)
    assert not any(d[1] in sab for n, d in mos.items() if n not in selected)
    assert mos[role['tail']][1] == node(p['sclk']) in clk
    assert only(ends(mos[role['sample_bl']]) & bl) == node(p['bl'])
    assert only(ends(mos[role['sample_blb']]) & blb) == node(p['blb'])
    sa_out = only(ends(mos[role['sample_bl']]) & sa)
    sab_out = only(ends(mos[role['sample_blb']]) & sab)
    cut = {n for n, d in circuit.body.items() if n[0] in 'rc' and set(d[:2]) & tail}
    assert all(set(circuit.body[n][:2]) <= tail for n in cut if n.startswith('r'))
    return dict(old_roles=role, removed=sorted(selected | cut), tail_nodes=sorted(tail),
                mux_gates=sorted(mux_load), sa_route=sa_out, sab_route=sab_out)


def audit_sources(source, corner):
    base = source / TRIPLE
    fixture = source / CLOSURE / 'c250' / corner
    if corner == 'FF':
        fixture = base / 'physical_qualification/FF'
    paths = dict(gds=base/'physical/macro_v6/sram_4x8.gds', lef=base/'physical/macro_v6/sram_4x8.lef',
                 geometry=base/'physical/macro_v6/gds_check/results.json',
                 lef_manifest=base/'physical/macro_v6/lef_delta.json',
                 pex=base/'physical/pex_verified/extracted_rc.spice', binding=fixture/'binding.spice',
                 pex_manifest=base/'physical/pex_verified/manifest.json',
                 pex_lvs=base/'physical/pex_verified/dc_lvs.log',
                 leaf=source/ISOLATED/'physical/signoff/strongarm_pex.spice',
                 leaf_lvs=source/ISOLATED/'physical/signoff/lvs.log',
                 leaf_audit=source/ISOLATED/'physical/signoff/pex_audit.json',
                 sch=source/ISOLATED/'physical/reference.spice', buf=base/'FF/buf_1.spice',
                 fixture_receipt=fixture/'preflight.json')
    paths.update({key: fixture/name for key, name in
                  [('bench', 'bench.spice'), ('map', 'map.json'), ('fabric', 'fabric.spice'),
                   ('models', 'model_hashes.json')]})
    hashes = {k: sha(p) for k, p in paths.items()}
    assert all(hashes[k] == digest for k, digest in PINNED.items()), hashes
    geo, pex, lef = (load(paths[k]) for k in ('geometry', 'pex_manifest', 'lef_manifest'))
    assert geo['status'] == 'PASS_GEOMETRY_LVS'
    assert pex['status'] == 'PASS_RC_STRUCTURE'
    assert pex['gds_sha256'] == lef['gds_sha256'] == geo['artifacts']['sram_4x8.gds'] == hashes['gds']
    assert pex['artifacts']['extracted_rc.spice'] == hashes['pex'] and lef['lef_sha256'] == hashes['lef']
    assert all('Circuits match uniquely.' in paths[k].read_text() for k in ('leaf_lvs', 'pex_lvs'))
    receipt = load(paths['fixture_receipt'])
    assert receipt['gate'] == 'READY' and receipt['corner'] == corner.lower()
    assert receipt['stop_ns'] == 250 and receipt['max_step_ps'] == 25
    assert receipt['nominal_v'] == 1.8 and receipt['temp_c'] == 27
    for key in ('bench', 'map', 'fabric', 'models', 'binding'):
        assert hashes[key] == receipt['outputs'][paths[key].name]
    return paths, hashes


def build(source, output, corner):
    paths, hashes = audit_sources(source, corner)
    physical_leaf = paths['leaf'].read_text()
    schematic = paths['sch'].read_text()
    leaf_ports = ['BL', 'BLB', 'SCLK', 'VDD', 'VSS', 'SA', 'SAB']
    for leaf in (schematic, physical_leaf):
        header = only(s.split() for s in leaf.splitlines() if s.startswith('.subckt '))
        assert header[1:] == [LEAF, *leaf_ports]
    leaf_cards = cards(physical_leaf)
    leaf = Circuit(leaf_cards)
    leaf_roles = strongarm(leaf, leaf_ports)
    assert len(leaf.mos) == len(cards(schematic)) == 11
    strongarm(Circuit(cards(schematic)), leaf_ports)
    assert Counter(name[0] for name in leaf_cards) == {'x': 11, 'r': 113, 'c': 84}
    terminal_sizes = {'BL': Decimal('0.64804'), 'BLB': Decimal('0.64793'),
                      'SCLK': Decimal('13.20089'), 'SA': Decimal('12.06283'), 'SAB': Decimal('12.69545')}
    actual_sizes = {}
    for port in terminal_sizes:
        group = leaf.group(port)
        caps = (d[2] for n, d in leaf_cards.items() if n.startswith('c') and set(d[:2]) & group)
        actual_sizes[port] = sum(Decimal(cap.removesuffix('f')) for cap in caps)
        assert abs(actual_sizes[port] - terminal_sizes[port]) < Decimal('.0001'), (port, actual_sizes[port])
    original = paths['binding'].read_text()
    base_cards = cards(original)
    circuit = Circuit(base_cards)
    raw = cards(paths['pex'].read_text())
    assert base_cards.keys() == raw.keys()
    raw_to_binding = {}
    for name, data in base_cards.items():
        count = 4 if name.startswith('x') else 2
        assert data[count:] == raw[name][count:]
        for physical, bound in zip(raw[name][:count], data[:count]):
            assert raw_to_binding.setdefault(physical, bound) == bound
    assert len(raw_to_binding) == len(set(raw_to_binding.values()))
    assert len(circuit.mos) == 1785
    archive = load(paths['map'])
    assert archive['gds_sha256'] == hashes['gds'] and archive['physical_pex_sha256'] == hashes['pex']
    mapping = deepcopy(archive)
    mapping['scope'] = 'Hybrid pre-layout eight StrongARM. Three in v6 and five isolated PEX instances.'
    probes = mapping['probes']
    columns = probes['columns']
    trunk = node(probes['control']['trunk'])
    clock = circuit.group(trunk)
    assert node(probes['control']['precharge_plate']) not in clock
    assert set(circuit.channels(clock)) == {n.lower() for n in probes['driver']}
    assert len(probes['driver']) == 8
    native_lanes, physical_lanes, additions = {}, {}, []
    strong_pins = ('bl', 'blb', 'sclk', 'vdd', 'vss', 'sa', 'sab')
    seen_bl = set()
    seen_cells = set()
    for bit in range(8):
        col = columns[str(bit)]
        probe = col['voltages']
        nets = {name: node(probe[name]) for name in strong_pins}
        assert nets['sclk'] in clock
        assert nets['vdd'] in circuit.group('VDD') and nets['vss'] in circuit.group('VSS')
        for role, label in [('bl', 'BL'), ('blb', 'BLB')]:
            line = circuit.group(nets[role])
            assert line not in seen_bl
            seen_bl.add(line)
            for row, cell in probe['cells'].items():
                wl_alias = ('rc8059', 'rc8084', 'rc8109', 'rc7944')[int(row)]
                wl = circuit.group(node(mapping['analysis_aliases'][v(wl_alias)]))
                state = circuit.group(node(cell['q' if role == 'bl' else 'qb']))
                access = circuit.transistor(line, wl, 'n', state)
                assert access and state not in seen_cells
                seen_cells.add(state)
        if bit in PHYSICAL:
            roles = strongarm(circuit, nets.values())
            assert current(roles['tail'], circuit.mos[roles['tail']][4]) == col['currents']['tail']
            # Audit existing physical non-inverting two-stage buffers.
            buf_roles = {}
            for out in ('sa', 'sab'):
                core = circuit.group(nets[out])
                destination = circuit.group(node(probe[f'out_{out}']))
                load_gates = {n: d for n, d in circuit.mos.items() if d[1] in core and n not in roles.values()}
                assert len(load_gates) == 2
                internal = only(set(circuit.group(only(ends(d) - circuit.group(d[3])))
                                    for d in load_gates.values()))
                drivers = circuit.channels(destination)
                assert len(drivers) == 2 and all(d[1] in internal for d in drivers.values())
                assert sorted(('n' if role_model(d, 'n') else 'p') for d in drivers.values()) == ['n', 'p']
                if out == 'sa':
                    assert node(probe['mux_sa']) in destination
                buf_roles[out] = sorted(load_gates.keys() | drivers.keys())
            physical_lanes[bit] = dict(roles=roles, buffers=buf_roles, nets=nets)
            continue
        lane = native(circuit, raw, col, trunk, bit)
        instance = f'XUNIFORM{bit}'
        sa_out, sab_out = (f'uniform{bit}_{p}' for p in ('sa', 'sab'))
        nets.update(sa=sa_out, sab=sab_out)
        additions.append(f"{instance} {' '.join(nets.values())} {LEAF}")
        for side, core_out in (('sa', sa_out), ('sab', sab_out)):
            rails = f"{nets['vss']} {nets['vss']} {nets['vdd']} {nets['vdd']}"
            additions.append(f"XUNIFORM_BUF{bit}_{side} {core_out} {rails} {lane[side+'_route']} {BUF}")
        lane.update(nets=nets, leaf_instance=instance, leaf_roles=leaf_roles)
        native_lanes[bit] = lane
        prefix = f'{instance.lower()}.'
        mos = leaf.mos
        leaf_node = lambda net: v(prefix + net)
        l_tail = mos[leaf_roles['tail']]
        diffs = {side: mos[leaf_roles[f'in_{side}']] for side in ('bl', 'blb')}
        probe.update(core_sa=leaf_node(only(ends(mos[leaf_roles['n_sa']]) & leaf.group('SA'))),
                     core_sab=leaf_node(only(ends(mos[leaf_roles['n_sab']]) & leaf.group('SAB'))),
                     sa=v(sa_out), sab=v(sab_out), out_sa=v(lane['sa_route']), out_sab=v(lane['sab_route']),
                     di_bl=leaf_node(only(ends(diffs['bl']) - leaf.group(l_tail[0]))),
                     di_blb=leaf_node(only(ends(diffs['blb']) - leaf.group(l_tail[0]))),
                     bl=leaf_node(diffs['bl'][1]), blb=leaf_node(diffs['blb'][1]),
                     ntail=leaf_node(l_tail[0]), clk_tail=leaf_node(l_tail[1]), clk_macro_port=v(nets['sclk']))
        probe['sclk'] = probe['clk_tail']
        for role, key in zip(('dibl', 'diblb', 'sa', 'sab'), ('reset0', 'reset1', 'reset2', 'reset3')):
            probe['clk_reset_'+role] = leaf_node(mos[leaf_roles[key]][1])
        for key in ('native_sampler_bl', 'native_sampler_blb'):
            del probe[key]
        for key in ('tail', 'reset0', 'reset1', 'reset2', 'reset3', 'in_bl', 'in_blb'):
            name = leaf_roles[key]
            col['currents'][key] = current(prefix + name, mos[name][4])
    assert len(seen_bl) == 16 and len(seen_cells) == 64
    sets = [set(lane['removed']) for lane in native_lanes.values()]
    removed = set.union(*sets)
    assert len(removed) == sum(map(len, sets))
    assert sum(name.startswith('x') for name in removed) == 35
    lines = [line for line in original.splitlines() if not line.split() or line.split()[0].lower() not in removed]
    idx = only(i for i, line in enumerate(lines) if line.lower() == '.ends sram_4x8_wrapper')
    lines[idx:idx] = additions
    edited = '\n'.join(lines)+'\n'
    assert f'.subckt sram_4x8_wrapper {PORTS}' in edited
    validate_edit(original, edited, removed, additions, archive, mapping, circuit, native_lanes)
    base_bench = paths['bench'].read_text()
    deck = instrument(base_bench, mapping)
    assert 'tran 10p 250n 0 25p' in deck
    output.mkdir(parents=True)
    for name, data in [('binding.spice', edited), ('bench.spice', deck), ('strongarm_pex.spice', physical_leaf),
                       ('buf_1.spice', paths['buf'].read_text())]:
        (output/name).write_text(data)
    for key in ('fabric', 'models'):
        path = paths[key]
        (output/path.name).write_bytes(path.read_bytes())
    save(output/'map.json', mapping)
    save(output/'changes.json', dict(gds_unchanged=True, physical_lanes=physical_lanes,
         replaced_lanes=native_lanes, removed_cards={k:base_cards[k] for k in sorted(removed)},
         added_cards=additions, leaf_explicit_incident_ff={k:str(val) for k,val in actual_sizes.items()},
         ports=PORTS.split(), unchanged_mos=len(circuit.mos)-35, audited_storage_nodes=64, raw_sources={
            k: {'path': str(p.relative_to(source)), 'sha256': hashes[k], 'bytes': p.stat().st_size}
            for k, p in paths.items()}))
    for name, before, after in [('binding', original, edited), ('bench', base_bench, deck)]:
        (output/f'{name}.diff').write_text(''.join(unified_diff(before.splitlines(True), after.splitlines(True),
             fromfile=f'v6/{name}.spice', tofile=f'uniform/{name}.spice')))
    save(output/'preflight.json', dict(gate='READY', corner=corner.lower(), stop_ns=250,
         max_step_ps=25, nominal_v=1.8, temp_c=27, active_strongarm=8, native_sense=0,
         outputs={p.name: sha(p) for p in sorted(output.iterdir()) if p.is_file()},
         bound_media='C250 original startup, six writes, native clocks and no artificial clamps'))
    print(f'READY {corner}: eight StrongARM, 35 original MOS removed, {len(removed)-35} obsolete R/C removed')


def validate_edit(original, edited, removed, additions, old_map, new_map, circuit, lanes):
    before, after = cards(original), cards(edited)
    added = cards('\n'.join(additions))
    assert len(added) == 15 and before.keys()-after.keys() == removed
    assert after.keys()-before.keys() == added.keys()
    assert all(after[k] == d for k, d in before.items() if k not in removed)
    assert all(after[k] == d for k, d in added.items())
    assert old_map['analysis_aliases'] == new_map['analysis_aliases']
    assert old_map['probes']['driver'] == new_map['probes']['driver']
    assert old_map['probes']['control'] == new_map['probes']['control']
    original_nodes = {node for n, data in before.items() for node in (data[:4] if n[0] == 'x' else data[:2])}
    all_tail = {n for lane in lanes.values() for n in lane['tail_nodes']}
    new_nodes = {f'uniform{bit}_{out}' for bit in REPLACE for out in ('sa', 'sab')}
    assert new_nodes.isdisjoint(original_nodes)
    for name, data in after.items():
        if name in added:
            nodes = data[:-1]
            assert set(nodes) <= original_nodes | new_nodes and '0' not in nodes
        else:
            nodes = data[:4] if name.startswith('x') else data[:2]
        assert not all_tail.intersection(nodes), name
    for bit in PHYSICAL:
        assert old_map['probes']['columns'][str(bit)] == new_map['probes']['columns'][str(bit)]
    # Verify that no additional component with only C endpoints is introduced.
    # The only non-v6 nets on the macro boundary are the two leaf-to-buffer outputs per replacement.
    assert {net for d in added.values() for net in d[:-1] if net not in original_nodes} == new_nodes
    for bit, lane in lanes.items():
        assert new_map['probes']['columns'][str(bit)]['voltages']['mux_sa'] == old_map['probes']['columns'][str(bit)]['voltages']['mux_sa']
        assert all(n in after for n in lane['mux_gates'])
        assert circuit.group(lane['nets']['vdd']).isdisjoint(circuit.group(lane['nets']['vss']))


def signals(value):
    if isinstance(value, str):
        yield value
    else:
        for child in value.values():
            yield from signals(child)


def instrument(before, mapping):
    current_vectors = {item for item in signals(mapping['probes']) if item.startswith('@')}
    voltage_vectors = set(signals(mapping['probes'])) - current_vectors
    voltage_vectors.update(mapping['analysis_aliases'].values())
    text = []
    for line in before.splitlines():
        if line == '.include "fabric.spice"':
            text.extend(['.include "strongarm_pex.spice"', '.include "buf_1.spice"'])
        if line.startswith(('.save ', 'wrdata waveform.dat ', 'wrdata currents.dat ')):
            words = [w for w in line.split() if not w.lower().startswith(('v(xdut.', '@m.xdut.'))]
            selected = (current_vectors if line.startswith('wrdata currents.dat ') else voltage_vectors)
            if line.startswith('.save '):
                selected = selected | current_vectors
            line = ' '.join([*words, *sorted(selected-set(words))])
        text.append(line)
    after = '\n'.join(text)+'\n'
    directives = ('.save ', 'wrdata ', '.include "strongarm_pex.spice"', '.include "buf_1.spice"')
    assert [l for l in before.splitlines() if not l.startswith(directives)] == [
        l for l in after.splitlines() if not l.startswith(directives)]
    return after


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='read-only directory containing historical phase3 artifacts')
    parser.add_argument('output', type=Path, help='new experiment/corner directory')
    parser.add_argument('--corner', choices=('TT', 'SS', 'FF'), required=True)
    args = parser.parse_args()
    build(args.source.resolve(), args.output.resolve(), args.corner)

#!/usr/bin/env python3
"""Prepare a hash-bound public fixture from audited distributed RC."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import shutil

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase3_rc_probe import reference_node_map
from phase6_array_pex import verify
from phase6_public_candidate import ports
from phase6_public_fixture import MODEL_HASHES, PUBLIC_MEASURE_VECTORS, make_deck, run


def physical_probe_groups(rc, cap, ext, depth, mos):
    """Resolve GDS-derived aliases and retain every distributed gate endpoint."""
    aliases = defaultdict(set)
    for left, right in re.findall(r'(?m)^equiv "([^\"]+)" "([^\"]+)"', ext):
        aliases[left].add(right)
        aliases[right].add(left)
    gate_nodes = defaultdict(list)
    for card in logical_cards(cap):
        if card.startswith('X'):
            gate_nodes[card.split()[2]].append(card.split()[0])
    rc_gates = defaultdict(set)
    mapping = reference_node_map(rc, cap, expected_mos=mos)
    for card in logical_cards(rc):
        if card.startswith('X'):
            gate = card.split()[2]
            rc_gates[mapping[gate]].add(gate)

    def resolve(alias, count):
        reached, pending = {alias}, [alias]
        while pending:
            for node in aliases[pending.pop()] - reached:
                reached.add(node)
                pending.append(node)
        matches = reached & gate_nodes.keys()
        if len(matches) != 1:
            raise ValueError(f'Alias lacks unique MOS gate net: {alias}')
        name, = matches
        if len(gate_nodes[name]) != count or not rc_gates[name]:
            raise ValueError(f'Unexpected gate endpoint count: {alias}')
        return dict(alias=alias, c_only_net=name, mos_gate_count=count,
                    rc_nodes=sorted(rc_gates[name]))

    owners = [resolve(f'Xmapped{12728 + i}.TE_B', 10) for i in range(8)]
    wordlines = [resolve(f'fabric_{depth}x8_external_rows_inst.wl_driver_{i}.WL', 16)
                 for i in range(depth)]
    if len({g['c_only_net'] for g in owners + wordlines}) != 8 + depth:
        raise ValueError('Ownership and wordline nets are aliased')
    return owners, wordlines


def bind(rc, depth):
    """Rename SPICE nodes bijectively while preserving all device parameters."""
    cards = [line.split() for line in logical_cards(rc)]
    if not cards or cards[0][:2] != ['.subckt', 'phase3_rc_flat'] or cards[-1][0] != '.ends':
        raise ValueError('Expected one flattened RC subcircuit')
    signature = cards[0][2:]
    external = {pin: re.sub(r'^(ADDR|DATA)\[(\d+)\]$', r'\1\2', pin) for pin in signature}
    if len(signature) != len(ports(depth)) or set(external.values()) != set(ports(depth)):
        raise ValueError('Physical port mismatch')
    names = set(signature)
    for card in cards[1:-1]:
        if card[0][0] not in 'XRC':
            raise ValueError(f'Unexpected element {card[0]}')
        names.update(card[1:5] if card[0].startswith('X') else card[1:3])
    if '0' in names:
        raise ValueError('Unexpected implicit ground inside extracted subcircuit')
    node_map = {**external, **{node: f'rc{i}' for i, node in
                                enumerate(sorted(names - set(signature)))}}
    if len(set(node_map.values())) != len(node_map):
        raise ValueError('Nonbijective node renaming')
    for index, card in enumerate(cards):
        if index == 0:
            card[2:] = [node_map[node] for node in signature]
        elif index < len(cards) - 1:
            end = 5 if card[0].startswith('X') else 3
            card[1:end] = [node_map[node] for node in card[1:end]]
    return '\n'.join(' '.join(card) for card in cards) + '\n', node_map, [external[p] for p in signature]


def checkpoint_deck(deck, plan):
    """Write cumulative native samples at diagnostic cycle boundaries."""
    if plan['coverage'] != 'DIAGNOSTIC':
        raise ValueError('Checkpoints require diagnostic coverage')
    transient, = re.findall(r'(?m)^tran .+$', deck)
    commands = []
    plan['checkpoints'] = []
    for index, cycle in enumerate(plan['cycles'], 1):
        after = cycle['sample_end_ns'] + 1
        name = f'checkpoint_{index:02d}.dat'
        plan['checkpoints'].append(dict(file=name, after_ns=after))
        commands.extend([f'stop when time > {after:g}n',
                         transient if index == 1 else 'resume',
                         f'wrdata {name} ' + ' '.join(plan['vectors']), 'delete all'])
    commands.append('resume')
    return deck.replace(transient, '\n'.join(commands), 1)


def prepare(source, output, corner, rows, solver, diagnostic, checkpoints=False, measure_public=False):
    proof = json.loads((source/'manifest.json').read_text())
    if proof['status'] != 'PASS_PUBLIC_RC_STRUCTURE' or proof['capacitance_mismatches'] != 0:
        raise ValueError('Audited public distributed RC required')
    for name, digest in proof['artifacts'].items():
        verify(source/name, digest)
    depth = proof['rows']
    mos = proof['raw_extraction']['mos']
    rc_path = source/('rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice')
    cap_path = source/('c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice')
    rc, cap = rc_path.read_text(), cap_path.read_text()
    actual_mos = sum(c.startswith('X') for c in logical_cards(rc))
    if actual_mos != mos:
        raise ValueError('PEX device count differs from receipt')
    owners, wordlines = physical_probe_groups(rc, cap, (source/'phase3_rc_flat.ext').read_text(), depth, actual_mos)
    core, node_map, pin_order = bind(rc, depth)
    deck, plan = make_deck(depth, corner, rows, solver, diagnostic=diagnostic)
    vectors = plan['vectors'][:10]
    for kind, groups in [('gate_groups', owners), ('row_groups', wordlines)]:
        plan[kind] = []
        for group in groups:
            indices = list(range(len(vectors)+1, len(vectors)+1+len(group['rc_nodes'])))
            vectors.extend(f'v(xdut.{node_map[n]})' for n in group['rc_nodes'])
            plan[kind].append(indices)
    if measure_public:
        plan['public_measure_vectors'] = PUBLIC_MEASURE_VECTORS
        vectors.extend(PUBLIC_MEASURE_VECTORS)
    plan['vectors'] = vectors
    deck = re.sub(r'(?m)^XDUT .*$', 'XDUT ' + ' '.join(pin_order) + ' phase3_rc_flat', deck)
    deck = re.sub(r'(?m)^\.save .*$', '.save ' + ' '.join(vectors), deck)
    deck = re.sub(r'(?m)^wrdata waveform\.dat .*$', 'wrdata waveform.dat ' + ' '.join(vectors), deck)
    deck = deck.replace('exploratory public schematic; real mapped v6 control', 'public distributed RC diagnostic')
    if checkpoints:
        deck = checkpoint_deck(deck, plan)
    output.mkdir(parents=True, exist_ok=False)
    (output/'core.spice').write_text(core)
    shutil.copyfile(MODEL_HASHES, output/'model_hashes.json')
    (output/'bench.spice').write_text(deck)
    (output/'plan.json').write_text(json.dumps(plan, indent=2)+'\n')
    (output/'probe_map.json').write_text(json.dumps(dict(owners=owners, wordlines=wordlines,
                                                        nodes=node_map), indent=2)+'\n')
    info = dict(status='PREPARED', depth=depth, corner=corner, solver=solver,
                coverage=plan['coverage'], qualification='NOT_CHARACTERIZED',
                physical_identity=dict(gds_sha256=proof['gds_sha256'],
                                       pex_receipt_sha256=sha256(source/'manifest.json'),
                                       rc_sha256=sha256(rc_path), c_only_sha256=sha256(cap_path)),
                inputs={name: sha256(output/name) for name in ('core.spice','model_hashes.json',
                    'bench.spice','plan.json','probe_map.json')}, generator_sha256=sha256(Path(__file__)))
    (output/'manifest.json').write_text(json.dumps(info, indent=2)+'\n')
    print(f'Prepared {output}: {len(plan["cycles"])} cycles, {plan["stop_ns"]} ns, {len(vectors)} vectors', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    p = actions.add_parser('prepare')
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('corner', choices=('TT','SS','FF'))
    p.add_argument('--rows', type=int, nargs='+')
    p.add_argument('--solver', choices=('sparse','klu'), default='klu')
    p.add_argument('--diagnostic', action='store_true')
    p.add_argument('--checkpoints', action='store_true')
    p.add_argument('--measure-public', action='store_true',
                   help='Record public clock, controls, supply voltage and supply current')
    p = actions.add_parser('run')
    p.add_argument('folder', type=Path)
    p.add_argument('--timeout', type=int, default=3600)
    p.add_argument('--wait-for-lock', action='store_true',
                   help='Queue this fixture behind other EDA jobs before validating and running it')
    args = parser.parse_args()
    if args.action == 'prepare':
        if not args.output.resolve().is_relative_to(ROOT/'build'):
            parser.error('Fresh output under build required')
        prepare(args.source.resolve(), args.output.resolve(), args.corner, args.rows, args.solver,
                args.diagnostic, args.checkpoints, args.measure_public)
    else:
        run(args.folder.resolve(), args.timeout, wait_for_lock=args.wait_for_lock)

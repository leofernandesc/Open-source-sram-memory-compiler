#!/usr/bin/env python3
"""Instrument the final physical sense-delay stage without modifying extracted RC."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from phase3_rc_extraction import logical_cards, sha256, ROOT
from phase3_rc_probe import reference_node_map
from phase6_public_capture_diagnostic_queue import check_pex
from phase6_public_fixture import validate
from phase6_public_internal_probe import check, load
from phase6_public_rc_fixture import bind
from phase6_public_read_path_probe import prepare as prepare_read_path


def delay_groups(pex, proof, stages, node_map):
    rc_name = 'rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice'
    cap_name = 'c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice'
    rc, cap = (pex/rc_name).read_text(), (pex/cap_name).read_text()
    _, actual_map, public = bind(rc, 8)
    check(actual_map == node_map, 'RC node binding mismatch')
    mapping = reference_node_map(rc, cap, expected_mos=proof['raw_extraction']['mos'])
    physical = {c.split()[0]: c.split() for c in logical_cards(rc) if c.startswith('X')}
    terminals = defaultdict(set)
    for card in logical_cards(cap):
        if card.startswith('X'):
            fields = card.split()
            for i in range(1, 5):
                terminals[fields[i]].add(physical[fields[0]][i])
    aliases = defaultdict(set)
    for a, b in re.findall(r'(?m)^equiv "([^\"]+)" "([^\"]+)"', (pex/'phase3_rc_flat.ext').read_text()):
        aliases[a].add(b)
        aliases[b].add(a)

    def resolve(alias):
        reached, pending = {alias}, [alias]
        while pending:
            for name in aliases[pending.pop()] - reached:
                reached.add(name)
                pending.append(name)
        matches = reached & terminals.keys()
        check(len(matches) == 1, f'Unresolved or ambiguous alias {alias}')
        return next(iter(matches))

    outputs = [resolve(f'Xsense_delay{i}.X') for i in range(stages)]
    check(len(set(outputs)) == stages, 'Sense delay outputs are aliased')
    for i in range(stages - 1):
        check(outputs[i] == resolve(f'Xsense_delay{i+1}.A'), f'Broken delay chain at {i}')
    check(outputs[-1] == resolve('Xmapped12837.B'), 'Final sense gate binding differs')
    groups = {}
    for i, net in enumerate(outputs):
        nodes = sorted(terminals[net])
        check(nodes and all(mapping[n] == net for n in nodes), f'Invalid RC terminals for {net}')
        groups['SENSE_DELAY' if i == stages - 1 else f'SENSE_DELAY_STAGE{i}'] = dict(
            c_only_net=net, rc_nodes=nodes, vectors=[f'v({node_map[n]})' if node_map[n] in public else
                                                    f'v(xdut.{node_map[n]})' for n in nodes])
    return groups


def prepare(pex, stream, folder, corner, row, stages):
    check(stages >= 2, 'At least two delay stages required')
    proof = check_pex(pex, stream)
    prepare_read_path(pex, stream, folder, corner, row)
    info, plan = validate(folder)
    probes = load(folder/'internal_probes.json')
    groups = delay_groups(pex, proof, stages, load(folder/'probe_map.json')['nodes'])
    old = probes['controls'].pop('SENSE_DELAY')
    check(old == groups['SENSE_DELAY' if stages == 2 else 'SENSE_DELAY_STAGE1'], 'Previous delay probe differs')
    probes['controls'].update(groups)
    vectors = sorted({v for group in probes['controls'].values() for v in group['vectors']} |
                     {v for bit in probes['bits'] for group in bit['groups'].values() for v in group['vectors']})
    probes['vectors'] = vectors
    probes['sense_delay_stages'] = stages
    deck = (folder/'bench.spice').read_text()
    deck, count = re.subn(r'(?m)^\.save .*$', lambda m: ' '.join(dict.fromkeys(m[0].split()+vectors)), deck)
    check(count == 1, 'Missing save command')
    for name in [c['file'] for c in plan['checkpoints']]+['waveform.dat']:
        target = 'internal.dat' if name == 'waveform.dat' else 'internal_'+name
        deck, count = re.subn(r'(?m)^wrdata '+re.escape(target)+r' .*$',
                             lambda m: f'wrdata {target} '+ ' '.join(vectors), deck)
        check(count == 1, f'Missing internal waveform command {target}')
    (folder/'bench.spice').write_text(deck)
    (folder/'internal_probes.json').write_text(json.dumps(probes, indent=2)+'\n')
    for name in ('bench.spice','internal_probes.json'):
        info['inputs'][name] = sha256(folder/name)
    info['sense_delay_generator_sha256'] = sha256(Path(__file__))
    (folder/'manifest.json').write_text(json.dumps(info, indent=2)+'\n')
    validate(folder)
    print(f'{folder}: {stages} physically bound delay stages, {len(vectors)} internal vectors', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('pex','stream','folder'):
        parser.add_argument(name, type=Path)
    parser.add_argument('corner', choices=('TT','SS','FF'))
    parser.add_argument('row', type=int)
    parser.add_argument('--stages', type=int, default=7)
    args = parser.parse_args()
    folder = args.folder.resolve()
    check(folder.is_relative_to(ROOT/'build'), 'Fresh build destination required')
    prepare(args.pex.resolve(), args.stream.resolve(), folder, args.corner, args.row, args.stages)

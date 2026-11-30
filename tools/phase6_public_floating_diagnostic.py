#!/usr/bin/env python3
"""Prepare a diagnostic-only capacitive-star reduction of a timed-out fixture."""
import argparse
from collections import defaultdict
from decimal import Decimal, localcontext
import json
from pathlib import Path
import shutil

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase3_sclk_recut import cap_ff, eliminate_star
from phase6_public_fixture import validate


def reduce_star(core, node, expected):
    cards = [line.split() for line in logical_cards(core)]
    if cards[0][0] != '.subckt' or cards[-1][0] != '.ends':
        raise ValueError('Expected flat subcircuit')
    if node in cards[0][2:]:
        raise ValueError('Floating node is a port')
    names = [card[0].lower() for card in cards[1:-1]]
    if len(names) != len(set(names)):
        raise ValueError('Duplicate element identifiers')
    removed, kept = [], []
    neighbors = defaultdict(Decimal)
    with localcontext() as ctx:
        ctx.prec = 40
        for card in cards[1:-1]:
            kind = card[0][0]
            if kind not in 'XRC':
                raise ValueError('Unexpected element')
            pins = card[1:5] if kind == 'X' else card[1:3]
            if node not in pins:
                kept.append(card)
                continue
            if kind != 'C' or len(card) != 4 or pins[0] == pins[1]:
                raise ValueError('Floating node has non-capacitive or invalid incidence')
            removed.append(card)
            neighbor = pins[1] if pins[0] == node else pins[0]
            neighbors[neighbor] += cap_ff(card[3])
        if sorted(removed) != sorted(expected):
            raise ValueError('Capacitive incidence differs from topology receipt')
        positive = {n: c for n, c in neighbors.items() if c > 0}
        if len(positive) < 2:
            raise ValueError('Insufficient positive capacitive neighbors')
        added = [[f'C_DIAG_STAR_{i}', a, b, f'{c}f']
                 for i, (a, b, c) in enumerate(eliminate_star(positive), 1)]
        if any(card[0].lower() in names for card in added):
            raise ValueError('Generated identifier collision')
        report = dict(node=node, removed=removed, added=added,
                      total_ff=str(sum(positive.values())),
                      positive_neighbors=len(positive),
                      zero_literals=sum(cap_ff(c[3]) == 0 for c in removed))
    reduced = '\n'.join(' '.join(c) for c in [cards[0], *kept, *added, cards[-1]]) + '\n'
    return reduced, report


def prepare(parent, topology, output):
    info, plan = validate(parent)
    receipt = json.loads((parent/'receipt.json').read_text())
    identity = info['physical_identity']
    if (info['coverage'] != 'DIAGNOSTIC' or plan['coverage'] != 'DIAGNOSTIC'
            or info.get('diagnostic_reduction') or receipt['returncode'] != 124
            or receipt['manifest_sha256'] != sha256(parent/'manifest.json')
            or receipt['log_sha256'] != sha256(parent/'ngspice.log')):
        raise ValueError('Original timed-out RC diagnostic required')
    proof = json.loads(topology.read_text())
    if (proof['status'] != 'DIAGNOSTIC_ONLY'
            or proof['source_manifest_sha256'] != identity['pex_receipt_sha256']
            or proof['rc_sha256'] != identity['rc_sha256']
            or proof['gds_sha256'] != identity['gds_sha256']):
        raise ValueError('Topology receipt does not match parent')
    component, = proof['passive_components']
    native, = component['nodes']
    mapping = json.loads((parent/'probe_map.json').read_text())['nodes']
    node = mapping[native]
    if f'v(xdut.{node})' in plan['vectors']:
        raise ValueError('Cannot remove monitored node')
    if f'singular matrix:  check node xdut.{node}' not in (parent/'ngspice.log').read_text(errors='replace'):
        raise ValueError('Floating node not identified in original solver log')
    expected = [[c['name'], *[mapping[n] for n in c['nodes']], c['literal']]
                for c in component['capacitors']]
    core, report = reduce_star((parent/'core.spice').read_text(), node, expected)
    output.mkdir(parents=True, exist_ok=False)
    for name in info['inputs']:
        if name != 'core.spice':
            shutil.copyfile(parent/name, output/name)
    (output/'core.spice').write_text(core)
    report.update(status='DIAGNOSTIC_ONLY', method='constant-free-charge capacitive Schur complement',
                  native_node=native, parent_manifest_sha256=sha256(parent/'manifest.json'),
                  parent_receipt_sha256=sha256(parent/'receipt.json'),
                  topology_sha256=sha256(topology), parent_core_sha256=info['inputs']['core.spice'],
                  reduced_core_sha256=sha256(output/'core.spice'), generator_sha256=sha256(Path(__file__)),
                  qualification='NOT_CHARACTERIZED')
    (output/'reduction.json').write_text(json.dumps(report, indent=2)+'\n')
    info['inputs']['core.spice'] = report['reduced_core_sha256']
    info['inputs']['reduction.json'] = sha256(output/'reduction.json')
    info['diagnostic_reduction'] = dict(method=report['method'], report_sha256=info['inputs']['reduction.json'],
                                       parent_manifest_sha256=report['parent_manifest_sha256'])
    info['generator_sha256'] = sha256(Path(__file__))
    (output/'manifest.json').write_text(json.dumps(info, indent=2)+'\n')
    validate(output)
    print(f'{output}: removed {len(report["removed"])} C, added {len(report["added"])} C; DIAGNOSTIC_ONLY')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path)
    parser.add_argument('topology', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    prepare(args.parent.resolve(), args.topology.resolve(), args.output.resolve())

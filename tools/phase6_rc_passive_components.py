#!/usr/bin/env python3
"""Inventory extracted resistor components with no MOS terminal or public port."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from phase3_rc_extraction import ROOT, logical_cards, sha256


def inspect(spice):
    parents = {}
    anchors = set()
    caps = []

    def find(node):
        parents.setdefault(node, node)
        while parents[node] != node:
            parents[node] = parents[parents[node]]
            node = parents[node]
        return node

    for line in logical_cards(spice):
        card = line.split()
        if card[0] == '.subckt':
            anchors.update(card[2:])
        elif card[0] == '.ends':
            continue
        elif card[0].startswith('X'):
            anchors.update(card[1:5])
        elif card[0].startswith('R'):
            parents[find(card[1])] = find(card[2])
        elif card[0].startswith('C'):
            find(card[1])
            find(card[2])
            caps.append(card)
        else:
            raise ValueError(f'Unexpected extracted card: {card[0]}')

    anchored = {find(node) for node in anchors}
    groups = defaultdict(list)
    for node in parents:
        groups[find(node)].append(node)
    passive = {root: nodes for root, nodes in groups.items() if root not in anchored}
    incident = defaultdict(list)
    for card in caps:
        for root in {find(card[1]), find(card[2])} & passive.keys():
            incident[root].append(dict(name=card[0], nodes=card[1:3], literal=card[3]))
    return dict(total_components=len(groups), anchored_components=len(anchored),
                passive_components=[dict(nodes=sorted(nodes), capacitors=incident[root])
                                    for root, nodes in sorted(passive.items())])


def main(source, output):
    receipt_path = source/'manifest.json'
    receipt = json.loads(receipt_path.read_text())
    if receipt['status'] not in ('PASS_PUBLIC_RC_STRUCTURE', 'PASS_DECODER_RC_STRUCTURE'):
        raise ValueError('Audited public or decoder distributed RC required')
    for name, digest in receipt['artifacts'].items():
        if sha256(source/name) != digest:
            raise ValueError(f'Input hash differs: {name}')
    name = ('rc_restored.spice' if 'rc_restored.spice' in receipt['artifacts']
            else 'extracted_rc.spice')
    result = dict(status='DIAGNOSTIC_ONLY', scope='resistor topology relative to MOS terminals and ports',
                  source_manifest_sha256=sha256(receipt_path), rc_sha256=sha256(source/name),
                  gds_sha256=receipt['gds_sha256'], runner_sha256=sha256(Path(__file__)),
                  **inspect((source/name).read_text()))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(f"{output}: {result['total_components']} components, "
          f"{len(result['passive_components'])} without MOS terminal or port")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    main(args.source.resolve(), args.output.resolve())

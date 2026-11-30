#!/usr/bin/env python3
"""Report passive extracted wire resistance from driver terminals to gates."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np

from phase3_rc_extraction import logical_cards, sha256
from phase3_rc_probe import reference_node_map
from phase3_sclk_recut import cap_ff
from phase6_decoder_internal_probe import gate_paths


def effective_resistances(edges, source, sinks):
    nodes = sorted({n for a,b,_ in edges for n in (a,b)} | {source, *sinks})
    unknowns = {n:i for i,n in enumerate(n for n in nodes if n != source)}
    if not unknowns:
        return {source: 0.0}
    conductance = np.zeros((len(unknowns),len(unknowns)))
    for a,b,r in edges:
        if not np.isfinite(r) or r <= 0 or a == b:
            raise ValueError('Invalid resistive edge')
        g = 1/r
        for n,other in [(a,b),(b,a)]:
            if n != source:
                i = unknowns[n]
                conductance[i,i] += g
                if other != source:
                    conductance[i,unknowns[other]] -= g
    # Diagonal of the grounded inverse gives the source-to-sink resistance
    # under a unit-current injection. Parallel routes are retained.
    try:
        inverse = np.linalg.solve(conductance,np.eye(len(unknowns)))
    except np.linalg.LinAlgError as exc:
        raise ValueError('Disconnected resistive component') from exc
    if not np.isfinite(inverse).all() or not np.allclose(
            conductance@inverse,np.eye(len(unknowns)),rtol=1e-7,atol=1e-7):
        raise ValueError('Unreliable conductance solve')
    result = {n:0.0 if n == source else float(inverse[unknowns[n],unknowns[n]]) for n in sinks}
    if any(r < 0 for r in result.values()):
        raise ValueError('Negative effective resistance')
    return result


def inspect(folder):
    manifest = json.loads((folder/'manifest.json').read_text())
    if manifest['status'] != 'PASS_DECODER_RC_STRUCTURE' or any(
            sha256(folder/name) != digest for name,digest in manifest['artifacts'].items()):
        raise ValueError('Unverified PEX')
    rc_path = folder/('rc_restored.spice' if 'rc_restored.spice' in manifest['artifacts'] else 'extracted_rc.spice')
    cap_path = folder/('c_only_restored.spice' if 'c_only_restored.spice' in manifest['artifacts'] else 'c_only.spice')
    rc, cap = rc_path.read_text(),cap_path.read_text()
    depth = manifest['rows']
    mapping = reference_node_map(rc,cap,expected_mos=manifest['raw_extraction']['mos'])
    paths = gate_paths(rc,cap,depth,manifest['raw_extraction']['mos'])
    nets = ['PCLK',*[f'row_decoder_0.DEC{i}' for i in range(4)],
            *sorted({p['group_net'] for p in paths})]
    cards = {c.split()[0]:c.split() for c in logical_cards(rc) if c.startswith('X')}
    cap_cards = [c.split() for c in logical_cards(cap) if c.startswith('X')]
    edges = defaultdict(list)
    incident = defaultdict(float)
    for line in logical_cards(rc):
        if line.startswith('R'):
            _,a,b,value = line.split()[:4]
            if mapping.get(a) != mapping.get(b):
                raise ValueError('Resistor crosses reference nets')
            edges[mapping.get(a)].append((a,b,float(value)))
        elif line.startswith('C'):
            _,a,b,value = line.split()[:4]
            for net in {mapping.get(a),mapping.get(b)} - {None}:
                incident[net] += float(cap_ff(value))
    result = []
    for net in nets:
        sinks = defaultdict(set)
        sources = defaultdict(set)
        for c in cap_cards:
            physical = cards[c[0]]
            kind = 'pfet' if '__pfet_' in c[5] else 'nfet'
            if c[2] == net:
                sinks[kind].add(physical[2])
            for i,j in ((1,3),(3,1)):
                if c[i] == net and c[j] == ('VDD' if kind == 'pfet' else 'VSS'):
                    sources[kind].add(physical[i])
        if net == 'PCLK':
            sources = {'port':{'PCLK'}}
        if not sources or not sinks:
            raise ValueError(f'Missing source or gate endpoints for {net}')
        all_sinks = sorted(set.union(*sinks.values()))
        source_results = []
        for kind,terminals in sorted(sources.items()):
            for node in sorted(terminals):
                resistances = effective_resistances(edges[net],node,all_sinks)
                source_results.append(dict(kind=kind,node=node,gate_resistance_ohm=resistances,
                                           max_ohm=max(resistances.values())))
        result.append(dict(net=net,incident_capacitance_ff=incident[net],
                           gate_terminals={k:sorted(v) for k,v in sinks.items()},
                           sources=source_results))
    return dict(depth=depth,pex_manifest_sha256=sha256(folder/'manifest.json'),nets=result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    cases = [inspect(args.root/f'pdn_{d}') for d in (8,16,32)]
    report = dict(status='DIAGNOSTIC_ONLY',qualification='NOT_CHARACTERIZED',
                  scope='Passive wire resistance only, no MOS on-resistance or dynamic coupling',
                  runner_sha256=sha256(Path(__file__)),cases=cases)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(report,stream,indent=2)
        stream.write('\n')
    for case in cases:
        print(case['depth'])
        for n in case['nets']:
            print(n['net'],round(n['incident_capacitance_ff'],2),
                  [(s['kind'],round(s['max_ohm'],2)) for s in n['sources']])

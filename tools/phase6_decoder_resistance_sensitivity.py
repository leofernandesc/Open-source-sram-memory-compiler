#!/usr/bin/env python3
"""Explore decoder wire resistance on the pinned physical RC network."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase3_rc_probe import reference_node_map
from phase6_decoder_drive_sensitivity import run, write_json
from phase6_decoder_internal_probe import gate_paths
from phase6_decoder_timing_diagnostics import inspect


def prepare(pex, parent, output, factor):
    prior = inspect(parent)
    proof = json.loads((pex/'manifest.json').read_text())
    info = json.loads((parent/'manifest.json').read_text())
    if (proof['status'] != 'PASS_DECODER_RC_STRUCTURE' or
            prior['pex_manifest_sha256'] != sha256(pex/'manifest.json') or
            any(sha256(pex/name) != digest for name,digest in proof['artifacts'].items())):
        raise ValueError('Unverified parent extraction')
    rc_path = pex/('rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice')
    cap_path = pex/('c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice')
    if sha256(rc_path) != sha256(parent/'extracted.spice'):
        raise ValueError('Parent fixture extraction differs')
    rc, cap = rc_path.read_text(), cap_path.read_text()
    mos = proof['raw_extraction']['mos']
    mapping = reference_node_map(rc, cap, expected_mos=mos)
    paths = gate_paths(rc, cap, proof['rows'], mos)
    nets = {f'row_decoder_0.DEC{i}' for i in range(4)} | {p['group_net'] for p in paths}
    changes = {}
    counts = Counter()
    for card in logical_cards(rc):
        if not card.startswith('R'):
            continue
        name, a, b, value = card.split()
        if mapping.get(a) != mapping.get(b):
            raise ValueError(f'Resistor crosses reference nets: {name}')
        if mapping.get(a) in nets:
            if not float(value) > 0:
                raise ValueError(f'Invalid resistance: {name}')
            changes[name] = (card, f'{name} {a} {b} {float(value)*factor:.12g}')
            counts[mapping[a]] += 1
    if set(counts) != nets:
        raise ValueError('Missing selected net resistors')
    patched, changed = re.subn(r'(?m)^R\S+[^\n]*$', lambda match: changes.get(match[0].split()[0], (None,match[0]))[1], rc)
    old_cards, new_cards = logical_cards(rc), logical_cards(patched)
    expected = [changes.get(c.split()[0], (None,c))[1] for c in old_cards]
    if new_cards != expected or changed < len(changes):
        raise ValueError('Unexpected RC modification')
    output.mkdir(parents=True, exist_ok=False)
    (output/'extracted.spice').write_text(patched)
    shutil.copyfile(parent/'bench.spice',output/'bench.spice')
    runner = Path(__file__).with_name('phase6_decoder_drive_sensitivity.py')
    info.update(status='EXPERIMENTAL_PREPARED', physical_layout=False, qualification='NOT_CHARACTERIZED',
                diagnostic_only=True, diagnostic_scope='Selected lane/group resistors scaled; original MOS and all capacitances retained',
                resistance_factor=factor, changed_resistors=len(changes), changed_net_counts=dict(counts),
                parent_audit_sha256=prior['audit_sha256'], parent_manifest_sha256=sha256(parent/'manifest.json'),
                original_rc_sha256=sha256(rc_path), runner_sha256=sha256(runner), generator_sha256=sha256(Path(__file__)),
                inputs={n:sha256(output/n) for n in ('extracted.spice','bench.spice')})
    write_json(output/'manifest.json',info)
    print(f'{output}: {len(changes)} resistors across {len(nets)} nets, factor {factor}',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    actions=parser.add_subparsers(dest='action',required=True)
    p=actions.add_parser('prepare')
    p.add_argument('pex',type=Path); p.add_argument('parent',type=Path); p.add_argument('output',type=Path)
    p.add_argument('--factor',type=float,choices=(.5,.25,.125),default=.25)
    p=actions.add_parser('run'); p.add_argument('folder',type=Path); p.add_argument('--timeout',type=int,default=1800)
    args=parser.parse_args()
    if args.action=='prepare':
        if not args.output.resolve().is_relative_to(ROOT/'build'):
            parser.error('Fresh build directory required')
        prepare(args.pex.resolve(),args.parent.resolve(),args.output.resolve(),args.factor)
    else:
        folder=args.folder.resolve()
        info=json.loads((folder/'manifest.json').read_text())
        if info['generator_sha256']!=sha256(Path(__file__)):
            raise ValueError('Generator identity differs')
        raise SystemExit(0 if run(folder,args.timeout) else 1)

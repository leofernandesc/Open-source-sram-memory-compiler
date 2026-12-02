#!/usr/bin/env python3
"""Prepare isolated final-gate release sensitivity with fixed extracted passives."""
import argparse
import json
from pathlib import Path
import re

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase6_decoder_drive_sensitivity import prepare as prepare_drive, run


def prepare(pex, parent, output, upstream, release):
    proof = json.loads((pex/'manifest.json').read_text())
    cap_name = 'c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice'
    cards = [c.split() for c in logical_cards((pex/cap_name).read_text()) if c.startswith('X')]
    selected = {}
    for row in range(proof['rows']):
        dec = f'DEC{row}'
        nmos, = [c for c in cards if {c[1], c[3]} == {dec, 'VSS'} and c[4] == 'VSS' and '__nfet_' in c[5]]
        row_n = nmos[2]
        pullups = [c for c in cards if {c[1], c[3]} == {row_n, 'VDD'} and c[4] == 'VDD' and '__pfet_' in c[5]]
        if len(pullups) != 2 or len({c[2] for c in pullups}) != 2:
            raise ValueError(f'Unexpected final NAND {row}')
        selected[dec] = [c[0] for c in pullups] + [nmos[0]]
    names = [n for row in selected.values() for n in row]
    if len(set(names)) != 3*proof['rows']:
        raise ValueError('Duplicate release device')
    prepare_drive(pex, parent, output, upstream, 'both')
    source = (output/'extracted.spice').read_text()
    by_name = {c.split()[0]: c for c in logical_cards(source) if c.startswith('X')}
    copies = [f'Xrelease_{name}_{i} '+by_name[name].split(maxsplit=1)[1]
              for name in names for i in range(1, release)]
    if any(c.split()[0] in by_name for c in copies):
        raise ValueError('Release clone name collision')
    patched, count = re.subn(r'(?m)^\.ends\b', lambda m: '\n'.join(copies)+'\n'+m[0], source)
    original_cards = logical_cards(source)
    new_cards = logical_cards(patched)
    copy_names = {c.split()[0] for c in copies}
    if count != 1 or [c for c in new_cards if c.split()[0] not in copy_names] != original_cards:
        raise ValueError('Unexpected change to upstream sensitivity cards')
    (output/'extracted.spice').write_text(patched)
    info = json.loads((output/'manifest.json').read_text())
    info.update(release_factor=release, release_devices=selected, release_cloned_mos=len(copies),
                release_generator_sha256=sha256(Path(__file__)),
                diagnostic_scope='Parallel lane/group drive and final NAND PFET/output inverter NFET at original RC terminals; passive RC fixed')
    info['inputs']['extracted.spice'] = sha256(output/'extracted.spice')
    (output/'manifest.json').write_text(json.dumps(info,indent=2,allow_nan=False)+'\n')
    print(f'{output}: {len(copies)} final release MOS copies')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    p = actions.add_parser('prepare')
    p.add_argument('pex', type=Path)
    p.add_argument('parent', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--upstream', type=int, choices=(2,3,4), default=4)
    p.add_argument('--release', type=int, choices=(2,3,4), default=2)
    p = actions.add_parser('run')
    p.add_argument('folder', type=Path)
    p.add_argument('--timeout', type=int, default=1800)
    args = parser.parse_args()
    if args.action == 'prepare':
        if not args.output.resolve().is_relative_to(ROOT/'build'):
            parser.error('Fresh build directory required')
        prepare(args.pex.resolve(),args.parent.resolve(),args.output.resolve(),args.upstream,args.release)
    else:
        info = json.loads((args.folder/'manifest.json').read_text())
        if info['release_generator_sha256'] != sha256(Path(__file__)):
            raise ValueError('Release generator identity changed')
        raise SystemExit(0 if run(args.folder.resolve(), args.timeout) else 1)

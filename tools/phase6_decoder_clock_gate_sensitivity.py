#!/usr/bin/env python3
"""Evaluate direct PCLK qualification of the final NAND on fixed decoder RC."""
import argparse
import json
from pathlib import Path
import re

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase6_decoder_drive_sensitivity import prepare as prepare_drive, run
from phase6_decoder_internal_probe import gate_paths


def prepare(pex, parent, output):
    proof = json.loads((pex/'manifest.json').read_text())
    rc_name = 'rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice'
    cap_name = 'c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice'
    rc, cap = (pex/rc_name).read_text(), (pex/cap_name).read_text()
    paths = gate_paths(rc, cap, proof['rows'], proof['raw_extraction']['mos'])
    cards = [c.split() for c in logical_cards(cap) if c.startswith('X')]
    physical = {c.split()[0]: c.split() for c in logical_cards(rc) if c.startswith('X')}
    changes, additions, records = {}, [], []
    for path in paths:
        row = path['row']
        clock, = path['signals']['clock_at_group_pfet']
        inverter, = [c for c in cards if {c[1], c[3]} == {f'DEC{row}', 'VSS'}
                     and '__nfet_' in c[5]]
        row_n = inverter[2]
        upper, = [c for c in cards if row_n in (c[1], c[3]) and '__nfet_' in c[5]]
        middle, = {upper[1], upper[3]} - {row_n}
        lower, = [c for c in cards if {c[1], c[3]} == {middle, 'VSS'}
                  and '__nfet_' in c[5]]
        pullup, = [c for c in cards if {c[1], c[3]} == {row_n, 'VDD'}
                   and c[2] == path['group_net'] and '__pfet_' in c[5]]
        if {upper[2], lower[2]} != {f'row_decoder_0.DEC{row % 4}', path['group_net']}:
            raise ValueError(f'Unexpected final NAND stack for row {row}')
        bottom = physical[lower[0]]
        ground_index = 1 if lower[1] == 'VSS' else 3
        ground = bottom[ground_index]
        new_node = f'clock_gate_stack_{row}'
        modified = bottom.copy()
        modified[ground_index] = new_node
        changes[bottom[0]] = ' '.join(modified)
        # Two copies of each 2-um device make a 4-um effective clock branch.
        # The new stack and local clock load are diagnostic, without routed RC.
        for index in range(2):
            nmos = bottom.copy()
            nmos[0] = f'Xclock_gate_N{row}_{index}'
            nmos[2] = clock
            nmos[4-ground_index] = new_node
            pfet = physical[pullup[0]].copy()
            pfet[0] = f'Xclock_gate_P{row}_{index}'
            pfet[2] = clock
            additions.extend([' '.join(nmos), ' '.join(pfet)])
        records.append(dict(row=row, clock=clock, original_bottom=bottom[0],
                            original_ground=ground, new_stack_node=new_node,
                            pullup_template=pullup[0]))
    if len(changes) != proof['rows'] or len(additions) != 4*proof['rows']:
        raise ValueError('Incomplete clock qualification')
    prepare_drive(pex, parent, output, 4, 'both')
    source = (output/'extracted.spice').read_text()
    original = logical_cards(source)
    names = {c.split()[0] for c in original}
    if any(c.split()[0] in names for c in additions):
        raise ValueError('Added device name collision')
    patched, _ = re.subn(r'(?m)^X\S+[^\n]*$',
                         lambda m: changes.get(m[0].split()[0], m[0]), source)
    patched, ends = re.subn(r'(?m)^\.ends\b', lambda m: '\n'.join(additions)+'\n'+m[0], patched)
    expected = [changes.get(c.split()[0], c) for c in original]
    expected[-1:-1] = additions
    if ends != 1 or logical_cards(patched) != expected:
        raise ValueError('Unexpected change to extracted cards')
    (output/'extracted.spice').write_text(patched)
    info = json.loads((output/'manifest.json').read_text())
    info.update(clock_gate_generator_sha256=sha256(Path(__file__)), clock_gate_rows=records,
                clock_gate_added_mos=len(additions),
                diagnostic_scope='Upstream 4x parallel drive and direct PCLK final NAND qualification; original passives fixed, added branches unrouted')
    info['inputs']['extracted.spice'] = sha256(output/'extracted.spice')
    (output/'manifest.json').write_text(json.dumps(info, indent=2, allow_nan=False)+'\n')
    print(f'{output}: {len(records)} clock-qualified rows, {len(additions)} additional MOS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    p = actions.add_parser('prepare')
    p.add_argument('pex', type=Path)
    p.add_argument('parent', type=Path)
    p.add_argument('output', type=Path)
    p = actions.add_parser('run')
    p.add_argument('folder', type=Path)
    p.add_argument('--timeout', type=int, default=1800)
    args = parser.parse_args()
    if args.action == 'prepare':
        if not args.output.resolve().is_relative_to(ROOT/'build'):
            parser.error('Fresh build directory required')
        prepare(args.pex.resolve(), args.parent.resolve(), args.output.resolve())
    else:
        info = json.loads((args.folder/'manifest.json').read_text())
        if info['clock_gate_generator_sha256'] != sha256(Path(__file__)):
            raise ValueError('Clock gate generator identity changed')
        raise SystemExit(0 if run(args.folder.resolve(), args.timeout) else 1)

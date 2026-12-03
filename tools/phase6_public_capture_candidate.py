#!/usr/bin/env python3
"""Prepare an isolated public core with actual PDK write/sense cells."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from phase6_public_candidate import ROOT, audit_core, make_core, sha

HD_SPICE = Path('/opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice')
HD_SHA = '304da9725492089107bb20840a4020558b028487d300f8df79bbbad5332aaa99'
PREFIX = 'sky130_fd_sc_hd__'
DELAYS = ('dlygate4sd1_1', 'dlygate4sd2_1', 'dlygate4sd3_1',
          'clkdlybuf4s15_1', 'clkdlybuf4s18_1', 'clkdlybuf4s25_1', 'clkdlybuf4s50_1')
DRIVERS = ('nor3b_1', 'nor3b_2', 'nor3b_4')


def definition(source, name):
    matches = re.findall(r'(?ms)^\.subckt ' + re.escape(name) + r' [^\n]*\n.*?^\.ends[^\n]*$', source)
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one definition for {name}')
    return matches[0]


def pdk_definition(name):
    if sha(HD_SPICE) != HD_SHA:
        raise ValueError('Installed HD SPICE differs from pinned physical library')
    return definition(HD_SPICE.read_text(), PREFIX + name)


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Unexpected baseline connectivity: {old}')
    return source.replace(old, new)


def make_capture_core(depth, driver, delay, stages, decoder=None):
    if driver not in DRIVERS or delay not in DELAYS or stages not in (0, 1, 2, 3):
        raise ValueError('Unsupported physical cell configuration')
    source = make_core(depth)
    definitions = []
    for name in {driver, *([delay] if stages else [])}:
        card = pdk_definition(name)
        if f'.subckt {PREFIX}{name} ' in source:
            if definition(source, PREFIX + name) != card:
                raise ValueError(f'Existing library definition differs for {name}')
        else:
            definitions.append(card)
    if driver != 'nor3b_1':
        source = replace_once(source,
            'Xmapped12685 WEb CSb OEb VSS VSS VDD VDD n44 ' + PREFIX + 'nor3b_1',
            'Xmapped12685 WEb CSb OEb VSS VSS VDD VDD n44 ' + PREFIX + driver)
    if stages:
        sense = ['Xmapped12837 n18 n179 VSS VSS VDD VDD n100 ' + PREFIX + 'and2_4']
        cells = []
        previous = 'n179'
        for stage in range(stages):
            node = f'SENSE_DLY{stage}'
            cells.append(f'Xsense_delay{stage} {previous} VSS VSS VDD VDD {node} {PREFIX}{delay}')
            previous = node
        cells.append(sense[0].replace('n18 n179 ', f'n18 {previous} '))
        source = replace_once(source, sense[0], '\n'.join(cells))
    if decoder is not None:
        from phase6_decoder_clock_gate_physical import candidate
        native = json.loads((decoder/'results.json').read_text())
        _, ports, _, _, circuit, reference, count = candidate(depth, native.get('output_pullup_factor', 1))
        if (native['status'] != 'PASS_NATIVE_DECODER' or native['depth'] != depth
                or native['ports'] != ports or native['expanded_mos'] != count):
            raise ValueError('Decoder receipt incompatible with candidate')
        for name, digest in native['artifacts'].items():
            if sha(decoder/name) != digest:
                raise ValueError(f'Changed decoder artifact {name}')
        if (decoder/'candidate.spice').read_text() != circuit or (decoder/'reference.spice').read_text() != reference:
            raise ValueError('Decoder physical reference differs')
        name = f'decoder_{depth}'
        source = replace_once(source, definition(source, name), circuit.rstrip())
    source = source.rstrip() + '\n\n' + '\n\n'.join(sorted(definitions)) + '\n'
    audit_core(source, depth)
    return source


def prepare(depth, driver, delay, stages, decoder, output):
    source = make_capture_core(depth, driver, delay, stages, decoder)
    proof = audit_core(source, depth)
    output.mkdir(parents=True, exist_ok=False)
    (output/'core.spice').write_text(source)
    proof.update(status='STRUCTURAL_PASS_CAPTURE_ECO', driver=driver, delay_cell=delay,
                 delay_stages=stages, baseline_core_sha256=sha(ROOT/f'build/phase6_public_20261129/{depth}x8/core.spice'),
                 core_sha256=sha(output/'core.spice'), hd_spice_sha256=HD_SHA,
                 generator_sha256=sha(Path(__file__)), decoder_receipt_sha256=sha(decoder/'results.json') if decoder else None)
    (output/'manifest.json').write_text(json.dumps(proof, indent=2)+'\n')
    print(output, proof['status'], proof['core_sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=(8,16,32))
    parser.add_argument('driver', choices=DRIVERS)
    parser.add_argument('delay', choices=DELAYS)
    parser.add_argument('stages', type=int, choices=(0,1,2,3))
    parser.add_argument('output', type=Path)
    parser.add_argument('--decoder', type=Path)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    prepare(args.depth, args.driver, args.delay, args.stages, args.decoder, args.output)

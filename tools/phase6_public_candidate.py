#!/usr/bin/env python3
"""Expand the sealed v6 schematic into exploratory public-port SRAMs."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

from phase6_decoder_electrical import circuit
from phase6_harness_functional import selected_rows

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'build/phase6_area_p6_20261129/baseline/macro_reference.spice'
REFERENCE_SHA = 'b3dd9e68bb7721deeaeb396bbb70a25c7d38c4ce606531cb2b02ee5308035dd8'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ports(depth: int) -> list[str]:
    return ['CLK', 'CSb', 'OEb', 'WEb',
            *[f'ADDR{i}' for i in range(depth.bit_length() - 1)],
            *[f'DATA{i}' for i in range(8)], 'VDD', 'VSS']


def make_core(depth: int) -> str:
    if depth not in (8, 16, 32):
        raise ValueError('Unsupported depth')
    if sha(REFERENCE) != REFERENCE_SHA:
        raise ValueError('Sealed v6 schematic hash mismatch')
    source = REFERENCE.read_text()
    name = f'sram_{depth}x8_wrapper'
    bits = depth.bit_length() - 1
    addresses = ['n78', 'n79', *[f'CAP_ADDR{i}' for i in range(2, bits)]]
    rows = [f'ROW{i}' for i in range(depth)]
    dec = [f'DEC{i}' for i in range(depth)]
    top_pattern = r'(?ms)^\.subckt sram_4x8_wrapper .*?^\.ends sram_4x8_wrapper$'
    leaf_pattern = r'(?ms)^\.subckt leaf_fabric .*?^\.ends leaf_fabric$'
    top = re.search(top_pattern, source).group(0).splitlines()
    leaf = re.search(leaf_pattern, source).group(0).splitlines()
    top[0] = '.subckt ' + name + ' ' + ' '.join(ports(depth))
    top[-1] = '.ends ' + name
    replacement = []
    for line in top:
        if line.startswith('Xmapped12740 '):
            old = line.split()
            replacement.extend(f'Xaddr{i} n75 ADDR{i} VSS VSS VDD VDD {addresses[i]} sky130_fd_sc_hd__dfxtp_1'
                               for i in range(2, bits))
            replacement.append(' '.join([old[0], 'VDD', 'VSS', *addresses,
                                         *old[5:-9], *rows, *dec, 'leaf_fabric']))
        elif re.match(r'Xmapped1283[2-5] ', line):
            continue
        else:
            replacement.append(line)
    replacement[-1:-1] = [f'Xqualify{i} DEC{i} n94 VSS VSS VDD VDD ROW{i} sky130_fd_sc_hd__and2_1'
                          for i in range(depth)]
    leaf_ports = ['VDD', 'VSS', *[f'A{i}' for i in range(bits)], 'PCLK', 'PRECH', 'SCLK', 'WE',
                  *[f'DIN{i}' for i in range(8)], *[f'DIN_B{i}' for i in range(8)],
                  *[f'DOUT{i}' for i in range(8)], *rows, *dec]
    fabric = ['.subckt leaf_fabric ' + ' '.join(leaf_ports)]
    fabric.extend(f'Xbit_r{row}_b{bit} VDD BL{bit} BLB{bit} VSS WL{row} bitcell_6t'
                  for row in range(depth) for bit in range(8))
    fabric.append('Xdecode ' + ' '.join(['VDD', 'VSS', 'PCLK',
                                         *[f'A{i}' for i in range(bits)], *dec, f'decoder_{depth}']))
    fabric.extend(f'Xdrive{i} VDD VSS ROW{i} WL{i} wl_driver' for i in range(depth))
    fabric.extend(line for line in leaf[1:-1] if line.startswith(('Xprecharge', 'Xwrite', 'Xsense', 'Xbufsa')))
    fabric.append('.ends leaf_fabric')
    result = re.sub(top_pattern, lambda _: '\n'.join(replacement), source)
    result = re.sub(leaf_pattern, lambda _: '\n'.join(fabric), result)
    return result + '\n' + circuit(depth)


def audit_core(source: str, depth: int) -> dict:
    # Resolve every instance against its actual formal signature. Transistor
    # model parameters follow the model name and are handled separately.
    definitions = {}
    for match in re.finditer(r'(?ms)^\.subckt (\S+) ([^\n]*?)\n(.*?)^\.ends[^\n]*', source):
        name, signature, body = match.groups()
        if name in definitions:
            raise ValueError(f'Duplicate subcircuit {name}')
        definitions[name] = (signature.split(), body.splitlines())
    name = f'sram_{depth}x8_wrapper'
    if definitions[name][0] != ports(depth):
        raise ValueError('Public pin signature mismatch')
    for cell, (_, body) in definitions.items():
        seen = set()
        for line in body:
            if not line.startswith('X'):
                continue
            tokens = line.split()
            if tokens[0].lower() in seen:
                raise ValueError(f'Duplicate instance in {cell}: {tokens[0]}')
            seen.add(tokens[0].lower())
            end = next((i for i, token in enumerate(tokens) if '=' in token), len(tokens))
            target = tokens[end - 1]
            if target in definitions:
                if end - 2 != len(definitions[target][0]):
                    raise ValueError(f'Pin count mismatch in {cell}: {line}')
            elif not target.startswith('sky130_fd_pr__'):
                raise ValueError(f'Undefined subcircuit {target}')
    top = definitions[name][1]
    fabric = definitions['leaf_fabric'][1]
    if sum(line.startswith('Xbit_') for line in fabric) != depth * 8:
        raise ValueError('Storage count mismatch')
    for row in range(depth):
        expected = [f'Xbit_r{row}_b{bit} VDD BL{bit} BLB{bit} VSS WL{row} bitcell_6t' for bit in range(8)]
        expected.append(f'Xdrive{row} VDD VSS ROW{row} WL{row} wl_driver')
        if any(line not in fabric for line in expected):
            raise ValueError(f'Row {row} connectivity mismatch')
        if f'Xqualify{row} DEC{row} n94 VSS VSS VDD VDD ROW{row} sky130_fd_sc_hd__and2_1' not in top:
            raise ValueError(f'Row {row} qualifier mismatch')
    for bit in range(8):
        if sum(line.endswith(f' DATA{bit} sky130_fd_sc_hd__ebufn_8') for line in top) != 1:
            raise ValueError(f'DATA{bit} driver mismatch')
    return {'status': 'STRUCTURAL_PASS_PUBLIC_SCHEMATIC', 'depth': depth,
            'storage_bits': depth * 8, 'ports': ports(depth), 'strongarm_bits': [3, 6, 7],
            'physical_identity': None, 'qualification': 'NOT_CHARACTERIZED'}


def prepare(depth: int, output: Path) -> None:
    source = make_core(depth)
    proof = audit_core(source, depth)
    output.mkdir(parents=True, exist_ok=False)
    (output / 'core.spice').write_text(source)
    proof.update(reference_sha256=REFERENCE_SHA, core_sha256=sha(output / 'core.spice'),
                 generator_sha256=sha(Path(__file__)))
    (output / 'manifest.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=(8, 16, 32))
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.depth, args.output)

#!/usr/bin/env python3
"""Assemble an isolated 8/16/32-row phase-port electrical harness.

This reuses frozen leaf definitions but contains no public SRAM control,
v6 sense ECO, layout, parasitics, or dimensional qualification.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import phase2_core
from phase6_decoder_electrical import LEAF, circuit

ROOT = Path(__file__).resolve().parents[1]
HD = Path('/opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice')


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def graph(depth: int) -> dict:
    if depth not in (8, 16, 32):
        raise ValueError('Only 8x8, 16x8 and 32x8 are specified')
    bits = depth.bit_length() - 1
    instances = []

    def put(name: str, cell: str, pins: dict[str, str]) -> None:
        instances.append({'name': name, 'cell': cell, 'pins': pins})

    for row in range(depth):
        for bit in range(8):
            put(f'bit_r{row}_b{bit}', 'bitcell_6t',
                {'VDD': 'VDD', 'VSS': 'VSS', 'WL': f'WL{row}',
                 'BL': f'BL{bit}', 'BLB': f'BLB{bit}'})
    put('decode', f'decoder_{depth}',
        {'VDD': 'VDD', 'VSS': 'VSS', 'PCLK': 'PCLK',
         **{f'A{i}': f'A{i}' for i in range(bits)},
         **{f'DEC{row}': f'DEC{row}' for row in range(depth)}})
    rails = {'VPWR': 'VDD', 'VPB': 'VDD', 'VGND': 'VSS', 'VNB': 'VSS'}
    for row in range(depth):
        put(f'qualify{row}', 'sky130_fd_sc_hd__and2_1',
            {'A': f'DEC{row}', 'B': 'WL_EN', 'X': f'ROW{row}', **rails})
        put(f'drive{row}', 'wl_driver',
            {'VDD': 'VDD', 'VSS': 'VSS', 'WL_IN': f'ROW{row}', 'WL': f'WL{row}'})
    for bit in range(8):
        put(f'complement{bit}', 'sky130_fd_sc_hd__inv_1',
            {'A': f'DIN{bit}', 'Y': f'DIN_B{bit}', **rails})
        pair = {'VDD': 'VDD', 'VSS': 'VSS', 'BL': f'BL{bit}', 'BLB': f'BLB{bit}'}
        put(f'precharge{bit}', 'precharge', {**pair, 'PRECH': 'PRECH'})
        put(f'write{bit}', 'write_driver',
            {**pair, 'DATA': f'DIN{bit}', 'DATA_B': f'DIN_B{bit}', 'WE': 'WE'})
        put(f'sense{bit}', 'sense_amp',
            {**pair, 'SCLK': 'SCLK', 'SA_OUT': f'DOUT{bit}', 'SA_OUTB': f'DOUT_B{bit}'})
    return {'name': f'sram_{depth}x8_phase_harness', 'rows': depth, 'bits': 8,
            'ports': ['VDD', 'VSS', *[f'A{i}' for i in range(bits)],
                      *[f'DIN{i}' for i in range(8)],
                      'PCLK', 'PRECH', 'SCLK', 'WE', 'WL_EN',
                      *[f'DOUT{i}' for i in range(8)]],
            'instances': instances}


def audit(design: dict) -> dict:
    depth = design['rows']
    if depth not in (8, 16, 32) or design['bits'] != 8:
        raise ValueError('Wrong dimension')
    instances = design['instances']
    names = [item['name'] for item in instances]
    if len(names) != len(set(names)):
        raise ValueError('Duplicate instance')
    counts = Counter(item['cell'] for item in instances)
    expected = {'bitcell_6t': depth * 8, f'decoder_{depth}': 1,
                'wl_driver': depth, 'sky130_fd_sc_hd__and2_1': depth,
                'sky130_fd_sc_hd__inv_1': 8, 'precharge': 8,
                'write_driver': 8, 'sense_amp': 8}
    if counts != expected:
        raise ValueError(f'Wrong instance inventory: {counts}')
    indexed = {item['name']: item for item in instances}
    for row in range(depth):
        for bit in range(8):
            pins = indexed[f'bit_r{row}_b{bit}']['pins']
            if (pins['WL'], pins['BL'], pins['BLB']) != (f'WL{row}', f'BL{bit}', f'BLB{bit}'):
                raise ValueError(f'Bitcell row/column alias at {row},{bit}')
        if indexed['decode']['pins'][f'DEC{row}'] != f'DEC{row}':
            raise ValueError(f'Decoder row {row} alias')
        if indexed[f'qualify{row}']['pins']['A'] != f'DEC{row}' or \
           indexed[f'qualify{row}']['pins']['X'] != f'ROW{row}' or \
           indexed[f'drive{row}']['pins']['WL_IN'] != f'ROW{row}' or \
           indexed[f'drive{row}']['pins']['WL'] != f'WL{row}':
            raise ValueError(f'Wordline row {row} alias')
    for bit in range(8):
        for role in ('precharge', 'write', 'sense'):
            pins = indexed[f'{role}{bit}']['pins']
            if pins['BL'] != f'BL{bit}' or pins['BLB'] != f'BLB{bit}':
                raise ValueError(f'Bitline column {bit} alias')
        if indexed[f'complement{bit}']['pins']['Y'] != f'DIN_B{bit}' or \
           indexed[f'sense{bit}']['pins']['SA_OUT'] != f'DOUT{bit}':
            raise ValueError(f'Data column {bit} alias')
    return {'status': 'STRUCTURAL_PASS', 'storage_bits': depth * 8,
            'rows': depth, 'columns': 8, 'instance_counts': dict(counts),
            'qualification': 'NOT_CHARACTERIZED'}


def emit(depth: int, output: Path) -> dict:
    leaves = phase2_core.selected_leaves()  # validates frozen source hashes
    design = graph(depth)
    proof = audit(design)
    output.mkdir(parents=True, exist_ok=False)
    definitions = []
    formals = {}
    for name in ('bitcell_6t', 'wl_driver', 'precharge', 'write_driver', 'sense_amp'):
        item = leaves[name]
        source = item['files'].get('netlist', item['files']['schematic'].with_suffix('.spice'))
        definitions.append(source.read_text())
        formals[name] = item['pins']
    definitions += [LEAF.read_text(), circuit(depth)]
    formals[f'decoder_{depth}'] = ['VDD', 'VSS', 'PCLK',
                                   *[f'A{i}' for i in range(depth.bit_length() - 1)],
                                   *[f'DEC{i}' for i in range(depth)]]
    hd = HD.read_text()
    for name in ('sky130_fd_sc_hd__inv_1', 'sky130_fd_sc_hd__and2_1'):
        definition = re.search(r'(?ms)^\.subckt ' + name + r' .*?^\.ends[^\n]*', hd)
        if not definition:
            raise ValueError(f'Missing standard cell {name}')
        text = definition.group(0)
        formals[name] = text.splitlines()[0].split()[2:]
        definitions.append(text + '\n')
    lines = ['.subckt ' + design['name'] + ' ' + ' '.join(design['ports'])]
    for item in design['instances']:
        pins = formals[item['cell']]
        if set(pins) != set(item['pins']):
            raise ValueError(f'Unbound formal pin in {item["name"]}')
        lines.append('X' + item['name'] + ' ' + ' '.join(item['pins'][pin] for pin in pins) +
                     ' ' + item['cell'])
    lines.append('.ends ' + design['name'])
    (output / 'core.spice').write_text('\n'.join(definitions + lines) + '\n')
    (output / 'graph.json').write_text(json.dumps(design, indent=2) + '\n')
    (output / 'topology.json').write_text(json.dumps(proof, indent=2) + '\n')
    manifest = {'status': 'STRUCTURAL_PASS', 'scope': 'phase_port_harness_only',
                'depth': depth, 'sources': {'keeper_2to4': sha(LEAF), 'hd_spice': sha(HD),
                                           'generator': sha(Path(__file__))},
                'outputs': {name: sha(output / name) for name in ('core.spice', 'graph.json', 'topology.json')},
                'physical_layout': False, 'qualification': 'NOT_CHARACTERIZED'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return proof


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('depth', type=int, choices=(8, 16, 32))
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(emit(args.depth, args.output), indent=2))


if __name__ == '__main__':
    main()

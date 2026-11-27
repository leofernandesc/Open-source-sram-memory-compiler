#!/usr/bin/env python3
"""Generate an isolated transistor-level predecoder experiment for 8/32 rows.

The selected 33-MOS 2-to-4 leaf is copied without editing. Upper predecode and
final row gates are exploratory CMOS; this is not a placed or extracted macro.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEAF = ROOT / 'cells/row_decoder/variants/keeper_0p84/row_decoder.spice'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mos(name: str, drain: str, gate: str, source: str, kind: str, width: float) -> str:
    model = 'pfet' if kind == 'p' else 'nfet'
    return (f'X{name} {drain} {gate} {source} '
            f'{"VDD" if kind == "p" else "VSS"} sky130_fd_pr__{model}_01v8 '
            f'L=0.15 W={width:g} nf=1 ad={width * .29:g} as={width * .29:g} '
            f'pd={2 * (width + .29):g} ps={2 * (width + .29):g} '
            f'nrd={.29 / width:g} nrs={.29 / width:g} m=1')


def inverter(name: str, output: str, signal: str) -> list[str]:
    return [mos(name + 'P', output, signal, 'VDD', 'p', 2),
            mos(name + 'N', output, signal, 'VSS', 'n', 1)]


def nand(name: str, output: str, inputs: list[str]) -> list[str]:
    lines = [mos(f'{name}P{i}', output, pin, 'VDD', 'p', 2)
             for i, pin in enumerate(inputs)]
    nodes = [output] + [f'{name}_S{i}' for i in range(1, len(inputs))] + ['VSS']
    lines.extend(mos(f'{name}N{i}', nodes[i], pin, nodes[i+1], 'n', len(inputs))
                 for i, pin in enumerate(inputs))
    return lines


def circuit(depth: int) -> str:
    if depth not in (8, 32):
        raise ValueError('Only the specified 8x8 and 32x8 configurations are supported')
    high_bits = 1 if depth == 8 else 3
    pins = ['VDD', 'VSS', 'PCLK', *[f'A{i}' for i in range(high_bits + 2)],
            *[f'DEC{i}' for i in range(depth)]]
    lines = [f'.subckt decoder_{depth} ' + ' '.join(pins),
             'XLOW VDD PCLK A0 A1 L0 L1 L3 L2 VSS row_decoder']
    for bit in range(2, high_bits + 2):
        lines += inverter(f'H{bit}', f'A{bit}B', f'A{bit}')
    for group in range(depth // 4):
        if depth == 8:
            literals = ['A2' if group else 'A2B']
        else:
            literals = [f'A{bit}' if (group >> (bit - 2)) & 1 else f'A{bit}B'
                        for bit in range(2, 5)]
        # Both old and new high-address groups must be off during precharge.
        # This masks the low decoder's finite PCLK-to-off tail while A2..A4 change.
        lines += nand(f'G{group}', f'G{group}N', [*literals, 'PCLK'])
        lines += inverter(f'G{group}', f'G{group}', f'G{group}N')
        selected = f'G{group}'
        for lane in range(4):
            row = 4 * group + lane
            lines += nand(f'R{row}', f'R{row}N', [f'L{lane}', selected])
            lines += inverter(f'R{row}', f'DEC{row}', f'R{row}N')
    lines.append(f'.ends decoder_{depth}')
    return '\n'.join(lines) + '\n'


def pwl(events: list[tuple[float, float]]) -> str:
    return 'PWL(' + ' '.join(f'{t:g}n {v:g}' for t, v in events) + ')'


def bench(depth: int, corner: str) -> str:
    if corner not in ('TT', 'SS', 'FF'):
        raise ValueError('Invalid corner')
    bits = 3 if depth == 8 else 5
    stop = 8 * depth + 1  # capture the release of the final selected row
    lines = [f'* Experimental {depth}x8 row decoder, no layout or PEX',
             f'.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" {corner.lower()}',
             '.include "row_decoder.spice"', '.include "candidate.spice"',
             '.temp 27', '.options method=gear reltol=1e-4 vabstol=1e-8 iabstol=1e-12',
             'VSS_SRC VSS 0 0', 'VDD_SRC VDD 0 PWL(0n 0 1n 1.8)']
    clock = [(0, 0)]
    for row in range(depth):
        t = 8 * row
        clock += [(t + 4, 0), (t + 4.05, 1.8), (t + 7.95, 1.8), (t + 8, 0)]
    lines.append('V_PCLK PCLK 0 ' + pwl(clock))
    for bit in range(bits):
        events = [(0, 0)]
        value = 0
        for row in range(1, depth):
            new = 1.8 if row & (1 << bit) else 0
            if new != value:
                events += [(8 * row + .1, value), (8 * row + .15, new)]
                value = new
        lines.append(f'V_A{bit} A{bit} 0 ' + pwl(events))
    ports = ['VDD', 'VSS', 'PCLK', *[f'A{i}' for i in range(bits)],
             *[f'DEC{i}' for i in range(depth)]]
    lines.append('XDUT ' + ' '.join(ports) + f' decoder_{depth}')
    lines.extend(f'C_LOAD{i} DEC{i} VSS 10f' for i in range(depth))
    lines += ['.control', 'set wr_singlescale', 'set wr_vecnames',
              f'tran 10p {stop}n 0 25p',
              'wrdata waveform.dat v(PCLK) ' + ' '.join(f'v(DEC{i})' for i in range(depth)),
              'quit', '.endc', '.end']
    return '\n'.join(lines) + '\n'


def prepare(depth: int, corner: str, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files = {'row_decoder.spice': LEAF.read_text(),
             'candidate.spice': circuit(depth), 'bench.spice': bench(depth, corner)}
    for name, contents in files.items():
        (output / name).write_text(contents)
    manifest = {'status': 'EXPERIMENTAL_PREPARED', 'depth': depth, 'corner': corner,
                'source_leaf': str(LEAF.relative_to(ROOT)), 'source_leaf_sha256': sha(LEAF),
                'generator_sha256': sha(Path(__file__)),
                'inputs': {name: sha(output / name) for name in files},
                'qualification': 'NOT_CHARACTERIZED', 'physical_layout': False}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('depth', type=int, choices=(8, 32))
    parser.add_argument('corner', choices=('TT', 'SS', 'FF'))
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.depth, args.corner, args.output)
    print(args.output)


if __name__ == '__main__':
    main()

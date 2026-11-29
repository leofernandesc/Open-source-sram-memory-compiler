#!/usr/bin/env python3
"""Prepare a hash-bound write/read phase fixture for the 8/16/32-row harness.

Ideal phase sources and the legacy selected sense leaf make this a diagnostic,
not public-macro qualification. Run serially after the current P5 simulator.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
HD = Path('/opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice')


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def selected_rows(depth: int, rows: list[int] | None = None) -> list[int]:
    result = list(range(depth)) if rows is None else list(rows)
    if not result or len(set(result)) != len(result) or any(row < 0 or row >= depth for row in result):
        raise ValueError('Rows must be unique addresses within the selected depth')
    return result


def make_deck(depth: int, corner: str, rows: list[int] | None = None,
              solver: str = 'sparse') -> tuple[str, list[dict]]:
    rows = selected_rows(depth, rows)
    if solver not in ('sparse', 'klu'):
        raise ValueError('Unsupported solver')
    bits = depth.bit_length() - 1
    # Every row is written before any read; alternate patterns stress both
    # polarities and every bitline. No storage initial condition is imposed.
    word = lambda row: (0xA7 ^ ((row * 37) & 0xFF))
    cycles = [('write', row, word(row)) for row in rows]
    cycles += [('read', row, word(row)) for row in rows]
    cycles += [('idle', 0, 0)] * 2
    cycles += [('read', row, word(row)) for row in reversed(rows)]
    signals = {name: [(0., 0.)] for name in
               ('CLK', 'PCLK', 'PRECH', 'SCLK', 'WE', 'WL_EN')}
    signals.update({f'A{bit}': [(0., 0.)] for bit in range(bits)})
    signals.update({f'DIN{bit}': [(0., 0.)] for bit in range(8)})

    def event(name: str, instant: float, value: float) -> None:
        previous = signals[name][-1][1]
        signals[name].extend([(instant, previous), (instant + .05, value)])

    samples = []
    for index, (operation, row, data) in enumerate(cycles):
        t = 10 + 20 * index
        for bit in range(bits):
            event(f'A{bit}', t - 2, (row >> bit) & 1)
        for bit in range(8):
            event(f'DIN{bit}', t - 2, (data >> bit) & 1)
        event('CLK', t, 1)
        event('CLK', t + 10, 0)
        if operation != 'idle':
            event('PRECH', t + .2, 1)
            event('PRECH', t + 10.5, 0)
            event('PCLK', t + 1, 1)
            event('PCLK', t + 9, 0)
            event('WL_EN', t + 1.5, 1)
            event('WL_EN', t + 9, 0)
            if operation == 'write':
                event('WE', t + .5, 1)
                event('WE', t + 9, 0)
            else:
                event('SCLK', t + 6, 1)
                event('SCLK', t + 11, 0)
        samples.append({'operation': operation, 'row': row,
                        'expected': data, 'sample_ns': t + 10.4})
    ports = ['VDD', 'VSS', *[f'A{i}' for i in range(bits)],
             *[f'DIN{i}' for i in range(8)],
             'PCLK', 'PRECH', 'SCLK', 'WE', 'WL_EN',
             *[f'DOUT{i}' for i in range(8)]]
    lines = [f'* {depth}x8 ideal-phase diagnostic, not qualified SRAM',
             f'.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" {corner.lower()}',
             '.include "core.spice"', '.include "capture_ff.spice"',
             '.temp 27', '.options method=gear reltol=1e-4 vabstol=1e-8 iabstol=1e-12',
             'VSS_SRC VSS 0 0', 'VDD_SRC VDD 0 PWL(0 0 1n 1.8)']
    if solver == 'klu':
        lines.append('.options klu')
    for name, events in signals.items():
        lines.append(f'V_{name} {name} 0 PWL(' +
                     ' '.join(f'{t:.6g}n {value * 1.8:.6g}' for t, value in events) + ')')
    lines.append('XCORE ' + ' '.join(ports) + f' sram_{depth}x8_phase_harness')
    lines.append('XCLKINV CLK VSS VSS VDD VDD CLKB sky130_fd_sc_hd__inv_1')
    for bit in range(8):
        lines.append(f'XFF{bit} CLKB DOUT{bit} VSS VSS VDD VDD Q{bit} sky130_fd_sc_hd__dfxtp_1')
        lines.append(f'C_Q{bit} Q{bit} VSS 1f')
    lines.extend(['.save ' + ' '.join(f'v(Q{bit})' for bit in range(8)),
                  '.control', 'set noaskquit', 'set wr_singlescale', 'set wr_vecnames',
                  'set num_threads=1',
                  f'tran 10p {10 + 20 * len(cycles)}n 0 10p',
                  'wrdata waveform.dat ' + ' '.join(f'v(Q{bit})' for bit in range(8)),
                  'quit', '.endc', '.end'])
    return '\n'.join(lines) + '\n', samples


def prepare(depth: int, corner: str, output: Path, rows: list[int] | None = None,
            solver: str = 'sparse', harness: Path | None = None) -> None:
    if depth not in (8, 16, 32) or corner not in ('TT', 'SS', 'FF'):
        raise ValueError('Unsupported dimension/corner')
    rows = selected_rows(depth, rows)
    source = harness if harness is not None else ROOT / 'build/phase6_harness_20261127' / f'{depth}x8'
    manifest = json.loads((source / 'manifest.json').read_text())
    if manifest['status'] != 'STRUCTURAL_PASS' or manifest['depth'] != depth:
        raise ValueError('Harness is not ready')
    if any(sha(source / name) != digest for name, digest in manifest['outputs'].items()):
        raise ValueError('Harness hash mismatch')
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(source / 'core.spice', output / 'core.spice')
    hd = HD.read_text()
    match = re.search(r'(?ms)^\.subckt sky130_fd_sc_hd__dfxtp_1 .*?^\.ends[^\n]*', hd)
    if not match:
        raise ValueError('Missing capture flop')
    (output / 'capture_ff.spice').write_text(match.group(0) + '\n')
    deck, samples = make_deck(depth, corner, rows, solver)
    (output / 'bench.spice').write_text(deck)
    (output / 'samples.json').write_text(json.dumps(samples, indent=2) + '\n')
    (output / 'manifest.json').write_text(json.dumps({
        'status': 'PREPARED', 'scope': 'IDEAL_PHASE_DIAGNOSTIC',
        'depth': depth, 'corner': corner, 'selected_rows': rows,
        'solver': solver, 'saved_vectors': [f'v(Q{bit})' for bit in range(8)],
        'coverage': 'FULL' if len(rows) == depth else 'SUBSET',
        'source_manifest_sha256': sha(source / 'manifest.json'),
        'inputs': {name: sha(output / name) for name in
                   ('core.spice', 'capture_ff.spice', 'bench.spice', 'samples.json')},
        'qualification': 'NOT_CHARACTERIZED'}, indent=2) + '\n')


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('depth', type=int, choices=(8, 16, 32))
    parser.add_argument('corner', choices=('TT', 'SS', 'FF'))
    parser.add_argument('output', type=Path)
    parser.add_argument('--rows', nargs='+', type=int, help='Diagnostic subset of row addresses; default is all rows')
    parser.add_argument('--solver', choices=('sparse', 'klu'), default='sparse')
    parser.add_argument('--harness', type=Path, help='Explicit hash-bound source harness directory')
    args = parser.parse_args()
    prepare(args.depth, args.corner, args.output, args.rows, args.solver, args.harness)
    print(args.output)


if __name__ == '__main__':
    main()

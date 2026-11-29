#!/usr/bin/env python3
"""Exercise captured addresses and real v6 public control in dimensional schematics."""
from __future__ import annotations

import argparse
import fcntl
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from phase6_public_candidate import ROOT, audit_core, ports, sha
from phase6_harness_functional import selected_rows

MODEL_HASHES = ROOT / 'build/phase3/p5_control_long_probe_20261129/OEb/SS/model_hashes.json'
GATE_NETS = ['n67', 'n66', 'n65', 'n64', 'n63', 'n62', 'n61', 'n19']


def make_deck(depth: int, corner: str, rows: list[int], solver: str) -> tuple[str, dict]:
    rows = selected_rows(depth, rows)
    bits = depth.bit_length() - 1
    # Distinct row payloads, followed by reverse-order complements and reads.
    word = lambda row: (0xA7 ^ (row * 37)) & 0xff
    cycles = [('idle', 0, 0)] * 2
    cycles += [('write', row, word(row)) for row in rows]
    cycles += [('read', row, word(row)) for row in rows]
    cycles += [('idle', 0, 0)]
    cycles += [('write', row, word(row) ^ 255) for row in reversed(rows)]
    cycles += [('read', row, word(row) ^ 255) for row in reversed(rows)]
    cycles += [('idle', 0, 0)]
    signals = {name: [(0., int(name in ('CSb', 'OEb', 'WEb')))]
               for name in ['CLK', 'CSb', 'OEb', 'WEb', 'HOST_EN', 'WEAK_EN',
                            *[f'ADDR{i}' for i in range(bits)], *[f'HOST{i}' for i in range(8)]]}

    def event(name: str, instant: float, value: int) -> None:
        previous = signals[name][-1][1]
        if previous != value:
            signals[name].extend([(instant, previous), (instant + .05, value)])

    records = []
    for index, (operation, address, data) in enumerate(cycles):
        rise = 10 + index * 20
        for pin, value in [('CSb', int(operation == 'idle')), ('OEb', int(operation != 'read')),
                           ('WEb', int(operation != 'write'))]:
            event(pin, rise - 3, value)
        for bit in range(bits):
            event(f'ADDR{bit}', rise - 3, (address >> bit) & 1)
        for bit in range(8):
            event(f'HOST{bit}', rise - 2.5, (data >> bit) & 1)
        event('HOST_EN', rise - 2, int(operation == 'write'))
        event('WEAK_EN', rise - 1.5, int(operation == 'idle'))
        event('CLK', rise, 1)
        event('CLK', rise + 10, 0)
        # Native plateau windows after capture and before the following control edge.
        records.append({'operation': operation, 'address': address, 'expected': data,
                        'rise_ns': rise, 'sample_start_ns': rise + 12, 'sample_end_ns': rise + 15})
        if operation == 'write':
            event('HOST_EN', rise + 15.5, 0)
        if operation == 'idle':
            event('WEAK_EN', rise + 15.5, 0)
    stop = 20 * len(cycles) + 10
    lines = [f'* {depth}x8 exploratory public schematic; real mapped v6 control',
             f'.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" {corner.lower()}',
             '.include "core.spice"', '.temp 27',
             '.options method=gear reltol=1e-4 vabstol=1e-8 iabstol=1e-12',
             'VSS_SRC VSS 0 0', 'VDD_SRC VDD 0 PWL(0 0 1n 1.8)',
             '.model HOST_SWITCH sw ron=1 roff=1e12 vt=.9 vh=.1',
             '.model WEAK_SWITCH sw ron=1k roff=1e12 vt=.9 vh=.1']
    if solver == 'klu':
        lines.append('.options klu')
    for name, values in signals.items():
        # Start with supplies at zero, avoiding DC inputs above the initial VDD.
        if values[0][1]:
            values = [(0., 0), (1., 1), *values[1:]]
        lines.append(f'V_{name} {name} 0 PWL(' +
                     ' '.join(f'{instant:g}n {value * 1.8:g}' for instant, value in values) + ')')
    lines.append('XDUT ' + ' '.join(ports(depth)) + f' sram_{depth}x8_wrapper')
    for bit in range(8):
        lines += [f'S_HOST{bit} HOST{bit} DATA{bit} HOST_EN 0 HOST_SWITCH',
                  f'S_WEAK{bit} HOST{bit} DATA{bit} WEAK_EN 0 WEAK_SWITCH',
                  f'C_LOAD{bit} DATA{bit} 0 10f']
    vectors = ['v(HOST_EN)', 'v(WEAK_EN)', *[f'v(DATA{i})' for i in range(8)],
               *[f'v(xdut.{net})' for net in GATE_NETS],
               *[f'v(xdut.xmapped12740.WL{i})' for i in range(depth)]]
    lines += ['.save ' + ' '.join(vectors), '.control', 'set noaskquit',
              'set wr_singlescale', 'set wr_vecnames', 'set num_threads=1',
              f'tran 10p {stop}n 0 25p', 'wrdata waveform.dat ' + ' '.join(vectors),
              'quit', '.endc', '.end']
    return '\n'.join(lines) + '\n', {'cycles': records, 'rows': rows, 'stop_ns': stop,
                                       'vectors': vectors, 'coverage': 'FULL' if len(rows) == depth else 'SUBSET'}


def prepare(source: Path, output: Path, corner: str, rows: list[int] | None, solver: str) -> None:
    manifest = json.loads((source / 'manifest.json').read_text())
    depth = manifest['depth']
    if sha(source / 'core.spice') != manifest['core_sha256']:
        raise ValueError('Core hash mismatch')
    audit_core((source / 'core.spice').read_text(), depth)
    deck, plan = make_deck(depth, corner, selected_rows(depth, rows), solver)
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(source / 'core.spice', output / 'core.spice')
    shutil.copyfile(MODEL_HASHES, output / 'model_hashes.json')
    (output / 'bench.spice').write_text(deck)
    (output / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    info = {'status': 'PREPARED', 'depth': depth, 'corner': corner, 'solver': solver,
            'coverage': plan['coverage'], 'physical_identity': None, 'qualification': 'NOT_CHARACTERIZED',
            'inputs': {name: sha(output / name) for name in ('core.spice', 'model_hashes.json', 'bench.spice', 'plan.json')},
            'generator_sha256': sha(Path(__file__))}
    (output / 'manifest.json').write_text(json.dumps(info, indent=2) + '\n')
    print(f'Prepared {output}: {len(plan["cycles"])} cycles, {plan["stop_ns"]} ns', flush=True)


def validate(folder: Path) -> tuple[dict, dict]:
    info = json.loads((folder / 'manifest.json').read_text())
    if any(sha(folder / name) != expected for name, expected in info['inputs'].items()):
        raise ValueError('Input hash mismatch')
    return info, json.loads((folder / 'plan.json').read_text())


def audit(folder: Path) -> dict:
    info, plan = validate(folder)
    receipt = json.loads((folder / 'receipt.json').read_text())
    log = (folder / 'ngspice.log').read_text(errors='replace')
    if receipt['returncode'] != 0 or receipt['log_sha256'] != sha(folder / 'ngspice.log') or \
       receipt.get('waveform_sha256') != sha(folder / 'waveform.dat') or \
       'ngspice-44.2 done' not in log or re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)', log, re.I | re.M):
        raise ValueError('Incomplete simulation or receipt')
    with (folder / 'waveform.dat').open() as stream:
        if [token.lower() for token in stream.readline().split()] != ['time', *[v.lower() for v in plan['vectors']]]:
            raise ValueError('Unexpected waveform header')
        samples = [[float(token) for token in line.split()] for line in stream]
    if not samples or any(len(row) != 1 + len(plan['vectors']) or not all(map(math.isfinite, row)) for row in samples):
        raise ValueError('Invalid native samples')
    if any(b[0] <= a[0] for a, b in zip(samples, samples[1:])) or samples[-1][0] < (plan['stop_ns'] - .025) * 1e-9:
        raise ValueError('Incomplete or nonmonotonic waveform')
    overlap = sum(sum(v >= .9 for v in row[19:]) > 1 for row in samples)
    results = []
    for cycle in plan['cycles']:
        window = [row for row in samples if cycle['sample_start_ns'] <= row[0] * 1e9 <= cycle['sample_end_ns']]
        if len(window) < 3:
            raise ValueError('Insufficient native plateau samples')
        operation = cycle['operation']
        expected = cycle['expected']
        bits_ok = [all((row[3 + bit] >= 1.44 if expected & (1 << bit) else row[3 + bit] <= .36)
                       for row in window) for bit in range(8)]
        gate_ok = all(all((gate <= .36 if operation == 'read' else gate >= 1.44) for gate in row[11:19]) for row in window)
        ownership_ok = all((row[1] >= 1.44 if operation == 'write' else row[1] <= .36) and
                           (row[2] >= 1.44 if operation == 'idle' else row[2] <= .36) for row in window)
        rise = cycle['rise_ns']
        evaluation = [row for row in samples if rise + 1 <= row[0] * 1e9 <= rise + 9]
        selected_ok = bool(evaluation) and all(
            all(v < .9 or (operation != 'idle' and i == cycle['address']) for i, v in enumerate(row[19:]))
            for row in evaluation) and (operation == 'idle' or any(row[19 + cycle['address']] >= 1.44 for row in evaluation))
        results.append({**cycle, 'native_samples': len(window), 'bits_ok': bits_ok,
                        'gate_ok': gate_ok, 'ownership_ok': ownership_ok, 'selected_row_ok': selected_ok,
                        'pass': all(bits_ok) and gate_ok and ownership_ok and selected_ok})
    reads = [r for r in results if r['operation'] == 'read']
    passed = not overlap and all(r['pass'] for r in results)
    report = {'status': 'PASS_PUBLIC_SCHEMATIC' if passed else 'FAIL_PUBLIC_SCHEMATIC',
              'depth': info['depth'], 'corner': info['corner'], 'coverage': plan['coverage'],
              'read_bits_passed': sum(sum(r['bits_ok']) for r in reads), 'read_bits_total': len(reads) * 8,
              'overlap_samples': overlap, 'cycles_passed': sum(r['pass'] for r in results),
              'cycles_total': len(results), 'cycles': results, 'qualification': 'NOT_CHARACTERIZED',
              'physical_identity': None, 'receipt_sha256': sha(folder / 'receipt.json')}
    with (folder / 'audit.json').open('x') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'cycles'}), flush=True)
    return report


def run(folder: Path, timeout: int) -> None:
    info, _ = validate(folder)
    for name, expected in json.loads((folder / 'model_hashes.json').read_text()).items():
        if sha(Path(name)) != expected:
            raise ValueError(f'PDK model hash mismatch: {name}')
    with (ROOT / 'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if any((folder / name).exists() for name in ('receipt.json', 'ngspice.log', 'waveform.dat', 'audit.json')):
            raise FileExistsError('Attempt already exists')
        simulator = Path(shutil.which('ngspice'))
        started = time.time()
        with (folder / 'ngspice.log').open('xb') as log:
            try:
                result = subprocess.run([str(simulator), '-n', '-b', 'bench.spice'], cwd=folder,
                                        stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                        timeout=timeout, env={**os.environ, 'OMP_NUM_THREADS': '1'})
                code = result.returncode
            except subprocess.TimeoutExpired:
                code = 124
        receipt = {'returncode': code, 'elapsed_s': time.time() - started,
                   'timeout_s': timeout, 'manifest_sha256': sha(folder / 'manifest.json'),
                   'simulator_sha256': sha(simulator), 'runner_sha256': sha(Path(__file__)),
                   'log_sha256': sha(folder / 'ngspice.log'), 'waveform_sha256':
                   sha(folder / 'waveform.dat') if (folder / 'waveform.dat').exists() else None}
        with (folder / 'receipt.json').open('x') as stream:
            json.dump(receipt, stream, indent=2)
            stream.write('\n')
        if code != 0:
            raise RuntimeError(f'Simulator exit {code}')
        if audit(folder)['status'] != 'PASS_PUBLIC_SCHEMATIC':
            raise RuntimeError('Public schematic audit failed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    p = actions.add_parser('prepare')
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('corner', choices=('TT', 'SS', 'FF'))
    p.add_argument('--rows', type=int, nargs='+')
    p.add_argument('--solver', choices=('sparse', 'klu'), default='klu')
    p = actions.add_parser('run')
    p.add_argument('folder', type=Path)
    p.add_argument('--timeout', type=int, default=1800)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.source, args.output, args.corner, args.rows, args.solver)
    else:
        run(args.folder, args.timeout)

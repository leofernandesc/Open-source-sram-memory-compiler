#!/usr/bin/env python3
"""Audit isolated 8/16/32-row transistor decoder waveforms against pinned inputs."""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
from pathlib import Path
import re


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def voltage(rows: list[list[float]], times: list[float], instant_ns: float, column: int) -> float:
    instant = instant_ns * 1e-9
    index = bisect.bisect_left(times, instant)
    if index == 0 or index >= len(rows):
        raise ValueError('Sampling outside the complete waveform')
    a, b = rows[index - 1], rows[index]
    fraction = (instant - a[0]) / (b[0] - a[0])
    return a[column] + fraction * (b[column] - a[column])


def crossing(rows: list[list[float]], column: int, start_ns: float, stop_ns: float,
             upward: bool) -> float:
    for a, b in zip(rows, rows[1:]):
        if b[0] < start_ns * 1e-9 or a[0] > stop_ns * 1e-9:
            continue
        left, right = a[column], b[column]
        if (left < .9 <= right) if upward else (left > .9 >= right):
            instant_ns = (a[0] + (.9 - left) / (right - left) * (b[0] - a[0])) * 1e9
            if start_ns <= instant_ns <= stop_ns:
                return instant_ns
    raise ValueError(f'Missing 50% crossing on column {column}')


def audit(folder: Path) -> dict:
    manifest = json.loads((folder / 'manifest.json').read_text())
    if manifest['status'] != 'EXPERIMENTAL_PREPARED' or manifest['depth'] not in (8, 16, 32):
        raise ValueError('Unexpected experiment identity')
    if any(sha(folder / name) != digest for name, digest in manifest['inputs'].items()):
        raise ValueError('Input hash mismatch')
    depth = manifest['depth']
    log = (folder / 'ngspice.log').read_text(errors='replace')
    if re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)', log, re.I | re.M):
        raise ValueError('Simulator error')
    if 'ngspice-44.2 done' not in log or 'No. of Data Rows' not in log:
        raise ValueError('Incomplete simulator log')
    with (folder / 'waveform.dat').open() as stream:
        header = stream.readline().split()
        expected = ['time', 'v(PCLK)', *[f'v(DEC{i})' for i in range(depth)]]
        if header != expected:
            raise ValueError('Unexpected waveform columns')
        rows = [[float(value) for value in line.split()] for line in stream]
    if len(rows) < depth * 10 or any(len(row) != depth + 2 or
                                    not all(math.isfinite(value) for value in row) for row in rows):
        raise ValueError('Invalid waveform samples')
    times = [row[0] for row in rows]
    if any(b <= a for a, b in zip(times, times[1:])) or times[-1] < depth * 8e-9 - 1e-12:
        raise ValueError('Nonmonotonic or incomplete waveform')
    for row in rows:
        asserted = [index for index, value in enumerate(row[2:]) if value >= .9]
        if len(asserted) > 1:
            raise ValueError(f'Overlapping active rows at {row[0] * 1e9:.6f}ns: {asserted}')
    extrema = []
    for address in range(depth):
        idle = 8 * address + 3
        active = 8 * address + 7
        if voltage(rows, times, idle, 1) > .36 or voltage(rows, times, active, 1) < 1.44:
            raise ValueError(f'PCLK state wrong for address {address}')
        idle_values = [voltage(rows, times, idle, col + 2) for col in range(depth)]
        active_values = [voltage(rows, times, active, col + 2) for col in range(depth)]
        if any(value > .36 for value in idle_values):
            raise ValueError(f'Precharge row asserted at address {address}')
        if active_values[address] < 1.44 or any(value > .36 for col, value in enumerate(active_values)
                                                    if col != address):
            raise ValueError(f'Incorrect active row at address {address}')
        extrema.append({'address': address, 'selected_v': active_values[address],
                        'max_unselected_v': max(value for col, value in enumerate(active_values)
                                                if col != address)})
    plateau_counts = {'precharge': 0, 'evaluation': 0}
    min_plateau_selected = math.inf
    max_plateau_wrong = -math.inf
    for row in rows:
        address = int(row[0] * 1e9 // 8)
        if address >= depth:
            continue
        phase_ns = row[0] * 1e9 - 8 * address
        if 1.5 <= phase_ns <= 3.8:
            plateau_counts['precharge'] += 1
            if max(row[2:]) > .36:
                raise ValueError(f'Precharge plateau asserted at address {address}')
        if 5.5 <= phase_ns <= 7.8:
            plateau_counts['evaluation'] += 1
            selected = row[address + 2]
            wrong = max(value for index, value in enumerate(row[2:]) if index != address)
            min_plateau_selected = min(min_plateau_selected, selected)
            max_plateau_wrong = max(max_plateau_wrong, wrong)
            if selected < 1.44 or wrong > .36:
                raise ValueError(f'Evaluation plateau invalid at address {address}')
    if min(plateau_counts.values()) < depth * 10:
        raise ValueError('Insufficient native plateau coverage')
    rise_delays = []
    fall_delays = []
    for address in range(depth):
        start = 8 * address
        clk_rise = crossing(rows, 1, start + 4, start + 4.1, True)
        dec_rise = crossing(rows, address + 2, start + 4, start + 7.8, True)
        clk_fall = crossing(rows, 1, start + 7.95, start + 8.1, False)
        dec_fall = crossing(rows, address + 2, start + 7.95, start + 8.8, False)
        rise_delays.append(dec_rise - clk_rise)
        fall_delays.append(dec_fall - clk_fall)
    return {'status': 'PASS_EXPLORATORY', 'depth': depth, 'corner': manifest['corner'],
            'samples': len(rows), 'checked_addresses': depth,
            'minimum_selected_v': min(item['selected_v'] for item in extrema),
            'maximum_unselected_v': max(item['max_unselected_v'] for item in extrema),
            'plateau_samples': plateau_counts,
            'minimum_plateau_selected_v': min_plateau_selected,
            'maximum_plateau_wrong_v': max_plateau_wrong,
            'pclk_to_row_rise_ns': [min(rise_delays), max(rise_delays)],
            'pclk_to_row_fall_ns': [min(fall_delays), max(fall_delays)],
            'waveform_sha256': sha(folder / 'waveform.dat'),
            'log_sha256': sha(folder / 'ngspice.log'), 'input_manifest_sha256': sha(folder / 'manifest.json'),
            'qualification': 'NOT_CHARACTERIZED', 'physical_layout': manifest.get('physical_layout', False)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    result = audit(args.folder)
    (args.folder / 'audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Extend the isolated v2 control probe without changing its preceding read."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import shutil

from phase3_p5_control_pilot import parse_pwl, require, validate_prepared
from phase3_p5_power_quiet import sha

SHIFT_NS = 5.0
EXTEND_NS = 3.0
SPLIT_NS = 147.0
OLD_STOP_NS = 166.95
STOP_NS = OLD_STOP_NS + SHIFT_NS + EXTEND_NS


def extend_events(events):
    require([e['cycle'] for e in events] == [6, 7], 'Unexpected v2 events')
    extended = copy.deepcopy(events)
    second = extended[1]
    for key, value in second.items():
        if key.endswith('_ns'):
            second[key] = value + SHIFT_NS
    for key, value in second['calibration'].items():
        if key.endswith('_ns'):
            second['calibration'][key] = value + SHIFT_NS
    for event in extended:
        event['calibration']['weak_off_ns'] += EXTEND_NS
    return extended


def extend_deck(source, events):
    lines = []
    for line in source.splitlines():
        if line.startswith('V_') and ' PWL(' in line:
            prefix, points = parse_pwl(line)
            before = [p for p in points if p[0] < SPLIT_NS]
            after = [p for p in points if p[0] >= SPLIT_NS]
            require(before and after and before[-1][1] == after[0][1], 'Nonconstant split interval')
            require(points[-1][0] == OLD_STOP_NS, 'Unexpected source stop')
            shifted = [(t + (SHIFT_NS if t >= SPLIT_NS else 0), v) for t, v in points]
            if prefix.startswith('V_HOST_WEAK_EN '):
                for event in events:
                    off = event['calibration']['weak_off_ns'] + (SHIFT_NS if event['cycle'] == 7 else 0)
                    for t, v in ((off, 1.8), (off + .05, 0.)):
                        matches = [i for i, p in enumerate(shifted) if abs(p[0]-t) < 1e-8 and p[1] == v]
                        require(len(matches) == 1, 'Missing weak-probe end transition')
                        shifted[matches[0]] = (t + EXTEND_NS, v)
            shifted[-1] = (STOP_NS, shifted[-1][1])
            line = prefix + 'PWL(' + ' '.join(f'{t:.9g}n {v:g}' for t, v in shifted) + ')'
            parse_pwl(line)
        elif line == f'tran 10p {OLD_STOP_NS:g}n 0 25p':
            line = f'tran 10p {STOP_NS:g}n 0 25p'
        lines.append(line)
    deck = '\n'.join(lines) + '\n'
    require(deck.count(f'tran 10p {STOP_NS:g}n 0 25p') == 1, 'Unexpected transient')
    return deck


def prepare(source, output):
    pre = validate_prepared(source)
    require(pre['stop_ns'] == OLD_STOP_NS, 'Expected v2 stop')
    events = json.loads((source/'events.json').read_text())
    deck = extend_deck((source/'bench.spice').read_text(), events)
    extended = extend_events(events)
    output.mkdir(parents=True, exist_ok=False)
    for name in ('binding.spice', 'fabric.spice', 'model_hashes.json', 'probes.json'):
        shutil.copyfile(source/name, output/name)
    (output/'bench.spice').write_text(deck)
    (output/'events.json').write_text(json.dumps(extended, indent=2)+'\n')
    receipt = {**pre, 'stop_ns': STOP_NS,
               'conditions': {**pre['conditions'], 'stop_ns': STOP_NS,
                              'clock_low_extension_ns': SHIFT_NS, 'weak_probe_extension_ns': EXTEND_NS},
               'v2_preflight_sha256': sha(source/'preflight.json'),
               'v2_bench_sha256': sha(source/'bench.spice'),
               'extension_runner_sha256': sha(Path(__file__)),
               'input_hashes': {p.name: sha(p) for p in output.iterdir()}}
    (output/'preflight.json').write_text(json.dumps(receipt, indent=2)+'\n')
    validate_prepared(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.source, args.output)

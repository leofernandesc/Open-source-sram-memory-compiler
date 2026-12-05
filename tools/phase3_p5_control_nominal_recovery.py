#!/usr/bin/env python3
"""Prepare a nominal-clock SS control probe with an earlier mask pulse."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import shutil

from phase3_p5_control_pilot import parse_pwl, require, validate_prepared
from phase3_p5_power_quiet import sha

ADVANCE_NS = 0.5


def advance_mask(deck, events, control):
    require([event['cycle'] for event in events] == [6, 7], 'Unexpected events')
    updated = copy.deepcopy(events)
    lines = deck.splitlines()
    matches = [index for index, line in enumerate(lines)
               if line.startswith(f'V_{control} {control} 0 PWL(')]
    require(len(matches) == 1, 'Expected exactly one control stimulus')
    index = matches[0]
    prefix, points = parse_pwl(lines[index])
    for event in updated:
        cal = event['calibration']
        for key in ('mask_ns', 'restore_ns'):
            edge = cal[key]
            for instant in (edge, edge + .05):
                hits = [i for i, (t, _) in enumerate(points) if abs(t-instant) < 1e-8]
                require(len(hits) == 1, 'Missing unique control edge endpoint')
                i = hits[0]
                t, value = points[i]
                points[i] = (t - ADVANCE_NS, value)
            cal[key] -= ADVANCE_NS
        require(cal['weak_on_ns'] + .05 < cal['mask_ns'] < cal['restore_ns'] < cal['weak_off_ns'],
                'Invalid probe event order')
    lines[index] = prefix + 'PWL(' + ' '.join(f'{t:.9g}n {v:g}' for t, v in points) + ')'
    parse_pwl(lines[index])
    return '\n'.join(lines) + '\n', updated


def prepare(source, output):
    pre = validate_prepared(source)
    conditions = pre['conditions']
    require(pre['corner'] == 'SS' and pre['stop_ns'] == 166.95 and
            conditions['period_ns'] == 20 and conditions['clock_high_ns'] == 10,
            'Expected nominal SS source')
    events = json.loads((source/'events.json').read_text())
    deck, updated = advance_mask((source/'bench.spice').read_text(), events, pre['control'])
    output.mkdir(parents=True, exist_ok=False)
    for name in ('binding.spice', 'fabric.spice', 'model_hashes.json', 'probes.json'):
        shutil.copyfile(source/name, output/name)
    (output/'bench.spice').write_text(deck)
    (output/'events.json').write_text(json.dumps(updated, indent=2)+'\n')
    receipt = {**pre, 'conditions': {**conditions, 'control_mask_advance_ns': ADVANCE_NS},
               'nominal_source_preflight_sha256': sha(source/'preflight.json'),
               'nominal_source_bench_sha256': sha(source/'bench.spice'),
               'recovery_runner_sha256': sha(Path(__file__)),
               'input_hashes': {p.name: sha(p) for p in output.iterdir()}}
    (output/'preflight.json').write_text(json.dumps(receipt, indent=2)+'\n')
    validate_prepared(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.source, args.output)

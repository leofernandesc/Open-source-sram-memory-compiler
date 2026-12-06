#!/usr/bin/env python3
"""Versioned diagnostic of the write ADDR pilot's ownership witness."""
from __future__ import annotations

import argparse
from bisect import bisect_left
import json
import math
from pathlib import Path
import re
import shutil

import phase3_p5_write_addr as base
from phase3_p5_control_pilot import parse_pwl, value_at, require
from review_phase3_bus_ss import (
    Trace, OUTPUT_ENABLES, HIGH, LOW, CONTROL_ON, CONTROL_OFF,
    bounded_current, currents, ge, le,
)

CASE = ('TT', 0, 'rise', 'setup', 1000)
PRECHARGE_WORD = base.PAYLOAD ^ 0xff
START, SETTLED_REQUEST, WEAK_OPEN, RESTORE_START, RESTORE_END = (
    247.85, 247.90, 248.40, 260., 260.05,
)


def change_deck(text):
    lines, changed = [], set()
    for line in text.splitlines():
        name = line.split(maxsplit=1)[0] if line.strip() else ''
        if re.fullmatch(r'V_WPAY[0-7]', name):
            prefix, points = parse_pwl(line)
            bit = int(name[-1])
            original = value_at(points, START)
            require(value_at(points, RESTORE_END) == original and
                    not any(START <= t <= RESTORE_END for t, _ in points),
                    'Unexpected source weak payload transition')
            complement = base.data.rail(PRECHARGE_WORD, bit)
            points = [(t, v) for t, v in points if t < START] + [
                (START, original), (SETTLED_REQUEST, complement),
                (RESTORE_START, complement), (RESTORE_END, original),
            ] + [(t, v) for t, v in points if t > RESTORE_END]
            line = prefix + 'PWL(' + ' '.join(f'{t:.9f}n {v:g}' for t, v in points) + ')'
            parse_pwl(line)
            changed.add(name)
        lines.append(line)
    require(changed == {f'V_WPAY{i}' for i in range(8)}, 'Unexpected weak payload sources')
    return '\n'.join(lines) + '\n'


def validate_original(original):
    pre = base.validate(original)
    require(tuple(pre[k] for k in ('corner', 'pin', 'direction', 'mode', 'offset_ps')) == CASE,
            'Wrong original pilot')
    expected = base.make_deck((base.SOURCE / 'TT' / 'bench.spice').read_text(),
                              json.loads((original / 'probes.json').read_text()), *CASE[1:])
    require((original / 'bench.spice').read_text() == expected, 'Original deck differs from generator')
    return pre


def provenance(original):
    return dict(qualification='DIAGNOSTIC_ONLY', original_preflight_sha256=base.sha(original/'preflight.json'),
                original_bench_sha256=base.sha(original/'bench.spice'),
                generator_sha256=base.sha(Path(__file__)), precharge_word=PRECHARGE_WORD,
                window_ns=[START, SETTLED_REQUEST, WEAK_OPEN, RESTORE_START, RESTORE_END])


def prepare(original, output):
    pre = validate_original(original)
    require(output.is_relative_to(base.ROOT/'build') and not output.is_relative_to(original),
            'Diagnostic output must be a separate build directory')
    output.mkdir(parents=True, exist_ok=False)
    for name in pre['input_hashes']:
        if name != 'bench.spice':
            shutil.copyfile(original/name, output/name)
    (output/'bench.spice').write_text(change_deck((original/'bench.spice').read_text()))
    pre['input_hashes'] = {name: base.sha(output/name) for name in pre['input_hashes']}
    pre['diagnostic'] = provenance(original)
    base.data.write_json(output/'preflight.json', pre)
    validate(original, output)


def validate(original, output):
    source, pre = validate_original(original), base.validate(output)
    require(pre['diagnostic'] == provenance(original), 'Diagnostic provenance mismatch')
    require((output/'bench.spice').read_text() == change_deck((original/'bench.spice').read_text()),
            'Diagnostic deck differs from generator')
    require({k:v for k,v in pre.items() if k not in ('diagnostic', 'input_hashes')} ==
            {k:v for k,v in source.items() if k != 'input_hashes'}, 'Pilot conditions changed')
    require({k:v for k,v in pre['input_hashes'].items() if k != 'bench.spice'} ==
            {k:v for k,v in source['input_hashes'].items() if k != 'bench.spice'}, 'Non-deck input changed')
    return pre


def witness(waveform, pins, result):
    names = ['time', *base.data.vectors(pins)]
    cols = {name:i for i,name in enumerate(names)}
    rows = []
    with waveform.open() as stream:
        header = stream.readline().split()
        indices = [header.index(name) for name in names]
        for line in stream:
            fields = line.split()
            t = float(fields[0])*1e9
            if START-.1 <= t <= 249.:
                values = tuple(float(fields[i]) for i in indices)
                require(all(math.isfinite(v) for v in values), 'Nonfinite diagnostic waveform')
                rows.append(values)
    for label in OUTPUT_ENABLES:
        cols[label] = cols[f'v(xdut.{pins[label]})']
    trace = Trace(rows, cols)
    gates = [ge(cols[label], HIGH) for label in OUTPUT_ENABLES]
    switches = [ge(cols['v(HOST_WEAK_EN)'], CONTROL_ON), le(cols['v(HOST_EN)'], CONTROL_OFF)]
    rails, quiet = [], []
    for bit in range(8):
        col = cols[f'v(DATA{bit})']
        rails.append(ge(col, HIGH) if PRECHARGE_WORD & (1 << bit) else le(col, LOW))
        for current in currents(cols, bit, False):
            quiet.extend(bounded_current(current))
    safe = trace.through(START, WEAK_OPEN, gates + switches)
    settled = trace.signal_window(SETTLED_REQUEST, WEAK_OPEN, gates + switches + rails + quiet, suffix=True)
    closure = result['host_closure']['time_ns']
    prior_index = bisect_left(trace.times, closure)-1
    require(prior_index >= 0, 'No pre-closure native sample')
    prior = trace.times[prior_index]
    complementary = all(sign*trace.rows[prior_index][col]+bias >= 0 for col,sign,bias in rails)
    charge_count = sum(bool(bit['charge_response']) for bit in result['ownership']['bits'])
    return dict(safe_precharge=safe, settled_suffix=settled, prior_ns=prior,
                prior_pads_v=[trace.rows[prior_index][cols[f'v(DATA{bit})']] for bit in range(8)],
                prior_complementary=complementary, charge_witnesses=charge_count,
                verified=bool(safe and settled and complementary and charge_count == 8))


def audit(original, output):
    validate(original, output)
    result = base.audit(output)
    pins = json.loads((output/'probes.json').read_text())
    diagnostic = witness(output/'waveform.dat', pins, result)
    status = 'PASS_DIAGNOSTIC' if result['status'] == 'PASS' and diagnostic['verified'] else 'INCONCLUSIVE_DIAGNOSTIC'
    if result['status'] == 'FAIL':
        status = 'FAIL_DIAGNOSTIC'
    return dict(status=status, qualification='DIAGNOSTIC_ONLY',
                electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                provenance=provenance(original), original_criteria_audit=result, witness=diagnostic)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'validate', 'run', 'audit'))
    parser.add_argument('original', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--timeout-s', type=int, default=14400)
    args = parser.parse_args()
    original, output = args.original.resolve(), args.output.resolve()
    if args.action == 'prepare':
        prepare(original, output)
    elif args.action == 'validate':
        validate(original, output)
        print('PREPARED_DIAGNOSTIC: verified inputs and eight weak payload sources')
    else:
        if args.action == 'run':
            validate(original, output)
            base.run(output, args.timeout_s)
        result = audit(original, output)
        if args.action == 'run':
            base.data.write_json(output/'diagnostic_audit.json', result)
        print(json.dumps(result))


if __name__ == '__main__':
    main()

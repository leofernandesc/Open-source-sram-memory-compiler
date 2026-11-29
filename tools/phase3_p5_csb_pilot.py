#!/usr/bin/env python3
"""Provisional isolated CSb disable/enable observations from sealed v6 traces."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from phase3_p5_power_quiet import SOURCE, PEX, BINDING, sha
from review_phase3_bus_ss import (
    Trace, ge, le, currents, bounded_current, inspect_probe, require,
    OUTPUT_ENABLES, HIGH, LOW, LIMIT_A, CONTROL_OFF, PROBE_OHM, VDD,
)


def measure(run: Path) -> dict:
    preflight = json.loads((run / 'preflight.json').read_text())
    receipt = json.loads((run / 'simulation.json').read_text())
    require(preflight['gate'] == 'READY' and preflight['topology'] == 'PHYSICAL_V6_READY', 'Wrong topology')
    require(preflight['physical_pex_sha256'] == PEX and preflight['outputs']['binding.spice'] == BINDING, 'Wrong physical identity')
    require(all(sha(run / name) == digest for name, digest in preflight['outputs'].items()), 'Input hash mismatch')
    require(receipt['status'] == 'COMPLETED' and receipt['returncode'] == 0 and not receipt['errors'], 'Incomplete simulation')
    require(receipt['preflight_sha256'] == sha(run / 'preflight.json'), 'Preflight hash mismatch')
    require(receipt['model_check']['sha256_matches'] == 319, 'Model check incomplete')
    path = run / 'waveform.dat'
    require(sha(path) == receipt['waveform_sha256'], 'Waveform hash mismatch')
    fixture = json.loads((run / 'fixture.json').read_text())
    reads = [event for event in fixture['cycles'] if event['operation'] == 'read']
    require(len(reads) == 9, 'Missing read events')
    pins = json.loads((run / 'probes.json').read_text())
    return dict(corner=preflight['corner'], conditions=preflight['conditions'],
                physical_pex_sha256=PEX, binding_sha256=BINDING, waveform_sha256=receipt['waveform_sha256'],
                receipt_sha256=sha(run/'simulation.json'), events=measure_waveform(path, pins, reads, 'CSb', 370))


def measure_waveform(path, pins, reads, control, minimum_end_ns):
    require(control in ('CSb', 'OEb', 'WEb'), 'Unsupported control')
    names = ['time', 'v(CLK)', *[f'v(DATA{bit})' for bit in range(8)],
             'v(CSb)', 'v(OEb)', 'v(WEb)', 'v(HOST_EN)', 'v(HOST_WEAK_EN)',
             *[f'i({prefix}{bit})' for prefix in ('v_sense_host', 'v_dut', 'v_sense_weak') for bit in range(8)],
             *[f'v(xdut.{pins[label]})' for label in OUTPUT_ENABLES]]
    columns = {name: i for i, name in enumerate(names)}
    columns.update({label: columns[f'v(xdut.{pins[label]})'] for label in OUTPUT_ENABLES})
    windows = [(e['calibration']['weak_on_ns'] - .1, e['calibration']['weak_off_ns'] + .1, []) for e in reads]
    with path.open() as stream:
        header = stream.readline().split()
        indices = [header.index(name) for name in names]
        last = -1.
        for line in stream:
            fields = line.split()
            require(len(fields) == len(header), 'Incomplete waveform sample')
            t = float(fields[0]) * 1e9
            require(math.isfinite(t) and t > last, 'Invalid waveform time')
            last = t
            for start, end, samples in windows:
                if start <= t <= end:
                    row = tuple(float(fields[i]) for i in indices)
                    require(all(math.isfinite(v) for v in row), 'Nonfinite selected waveform sample')
                    samples.append(row)
        require(last >= minimum_end_ns - 1e-6, 'Truncated waveform')
    events = []
    for event, (_, _, rows) in zip(reads, windows):
        trace = Trace(rows, columns)
        cal = event['calibration']
        start, mask, restore, end = (cal[key] for key in ('weak_on_ns', 'mask_ns', 'restore_ns', 'weak_off_ns'))
        signal = f'v({control})'
        disable_rising = control != 'WEb'
        disable = trace.edge(signal, mask-.025, mask+.075, VDD/2, disable_rising)
        enable = trace.edge(signal, restore-.025, restore+.075, VDD/2, not disable_rising)
        read_state = {'CSb': le(columns['v(CSb)'], LOW), 'OEb': le(columns['v(OEb)'], LOW),
                      'WEb': ge(columns['v(WEb)'], HIGH)}
        constant = [le(columns['v(CLK)'], LOW), le(columns['v(HOST_EN)'], CONTROL_OFF),
                    *(spec for name, spec in read_state.items() if name != control)]
        masked = ge(columns[signal], HIGH) if disable_rising else le(columns[signal], LOW)
        require(trace.through(start+.05, end, constant), f'{control} event not isolated')
        require(trace.through(start+.05, mask, [read_state[control]]), f'{control} not active before mask')
        require(trace.through(mask+.05, restore, [masked]), f'{control} mask not sustained')
        require(trace.through(restore+.05, end, [read_state[control]]), f'{control} restore not sustained')
        bits = []
        for bit in range(8):
            polarity = ((event['expected'] ^ 255) >> bit) & 1
            observation = inspect_probe(trace, bit, polarity, start+.05, mask, restore, True)
            host, macro, weak = currents(columns, bit, False)
            sign, rail = (1., VDD) if polarity else (-1., 0.)
            drive_spec = [le(columns[OUTPUT_ENABLES[bit]], LOW), ge(columns['v(HOST_WEAK_EN)'], CONTROL_OFF),
                          le(columns['v(HOST_EN)'], CONTROL_OFF), (weak, sign, -LIMIT_A),
                          (macro, -sign, -LIMIT_A), (bit+2, -sign, sign*rail-PROBE_OHM*LIMIT_A),
                          *bounded_current(host)]
            resumed = trace.signal_window(enable, end, drive_spec, suffix=True)
            release = observation['release']
            prior = observation['conduction']
            host_quiet = trace.through(start+.05, end, bounded_current(host))
            valid_disable = prior and release and host_quiet and release['first_actual_ns'] >= disable
            valid_enable = valid_disable and resumed and resumed['first_actual_ns'] >= enable
            bits.append(dict(bit=bit, data_bit=(event['expected'] >> bit)&1,
                             tdis_upper_ps=(release['first_actual_ns']-disable)*1000 if valid_disable else None,
                             ten_upper_ps=(resumed['first_actual_ns']-enable)*1000 if valid_enable else None,
                             drive_before=prior, release=release, drive_after=resumed, host_quiet=host_quiet))
        events.append(dict(cycle=event['cycle'], expected=event['expected'], disable_50_ns=disable,
                           enable_50_ns=enable, bits=bits))
    return events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = dict(qualification='PROVISIONAL', electrical_qualification='NOT_CHARACTERIZED',
                  method='50% CSb crossing to first native sample of sustained witness under 1kOhm opposing probe',
                  corners=[measure(SOURCE / corner) for corner in ('TT', 'SS', 'FF')])
    for corner in result['corners']:
        bits = [bit for event in corner['events'] for bit in event['bits']]
        summary = {}
        for metric in ('tdis_upper_ps', 'ten_upper_ps'):
            values = [bit[metric] for bit in bits if bit[metric] is not None]
            summary[metric] = dict(measured=len(values), total=len(bits), max_ps=max(values, default=None),
                                   bit_polarities=len({(bit['bit'],bit['data_bit']) for bit in bits if bit[metric] is not None}))
        corner['summary'] = summary
        print(corner['corner'], json.dumps(summary))
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Describe sense-tail current at measured voltage events in the nominal replay."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phase3_p5_nominal_sense_current_probe import OUTPUT, current_vectors, validate
from phase3_p5_nominal_sense_order_diagnostic import bracket, load_wave
from phase3_p5_pvt_internal_audit import crossings
from phase3_rc_read_path import WORDLINES
from phase3_replay_v6_integrated import INPUT, ROOT, sha, validate as validate_nominal

REFERENCE = ROOT / 'build/phase3/p5_b_nominal_sense_order_diagnostic_20261205_1249.json'
REFERENCE_SHA = '1be9d57c7d41554ca4692f2f4287412512d7d1a78a4a1a186b46bb90bf1a3183'


def verify_receipt(folder, preflight):
    path = folder / 'simulation.json'
    receipt = json.loads(path.read_text())
    assert receipt['status'] == 'COMPLETED' and receipt['returncode'] == 0
    assert receipt['simulation_ns'] == 370 and not receipt['errors']
    assert receipt['preflight_outputs_verified']
    assert receipt['preflight_sha256'] == sha(folder / 'preflight.json')
    assert receipt['model_check']['sha256_matches'] == 319
    for name, key in [('waveform.dat', 'waveform_sha256'), ('currents.dat', 'currents_sha256'),
                      ('ngspice.log', 'log_sha256')]:
        assert receipt[key] == sha(folder / name)
    assert preflight['stop_ns'] == 370
    return {'receipt_sha256': sha(path), **{k: receipt[k] for k in (
        'preflight_sha256', 'waveform_sha256', 'currents_sha256', 'log_sha256')}}


def event(time, wave, ctime, current, at, tail, diff, sense, wl):
    value = lambda vector: float(np.interp(at, time, vector))
    return dict(time_ns=at, voltage_bracket_ns=bracket(time, at), tail_gate_v=value(tail),
                signed_bl_delta_v=value(diff), signed_sense_delta_v=value(sense), wl_v=value(wl),
                tail_drain_current_a=float(np.interp(at, ctime, current)) if current is not None else None,
                current_bracket_ns=bracket(ctime, at) if current is not None else None)


def analyze(corner, historical):
    assert sha(REFERENCE) == REFERENCE_SHA
    reference = json.loads(REFERENCE.read_text())['points'][corner]
    source = INPUT / corner
    source_pre = validate_nominal(source, corner)
    source_receipt = verify_receipt(source, source_pre)
    for key in ('receipt_sha256', 'preflight_sha256', 'waveform_sha256', 'currents_sha256'):
        assert source_receipt[key] == reference['source'][key]
    folder = source if historical else OUTPUT / corner
    preflight = source_pre if historical else validate(folder, corner)
    receipt = source_receipt if historical else verify_receipt(folder, preflight)
    mapping = reference['mapping']
    native_vectors = current_vectors(source)
    assert set(native_vectors) == {bit for bit, m in mapping.items() if m['tail_current'] is None}
    current_names = {bit: m['tail_current'] or (None if historical else native_vectors[bit])
                     for bit, m in mapping.items()}
    records = json.loads((folder / 'fixture.json').read_text())['cycles']
    pins = json.loads((folder / 'probes.json').read_text())
    wl_names = [f'v(xdut.{pins[k]})' for k in WORDLINES]
    names = ['time', *wl_names]
    for m in mapping.values():
        names.extend([m['gates']['tail'], *m['bl'], *m['sense']])
    time, wave = load_wave(folder / 'waveform.dat', names)
    ctime, currents = load_wave(folder / 'currents.dat', ['time', *filter(None, current_names.values())])
    comparison = {'waveform_hash_identical': receipt['waveform_sha256'] == source_receipt['waveform_sha256']}
    if not comparison['waveform_hash_identical']:
        old_time, old_wave = load_wave(source / 'waveform.dat', names)
        comparison['same_native_time_grid'] = bool(np.array_equal(time, old_time))
        comparison['max_abs_voltage_delta_v_by_vector'] = {
            name: float(np.max(np.abs(values - np.interp(time, old_time, old_wave[name]))))
            for name, values in wave.items() if name != 'time'}
    vdd = preflight['conditions']['vdd_v']
    lanes = []
    for old in reference['lanes']:
        cycle, bit = old['cycle'], str(old['bit'])
        rec, m = records[cycle], mapping[bit]
        assert rec['operation'] == 'read' and rec['row'] == old['row']
        expected = (rec['expected'] >> int(bit)) & 1
        assert expected == old['expected']
        begin, end = rec['rise_ns'], rec['fall_ns']
        tail, wl = wave[m['gates']['tail']], wave[wl_names[rec['row']]]
        diff = (2*expected-1)*(wave[m['bl'][0]]-wave[m['bl'][1]])
        sense = (2*expected-1)*(wave[m['sense'][0]]-wave[m['sense'][1]])
        current = currents[current_names[bit]] if current_names[bit] else None
        wl80, = crossings(time, wl, begin+.025, end+.025, .8*vdd)
        edges = {}
        for p in (20, 50, 80):
            at, = crossings(time, tail, begin, end, p*vdd/100)
            sample = event(time, wave, ctime, current, at, tail, diff, sense, wl)
            sample['wl80_to_event_ps'] = (at-wl80)*1000
            sample['historical_event_shift_ps'] = (at-old['gates']['tail'][str(p)][0]['time_ns'])*1000
            edges[str(p)] = sample
        first, last = edges['20']['time_ns'], edges['50']['time_ns']
        zero = [event(time, wave, ctime, current, at, tail, diff, sense, wl)
                for at in crossings(time, diff, first, last, 0)]
        native_samples = []
        if current is not None:
            for i in np.flatnonzero((ctime >= first-.05) & (ctime <= last)):
                at = float(ctime[i])
                native_samples.append(dict(time_ns=at, tail_drain_current_a=float(current[i]),
                    tail_gate_v=float(np.interp(at, time, tail)), signed_bl_delta_v=float(np.interp(at, time, diff)),
                    signed_sense_delta_v=float(np.interp(at, time, sense))))
        lanes.append(dict(cycle=cycle, row=rec['row'], bit=int(bit), expected=expected,
                          architecture=old['architecture'], tail_device=m['tail_device'],
                          current_vector=current_names[bit], edges=edges, bl_zero_crossings=zero,
                          native_current_samples_tail20_minus50ps_to_tail50=native_samples,
                          historical_raw_status=old['raw_status']))
    assert len(lanes) == 72
    if historical:
        assert sum(l['current_vector'] is not None for l in lanes) == 27
        assert all(abs(e['historical_event_shift_ps']) < 1e-5 for l in lanes for e in l['edges'].values())
    else:
        assert all(l['current_vector'] and l['native_current_samples_tail20_minus50ps_to_tail50'] for l in lanes)
    return dict(corner=corner, historical=historical, conditions=preflight['conditions'],
                source=source_receipt, observed=receipt, comparison=comparison, lanes=lanes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('corner', choices=('TT', 'SS', 'FF'))
    parser.add_argument('output', type=Path)
    parser.add_argument('--historical', action='store_true', help='validate observer against original partial currents')
    args = parser.parse_args()
    point = analyze(args.corner, args.historical)
    report = dict(status='DIAGNOSTIC_ONLY', qualification='PROVISIONAL',
                  electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                  reference_sha256=REFERENCE_SHA, analyzer_sha256=sha(Path(__file__)),
                  limits='Drain-current samples and voltage crossings are descriptive. No regeneration current threshold or B acceptance limit is inferred. Interpolated values retain native brackets.',
                  point=point)
    with args.output.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')
    lanes = point['lanes']
    print(args.corner, 'lanes', len(lanes), 'current available', sum(l['current_vector'] is not None for l in lanes),
          'negative BL at tail20', sum(l['edges']['20']['signed_bl_delta_v'] < 0 for l in lanes),
          'zero crossings', sum(len(l['bl_zero_crossings']) for l in lanes))
    print(args.output, sha(args.output))


if __name__ == '__main__':
    main()

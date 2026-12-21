#!/usr/bin/env python3
"""Measure opposite-polarity DATA setup-fall and hold-rise on a sealed native waveform."""
import math
from pathlib import Path
import sys

import phase3_4x8_supervisor as s
import phase3_4x8_v7_a2_observer_v4 as reference
from phase3_rc_characterization import crossing, valid_suffix_start

LEVELS = (0.36, 0.9, 1.44)


def edge(rows, col, begin, end, direction):
    falling = direction == 'fall'
    thresholds = LEVELS[::-1] if falling else LEVELS
    reverse = 'rise' if falling else 'fall'
    marks = [crossing(rows, col, begin, end, value, direction) for value in thresholds]
    if not all(len(mark) == 1 for mark in marks):
        return None
    times = [mark[0] for mark in marks]
    if not times[0] < times[1] < times[2] or any(
            crossing(rows, col, begin, end, value, reverse) for value in thresholds):
        return None
    return times


def stimulus(rows, data_col, target, kind, offset_ps):
    rise_ns = target['rise_ns']
    end = (target['fall_ns'] - 1) * 1e-9
    begin = (target['host_enable_ns'] - .2) * 1e-9
    clk = edge(rows, 1, (rise_ns - .1) * 1e-9, (rise_ns + .2) * 1e-9, 'rise')
    hold = kind == 'hold_rise'
    split = (rise_ns + offset_ps / 1000 - .15) * 1e-9 if hold else begin
    leading = edge(rows, data_col, begin, split, 'fall') if hold else None
    data = edge(rows, data_col, split, end, 'rise' if hold else 'fall')
    if data is None or clk is None or (hold and (leading is None or leading[-1] >= data[0])):
        return None
    end_value = int(hold)
    stable = valid_suffix_start(rows, data_col, data[0], end, end_value)
    measured_offset = (data[1] - clk[1]) * 1e12
    if stable is None or stable > data[-1] + 1e-15 or abs(measured_offset - offset_ps) > 100:
        return None
    return dict(data_crossings_s=data, clock_crossings_s=clk, leading_fall_crossings_s=leading,
                measured_ps=measured_offset if hold else -measured_offset)


def audit(run, corner, expected_bit):
    import numpy as np
    from analyze_phase3_integrated_ss import high_phase
    from run_phase3_eco_pex import protocol_checks
    from review_phase3_bus_ss import CONTROL_OFF, bounded_current, currents, le

    plan = s.read(run/'schedule.json')
    kind = plan['timing_kind']
    bit = plan['target_bit']
    cycles = plan['cycles']
    target = cycles[plan['target_cycle']]
    mask = 1 << bit
    s.require(kind in {'setup_fall','hold_rise'} and bit == expected_bit and bit in range(8) and target['cycle'] == 7
              and plan['previous_target_word'] == mask and target['expected'] == (255 ^ mask),
              'Unexpected opposite-polarity pilot')
    deck = (run / 'bench.spice').read_text().splitlines()
    s.require(corner in ('TT','SS','FF') and
              [line.split()[-1] for line in deck if line.lower().startswith('.lib ')] == [corner.lower()]
              and plan['expected_target_word'] == target['expected']
              and target['initial_contents'][target['row']] == mask
              and cycles[target['readback_cycle']]['expected'] == target['expected'],
              'Corner, target history or word mismatch')
    sim = reference.verify(run, plan['stop_ns'])
    replay, trace, t, signals = reference.load_trace(run)
    rows, cols = trace.rows, trace.cols
    data_col = bit + 2
    s.require(cols[f'v(DATA{bit})'] == data_col and cols['v(CLK)'] == 1, 'Public probe order')
    crossing_receipt = stimulus(rows, data_col, target, kind, plan['programmed_offset_ps'])
    gates = dict(effective_stimulus=crossing_receipt is not None)
    strong = (t >= target['host_enable_ns'] + .25) & (t <= target['fall_ns'] - 1)
    samples = np.asarray(rows)
    gates['strong_host'] = bool(np.any(strong) and np.all(samples[strong, cols['v(HOST_EN)']] >= 1.44))
    current = None
    if crossing_receipt:
        start, _, end = crossing_receipt['data_crossings_s']
        steady = strong & ((t <= start * 1e9 - .25) | (t >= end * 1e9 + .25))
        if np.any(steady):
            current = float(np.max(np.abs(samples[steady, cols[f'i(v_sense_host{bit})']])) * 1e6)
    gates['target_steady_current'] = current is not None and current <= 50

    protocol = protocol_checks(rows, cols, cycles)
    relevant = [item for item in protocol if item.get('scope') != 'diagnostic']
    independent = [item for item in relevant if not (item.get('cycle') == target['cycle']
                                                     and item.get('bit') == bit)]
    gates['independent_protocol'] = bool(independent and all(p['status'] == 'PASS' for p in independent))
    target_din = next(item for item in protocol if item['kind'] == 'write_data_ready_before_we20'
                      and item['cycle'] == target['cycle'] and item['bit'] == bit)
    gates['unique_write_enable'] = target_din['we20_ns'] is not None
    phases = [high_phase(rows, cols, cycle) for cycle in cycles]
    gates['control_address_wordlines'] = all(p['wl_ok'] and p['mode_ok'] and p['address_ok'] for p in phases)
    pins = s.read(run/'internals.json')['probes']['columns']
    retention = {}
    for cycle in cycles:
        if cycle['kind'] != 'write':
            continue
        later = next((c for c in cycles[cycle['cycle']+1:]
                      if c['kind'] == 'write' and c['row'] == cycle['row']), None)
        end = later['control_start_ns'] - .1 if later else plan['stop_ns'] - .2
        for lane in range(8):
            cell = pins[str(lane)]['voltages']['cells'][str(cycle['row'])]
            expected = (cycle['expected'] >> lane) & 1
            state = replay.state_range(t, signals, cell, cycle['fall_ns'] + .55, end, expected)
            retention[f'{cycle["cycle"]}:{lane}'] = replay.result_range(state)
    key = f'{target["cycle"]}:{bit}'
    gates['independent_retention'] = all(value == 'PASS' for k, value in retention.items() if k != key)
    old_cell = pins[str(bit)]['voltages']['cells'][str(target['row'])]
    old_retention = replay.state_range(t, signals, old_cell, target['fall_ns'] + .55,
                                       plan['stop_ns'] - .2, 1)

    def observe(cycle):
        return reference.compact.nominal.read_metrics(trace, cycle, reference.compact.nominal.Results(run))

    read = cycles[target['readback_cycle']]
    target_good, detail = observe(read)
    alternate_word = read['expected'] ^ mask
    old_good, old_detail = observe(dict(read, kind='prime', expected=alternate_word))
    old_proven = bool(old_good and replay.result_range(old_retention) == 'PASS'
                      and old_detail['word_verification'] == 'VERIFIED')
    quiet = [le(cols['v(HOST_WEAK_EN)'], CONTROL_OFF)]
    for lane in range(8):
        host, _, weak = currents(cols, lane, False)
        quiet += bounded_current(host) + bounded_current(weak)
    gates['target_read_ownership'] = trace.through(detail['clk_fall50_s'] * 1e9,
                                                   detail['observation_end_s'] * 1e9, quiet)
    gates['target_other_lanes'] = all(lane['internal_capture_verified'] and lane['drive_enabled']
                                     and lane['data_valid_since_s'] is not None
                                     and lane['transition'] == 'rise'
                                     for lane in detail['bits'] if lane['bit'] != bit)
    reads = {}
    for cycle in cycles:
        if cycle['kind'] not in ('read','prime') or cycle['cycle'] == read['cycle']:
            continue
        good, observation = observe(cycle)
        if not good and old_proven and cycle['cycle'] == read['cycle'] + 1:
            good, stable_observation = observe(dict(cycle, kind='prime'))
            start, end = observation['clk_fall50_s'], observation['observation_end_s']
            recovery = []
            for lane in observation['bits']:
                index = lane['bit']
                stable = valid_suffix_start(rows, index + 2, start, end, int(index == bit))
                transition = edge(rows, index + 2, start, end, 'fall')
                checked = lane['internal_capture_verified'] and lane['drive_enabled'] and stable is not None
                if index == bit:
                    checked = checked and stable <= start + 1e-15 and not any(
                        crossing(rows, index + 2, start, end, threshold, direction)
                        for threshold in LEVELS for direction in ('rise','fall'))
                else:
                    checked = (checked and transition is not None and lane['transition'] == 'fall'
                               and lane['local_capture_s'] <= transition[0]
                               and stable <= transition[-1] + 1e-15)
                recovery.append(bool(checked))
            good = bool(good and stable_observation['word_verification'] == 'VERIFIED' and all(recovery))
        reads[str(cycle['cycle'])] = bool(good)
    gates['independent_reads'] = bool(reads and all(reads.values()))
    target_pass = target_good and retention[key] == 'PASS' and target_din['status'] == 'PASS'
    return dict(
        corner=corner, programmed_offset_ps=plan['programmed_offset_ps'],
        elapsed_s=sim['elapsed_s'], candidate=s.V7_PEX_SHA, timing_kind=kind, target_bit=bit, gates=gates,
        status=reference.classify(all(gates.values()), target_pass, old_proven),
        crossings=crossing_receipt, target_old_state_proven=old_proven,
        target_steady_current_ua=current, target_din=target_din, target_readback=detail,
        alternate_readback=old_detail, old_retention=old_retention,
        independent_reads=reads, retention=retention, qualification='DIAGNOSTIC_ONLY',
        signoff_achieved=False, simulation_sha256=s.sha(run/'simulation.json'),
        preflight_sha256=s.sha(run/'preflight.json'), observer_sha256=s.sha(Path(__file__)),
        waveform_sha256=sim['waveform_sha256'], currents_sha256=sim['currents_sha256'],
    )


def regression():
    target = dict(rise_ns=10, fall_ns=20, host_enable_ns=6.5)
    setup = [(time * 1e-9, clk, data) for time, clk, data in
             [(6.3,0,1.8),(8.9,0,1.8),(9.0,0,1.8),(9.05,0,0),(9.9,0,0),
              (10,0,0),(10.05,1.8,0),(11,1.8,0),(19,1.8,0)]]
    hold = [(time * 1e-9, clk, data) for time, clk, data in
            [(6.3,0,1.8),(7,0,1.8),(7.05,0,0),(9.9,0,0),(10,0,0),
             (10.05,1.8,0),(10.25,1.8,0),(10.30,1.8,1.8),(11,1.8,1.8),(19,1.8,1.8)]]
    lane1 = [(t, c, 0, d) for t,c,d in setup]
    s.require(stimulus(lane1, 3, target, 'setup_fall', -1000) and
              not stimulus(lane1, 2, target, 'setup_fall', -1000), 'DATA1 selection')
    s.require(stimulus([(t,c,0,d) for t,c,d in hold], 3, target, 'hold_rise', 250),
              'DATA1 hold rise')
    a = stimulus(setup, 2, target, 'setup_fall', -1000)
    b = stimulus(hold, 2, target, 'hold_rise', 250)
    s.require(a and math.isclose(a['measured_ps'], 1000, abs_tol=1e-8), 'Setup fall reference')
    s.require(b and math.isclose(b['measured_ps'], 250, abs_tol=1e-8), 'Hold rise reference')
    s.require(stimulus(hold, 2, target, 'hold_rise', -250) is None, 'Wrong hold offset')
    s.require(stimulus([(t,c,0) for t,c,d in setup], 2, target, 'setup_fall', -1000) is None,
              'Missing setup edge')
    extra = hold[:-1] + [(12e-9,1.8,0), (13e-9,1.8,1.8), hold[-1]]
    s.require(stimulus(extra, 2, target, 'hold_rise', 250) is None, 'Ambiguous hold edge')
    s.require(reference.classify(True, False, True) == 'FAIL'
              and reference.classify(True, False, False) == 'INCONCLUSIVE', 'Failure classification')
    print('PASS_OFFLINE_STIMULUS_REGRESSION')


if __name__ == '__main__':
    regression()

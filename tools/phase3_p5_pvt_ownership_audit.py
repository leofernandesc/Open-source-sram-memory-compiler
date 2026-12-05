#!/usr/bin/env python3
"""Observe DUT drive, release and host handoff at the actual fixture VDD."""
from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import json
from pathlib import Path

import numpy as np

from phase3_p5_pvt_sweep import validate, validate_source, check_models, require, sha
from phase3_replay_v6_integrated import INPUT
from phase3_power_integrated_pilot import analyze as verify_receipt
from phase3_rc_read_path import OUTPUT_ENABLES
from review_phase3_bus_ss import Trace, ge, le, LIMIT_A, PROBE_OHM, WITNESS_NS


class Ownership:
    def __init__(self, trace, vdd):
        self.trace = trace
        self.vdd = vdd
        self.low, self.high = .2*vdd, .8*vdd
        # SPICE switch thresholds are vt +/- vh, scaled by the PVT deck.
        self.on, self.off = vdd*(.5+1/18), vdd*(.5-1/18)
        self.strong = trace.cols['v(HOST_EN)']
        self.weak = trace.cols['v(HOST_WEAK_EN)']

    def lane(self, bit):
        c = self.trace.cols
        return (c[f'v(DATA{bit})'], c[OUTPUT_ENABLES[bit]],
                c[f'i(v_sense_host{bit})'], c[f'i(v_dut{bit})'],
                c[f'i(v_sense_weak{bit})'])

    @staticmethod
    def quiet(*columns):
        return [term for col in columns for term in (ge(col, -LIMIT_A), le(col, LIMIT_A))]

    def probe(self, word, start, change, end, drive_required=True):
        t = self.trace
        lanes = []
        for bit in range(8):
            pad, te, host, dut, weak = self.lane(bit)
            polarity = bool(word & (1 << bit))
            rail, sign = (self.vdd, 1.) if polarity else (0., -1.)
            probe_alone = [ge(self.weak, self.off), le(self.strong, self.off), *self.quiet(host)]
            enabled = [le(te, self.low), *probe_alone]
            drive = [*enabled, (weak, sign, -LIMIT_A), (dut, -sign, -LIMIT_A),
                     (pad, -sign, sign*rail-PROBE_OHM*LIMIT_A)]
            release = [*probe_alone, ge(te, self.high), *self.quiet(weak, dut),
                       ge(pad, self.high) if polarity else le(pad, self.low)]
            conduction = t.signal_window(start, change, drive, suffix=True) if drive_required else None
            released = t.signal_window(change, end, release, suffix=True)
            lanes.append(dict(bit=bit, probe_word_bit=int(polarity), conduction=conduction, release=released,
                              status='PASS' if released and (conduction or not drive_required) else 'INCONCLUSIVE'))
        return dict(start_ns=start, change_ns=change, end_ns=end, drive_required=drive_required,
                    lanes=lanes, status='PASS' if all(l['status']=='PASS' for l in lanes) else 'INCONCLUSIVE')

    def switch_edge(self, name, start, end, rising):
        return self.trace.edge(name, start, end, self.on if rising else self.off, rising)

    def strong_closure(self, start):
        t = self.trace
        commanded = self.switch_edge('v(HOST_EN)', start, start+.1, True)
        lo, hi = bisect_left(t.times, start), bisect_right(t.times, start+WITNESS_NS)
        hosts = [self.lane(bit)[2] for bit in range(8)]
        for i in range(lo, hi):
            if t.rows[i][self.strong] >= self.off and any(abs(t.rows[i][col]) > LIMIT_A for col in hosts):
                return dict(time_ns=t.times[i], bracket_ns=t.times[i-1:i+1], mode='native_host_current')
        j = bisect_left(t.times, commanded)
        return dict(time_ns=commanded, bracket_ns=t.times[j-1:j+1], mode='switch_control_without_resolved_current')

    def charge(self, pad, host, dut, start, end, event, wanted):
        t = self.trace
        sign = 1. if wanted else -1.
        rail = ge(pad, self.high) if wanted else le(pad, self.low)
        quiet = self.quiet(host, dut)
        prior = t.times[bisect_left(t.times, event)-1]
        final = t.signal_window(event, end, [rail, *quiet], suffix=True)
        if not final or (event > start and not t.through(start, event, quiet)):
            return None
        edges = (t.points(event, final['first_actual_ns'], [(dut, sign, 0.), (host, sign, 0.)])
                 if event < final['first_actual_ns'] else [])
        active = [(when, im, ih) for when, (im, ih) in edges if abs(im)>LIMIT_A]
        if active and (active[0][0]-event > WITNESS_NS
                       or (t.value(final['first_actual_ns'], pad)-t.value(prior, pad))*sign < self.high-self.low
                       or any(im>0 or ih<=0 for _, im, ih in active)
                       or (event < active[-1][0] and t.signal_window(event, active[-1][0], [rail, *quiet]))):
            return None
        return dict(event_ns=event, pad_before_v=t.value(prior, pad),
                    pad_settled_v=t.value(final['first_actual_ns'], pad), settled=final,
                    last_large_dut_sample_ns=active[-1][0] if active else None)

    def write(self, start, end, event, payload):
        t = self.trace
        lanes = []
        strong_on = t.through(start, end, [ge(self.strong, self.off)])
        weak_off = t.through(start, end, [le(self.weak, self.off)])
        for bit in range(8):
            pad, te, host, dut, weak = self.lane(bit)
            enabled = [ge(self.strong, self.off), le(te, self.high)]
            polarities = [[ge(host, LIMIT_A), le(dut, -LIMIT_A)], [le(host, -LIMIT_A), ge(dut, LIMIT_A)]]
            overlap = next((w for terms in polarities if (w := t.signal_window(start, end, [*enabled, *terms]))), None)
            disabled = t.through(start, end, [ge(te, self.high)])
            charge = self.charge(pad, host, dut, start, end, event, bool(payload & (1 << bit))) if disabled else None
            off_opposition = (next((w for terms in polarities if (w := t.signal_window(start, end, terms))), None)
                              if disabled and not charge else None)
            quiet = t.signal_window(start, end, self.quiet(host, dut, weak), suffix=True)
            status = ('FAIL' if overlap else 'PASS' if disabled and strong_on and weak_off and quiet and charge
                      and not off_opposition else 'INCONCLUSIVE')
            lanes.append(dict(bit=bit, status=status, sustained_opposition=overlap, disabled_gate=disabled,
                              opposition_with_gate_off=off_opposition, charge_response=charge, quiet_suffix=quiet))
        return dict(start_ns=start, end_ns=end, strong_host_on=strong_on, weak_host_off=weak_off,
                    lanes=lanes, status=combine(l['status'] for l in lanes))

    def gap(self, start, end):
        t = self.trace
        lo, hi = bisect_right(t.times, start), bisect_left(t.times, end)
        if hi-lo < 3 or t.times[hi-1]-t.times[lo] < WITNESS_NS:
            return None
        quiet = [term for bit in range(8) for term in self.quiet(*self.lane(bit)[2:])]
        gates = [ge(t.cols[label], self.high) for label in OUTPUT_ENABLES]
        if not (t.through(t.times[lo], t.times[hi-1], quiet) and t.through(start, end, gates)):
            return None
        return dict(first_actual_ns=t.times[lo], last_actual_ns=t.times[hi-1], samples=hi-lo,
                    unobserved_edges_ps=[1000*(t.times[lo]-start),1000*(end-t.times[hi-1])])


def combine(statuses):
    values = set(statuses)
    return 'FAIL' if 'FAIL' in values else 'INCONCLUSIVE' if 'INCONCLUSIVE' in values else 'PASS'


def review(observer, records):
    t = observer.trace
    results = []
    for i, rec in enumerate(records):
        operation, before = rec['operation'], rec['previous_operation']
        previous = records[i-1] if i else None
        following = records[i+1] if i+1 < len(records) else None
        control, rise, fall = rec['control_start_ns'], rec['rise_ns'], rec['fall_ns']
        item = dict(cycle=rec['cycle'], operation=operation)
        if operation == 'read':
            cal = rec['calibration']
            start, mask, restore = (cal[k] for k in ('weak_on_ns','mask_ns','restore_ns'))
            probe = observer.probe(rec['expected']^255, start+WITNESS_NS, mask, restore)
            host_off = t.through(control, start, [le(observer.strong, observer.off)])
            host_quiet = all(t.through(control, start, observer.quiet(observer.lane(bit)[2])) for bit in range(8))
            item.update(probe=probe, host_off=host_off, host_quiet=host_quiet,
                        status=combine([probe['status'], 'PASS' if host_off and host_quiet else 'INCONCLUSIVE']))
        elif operation == 'idle':
            resumed = before == 'read'
            start = previous['calibration']['restore_ns'] if resumed else 3.55
            change = control if resumed else rise
            end = (observer.switch_edge('v(HOST_WEAK_EN)', previous['weak_off_ns'], previous['weak_off_ns']+.1, False)
                   if resumed else fall)
            probe = observer.probe(previous['expected']^255 if resumed else 0xAA, start, change, end, resumed)
            release_by_rise = all(l['release'] and l['release']['from_ns'] <= rise for l in probe['lanes'])
            item.update(probe=probe, release_by_rise=release_by_rise,
                        status=combine([probe['status'], 'PASS' if release_by_rise else 'INCONCLUSIVE']))
        elif operation == 'write':
            closure = None if before == 'write' else observer.strong_closure(rec['host_enable_ns'])
            on = control if closure is None else closure['time_ns']
            payload_event = rec['host_payload_ns'] if closure is None else on
            if 'host_off_ns' in rec:
                opening = observer.switch_edge('v(HOST_EN)', rec['host_off_ns'], rec['host_off_ns']+.1, False)
                until = t.times[bisect_left(t.times, opening)-1]
            else:
                until = following['control_start_ns']
            write = observer.write(on, until, payload_event, rec['expected'])
            item.update(write=write, closure=closure, status=write['status'])
            if before in ('idle','read'):
                weak_off_start = 45.99 if before == 'idle' else previous['weak_off_ns']
                probe_end = observer.switch_edge('v(HOST_WEAK_EN)', weak_off_start, on, False)
                probe = (observer.probe(0xAA, previous['fall_ns'], previous['fall_ns'], probe_end, False)
                         if before == 'idle' else observer.probe(previous['expected']^255,
                             previous['calibration']['restore_ns'], control, probe_end))
                gap = observer.gap(probe_end, on)
                item.update(handoff_probe=probe, isolated_gap=gap,
                            status=combine([write['status'], probe['status'], 'PASS' if gap else 'INCONCLUSIVE']))
        else:
            raise ValueError(f'Unknown operation {operation}')
        results.append(item)
    return results


def analyze(run):
    pre = json.loads((run/'preflight.json').read_text())
    corner = pre['corner'].upper()
    pre = validate_source(run, corner) if run == INPUT/corner else validate(run, corner)
    receipt = json.loads((run/'simulation.json').read_text())
    require(receipt['corner']==corner.lower() and receipt['model_check']==check_models(run), 'Wrong receipt/model closure')
    verify_receipt(run)
    vdd = pre['conditions']['vdd_v']
    pins = json.loads((run/'probes.json').read_text())
    names = ['time', 'v(VDD)', 'v(HOST_EN)', 'v(HOST_WEAK_EN)', *(f'v(DATA{i})' for i in range(8)),
             *(f'i({prefix}{i})' for prefix in ('v_sense_host','v_dut','v_sense_weak') for i in range(8)),
             *(f'v(xdut.{pins[label]})' for label in OUTPUT_ENABLES)]
    with (run/'waveform.dat').open() as stream:
        header = stream.readline().split()
    require(len(set(names))==len(names) and all(header.count(n)==1 for n in names), 'Missing/duplicate ownership probes')
    rows = np.loadtxt(run/'waveform.dat', skiprows=1, usecols=[header.index(n) for n in names], ndmin=2)
    require(np.isfinite(rows).all() and np.all(np.diff(rows[:,0])>0) and abs(rows[-1,0]-370e-9)<1e-14,
            'Incomplete native waveform')
    require(np.max(np.abs(rows[rows[:,0]>=10e-9,1]-vdd)) <= .001*vdd, 'Unexpected actual VDD')
    cols = {name:i for i,name in enumerate(names)}
    cols.update({label:cols[f'v(xdut.{pins[label]})'] for label in OUTPUT_ENABLES})
    observer = Ownership(Trace(rows, cols), vdd)
    fixture = json.loads((run/'fixture.json').read_text())
    require(len(fixture['cycles'])==18, 'Unexpected fixture cycle count')
    for cycle in fixture['cycles']:
        if cycle['operation']=='read':
            require(cycle['calibration']['current_floor_a']==LIMIT_A and cycle['calibration']['ron_ohm']==PROBE_OHM,
                    'Unexpected probe parameters')
    cycles = review(observer, fixture['cycles'])
    return dict(status=combine(c['status'] for c in cycles), scope='EXPLORATORY_PVT_OWNERSHIP',
                qualification='PROVISIONAL', electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                conditions=pre['conditions'], thresholds_v=dict(low=observer.low,high=observer.high,
                switch_on=observer.on,switch_off=observer.off), current_limit_a=LIMIT_A, witness_ns=WITNESS_NS,
                preflight_sha256=sha(run/'preflight.json'), waveform_sha256=receipt['waveform_sha256'],
                receipt_sha256=sha(run/'simulation.json'), analyzer_sha256=sha(Path(__file__)),
                trace_sha256=sha(Path(__file__).with_name('review_phase3_bus_ss.py')),
                cycle_counts=dict(Counter(c['status'] for c in cycles)), cycles=cycles)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    run, out = args.run.resolve(strict=True), args.output.resolve()
    require(not out.exists() and not out.is_relative_to(run), 'Output must be new and separate')
    report = analyze(run)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(f'{run}: {report["status"]} {report["cycle_counts"]}')

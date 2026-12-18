"""Read the sealed waves and explain only the unresolved host charge witnesses."""
from bisect import bisect_left
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/strongarm_integrated'))
from integrated_analyzer import observers
from prepare_integrated import OUT, load, sha

TARGET = {'TT': {2: [4,7]}, 'FF': {2: [1,2,4,7], 10:list(range(8))}}


def main():
    observers(OUT/'reference')
    from review_phase3_bus_ss import Trace, EXTRA, OUTPUT_ENABLES
    from review_phase3_bus_ss import HIGH, LOW, LIMIT_A, WITNESS_NS, CONTROL_OFF
    from review_phase3_bus_ss import currents, ge, le, bounded_current, inspect_charge
    from phase3_rc_probe_report import read_waveform

    output = []
    for corner, cases in TARGET.items():
        run = OUT/corner
        receipt = load(run/'receipt.json')
        for name in ('waveform.dat','currents.dat','revised_ownership.json','fixture.json',
                     'simulation.json','probes.json','internals.json','bench.spice','binding.spice'):
            assert sha(run/name) == receipt['files'][name], name
        assert receipt['result']['verdict'] == 'INCONCLUSIVO'
        plans = load(run/'fixture.json')['cycles']
        ownership = load(run/'revised_ownership.json')
        rows, cols = read_waveform(run/'waveform.dat',load(run/'internals.json')['voltage_nodes'],
                                   EXTRA,minimum_end=370e-9-1e-15)
        cols.update({k:cols[v] for k,v in load(run/'probes.json').items()})
        trace = Trace(rows,cols)
        for cycle, bits in cases.items():
            record = ownership[cycle]
            strong = record['strong_check']
            event = record['host_closure']['time_ns']
            end = strong['end_ns']
            payload = plans[cycle]['expected']
            prior = trace.times[bisect_left(trace.times,event)-1]
            assert event == strong['start_ns']
            for bit in bits:
                host, dut, weak = currents(cols,bit,False)
                pad, te = bit+2, cols[OUTPUT_ENABLES[bit]]
                sign = 1 if payload >> bit & 1 else -1
                original = strong['bits'][bit]
                assert original['charge_response'] is None and original['disabled_gate']
                assert inspect_charge(trace,bit,event,end,event,payload,host,dut) is None
                quiet = [*bounded_current(host),*bounded_current(dut)]
                rail = [ge(pad,HIGH)] if sign > 0 else [le(pad,LOW)]
                final = trace.signal_window(event,end,[*rail,*quiet],suffix=True)
                assert final, (corner, cycle, bit, 'missing final witness')
                settle = final['first_actual_ns']
                active = [(t,im,ih) for t,(im,ih) in
                          trace.points(event,settle,[(dut,sign,0),(host,sign,0)]) if abs(im)>LIMIT_A]
                assert active
                before, after = trace.value(prior,pad),trace.value(settle,pad)
                stroke = sign*(after-before)
                checks = dict(late_onset=active[0][0]-event>WITNESS_NS,
                              swing_below_1p08V=stroke < HIGH-LOW,
                              wrong_current_sign=any(im>0 or ih<=0 for _,im,ih in active),
                              recurrence=bool(event<active[-1][0] and trace.signal_window(event,active[-1][0],[*rail,*quiet])))
                assert checks['swing_below_1p08V'] and not checks['late_onset'] and not checks['recurrence']
                assert (before <= LOW if sign < 0 else before >= HIGH)
                points = trace.points(prior,settle,[(i,1,0) for i in (pad,host,dut,weak,te)])
                tail = trace.points(settle,end,[(i,1,0) for i in (pad,host,dut,te)])
                above = trace.regions(event,settle,[ge(dut,LIMIT_A) if sign < 0 else le(dut,-LIMIT_A)])
                def charge(idx):
                    return sum((t1-t0)*(v0[idx]+v1[idx])*.5*1e6
                               for (t0,v0),(t1,v1) in zip(points,points[1:]))
                output.append(dict(corner=corner,cycle=cycle,bit=bit,payload_bit=int(sign>0),
                    before_ns=prior,event_ns=event,settle_ns=settle,end_ns=end,
                    pad_before_v=before,pad_after_v=after,swing_mv=stroke*1e3,
                    waveform_sha256=receipt['files']['waveform.dat'], raw_cycle_verdict=record['verdict'],
                    pad_peak_excursion_mv=max(abs(v[0]-before) for _,v in points)*1e3,
                    blocking_conditions=[k for k,v in checks.items() if v],
                    active_samples=[dict(ns=t,signed_dut_ua=im*1e6,signed_host_ua=ih*1e6) for t,im,ih in active],
                    peak_dut_ua=max((im*1e6*sign for _,im,_ in active),key=abs),
                    peak_host_ua=max((v[1]*1e6 for _,v in points),key=abs),
                    above_floor_span_ps=sum((b-a)*1e3 for a,b in above),
                    host_charge_fc=charge(1),dut_charge_fc=charge(2),weak_charge_fc=charge(3),
                    external_10ff_charge_fc=10*(after-before),
                    settled_dut_peak_ua=max(abs(v[2])*1e6 for _,v in tail),
                    te_min_v=min(min(v[4] for _,v in points), min(v[3] for _,v in tail)),
                    weak_off=strong['weak_host_off'],
                    probe_isolation=record.get('initial_idle_bridged') or record.get('conductance_gap_isolated'),
                    pad_rail_retained=trace.through(settle,end,rail),
                    weak_gate_off=trace.through(event,end,[le(cols['v(HOST_WEAK_EN)'],CONTROL_OFF)]),
                    raw_off_gate_opposition=original['opposition_with_gate_off'],
                    samples=[dict(ns=t,pad_v=v[0],host_ua=v[1]*1e6,dut_ua=v[2]*1e6,
                                  weak_ua=v[3]*1e6,te_b_v=v[4]) for t,v in points]))
        del trace, rows
    print(json.dumps(output,indent=2,allow_nan=False))


if __name__ == '__main__':
    main()

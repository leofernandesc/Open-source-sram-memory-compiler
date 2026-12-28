"""Verify completed candidate receipts and compare the existing waveforms offline."""
from bisect import bisect_left, bisect_right
import json

from compact_prepare import DIGEST, ORDER, OUT, REF, ROOT, STAGES, baseline, load, receipt_check, sha
from integrated_analyzer import observers


def extent(values):
    values = list(values)
    return [min(values), max(values)] if values else None


def verify_inputs(manifest):
    assert manifest['identity'] == receipt_check()
    for path, files in ((OUT, manifest['files']), (ROOT, manifest['runtime_sources']),
                        (REF/'build/phase3', manifest['observer_sources'])):
        for name, expected in files.items():
            assert sha(path/name) == expected, path/name


def verify_corner(stage, corner, manifest, verdict):
    run, old = OUT/stage/corner, baseline(stage, corner)
    receipt = load(run/'receipt.json')
    assert (receipt['stage'], receipt['corner']) == (stage, corner)
    assert receipt['physical_pex_sha256'] == DIGEST
    assert receipt['result'] == load(run/'decision.json') and receipt['result']['gate'] == verdict
    for name, expected in receipt['files'].items():
        assert sha(run/name) == expected, run/name
    for name, expected in manifest['comparisons'][f'{stage}/{corner}'].items():
        assert sha(old/name) == expected, old/name
    sim = load(run/'simulation.json')
    assert sim['status'] == 'COMPLETED' and sim['returncode'] == 0
    assert sim['simulation_ns'] == sim['currents_end_ns'] == (250 if stage == 'c250' else 370)
    for name, field in (('waveform.dat', 'waveform_sha256'), ('currents.dat', 'currents_sha256'),
                        ('ngspice.log', 'log_sha256')):
        assert receipt['files'][name] == sim[field], run/name
    comparison = load(run/'vs_macro_r05.json')
    assert comparison['candidate']['waveform_sha256'] == sim['waveform_sha256']
    assert (comparison['macro_r05']['waveform_sha256'] ==
            load(old/'simulation.json')['waveform_sha256'] == sha(old/'waveform.dat'))
    if stage == 'integrated' and corner == 'FF':
        old_receipt = load(old/'receipt.json')
        for name in ('waveform.dat', 'currents.dat', 'revised_ownership.json', 'simulation.json',
                     'fixture.json', 'internals.json', 'probes.json'):
            assert sha(old/name) == old_receipt['files'][name], old/name
    return run, old, comparison, receipt, sim


def diagnostics(cycles, operations):
    reads = [value for key, value in cycles.items() if operations[key] == 'read']
    return dict(
        min_d_capture_margin_ns=min(m for row in reads for m in row['d_margin_to_capture_ns'] if m is not None),
        read_sclk_skew_ps=extent(row['sclk_skew_ps'] for row in reads if row['sclk_skew_ps'] is not None),
        read_local_sclk_from_trunk_ps=extent((t-row['trunk50_ns'])*1000 for row in reads
            if row['trunk50_ns'] is not None for t in row['sclk50_ns'] if t is not None),
        read_abs_col7_bl_minus_blb_mv=extent(abs(row['col7_bl_minus_blb_mv_at_sclk50'])
            for row in reads if row['col7_bl_minus_blb_mv_at_sclk50'] is not None),
        wl_clk_to_output_ns={str(index):extent(row['wl_from_clk_ns'] for row in cycles.values()
            if row['row'] == index and row['wl_from_clk_ns'] is not None) for index in range(4)},
        wl_input_to_output_ns={str(index):extent(row['wl_propagation_ns'] for row in cycles.values()
            if row['row'] == index and row['wl_propagation_ns'] is not None) for index in range(4)},
        local_vdd_min_v=min(rail['vdd_min'] for row in cycles.values() for rail in row['rails_v']),
        local_vss_max_v=max(rail['vss_max'] for row in cycles.values() for rail in row['rails_v']),
    )


def compare_corner(stage, corner, manifest, verdict):
    run, old, comparison, receipt, sim = verify_corner(stage, corner, manifest, verdict)
    current = comparison['candidate']['cycles']
    previous = comparison['macro_r05']['cycles']
    assert set(current) == set(previous)
    cycles = load(run/'analysis.json').get('cycles')
    operations = {k: cycles[k]['operation'] if cycles else 'read' for k in current}
    now, before = diagnostics(current, operations), diagnostics(previous, operations)
    delta = comparison['delta']
    now_q, old_q = comparison['raw_candidate'], comparison['raw_macro_r05']
    details = dict(
        gate=verdict, simulation=sim, receipt_sha256=sha(run/'receipt.json'),
        candidate=now, macro_r05=before, candidate_qualification=now_q, macro_r05_qualification=old_q,
        max_abs_per_cycle_bl_minus_blb_delta_mv=max(abs(row['col7_bl_minus_blb_mv_at_sclk50'])
            for row in delta.values() if 'col7_bl_minus_blb_mv_at_sclk50' in row),
        wl_clk_to_output_delta_ps={str(index):extent(row['wl_from_clk_ns']*1000 for key,row in delta.items()
            if current[key]['row']==index and 'wl_from_clk_ns' in row) for index in range(4)},
    )
    if stage == 'c250':
        details['min_joint_capture_margin_ns'] = [q['joint_margin_ns'][0] for q in (old_q, now_q)]
    else:
        details['ownership_unresolved'] = [k for k,v in cycles.items() if v['ownership']!='PASS'
                                           and k not in receipt['result']['ownership_complementary']]
        path = run/'ownership_complementary.json'
        details['ownership_complementary'] = {}
        if path.is_file():
            comp = load(path)
            assert comp['waveform_sha256'] == sim['waveform_sha256']
            assert comp['currents_sha256'] == sim['currents_sha256']
            assert comp['raw_observer_sha256'] == receipt['files']['revised_ownership.json']
            assert sorted(comp['cycles']) == receipt['result']['ownership_complementary']
            details['ownership_complementary'] = comp['cycles']
    return details


def inspect_ff_c8(run):
    from review_phase3_bus_ss import (
        Trace, EXTRA, OUTPUT_ENABLES, HIGH, LOW, LIMIT_A, WITNESS_NS,
        bounded_current, currents, ge, inspect_charge,
    )
    from phase3_rc_probe_report import read_waveform

    record = next(row for row in load(run/'revised_ownership.json') if row['cycle'] == 8)
    bit = 6
    strong = record['strong_check']
    event, end = strong['start_ns'], strong['end_ns']
    original = strong['bits'][bit]
    payload = next(c['expected'] for c in load(run/'fixture.json')['cycles'] if c['cycle']==8)
    assert (payload >> bit) & 1
    rows, cols = read_waveform(run/'waveform.dat', load(run/'internals.json')['voltage_nodes'],
                               EXTRA, minimum_end=370e-9-1e-15)
    cols.update({name:cols[node] for name,node in load(run/'probes.json').items()})
    trace = Trace(rows, cols)
    host, dut, weak = currents(cols, bit, False)
    pad, te = bit+2, cols[OUTPUT_ENABLES[bit]]
    quiet = [ge(pad,HIGH), *bounded_current(host), *bounded_current(dut)]
    final = trace.signal_window(event,end,quiet,suffix=True)
    settle = final['first_actual_ns']
    i0 = bisect_left(trace.times,event)
    i1 = bisect_right(trace.times,settle)
    samples = [dict(ns=t, data_v=r[pad], te_b_v=r[te], dut_ua=r[dut]*1e6,
                    host_ua=r[host]*1e6, weak_ua=r[weak]*1e6)
               for t,r in zip(trace.times[i0-1:i1], trace.rows[i0-1:i1])]
    active = [s for s in samples[1:] if abs(s['dut_ua'])>LIMIT_A*1e6]
    wrong = [s for s in active if s['dut_ua']>0 or s['host_ua']<=0]
    swing = trace.value(settle,pad)-trace.value(samples[0]['ns'],pad)
    recurrence = event<active[-1]['ns'] and trace.signal_window(event,active[-1]['ns'],quiet)
    response = inspect_charge(trace,bit,event,end,event,payload,host,dut)
    assert response == original['charge_response']
    return dict(
        ownership=record['verdict'], operation=record['kind'], payload=f'0x{payload:02X}',
        waveform_sha256=sha(run/'waveform.dat'), bit=bit, strong_host_closure_ns=event,
        current_floor_ua=LIMIT_A*1e6, event_to_first_active_ps=(active[0]['ns']-event)*1000,
        native_active_samples=len(active), wrong_polarity_samples=wrong,
        latest_above_floor_ns=active[-1]['ns'], observed_data_swing_v=swing,
        observer_rejection=dict(late_onset=active[0]['ns']-event>WITNESS_NS,
                                insufficient_excursion=swing<HIGH-LOW,
                                current_polarity=bool(wrong), recurrence=bool(recurrence)),
        peak_dut_ua=max((s['dut_ua'] for s in active),key=abs),
        min_te_b_v=min(r[te] for r in trace.rows[i0:bisect_right(trace.times,end)]),
        quiet_suffix=final, isolation=record['conductance_gap_isolated'],
        release_verified=record['release_verified'], conduction_verified=record['conduction_verified'],
        weak_host_off=strong['weak_host_off'], raw_observer_bit=original, native_samples=samples,
    )


def main():
    manifest, campaign = load(OUT/'manifest.json'), load(OUT/'campaign.json')
    verify_inputs(manifest)
    summary = {f'{stage}/{corner}':compare_corner(stage, corner, manifest, campaign['results'][f'{stage}/{corner}'])
               for stage in STAGES for corner in ORDER}
    observers(OUT/'integrated/reference')
    ff = {name:inspect_ff_c8(run) for name,run in (
        ('candidate',OUT/'integrated/FF'), ('macro_r05',baseline('integrated','FF')))}
    print(json.dumps(dict(campaign=campaign, corners=summary, ff_c8=ff,
                          extracted=load(OUT/'extracted_comparison.json')), indent=2, allow_nan=False))


if __name__ == '__main__':
    main()

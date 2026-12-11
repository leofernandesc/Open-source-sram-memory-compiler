#!/usr/bin/env python3
"""Evaluate the predeclared C250 observers and compare branch edges with v6."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

from build_variant import CLOSURE, ISOLATED, PHYSICAL, TRIPLE, load, save, sha, signals

LEGACY = (
    TRIPLE + '/analyze_triple.py', TRIPLE + '/prepare_triple.py', ISOLATED + '/compare_ff.py',
    CLOSURE + '/qualify_c250.py', CLOSURE + '/closure_prepare.py',
    'strongarm_virtual_eco_20261121/analyze_eco.py',
    'strongarm_virtual_eco_20261121/prepare_virtual_eco.py',
    'strongarm_physical_sclk_campaign_20261121/analyze_capture.py',
    'strongarm_physical_sclk_campaign_20261121/prepare_capture.py',
    'sense3_strongarm_tt_20261121/analyze.py',
)


def existing_observers(source):
    """Import archived observers without changing their working tree or writing caches."""
    sys.dont_write_bytecode = True
    for path in LEGACY:
        sys.path.insert(0, str((source/path).parent))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    sys.path.insert(0, str(source.parents[1]/"tools"))
    # These two modules use repository-relative sys.path entries in the archive.
    # Absolute entries above work with checkpoints restored anywhere.
    import analyze_triple as observer
    from qualify_c250 import verify_bus
    return observer, verify_bus


def first_mid(metrics, direction='up', level='50'):
    matches = metrics['crossings'][direction][level]
    return matches[0]['mid_ns'] if len(matches) == 1 else None


def time_shift(current, previous, direction='up', level='50'):
    a, b = first_mid(current, direction, level), first_mid(previous, direction, level)
    return 1000 * (a-b) if a is not None and b is not None else None


def driver_metric(observer, t, i, probes, start):
    window = observer.win(t, start+1, start+19.9)
    currents = {key: i[name][window] for key, name in probes['driver'].items()}
    # Absolute sum magnitudes on output-stage MOS drains, not a rail-power metric.
    total = np.abs(list(currents.values())).sum(axis=0)
    return dict(fingers={name: observer.metric(t[window], data) for name, data in currents.items()},
                peak_sum_abs_finger_ids_ua=float(total.max()*1e6))


def qualification(source, run, *, reference_pex_sha256=None):
    rec = load(run/'simulation.json')
    base = dict(corner=run.name, method='C250, unchanged archived decision and bus observers', simulation=rec)
    if rec['status'] != 'COMPLETED':
        return dict(**base, verdict='INCONCLUSIVE', gaps=['Transient or export incomplete'])
    observer, bus_observer = existing_observers(source)
    assert sha(run/'currents.dat') == rec['currents_sha256']
    t, raw = observer.verify_waveform(run)
    ti, i = observer.table(run/'currents.dat')
    assert np.array_equal(t, ti), 'voltage and current grids differ'
    mapping = load(run/'map.json')
    probes = mapping['probes']
    s = observer.analysis_signals(raw, mapping)
    assert all(sig in (i if sig.startswith('@') else s) for sig in signals(probes))
    historical = (source/TRIPLE/'physical_qualification/FF' if run.name == 'FF'
                  else source/CLOSURE/'c250'/run.name)
    reference = load(historical/'analysis.json')
    reference_rec = load(historical/'simulation.json')
    assert reference['simulation']['waveform_sha256'] == reference_rec['waveform_sha256']
    expected_reference = reference_pex_sha256 or mapping['physical_pex_sha256']
    assert load(historical/'map.json')['physical_pex_sha256'] == expected_reference
    # Archived analysis has a native-vs-StrongARM dispatch keyed by bit index.
    # Here every lane is StrongARM. The context is limited to this process.
    observer.BITS = tuple(range(8))
    writes = observer.inspect_writes(t, s)
    storage = observer.retention(t, s, probes['columns'])
    reads = observer.read_cycles(t, s)
    bus = bus_observer(t, s)
    errors, gaps, early_mismatch = [], [], []
    for w in writes:
        if not w['matches']:
            (errors if w['payload'] is not None else gaps).append(f"c{w['cycle']} write payload or selection")
    for cycle, write in storage.items():
        for bit, pair in write['retention'].items():
            if pair['opposite_pair_at_end'] or pair['wrong_sample_count'] >= 2:
                errors.append(f'c{cycle} stored bit {bit}: opposite pair')
            elif not pair['endpoints_correct']:
                gaps.append(f'c{cycle} stored bit {bit}: holding evidence inconclusive')
    for cycle, (start, row, data) in observer.READS.items():
        check = reads[cycle]
        clk = observer.compare_clk(t, s, probes['columns'], start, {})
        v6_clk = reference['reads'][str(cycle)]['clocks']
        per_branch = {}
        for label, observation in clk.items():
            archived = label if label in v6_clk else label.removesuffix('_clk_tail')+'_sclk'
            if archived in v6_clk:
                old = v6_clk[archived]['triple']
                new = observation['triple']
                observation['compared']['v6'] = dict(
                    reference=old, delta_ps={d: {l: time_shift(new, old, d, l) for l in ('20', '50', '80')}
                                             for d in ('up', 'down')})
        for bit, lane in enumerate(check['lanes']):
            expected = (data >> bit) & 1
            column = probes['columns'][str(bit)]
            diagnostic = observer.active_read(t, s, i, lane, column, clk, start, expected, row, bit)
            pair = observer.state_range(t, s, column['voltages']['cells'][str(row)], start-.1, start+15.55, expected)
            lane['storage'] = pair
            lane['electrical'] = diagnostic
            lane['same_physical_branch_as_v6'] = bit in PHYSICAL
            newclk = clk[f'b{bit}_sclk']['triple']
            oldclk = v6_clk[f'b{bit}_sclk']['triple']
            per_branch[bit] = {d: {pct: time_shift(newclk, oldclk, d, pct) for pct in ('20', '50', '80')}
                               for d in ('up', 'down')}
            if pair['opposite_pair_at_end'] or pair['wrong_sample_count'] >= 2:
                errors.append(f'c{cycle} bit {bit}: opposite bitcell pair')
            elif not pair['endpoints_correct']:
                gaps.append(f'c{cycle} bit {bit}: unresolved bitcell evidence')
            if diagnostic['pair_wrong_from_ns'] is not None:
                errors.append(f'c{cycle} bit {bit}: sustained opposite sense decision')
                early_mismatch.append(dict(cycle=cycle, bit=bit, stage='sense',
                                           start_ns=diagnostic['pair_wrong_from_ns']))
            elif diagnostic['pair_correct_from_ns'] is None:
                gaps.append(f'c{cycle} bit {bit}: sense decision not qualified')
            if lane['evidence'] == 'FAIL':
                errors.append(f'c{cycle} bit {bit}: incorrect D, Q or DATA')
            elif lane['evidence'] != 'PASS':
                gaps.append(f'c{cycle} bit {bit}: D/Q/DATA evidence insufficient')
            if any(a is None for a in diagnostic['recovery'].values()):
                wrong = any(a <= observer.LOW for a in diagnostic['recovery_final_v'].values())
                (errors if wrong else gaps).append(f'c{cycle} bit {bit}: reset/precharge recovery')
        if check['verdict'] != 'PASS':
            (errors if check['verdict'] == 'FAIL' else gaps).append(f'c{cycle}: archived word/WL observer')
        check.update(clocks=clk, phases=observer.phases(clk), per_branch_vs_v6_ps=per_branch,
                     driver=driver_metric(observer, t, i, probes, start))
    for role in ('reads', 'writes'):
        for c, report in bus[role].items():
            if report['verdict'] != 'PASS':
                (errors if report['verdict'] == 'FAIL' else gaps).append(f'c{c} {role}: bus observer')
    return dict(**base, verdict=('VIRTUAL_UNIFORM_FAIL' if errors else 'INCONCLUSIVE' if gaps
                                 else 'VIRTUAL_UNIFORM_PASS'), errors=errors, gaps=gaps, reads=reads,
                writes=writes, storage=storage, bus=bus, samples=len(t), max_step_ps=float(np.diff(t).max()*1e3),
                earliest_logged_wrong_sense=sorted(early_mismatch, key=lambda e: e['start_ns']),
                v6_reference={'analysis_path': str((historical/'analysis.json').relative_to(source)),
                              'analysis_sha256': sha(historical/'analysis.json'),
                              'simulation_sha256': sha(historical/'simulation.json')},
                observers={p: sha(source/p) for p in LEGACY})


def write_lanes(run, result):
    if 'reads' not in result:
        return
    rows = []
    for cycle, check in result['reads'].items():
        for lane in check['lanes']:
            m = lane['electrical']
            mark = m['checkpoints'].get('tail_1ua', {})
            u = m.get('currents', {})
            rows.append(dict(cycle=cycle, bit=lane['bit'], expected=lane['expected'], d=lane.get('d_bit'),
                             q=lane.get('q_bit'), data=lane.get('data_bit'), verdict=lane['evidence'],
                             capture_ns=m.get('capture_ns'), d_margin_ns=lane.get('d_correct_margin_ns'),
                             regeneration_margin_ns=m.get('stable_decision_margin_ns'),
                             joint_margin_ns=m.get('joint_d_sense_margin_ns'),
                             recovery_ns=max(m['recovery'].values()) if None not in m['recovery'].values() else None,
                             tail_1ua_ns=mark.get('time_ns'), diff_at_tail_1ua_v=mark.get('v',{}).get('blb_minus_bl'),
                             tail_peak_ua=u.get('tail_eval', {}).get('peak_abs_ua'),
                             tail_reset_ps=u.get('reset_overlap_eval',{}).get('duration_ps'),
                             tail_prech_ps=u.get('precharge_overlap_end',{}).get('duration_ps'),
                             gate50_up_shift_vs_v6_ps=check['per_branch_vs_v6_ps'][lane['bit']]['up']['50']))
    with (run/'lanes.csv').open('w', newline='') as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)


def summary(result):
    if 'reads' not in result:
        return result
    reads = result['reads']
    lanes = [lane for r in reads.values() for lane in r['lanes']]
    diagnostics = [lane['electrical'] for lane in lanes]
    current = [m['currents'] for m in diagnostics if 'currents' in m]

    def interval(values):
        known = [v for v in values if v is not None]
        return [min(known), max(known)] if known else None

    def word(lanes, key):
        bits = [lane.get(key) for lane in lanes]
        return sum(bit << k for k, bit in enumerate(bits)) if None not in bits else None

    ordered_reads = {str(c): dict(expected=r['expected'], observed=r['words'], verdict=r['verdict'],
                                d=word(r['lanes'], 'd_bit'), q=word(r['lanes'], 'q_bit'),
                                branch_skew50_ps=r['phases']['tail_gate_skew_ps'],
                                trunk_vs_v6_ps=r['clocks']['trunk']['compared']['v6']['delta_ps'],
                                and2_drain_abs_sum_peak_ua=r['driver']['peak_sum_abs_finger_ids_ua'])
                     for c, r in reads.items()}
    early = [m for m in diagnostics if 'tail_1ua' in m['checkpoints']]
    polarity = sum((d['checkpoints']['tail_1ua']['v']['blb_minus_bl'] < 0 if d['expected'] else
                    d['checkpoints']['tail_1ua']['v']['blb_minus_bl'] > 0) for d in early)
    return dict(verdict=result['verdict'], corner=result['corner'], reads=ordered_reads,
                writes=sum(w['matches'] for w in result['writes']),
                retained_pairs=sum(v['endpoints_correct'] and v['wrong_sample_count']==0
                                   for record in result['storage'].values() for v in record['retention'].values()),
                lane_evidence_counts={k: sum(x['evidence'] == k for x in lanes)
                                      for k in ('PASS', 'FAIL', 'INCONCLUSIVE')},
                sample_count=result['samples'], max_step_ps=result['max_step_ps'],
                early_bitline_polarities=dict(expected=polarity, recorded=len(early)),
                joint_margin_ns=interval(m.get('joint_d_sense_margin_ns') for m in diagnostics),
                tail_peak_ua=interval(v['tail_eval']['peak_abs_ua'] for v in current),
                tail_reset_rise_ps=interval(v['reset_overlap_eval']['duration_ps'] for v in current),
                tail_charge_in_overlap_fc=interval(v['reset_overlap_eval']['tail_charge_during_overlap_fc'] for v in current),
                tail_prech_fall_ps=interval(v['precharge_overlap_end']['duration_ps'] for v in current),
                latest_recovery_ns=max((a for m in diagnostics for a in m['recovery'].values() if a is not None),
                                       default=None),
                errors=result['errors'], gaps=result['gaps'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('run', type=Path)
    args = parser.parse_args()
    try:
        result = qualification(args.source.resolve(), args.run.resolve())
    except (AssertionError, TypeError, ValueError, KeyError, OSError) as failure:
        result = dict(verdict='INCONCLUSIVE', gap=repr(failure))
    save(args.run/'analysis.json', result)
    write_lanes(args.run, result)
    save(args.run/'qualification.json', summary(result))
    print(result['verdict'])

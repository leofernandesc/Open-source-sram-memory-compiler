"""Generalize the archived C250 lane, retention and bus rules to physical TT/SS/FF."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

from prepare_c250 import PINNED, CORNERS, reverify, source_runs, load, save, sha
from analyze_variant import LEGACY, driver_metric, existing_observers, first_mid, signals, summary, time_shift, write_lanes
from build_variant import PHYSICAL
from analyze_ss import comparisons, disambiguate_reference, first_divergences, rail_analysis

def qualification(source, run, reference, observer, bus_observer, t, s, i, mapping):
    rec = load(run/'simulation.json')
    base = dict(corner=run.name, method='C250, unchanged archived decision and bus observers', simulation=rec)
    if rec['status'] != 'COMPLETED':
        return dict(**base, verdict='INCONCLUSIVE', gaps=['Transient or export incomplete'])
    probes = mapping['probes']
    assert all(sig in (i if sig.startswith('@') else s) for sig in signals(probes))
    v6 = reference.get('v6',{})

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
        v6_clk = v6.get('reads',{}).get(str(cycle),{}).get('clocks',{})
        per_branch = {}
        for label, observation in clk.items():
            archived = label if label in v6_clk else label.removesuffix('_clk_tail')+'_sclk'
            if archived in v6_clk:
                old = v6_clk[archived]['triple']
                new = observation['triple']
                observation['compared']['v6'] = dict(
                    reference=old, delta_ps={d: {l: time_shift(new, old, d, l) for l in ('20', '50', '80')}
                                             for d in ('up', 'down')})
        if 'v6' not in clk['trunk']['compared']:
            clk['trunk']['compared']['v6'] = {'delta_ps': None}
        for bit, lane in enumerate(check['lanes']):
            expected = (data >> bit) & 1
            column = probes['columns'][str(bit)]
            diagnostic = observer.active_read(t, s, i, lane, column, clk, start, expected, row, bit)
            pair = observer.state_range(t, s, column['voltages']['cells'][str(row)], start-.1, start+15.55, expected)
            lane['storage'] = pair
            lane['electrical'] = diagnostic
            lane['same_physical_branch_as_v6'] = bit in PHYSICAL
            newclk = clk[f'b{bit}_sclk']['triple']
            oldclk = v6_clk.get(f'b{bit}_sclk',{}).get('triple')
            per_branch[bit] = {d: {pct: time_shift(newclk, oldclk, d, pct) if oldclk else None for pct in ('20', '50', '80')}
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
    return dict(**base, verdict=(f'PHYSICAL_UNIFORM_C250_FAIL_{run.name}' if errors else 'INCONCLUSIVE' if gaps
                                 else f'PHYSICAL_UNIFORM_C250_PASS_{run.name}'), errors=errors, gaps=gaps, reads=reads,
                writes=writes, storage=storage, bus=bus, samples=len(t), max_step_ps=float(np.diff(t).max()*1e3),
                earliest_logged_wrong_sense=sorted(early_mismatch, key=lambda e: e['start_ns']),
                observers={p: sha(source/p) for p in LEGACY})



def read_references(source, project_phase3, case, p, observer):
    """Diagnostic controls are optional. All supplied controls must be independently sealed."""
    analyses, waveform_metrics, normalized, provenance = {}, {}, {}, {}
    for tag, directory in source_runs(source,project_phase3,case.name).items():
        record = p['references'][tag]
        assert record['corner']==case.name
        tag_name = f'{tag}_physical_{case.name.lower()}' if tag=='v6' else f'uniform_virtual_{case.name.lower()}'
        if record['status']!='VERIFIED' or any(not (directory/name).is_file() for name in record.get('files',{})):
            provenance[tag_name] = {'status':'NOT_OBSERVED','corner':case.name}
            waveform_metrics[tag_name] = {'status':'NOT_OBSERVED'}
            continue
        for name,digest in record['files'].items():
            assert sha(directory/name)==digest, (tag,case.name,name)
        data = load(directory/'analysis.json')
        receipt = load(directory/'simulation.json')
        assert data['simulation']['waveform_sha256']==receipt['waveform_sha256']
        analyses[tag]=data
        normalized[tag_name]=disambiguate_reference(data)
        provenance[tag_name]=dict(analysis_sha256=sha(directory/'analysis.json'),
                                  waveform_sha256=receipt['waveform_sha256'],corner=case.name)
        if (directory/'waveform.dat').is_file():
            t, raw = observer.verify_waveform(directory)
            mapping = load(directory/'map.json')
            waveform_metrics[tag_name]=rail_analysis(observer,t,observer.analysis_signals(raw,mapping),
                                                      normalized[tag_name],mapping)
        else:
            waveform_metrics[tag_name]={'status':'NOT_OBSERVED'}
    return analyses, waveform_metrics, normalized, provenance


def write_margins(case, raw, t):
    """Keep the historical per-bit summary and add the original time-grid brackets."""
    reads = raw['reads']
    rows = []
    for c,read in reads.items():
        for b,lane in enumerate(read['lanes']):
            e = lane['electrical']
            d, sense = lane.get('d_correct_margin_ns'), e.get('stable_decision_margin_ns')
            cap = e.get('capture_ns')
            bound = lambda v: [float(t[max(0,min(len(t)-1,n))])
                               for n in (np.searchsorted(t,v)-1,np.searchsorted(t,v))] if v is not None else None
            rows.append(dict(cycle=c, bit=b, capture_ns=cap,
                capture_bracket_ns=lane['capture']['bracket_ns'] if lane['capture'] else None,
                d_margin_ns=d,sense_margin_ns=sense,joint_margin_ns=e['joint_d_sense_margin_ns'],
                d_stable_sample_interval_ns=bound(cap-d if None not in (cap,d) else None),
                sense_stable_sample_interval_ns=bound(e['pair_correct_from_ns']),
                limiter='NOT_OBSERVED' if None in (d,sense) else 'D' if d<sense else 'SA/SAB' if sense<d else 'D+SA/SAB'))
    save(case/'timing_samples.json',dict(method='Native capture brackets and stability sample intervals. '
                                         'Sub-step interpolated differences are diagnostic only.',rows=rows))
    with (case/'per_bit.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['bit','min_joint_margin_ns','min_d_margin_ns','min_sense_margin_ns','last_recovery_ns'])
        for b in range(8):
            measures = [read['lanes'][b]['electrical'] for read in reads.values()]
            def bound(values,select=min):
                return select((v for v in values if v is not None),default=None)
            writer.writerow([b,bound(m['joint_d_sense_margin_ns'] for m in measures),
                bound(read['lanes'][b].get('d_correct_margin_ns') for read in reads.values()),
                bound(m['stable_decision_margin_ns'] for m in measures),
                bound((v for m in measures for v in m['recovery'].values()),max)])
    return rows


def precharge_windows(observer, t, s, currents, raw, mapping):
    # Keep the former post-capture observer intact and also review the whole read.
    records = {}
    for cycle,(start,row,_) in observer.READS.items():
        rows=observer.win(t,start-.1,start+19.9)
        grid=t[rows]
        records[str(cycle)]={}
        for bit,lane in enumerate(raw['reads'][cycle]['lanes']):
            col=mapping['probes']['columns'][str(bit)]
            vectors=col['currents']
            pulse=observer.current_overlap(grid,currents[vectors['tail']][rows],
                {name:currents[value][rows] for name,value in vectors.items() if name.startswith('X')},
                s[col['voltages']['clk_tail']][rows])
            cap=lane['electrical'].get('capture_ns')
            wl_wave=s[observer.V(observer.ROW_WL[row])]
            prech_wave=s[mapping['probes']['control']['precharge_plate']]
            overlaps=[]
            for a,b in pulse['intervals_ns']:
                native=t[(t>=a)&(t<=b)]
                timeline=np.r_[a,native,b]
                wl=np.interp(timeline,t,wl_wave)
                pre=np.interp(timeline,t,prech_wave)
                overlaps.append(dict(interval_ns=[a,b],
                    relative_to_capture_ns=[a-cap,b-cap] if cap is not None else None,
                    wl_range_v=[float(wl.min()),float(wl.max())],
                    prech_range_v=[float(pre.min()),float(pre.max())],
                    native_sample_count=len(native)))
            records[str(cycle)][str(bit)]=dict(window_ns=[float(grid[0]),float(grid[-1])],
                total_ps=pulse['duration_ps'], intervals=overlaps)
    return {'marker_ua':1,'scope':'Whole C250 read window, from cycle start -0.1 ns to end +19.9 ns',
            'cycles':records}


def evaluate(source, project_phase3, physical, case):
    """Evaluate one completed receipt. No call in this module launches SPICE."""
    assert case.name in CORNERS
    p = reverify(physical,case)
    sim = load(case/'simulation.json')
    if sim['status']!='COMPLETED':
        result = dict(corner=case.name, verdict='INCONCLUSIVE', simulation=sim,
                      gaps=['Transient or export incomplete'])
        save(case/'qualification.json',result)
        save(case/'analysis.json',result)
        return result['verdict']
    assert sha(case/'currents.dat')==sim['currents_sha256']
    observer,bus_observer = existing_observers(source)
    t, wave = observer.verify_waveform(case)
    ti, currents = observer.table(case/'currents.dat')
    assert np.array_equal(t,ti)
    mapping = load(case/'map.json')
    assert mapping['physical_pex_sha256']==PINNED['pex']
    s = observer.analysis_signals(wave,mapping)
    refs, ref_rails, normalized, identity = read_references(source,project_phase3,case,p,observer)
    raw = qualification(source,case,refs,observer,bus_observer,t,s,currents,mapping)
    if raw['verdict']==f'PHYSICAL_UNIFORM_C250_PASS_{case.name}' and summary(raw)['retained_pairs']!=48:
        raw['verdict']='INCONCLUSIVE'
        raw['gaps'].append('Not all 48 storage pairs have the archived clean-retention evidence')
    readings = {str(c):value for c,value in raw['reads'].items()}
    rails = rail_analysis(observer,t,s,readings,mapping)
    dynamics = comparisons(observer,t,s,dict(reads=readings),dict(reads=normalized,physical_map=mapping))
    raw['first_divergences']=first_divergences(observer,t,s,raw,mapping)
    raw['reference_hashes']=identity
    save(case/'power.json',{**rails,'references':ref_rails})
    save(case/'electrical_comparison.json',dict(references=identity,cycles=dynamics))
    save(case/'precharge_windows.json',precharge_windows(observer,t,s,currents,raw,mapping))
    save(case/'analysis.json',raw)
    write_lanes(case,raw)
    timing=write_margins(case,raw,t)
    metrics=summary(raw)
    known = [row for row in timing if row['joint_margin_ns'] is not None]
    metrics['limiting_lane']=min(known,key=lambda row:row['joint_margin_ns']) if known else None
    save(case/'qualification.json',metrics)
    return raw['verdict']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('source','project_phase3','physical','case'):
        parser.add_argument(key,type=Path)
    a=parser.parse_args()
    print(evaluate(*(getattr(a,k).resolve() for k in ('source','project_phase3','physical','case'))))

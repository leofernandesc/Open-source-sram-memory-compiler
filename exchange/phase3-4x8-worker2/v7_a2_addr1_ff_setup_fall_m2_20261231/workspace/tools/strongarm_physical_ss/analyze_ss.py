"""Apply the historical C250 verdict and compare directly measured SS waveforms."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

from prepare_ss import CLOSURE, PINNED, load, node, save, sha
from build_variant import PINNED as V6
from analyze_variant import existing_observers, first_mid, qualification, summary, write_lanes

RAIL_MARK_V = .010


def intervals(t, values, threshold):
    """Intervals above threshold with linear crossings on the exported grid."""
    active = values > threshold
    indices = np.flatnonzero(active[1:] != active[:-1])
    edges = t[indices] + (t[indices+1]-t[indices]) * (
        (threshold-values[indices]) / (values[indices+1]-values[indices]))
    bounds = ([t[0]] if active[0] else []) + edges.tolist() + ([t[-1]] if active[-1] else [])
    return [[float(a), float(b)] for a,b in zip(bounds[::2], bounds[1::2])]


def interval_totals(limits):
    return dict(intervals_ns=limits, total_ps=1000*sum(b-a for a,b in limits),
                longest_ps=1000*max((b-a for a,b in limits),default=0))


def extremum(t, values, maximum=False):
    idx = int(np.argmax(values) if maximum else np.argmin(values))
    return dict(time_ns=float(t[idx]), value_v=float(values[idx]))


def rail_analysis(observer, t, s, reads, mapping):
    per_cycle = {}
    for cycle, (start, row, _expected) in observer.READS.items():
        cols = mapping['probes']['columns']
        trunk = s[mapping['probes']['control']['trunk']]
        measures = observer.clock_metrics(t,trunk,start-.1,start+19.9)
        first = first_mid(measures, 'up', '20')
        branches = [observer.clock_metrics(t,s[col['voltages']['sclk']],start-.1,start+19.9)
                    for col in cols.values()]
        down = [first_mid(clock, 'down', '20') for clock in branches]
        if first is None or None in down:
            per_cycle[str(cycle)] = dict(status='NOT_OBSERVED')
            continue
        cap = [lane['electrical'].get('capture_ns') for lane in reads[str(cycle)]['lanes']]
        contexts = {'clock_active': (first,max(down)), 'through_recovery': (first,start+19.9)}
        if None not in cap and min(cap) > first:
            contexts['through_first_capture'] = (first,min(cap))
        stages = {}
        for name,(lo,hi) in contexts.items():
            grid = np.r_[lo,t[(t>lo)&(t<hi)],hi]
            sample = lambda vector: np.interp(grid,t,s[vector])
            voltages = {
                'vdd':np.asarray([sample(col['voltages']['vdd']) for col in cols.values()]),
                'vss':np.asarray([sample(col['voltages']['vss']) for col in cols.values()]),
            }
            delta = voltages['vdd']-voltages['vss']
            d_vdd = sample('v(vdd)')-voltages['vdd']
            d_vss = voltages['vss']-(sample('v(vss)') if 'v(vss)' in s else 0.0)
            lanes = {}
            for bit in range(8):
                levels = dict(vdd_min=extremum(grid,voltages['vdd'][bit]),
                              vss_max=extremum(grid,voltages['vss'][bit],True),
                              differential_min=extremum(grid,delta[bit]),
                              vdd_drop=interval_totals(intervals(grid,d_vdd[bit],RAIL_MARK_V)),
                              vss_lift=interval_totals(intervals(grid,d_vss[bit],RAIL_MARK_V)))
                lanes[str(bit)] = levels
            excursions = np.logical_or(d_vdd>RAIL_MARK_V, d_vss>RAIL_MARK_V)
            simultaneous = excursions.sum(axis=0)
            peak = int(simultaneous.max())
            all_min = extremum(grid,delta.min(axis=0))
            at_min = int(np.argmin(delta.min(axis=0)))
            stages[name] = dict(interval_ns=[lo,hi], lanes=lanes,
                max_simultaneous_columns=peak, time_of_max_simultaneous_ns=float(grid[np.argmax(simultaneous)]),
                min_delta=all_min, columns_delta_at_min_ns_v=delta[:,at_min].tolist())
        per_cycle[str(cycle)] = stages
    return dict(marker_v=RAIL_MARK_V, cycles=per_cycle,
        terminal_scope='Physical local reset PMOS SA supply and tail NMOS return; durations marked relative to the external rails.')


def disambiguate_reference(reference_analysis):
    reads = {}
    for cycle, read in reference_analysis['reads'].items():
        if 'column_diagnostics' in read:
            read = {**read, 'phases':read['phase_summary'],
                    'lanes':[{**lane,'electrical':read['column_diagnostics'][str(bit)]}
                             for bit,lane in enumerate(read['lanes'])]}
        reads[str(cycle)] = read
    return reads


def comparisons(observer, t, s, result, historical):
    mapping = historical['physical_map']
    findings = {}
    for cycle,(start,row,expected) in observer.READS.items():
        c = str(cycle)
        current = result['reads'][c]
        references = {name: data[c] for name,data in historical['reads'].items()}
        clocks = current['clocks']
        driver = observer.clock_metrics(t,s[mapping['probes']['control']['driver_terminal']],start-.1,start+19.9)
        wl = observer.clock_metrics(t,s[observer.V(observer.ROW_WL[row])],start-.1,start+19.9)
        pick = lambda clk: first_mid(clk, 'up', '50')
        align = lambda a,b: 1000*(a-b) if None not in (a,b) else None
        trunk = clocks['trunk']['triple']
        trunk50, tap50, wl50 = pick(trunk),pick(clocks['tap80']['triple']),pick(wl)
        findings[c] = dict(trunk=trunk,wl=wl,driver_terminal=driver,
                          trunk_after_driver_ps=align(trunk50,pick(driver)),
                          trunk_after_tap80_ps=align(trunk50,tap50),trunk_after_wl_ps=align(trunk50,wl50),
                          skew_tail_50_ps=current['phases']['tail_gate_skew_ps'], 
                          refs={}, lanes=[])
        for name,read in references.items():
            ref_clock = read['clocks']['trunk']['triple']
            findings[c]['refs'][name] = dict(trunk=ref_clock,
                trunk_delta_physical_minus_reference_ps=align(trunk50,pick(ref_clock)),
                up_slew_delta_physical_minus_reference_ps=(trunk['up_slew_ps']-ref_clock['up_slew_ps']
                    if None not in (trunk['up_slew_ps'],ref_clock['up_slew_ps']) else None),
                trunk_after_tap80_ps=read['phases']['tap80_to_trunk_ps'])
        for bit,lane in enumerate(current['lanes']):
            m = lane['electrical']
            probes = mapping['probes']['columns'][str(bit)]
            vv = probes['voltages']
            currents = m.get('currents',{})
            overlaps = {}
            for label in ('reset_overlap_eval','reset_overlap_end','precharge_overlap_end'):
                data = currents.get(label, {})
                sampled = []
                for lo,hi in data.get('intervals_ns',[]):
                    grid = np.r_[lo,t[(t>lo)&(t<hi)],hi]
                    wl_i = np.interp(grid,t,s[observer.V(observer.ROW_WL[row])])
                    pre_i = np.interp(grid,t,s[mapping['probes']['control']['precharge_plate']])
                    sampled.append(dict(interval_ns=[lo,hi],wl_min_v=float(wl_i.min()),
                                        wl_max_v=float(wl_i.max()),prech_min_v=float(pre_i.min()),
                                        prech_max_v=float(pre_i.max())))
                overlaps[label] = dict(duration_ps=data.get('duration_ps'), intervals=sampled)
            stages = {name: check for name,check in m['checkpoints'].items()
                      if name in ('clk20','clk50','clk80','tail_1ua','valid_pair','capture')}
            lane_report = dict(bit=bit,expected=(expected>>bit)&1,
                activation_ns=first_mid(clocks[f'b{bit}_clk_tail']['triple'],'up','50'),
                gate_slew_ps=clocks[f'b{bit}_clk_tail']['triple']['up_slew_ps'],
                sense_stable_ns=m['pair_correct_from_ns'],d_margin_ns=lane.get('d_correct_margin_ns'),
                joint_margin_ns=m['joint_d_sense_margin_ns'],
                blb_minus_bl_at_tail_1ua_v=stages.get('tail_1ua',{}).get('v',{}).get('blb_minus_bl'),
                recovery_ns=m['recovery'],overlaps=overlaps)
            lane_report['references'] = {name:{
                'joint_margin_ns':rd['lanes'][bit]['electrical'].get('joint_d_sense_margin_ns'),
                'tail_gate50_ns':first_mid(rd['clocks'][f'b{bit}_sclk']['triple']),
                'tail_peak_ua':rd['lanes'][bit]['electrical'].get('currents',{}).get('tail_eval',{}).get('peak_abs_ua')
            } for name,rd in references.items()}
            findings[c]['lanes'].append(lane_report)
    return findings


def first_divergences(observer,t,s,result,mapping):
    failures = []
    cols = mapping['probes']['columns']
    for cycle, write in result['storage'].items():
        for bit, pair in write['retention'].items():
            if not (pair['opposite_pair_at_end'] or pair['wrong_sample_count'] >= 2):
                continue
            cell = cols[str(bit)]['voltages']['cells'][str(write['row'])]
            q, qb = s[cell['q']], s[cell['qb']]
            expected = (write['payload'] >> int(bit)) & 1
            opposite = ((q<=observer.LOW)&(qb>=observer.HIGH)) if expected else ((q>=observer.HIGH)&(qb<=observer.LOW))
            indexes = np.flatnonzero(opposite & observer.win(t,pair['begin_ns'],pair['end_ns']))
            if len(indexes):
                failures.append(dict(cycle=int(cycle),bit=int(bit),stage='Q/QB após WL de escrita',
                                     time_ns=float(t[indexes[0]])))
    for cycle,(start,row,payload) in observer.READS.items():
        for lane in result['reads'][cycle]['lanes']:
            bit = lane['bit']
            expected = lane['expected']
            diagnostic = lane['electrical']
            pair = lane['storage']
            cap = diagnostic.get('capture_ns')
            path = mapping['probes']['columns'][str(bit)]['voltages']
            if pair['opposite_pair_at_end'] or pair['wrong_sample_count'] >= 2:
                q,qb = (s[path['cells'][str(row)][name]] for name in ('q','qb'))
                opposite = ((q<=observer.LOW)&(qb>=observer.HIGH)) if expected else ((q>=observer.HIGH)&(qb<=observer.LOW))
                indices = np.flatnonzero(opposite & observer.win(t,pair['begin_ns'],pair['end_ns']))
                if len(indices):
                    failures.append(dict(cycle=cycle,bit=bit,stage='Q/QB da bitcell',
                                         time_ns=float(t[indices[0]])))
                    continue
            if diagnostic['pair_wrong_from_ns'] is not None:
                failures.append(dict(cycle=cycle,bit=bit,stage='SA/SAB',
                                     time_ns=diagnostic['pair_wrong_from_ns']))
                continue
            if lane['evidence']=='FAIL':
                at = {'d':cap,'q':start+11,'data':start+11.5}
                for signal in at:
                    if lane.get(signal+'_bit') == 1-expected and at[signal] is not None:
                        failures.append(dict(cycle=cycle,bit=bit,stage=signal.upper(),time_ns=at[signal]))
                        break
    return sorted(failures,key=lambda entry:entry['time_ns'])


def evaluate(source, virtual, run):
    raw = qualification(source,run,reference_pex_sha256=V6['pex'])
    raw['verdict'] = {'VIRTUAL_UNIFORM_PASS':'PHYSICAL_UNIFORM_C250_PASS_SS',
                      'VIRTUAL_UNIFORM_FAIL':'PHYSICAL_UNIFORM_C250_FAIL_SS'}.get(raw['verdict'],raw['verdict'])
    if 'reads' in raw and raw['verdict'] == 'PHYSICAL_UNIFORM_C250_PASS_SS' and summary(raw)['retained_pairs'] != 48:
        raw['verdict'] = 'INCONCLUSIVE'
        raw['gaps'].append('Not all 48 storage pairs have the archived clean-retention evidence')
    if 'reads' not in raw:
        save(run/'analysis.json',raw)
        save(run/'qualification.json',raw)
        return raw['verdict']
    observer,_ = existing_observers(source)
    t, s = observer.verify_waveform(run)
    ti,i = observer.table(run/'currents.dat')
    assert np.array_equal(t,ti)
    physical_map = load(run/'map.json')
    assert physical_map['physical_pex_sha256'] == PINNED['pex']
    s = observer.analysis_signals(s,physical_map)
    historical_run = source/CLOSURE/'c250/SS'
    refs = {}
    ref_hashes = {}
    ref_rails = {}
    for tag,directory in [('v6_physical_ss',historical_run),('uniform_virtual_ss',virtual)]:
        reference = load(directory/'analysis.json')
        receipt = load(directory/'simulation.json')
        assert reference['simulation']['waveform_sha256'] == receipt['waveform_sha256']
        ref_hashes[tag] = dict(analysis_sha256=sha(directory/'analysis.json'),
                               waveform_sha256=receipt['waveform_sha256'])
        refs[tag] = disambiguate_reference(reference)
        if (directory/'waveform.dat').is_file():
            tref, sref = observer.verify_waveform(directory)
            ref_map = load(directory/'map.json')
            ref_rails[tag] = rail_analysis(observer,tref,observer.analysis_signals(sref,ref_map),refs[tag],ref_map)
        else:
            ref_rails[tag] = {'status':'NOT_OBSERVED'}
    readings = {str(c):value for c,value in raw['reads'].items()}
    rails = rail_analysis(observer,t,s,readings,physical_map)
    dynamics = comparisons(observer,t,s,dict(reads=readings),dict(reads=refs,physical_map=physical_map))
    raw['first_divergences'] = first_divergences(observer,t,s,raw,physical_map)
    raw['reference_hashes'] = ref_hashes
    save(run/'power.json',{**rails, 'references':ref_rails})
    save(run/'electrical_comparison.json',dict(references=ref_hashes, cycles=dynamics))
    save(run/'analysis.json',raw)
    write_lanes(run,raw)
    save(run/'qualification.json',summary(raw))
    with (run/'per_bit.csv').open('w',newline='') as stream:
        result = csv.writer(stream)
        result.writerow(['bit','min_joint_margin_ns','min_d_margin_ns','min_sense_margin_ns','last_recovery_ns'])
        for b in range(8):
            measures = [read['lanes'][b]['electrical'] for read in raw['reads'].values()]
            def bound(values,f=min):
                return f((v for v in values if v is not None),default=None)
            result.writerow([b,bound(m['joint_d_sense_margin_ns'] for m in measures),
                bound(read['lanes'][b].get('d_correct_margin_ns') for read in raw['reads'].values()),
                bound(m['stable_decision_margin_ns'] for m in measures),
                bound((v for m in measures for v in m['recovery'].values()),max)])
    return raw['verdict']


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('virtual',type=Path)
    parser.add_argument('run',type=Path)
    args = parser.parse_args()
    print(evaluate(*(p.resolve() for p in (args.source,args.virtual,args.run))))

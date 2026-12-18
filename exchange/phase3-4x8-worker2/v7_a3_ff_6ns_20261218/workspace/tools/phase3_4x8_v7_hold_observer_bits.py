#!/usr/bin/env python3
"""Audit a selected DATA bit on the isolated v7 falling hold fixture."""
import math
import sys
from pathlib import Path

from phase3_4x8_supervisor import V7, V7_BATCH, V7_PEX_SHA, read, require, sha, write

REFERENCE = V7_BATCH / 'source/integrated/reference'
sys.path.insert(0, str(V7 / 'tools/phase3'))
import compact_sweep as compact


def classify(fixture, target_pass, old_state):
    if not fixture:
        return 'INCONCLUSIVE'
    if target_pass:
        return 'PASS'
    return 'FAIL' if old_state else 'INCONCLUSIVE'


def verify(run, horizon):
    sim = read(run / 'simulation.json')
    pre = read(run / 'preflight.json')
    attempt = read(run / 'attempt.json')
    require(pre['physical_pex_sha256'] == V7_PEX_SHA, 'PEX identity')
    require(attempt['preflight_sha256'] == sha(run / 'preflight.json'), 'Attempt identity')
    require(all(sha(run / n) == h for n, h in pre['outputs'].items()), 'Input hashes')
    require(sim['model_files_verified'] == attempt['model_files_verified'] == len(read(run / 'model_hashes.json')) == 319, 'Model closure')
    require(sim['status'] == 'COMPLETED' and sim['returncode'] == 0 and not sim['errors'], 'Incomplete simulator receipt')
    require(all(math.isclose(sim[k], horizon, abs_tol=1e-5) for k in ('simulation_ns','currents_end_ns')), 'Incomplete horizon')
    for n,k in [('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'),('ngspice.log','log_sha256')]:
        require(sha(run / n) == sim[k], 'Output identity: ' + n)
    return sim


def load_trace(run):
    from integrated_analyzer import observers
    replay = observers(REFERENCE)
    trace, t, signals = compact.nominal.observations(run)
    return replay, trace, t, signals


def rising(rows, col, begin, end):
    from phase3_rc_characterization import crossing
    marks = [crossing(rows,col,begin,end,v,'rise') for v in (.36,.9,1.44)]
    reverse = [crossing(rows,col,begin,end,v,'fall') for v in (.36,.9,1.44)]
    return [m[0] for m in marks] if all(len(m)==1 for m in marks) and not any(reverse) and marks[0][0]<marks[1][0]<marks[2][0] else None


def audit(run):
    import numpy as np
    run = run.resolve()
    plan = read(run / 'schedule.json')
    sim = verify(run, plan['stop_ns'])
    replay, trace, t, signals = load_trace(run)
    from phase3_rc_characterization import valid_suffix_start
    from analyze_phase3_integrated_ss import high_phase
    from run_phase3_eco_pex import protocol_checks
    from measure_phase3_access_disable import measure_word
    from review_phase3_bus_ss import CONTROL_OFF, bounded_current, currents, le
    cycles = plan['cycles']
    target = cycles[plan['target_cycle']]
    bit = plan['target_bit']
    require(isinstance(bit, int) and 0 <= bit < 8 and target['cycle'] == 7 and target['expected'] == 255, 'Unexpected pilot target')
    rows, cols = trace.rows, trace.cols
    rise = target['rise_ns']
    from phase3_rc_characterization import crossing
    offset = plan['programmed_host0_hold_ps']
    start = (target['host_enable_ns']-.2)*1e-9
    split = (rise+offset/1000-.15)*1e-9
    end = (target['fall_ns']-1)*1e-9
    data_rise = rising(rows,bit+2,start,split)
    marks = [crossing(rows,bit+2,split,end,v,'fall') for v in (1.44,.9,.36)]
    reverse = [crossing(rows,bit+2,split,end,v,'rise') for v in (.36,.9,1.44)]
    data_edge = [m[0] for m in marks] if all(len(m)==1 for m in marks) and not any(reverse) and marks[0][0]<marks[1][0]<marks[2][0] else None
    clk_edge = rising(rows,1,(rise-.1)*1e-9,(rise+.2)*1e-9)
    stable = None if data_edge is None else valid_suffix_start(rows,bit+2,data_edge[0],end,0)
    actual = (data_edge[1]-clk_edge[1])*1e12 if data_edge and clk_edge else None
    arr = np.asarray(rows)
    strong = (t >= target['host_enable_ns']+.25) & (t <= target['fall_ns']-1)
    valid_stimulus = bool(data_rise and data_edge and clk_edge and data_rise[2]<data_edge[0] and stable is not None and stable <= data_edge[2]+1e-15 and abs(actual-offset)<=100)
    gates = {'effective_stimulus':valid_stimulus,'strong_host':bool(np.any(strong) and np.all(arr[strong,cols['v(HOST_EN)']]>=1.44))}
    protocol = protocol_checks(rows,cols,cycles)
    gate_checks = [p for p in protocol if p.get('scope')!='diagnostic' and not (p.get('cycle')==target['cycle'] and p['bit']==bit)]
    gates['independent_protocol'] = all(p['status']=='PASS' for p in gate_checks)
    target_din = next(p for p in protocol if p['kind']=='write_data_ready_before_we20' and p['cycle']==target['cycle'] and p['bit']==bit)
    gates['unique_write_enable'] = target_din['we20_ns'] is not None
    current = None
    if data_edge:
        arr = np.asarray(rows)
        mask = strong & ((t <= data_edge[0]*1e9-.25) | (t >= data_edge[2]*1e9+.25))
        if np.any(mask):
            current = float(np.max(np.abs(arr[mask,cols[f'i(v_sense_host{bit})']]))*1e6)
    gates['target_steady_current'] = current is not None and current <= 50
    phases = {c['cycle']:high_phase(rows,cols,c) for c in cycles}
    gates['control_address_wordlines'] = all(all(p[k] for k in ('wl_ok','mode_ok','address_ok')) for p in phases.values())
    pins = read(run/'internals.json')['probes']['columns']
    retention = {}
    for c in cycles:
        if c['kind']!='write':
            continue
        # Test retention until just before the next write to the same row, or the final idle.
        later = next((x for x in cycles[c['cycle']+1:] if x['kind']=='write' and x['row']==c['row']),None)
        end = later['control_start_ns']-.1 if later else plan['stop_ns']-.2
        for b in range(8):
            cell = pins[str(b)]['voltages']['cells'][str(c['row'])]
            expected = (c['expected']>>b)&1
            item = replay.state_range(t,signals,cell,c['fall_ns']+.55,end,expected)
            item['verdict'] = replay.result_range(item)
            retention[f"{c['cycle']}:{b}"] = item
    key = f"{target['cycle']}:{bit}"
    gates['independent_retention'] = all(v['verdict']=='PASS' for k,v in retention.items() if k!=key)
    reads = {}
    target_read = target['readback_cycle']
    for c in cycles:
        if c['kind'] not in ('read','prime'):
            continue
        result = compact.nominal.Results(run)
        good, detail = compact.nominal.read_metrics(trace,c,result)
        reads[str(c['cycle'])] = detail
        if c['cycle'] != target_read:
            # A verified failed target write leaves the target bit already low on the
            # immediately following complementary read. Check its stable low
            # interval and all seven real falling edges independently.
            if (not good and c['cycle'] == target_read + 1 and old_proven
                    and c['expected'] == 0 and c['previous_word'] == 255):
                from phase3_rc_characterization import crossing
                word_good, _ = compact.nominal.read_metrics(trace, dict(c, kind='prime'), compact.nominal.Results(run))
                fall, end = detail['clk_fall50_s'], detail['observation_end_s']
                lanes = []
                for lane in detail['bits']:
                    b = lane['bit']
                    marks = [crossing(rows,b+2,fall,end,v,'fall') for v in (1.44,.9,.36)]
                    reverse = [crossing(rows,b+2,fall,end,v,'rise') for v in (.36,.9,1.44)]
                    stable = valid_suffix_start(rows,b+2,fall,end,0)
                    valid = lane['internal_capture_verified'] and lane['drive_enabled'] and stable is not None and not any(reverse)
                    if b == bit:
                        valid = valid and lane['transition'] is None and not any(marks) and stable <= fall+1e-15
                    else:
                        valid = valid and lane['transition']=='fall' and all(len(m)==1 for m in marks)
                        if valid:
                            a,m,z = (x[0] for x in marks)
                            valid = lane['local_capture_s'] <= a < m < z and stable <= z+1e-15
                    lanes.append(dict(bit=b,pass_=bool(valid),fall_crossings_s=marks,stable_since_s=stable))
                good = bool(word_good and all(l['pass_'] for l in lanes))
                detail['recovery_from_verified_old_state'] = dict(previous_actual_word=f'0x{255 & ~(1 << bit):02X}',word_verified=bool(word_good),lane_checks=lanes)
            gates[f"read_{c['cycle']}"] = good
            continue
        blank = [le(cols['v(HOST_WEAK_EN)'],CONTROL_OFF)]
        for b in range(8):
            host,_,weak = currents(cols,b,False)
            blank += bounded_current(host)+bounded_current(weak)
        gates['target_read_ownership'] = trace.through(detail['clk_fall50_s']*1e9,detail['observation_end_s']*1e9,blank)
        gates['target_other_lanes'] = all(x['internal_capture_verified'] and x['drive_enabled'] and x['data_valid_since_s'] is not None and x['transition']=='rise' for x in detail['bits'] if x['bit']!=bit)
        target_good = good and retention[key]['verdict']=='PASS' and target_din['status']=='PASS'
        alternate = measure_word(rows,cols,dict(c,expected=c['expected'] & ~(1<<bit)))
        old = alternate['bits'][bit]
        cell = pins[str(bit)]['voltages']['cells'][str(target['row'])]
        old_retention = replay.state_range(t,signals,cell,target['fall_ns']+.55,plan['stop_ns']-.2,0)
        old_proven = replay.result_range(old_retention)=='PASS' and old['internal_capture_verified'] and old['drive_enabled'] and old['data_valid_since_s'] is not None and alternate['word_verification']=='VERIFIED'
    result = dict(status=classify(all(gates.values()),target_good,old_proven), candidate=V7_PEX_SHA,
                  signoff_achieved=False, qualification='DIAGNOSTIC_ONLY', gates=gates,
                  programmed_hold_ps=offset,
                  actual_hold_ps=actual if valid_stimulus else None,
                  data_crossings_ns=[x*1e9 for x in data_edge] if data_edge else None,
                  clock_crossings_ns=[x*1e9 for x in clk_edge] if clk_edge else None,
                  target_steady_current_ua=current,target_din=target_din,target_old_state_proven=old_proven,
                  retention=retention,old_retention=old_retention,reads=reads,protocol=protocol,
                  elapsed_s=sim['elapsed_s'], simulation_sha256=sha(run/'simulation.json'),
                  preflight_sha256=sha(run/'preflight.json'), observer_sha256=sha(Path(__file__).resolve()),
                  waveform_sha256=sim['waveform_sha256'],currents_sha256=sim['currents_sha256'])
    return result


def regression():
    run = V7_BATCH/'TT-50ps-5ff/TT'
    verify(run,884.5)
    replay,trace,t,signals = load_trace(run)
    plan = read(run/'schedule.json')
    first = next(c for c in plan['cycles'] if c['kind']=='read')
    good,detail = compact.nominal.read_metrics(trace,first,compact.nominal.Results(run))
    require(good and detail['word_verification']=='VERIFIED','Sealed A1 read replay')
    clk = rising(trace.rows,1,(first['rise_ns']-.1)*1e-9,(first['rise_ns']+.2)*1e-9)
    require(clk is not None,'A1 actual CLK edge')
    marks = rising([(0,0),(1,1.8),(2,1.8)],1,0,2)
    require(marks is not None and all(math.isclose(a,b,abs_tol=1e-12) for a,b in zip(marks,(.2,.5,.8))),'Synthetic crossing')
    require(rising([(0,0),(1,1.8),(2,0),(3,1.8)],1,0,3) is None,'Ambiguous edge')
    require([classify(*args) for args in [(True,True,False),(True,False,True),(True,False,False),(False,True,False)]]==['PASS','FAIL','INCONCLUSIVE','INCONCLUSIVE'],'Classification')
    return dict(status='PASS_OFFLINE_REGRESSION',source_waveform_sha256=sha(run/'waveform.dat'),observer_sha256=sha(Path(__file__).resolve()),a1_read_cycle=first['cycle'],a1_clk_crossings_ns=[v*1e9 for v in clk],synthetic_crossings=True,classification=True)


if __name__=='__main__':
    if sys.argv[1]=='regression':
        print(regression())
    else:
        run=Path(sys.argv[1]).resolve()
        out=run/'a2-observation-v3.json'
        require(not out.exists(),'Preserve existing observation')
        write(out,dict(audit(run),prior_observation_sha256=sha(run/'a2-observation.json')))
        print(read(out)['status'])

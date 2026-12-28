#!/usr/bin/env python3
"""Audit clock pulse diagnostic with native threshold crossings and full readback."""
import math
import re
from pathlib import Path
import phase3_4x8_supervisor as s
import phase3_4x8_v7_hold_observer_v2 as shared


def clock_check(rows,cycles,high,low,slew_ps=50):
    from phase3_rc_characterization import crossing
    edges=[]
    tol_ns=.01 # 10 ps threshold interpolation / programmed width tolerance
    for c in cycles:
        item={}
        for kind in ('rise','fall'):
            nominal=c[kind+'_ns']; levels=(.36,.9,1.44) if kind=='rise' else (1.44,.9,.36)
            a,b=(nominal-.01)*1e-9,(nominal+slew_ps/1000+.02)*1e-9
            marks=[crossing(rows,1,a,b,v,kind) for v in levels]
            reverse=[crossing(rows,1,a,b,v,'fall' if kind=='rise' else 'rise') for v in levels]
            if not all(len(m)==1 for m in marks) or any(reverse): return dict(valid=False,reason='missing or ambiguous clock edge',cycle=c['cycle'],edge=kind)
            v=[m[0]*1e9 for m in marks]
            if not v[0]<v[1]<v[2] or abs(v[1]-nominal-slew_ps/2000)>tol_ns: return dict(valid=False,reason='clock edge order or timing',cycle=c['cycle'],edge=kind)
            item[kind]=v
        edges.append(item)
    for level in (.36,.9,1.44):
        for kind in ('rise','fall'):
            if len(crossing(rows,1,rows[0][0],rows[-1][0],level,kind))!=len(cycles): return dict(valid=False,reason='unexpected clock edge outside window',edge=kind)
    highs=[e['fall'][1]-e['rise'][1] for e in edges]
    lows=[b['rise'][1]-a['fall'][1] for a,b in zip(edges,edges[1:])]
    periods=[b['rise'][1]-a['rise'][1] for a,b in zip(edges,edges[1:])]
    valid=all(abs(v-expected)<=tol_ns for series,expected in ((highs,high),(lows,low),(periods,high+low)) for v in series)
    return dict(valid=valid,tolerance_ns=tol_ns,high_ns=highs,low_ns=lows,period_ns=periods,edges_ns=edges)


def window_plan(plan):
    import copy
    p=copy.deepcopy(plan)
    for c,nxt in zip(p['cycles'],p['cycles'][1:]):
        if c['kind'] in ('read','prime'):
            c['calibration']['weak_on_ns']=min(c['calibration']['weak_on_ns'],nxt['control_start_ns']-.1,nxt['rise_ns']-.1)
    return p


def audit(run,reference=False):
    from phase3_4x8_v7_hold_observer_v2 import compact
    plan=s.read(run/'schedule.json');sim=shared.verify(run,plan['stop_ns'])
    replay,trace,t,signals=shared.load_trace(run)
    from analyze_phase3_integrated_ss import high_phase
    from run_phase3_eco_pex import protocol_checks
    p=window_plan(plan);cycles=p['cycles'];rows,cols=trace.rows,trace.cols
    high=p.get('programmed_high_ns',10);low=p.get('programmed_low_ns',10)
    clock=clock_check(rows,cycles,high,low,p.get('clock_slew_ps',50))
    deck=(run/'bench.spice').read_text()
    gates={'clock':clock['valid'],'no_artificial_ic':not re.search(r'^\s*\.(?:ic|nodeset)\b',deck,re.M|re.I)}
    details={};retention={};reads={};protocol=[];errors=[]
    if clock['valid']:
        try:
            phases={str(c['cycle']):high_phase(rows,cols,c) for c in cycles}
            gates['address_mode_wl']=all(all(x[k] for k in ('wl_ok','mode_ok','address_ok')) for x in phases.values());details['phases']=phases
            protocol=protocol_checks(rows,cols,cycles)
            gates['protocol']=all(x['status']=='PASS' for x in protocol if x.get('scope')!='diagnostic')
            pins=s.read(run/'internals.json')['probes']['columns']
            for c in cycles:
                if c['kind']=='write':
                    later=next((x for x in cycles[c['cycle']+1:] if x['kind']=='write' and x['row']==c['row']),None)
                    end=later['control_start_ns']-.1 if later else p['stop_ns']-.2
                    for b in range(8):
                        cell=pins[str(b)]['voltages']['cells'][str(c['row'])]
                        item=replay.state_range(t,signals,cell,c['fall_ns']+.55,end,(c['expected']>>b)&1)
                        item['verdict']=replay.result_range(item);retention[f"{c['cycle']}:{b}"]=item
                elif c['kind'] in ('read','prime'):
                    good,d=compact.nominal.read_metrics(trace,c,compact.nominal.Results(run))
                    nxt=cycles[c['cycle']+1]
                    end=d['observation_end_s']*1e9
                    good=bool(good and d['word_verified_from_s'] is not None and d['word_verified_from_s']*1e9<end<nxt['control_start_ns'] and end<nxt['rise_ns'])
                    reads[str(c['cycle'])]={'pass':good,'detail':d}
            gates['retention']=len(retention)==8*sum(c['kind']=='write' for c in cycles) and all(x['verdict']=='PASS' for x in retention.values())
            gates['reads']=len(reads)==sum(c['kind'] in ('read','prime') for c in cycles) and all(x['pass'] for x in reads.values())
            gates['write_readback']=all(str(c['readback_cycle']) in reads and reads[str(c['readback_cycle'])]['pass'] and cycles[c['readback_cycle']]['row']==c['row'] and cycles[c['readback_cycle']]['expected']==c['expected'] for c in cycles if c['kind']=='write')
        except (ValueError,AssertionError,RuntimeError) as e:
            errors.append(str(e));gates['observer_complete']=False
    return dict(status='PASS' if all(gates.values()) and not errors else 'INCONCLUSIVE',qualification='DIAGNOSTIC_ONLY',signoff_achieved=False,candidate=s.V7_PEX_SHA,clock=clock,gates=gates,details=details,retention=retention,reads=reads,protocol=protocol,errors=errors,simulation_sha256=s.sha(run/'simulation.json'),preflight_sha256=s.sha(run/'preflight.json'),waveform_sha256=sim['waveform_sha256'],currents_sha256=sim['currents_sha256'],observer_sha256=s.sha(Path(__file__)),elapsed_s=sim['elapsed_s'])


def regression():
    run=s.BASE/'v7_a2_data0_setup_ss_20261210/SS-DATA0-rise-setup--4000ps/SS'
    result=audit(run,True);print('reference',result['status'],result['gates'],result['errors'],flush=True)
    s.require(result['status']=='PASS','Safe SS reference failed')
    from phase3_4x8_v7_a3_pilot import schedule
    for h,l in ((10,10),(8,10),(10,8),(8,8)):
        p=schedule(h,l);rows=[(0.,0.)]
        for c in p['cycles']:
            for key,old,new in (('rise_ns',0.,1.8),('fall_ns',1.8,0.)):
                t=c[key]*1e-9;rows.extend([(t,old),(t+.05e-9,new)])
        rows.append((p['stop_ns']*1e-9,0.))
        s.require(clock_check(rows,p['cycles'],h,l)['valid'],'Synthetic variable clock')
        s.require(not clock_check(rows[:2]+rows[4:],p['cycles'],h,l)['valid'],'Missing clock edge accepted')
        a,b=rows[2],rows[3];extra=(a[0]+(b[0]-a[0])*.3,0.);extra2=(a[0]+(b[0]-a[0])*.6,1.8)
        s.require(not clock_check(rows[:3]+[extra,extra2]+rows[3:],p['cycles'],h,l)['valid'],'Extra clock edge accepted')
    return dict(status='PASS_OFFLINE_REGRESSION',reference_waveform_sha256=result['waveform_sha256'],reference_simulation_sha256=result['simulation_sha256'],observer_sha256=s.sha(Path(__file__)),reference_gates=result['gates'],synthetic_widths=4)

if __name__=='__main__': print(regression())

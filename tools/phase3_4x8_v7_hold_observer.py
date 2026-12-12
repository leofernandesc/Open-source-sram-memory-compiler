#!/usr/bin/env python3
"""Audit post-clock DATA0 perturbation on the v7 public write interface."""
from pathlib import Path
import numpy as np
import phase3_4x8_supervisor as s
import phase3_4x8_v7_a2_observer_v3 as base


def audit(run):
    from phase3_rc_characterization import crossing
    from run_phase3_eco_pex import protocol_checks
    from analyze_phase3_integrated_ss import high_phase
    run=Path(run).resolve(); plan=s.read(run/'schedule.json'); sim=base.verify(run,plan['stop_ns'])
    replay,trace,t,signals=base.load_trace(run)
    c=plan['cycles'][plan['target_cycle']]; rise=c['rise_ns']; offset=plan['programmed_host0_hold_ps']
    rows,cols=trace.rows,trace.cols
    clk=base.rising(rows,1,(rise-.1)*1e-9,(rise+.2)*1e-9)
    data_rise=base.rising(rows,2,(c['host_payload_ns']-.2)*1e-9,(rise-.1)*1e-9)
    data_fall=[crossing(rows,2,(rise-.05)*1e-9,(rise+offset/1000+.3)*1e-9,v,'fall') for v in (1.44,.9,.36)]
    fall_ok=all(len(x)==1 for x in data_fall)
    actual=(data_fall[1][0]-clk[1])*1e12 if clk and fall_ok else None
    gates={'source_rise_before_clock':data_rise is not None and clk is not None and data_rise[2]<clk[0],
           'single_fall_after_clock':bool(fall_ok and clk and clk[2]<data_fall[0][0]<data_fall[1][0]<data_fall[2][0]),
           'offset_matches':actual is not None and abs(actual-offset)<=100,
           'strong_host_through_fall':fall_ok and data_fall[2][0]*1e9<c['host_off_ns']-1}
    protocol=protocol_checks(rows,cols,plan['cycles'])
    gates['other_protocol']=all(x['status']=='PASS' for x in protocol if x.get('scope')!='diagnostic' and not(x.get('cycle')==c['cycle'] and x.get('bit')==0))
    phases=[high_phase(rows,cols,x) for x in plan['cycles']]
    gates['mode_address_wordline']=all(all(p[k] for k in ('wl_ok','mode_ok','address_ok')) for p in phases)
    reads={}
    for x in plan['cycles']:
        if x['kind'] in ('read','prime'):
            good,details=base.compact.nominal.read_metrics(trace,x,base.compact.nominal.Results(run))
            reads[str(x['cycle'])]=dict(pass_=bool(good),word_verification=details.get('word_verification'))
    target_read=c['readback_cycle'];target_good=reads[str(target_read)]['pass_']
    other_good=all(v['pass_'] for k,v in reads.items() if int(k)!=target_read)
    gates['other_readbacks']=other_good
    status='PASS' if all(gates.values()) and target_good else 'INCONCLUSIVE'
    return dict(status=status,qualification='DIAGNOSTIC_ONLY',candidate=s.V7_PEX_SHA,corner=run.name,
                programmed_hold_ps=offset,actual_hold_ps=actual,gates=gates,target_readback_pass=target_good,
                readbacks=reads,simulation_sha256=s.sha(run/'simulation.json'),preflight_sha256=s.sha(run/'preflight.json'),
                waveform_sha256=s.sha(run/'waveform.dat'),currents_sha256=s.sha(run/'currents.dat'),
                observer_sha256=s.sha(Path(__file__)),signoff_achieved=False,elapsed_s=sim['elapsed_s'])

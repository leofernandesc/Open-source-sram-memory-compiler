"""Inspect c26 DATA capture, WE use, storage and c27 public readback offline."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np

from nominal_prepare import load, save
from integrated_analyzer import observers


def band_interval(t,signal,start,end,one):
    if not t[0]<=start<end<=t[-1]:
        return False
    native=(t>=start)&(t<=end)
    values=np.r_[np.interp([start,end],t,signal),signal[native]]
    return bool(np.count_nonzero(native)>=3 and (min(values)>=1.44 if one else max(values)<=.36))


def analyze(case):
    spec=spec_from_file_location('c26_nominal_observer',Path(__file__).resolve().with_name('analyze.py'))
    nominal=module_from_spec(spec)
    spec.loader.exec_module(nominal)
    historical=observers(case.parent/'reference')
    from analyze_phase3_integrated_ss import high_phase
    from measure_phase3_access_disable import measure_word
    from phase3_rc_characterization import crossing, valid_suffix_start
    from phase3_rc_probe_report import read_word
    from phase3_rc_read_path import WORDLINES
    from run_phase3_eco_pex import protocol_checks

    plan=load(case/'schedule.json')
    write,read=plan['cycles'][26:28]
    instrument=load(case/'instrumentation.json')
    internals=load(case/'internals.json')['probes']['columns']
    trace,t,signals=nominal.observations(case)
    rows,cols=trace.rows,trace.cols
    data=np.asarray(rows).T
    rise=write['rise_ns']
    clk50=trace.edge('v(CLK)',rise,rise+.1,.9,True)
    assert clk50 is not None
    setup,hold=plan.get('data_setup_witness_ns',2.5),1.
    first_change=min(write[n] for n in ('host_enable_ns','host_payload_ns','control_start_ns'))
    before_early=first_change-.1
    before_rise=rise-.1
    low_phase_idle={name:band_interval(t,data[cols[name]],before_early,before_rise,False)
                    for name in (*WORDLINES,'macro_core.write_drive.X')}
    def edges_ns(column,start,end,direction):
        return [x*1e9 for x in crossing(rows,column,start*1e-9,end*1e-9,.9,direction)]
    causal_edges=dict(csb_fall_ns=edges_ns(cols['v(CSb)'],write['control_start_ns']-.1,rise,'fall'),
                      web_fall_ns=edges_ns(cols['v(WEb)'],write['control_start_ns']-.1,rise,'fall'),
                      write_mux_select_rise_ns=edges_ns(cols[instrument['write_mux_select']['node']],
                                                       before_early,rise+2,'rise'),
                      write_mux_select_fall_ns=edges_ns(cols[instrument['write_mux_select']['node']],
                                                       before_early,rise+2,'fall'))
    checks=protocol_checks(rows,cols,[write])
    din={p['bit']:p for p in checks if p['kind']=='write_data_ready_before_we20'}
    phases=[high_phase(rows,cols,c) for c in (write,read)]
    word=measure_word(rows,cols,read)
    phase_ok=all(all(p[k] for k in ('mode_ok','address_ok','wl_ok')) for p in phases)
    read_end=word['observation_end_s']*1e9
    observed_word=read_word(rows,[sample[0] for sample in rows],read_end-.2)
    host_off=band_interval(t,data[cols['v(HOST_EN)']],read['control_start_ns'],read_end,False)
    weak_off=band_interval(t,data[cols['v(HOST_WEAK_EN)']],read['control_start_ns'],read_end,False)
    lanes=[]
    for b in range(8):
        expected=(write['expected']>>b)&1
        assert expected==0
        dcol,ccol,qcol=(cols[instrument[f'latch_{role}{b}']['node']] for role in ('d','clk','q'))
        local=crossing(rows,ccol,(rise-1)*1e-9,(rise+2)*1e-9,.9,'rise')
        falls=crossing(rows,dcol,(write['host_enable_ns']-.25)*1e-9,(rise+2)*1e-9,.9,'fall')
        old_q=band_interval(t,data[qcol],before_early-.8,before_early,True)
        captured=False
        if len(local)==len(falls)==1:
            before=local[0]*1e9
            captured=bool(falls[0]<local[0] and np.interp(before,t,data[dcol])<=.36
                          and din[b]['status']=='PASS')
        prior=[]
        for row,old_word in enumerate(write['initial_contents']):
            pairs=internals[str(b)]['voltages']['cells'][str(row)]
            witness=historical.state_range(t,signals,pairs,before_early,before_rise,(old_word>>b)&1)
            prior.append(historical.result_range(witness))
        retained=historical.state_range(t,signals,internals[str(b)]['voltages']['cells']['2'],
                                         write['fall_ns']+.55,read_end,expected)
        retained_status=historical.result_range(retained)
        pad_column=cols[f'v(DATA{b})']
        pad=data[pad_column]
        pad_ok=band_interval(t,pad,clk50-setup,clk50+hold,False)
        pad_ready=valid_suffix_start(rows,pad_column,write['host_enable_ns']*1e-9,
                                     (clk50+hold)*1e-9,0)
        passed=bool(old_q and captured and pad_ok and retained_status=='PASS' and all(v=='PASS' for v in prior))
        lanes.append(dict(bit=b,passed=passed,old_latch_q_high=old_q,pre_write_storage=prior,
            local_d50_to_clk50_ps=(local[0]-falls[0])*1e12 if len(local)==len(falls)==1 else None,
            local_clk50_ns=local[0]*1e9 if len(local)==1 else None,
            latch_d_fall50_ns=falls[0]*1e9 if len(falls)==1 else None,
            pad_valid_since_ns=pad_ready*1e9 if pad_ready is not None else None,
            public_data_vector=dict(name=f'v(DATA{b})',column=pad_column),
            mux_select_edges_ns=dict(rise=edges_ns(cols[instrument[f'mux_select{b}']['node']],before_early,rise+2,'rise'),
                                     fall=edges_ns(cols[instrument[f'mux_select{b}']['node']],before_early,rise+2,'fall')),
            pad_valid_lead_ns=clk50-pad_ready*1e9 if pad_ready is not None else None,
            pad_band_before_and_after=pad_ok,din_before_we20=din[b],retention=retained,retention_status=retained_status))
    causal_ok=all(p['status']=='PASS' for p in checks if p.get('scope')!='diagnostic')
    passed=(all(low_phase_idle.values()) and phase_ok and host_off and weak_off
            and word['word_verification']=='VERIFIED' and observed_word['word_hex']=='0x00'
            and causal_ok and all(b['passed'] for b in lanes))
    return dict(status='PASS' if passed else 'FUNCTIONAL_FAILED', scope=plan['scope'],
                setup_witness_goal_ns=setup,hold_witness_ns=hold,public_clk50_ns=clk50,
                address_mode_wl=phase_ok, read_host_off=host_off, read_weak_off=weak_off,
                causal_checks=causal_ok, readback=word, observed_word=observed_word,
                prior_low_phase=dict(from_ns=before_early,to_ns=before_rise,gates_low=low_phase_idle),
                causal_edges=causal_edges,lanes=lanes,protocol_checks=checks)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    save(a.output.resolve(),analyze(a.case.resolve()))

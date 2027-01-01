"""Analyze the one StrongARM run and archived control. Offline only."""
import json
import sys
from pathlib import Path

import numpy as np

from prepare import CURRENTS, HIGH, LOW, MODEL_BOUND, RESET_NAMES, START, STOP, VOLTAGES, crossing, read, require, sha, write

MARKER = 1e-6


def table(path,vs):
    with path.open() as f:
        header=f.readline().lower().split()
        values=np.loadtxt(f,ndmin=2)
    require(header==["time",*vs.values()] and values.shape[1]==len(header),
            f"wrong waveform schema: {path}")
    t=values[:,0]*1e9+START
    require(np.isfinite(values).all() and np.all(np.diff(t)>0) and
            abs(t[0]-START)<1e-7 and abs(t[-1]-STOP)<1e-5, f"incomplete waveform: {path}")
    return t,dict(zip(vs,values[:,1:].T))


def choose(t,s,a,b):
    require(t[0]<=a<b<=t[-1]+1e-5,"invalid measurement interval")
    ts=np.r_[a,t[(t>a)&(t<b)],b]
    return ts,{k:np.interp(ts,t,v) for k,v in s.items()}


def logic(v,expected):
    return v>=HIGH if expected else v<=LOW


def suffix(t,ok):
    if not ok[-1]:
        return None
    missing=np.flatnonzero(~ok)
    return float(t[missing[-1]+1] if len(missing) else t[0])


def metric(t,i):
    return dict(peak_abs_ua=float(np.max(np.abs(i)))*1e6,
                abs_charge_fc=float(np.trapezoid(np.abs(i),t))*1e6,
                signed_charge_fc=float(np.trapezoid(i,t))*1e6)


def at(t,rows,u):
    return {k:float(np.interp(u,t,v)) for k,v in rows.items()}


def current_overlap(t,tail,reset,sclk):
    # Add interpolated crossings to avoid implying all adjacent samples overlap.
    points=set(t)
    for values in (tail,*reset.values()):
        points.update(crossing(t,np.abs(values),MARKER,True))
        points.update(crossing(t,np.abs(values),MARKER,False))
    bounds=np.asarray(sorted(points))
    mid=(bounds[1:]+bounds[:-1])/2
    nt=np.interp(mid,t,np.abs(tail))
    pr=[np.interp(mid,t,np.abs(v)) for v in reset.values()]
    mask=(nt>MARKER)&(np.max(pr,axis=0)>MARKER)
    rail=np.interp(mid,t,sclk)
    # Clock above 80% across any overlap is recorded separately for review.
    dt=np.diff(bounds)
    ends=np.flatnonzero(np.diff(np.r_[False,mask,False]))
    return dict(intervals_ns=[[float(bounds[i]),float(bounds[j])] for i,j in ends.reshape(-1,2)],
                duration_ps=float(np.sum(dt[mask]))*1e3,
                duration_at_sclk_high_ps=float(np.sum(dt[mask&(rail>=HIGH)]))*1e3,
                tail_charge_during_overlap_fc=float(np.sum(dt[mask]*nt[mask]))*1e6)


def evaluate(t,v,i,case,number):
    cap=case["capture_ns"]
    rise20,rise50,rise80=case["sclk_up_20_50_80_ns"]
    fall80,fall50,fall20=case["sclk_down_80_50_20_ns"]
    start=case["base_ns"]+1
    end=case["base_ns"]+19.9 if number!=17 else STOP
    expected=case["expected"]
    ev,e=choose(t,v,rise20,cap)
    measured_logic=logic(e["sa"],expected)&logic(e["sab"],not expected)
    d_stable=suffix(ev,logic(e["d"],expected))
    pair_stable=suffix(ev,measured_logic)
    combined_stable=suffix(ev,measured_logic&logic(e["d"],expected))
    opposite_stable=suffix(ev,logic(e["sa"],not expected)&logic(e["sab"],expected)&logic(e["d"],not expected))
    qtime,q=choose(t,v,cap,cap+2)
    q_stable=suffix(qtime,logic(q["q"],expected))
    # Clamp currents are displacement/charging demand under the replay source.
    ts,rv=choose(t,v,cap,end)
    first_reset=suffix(ts,np.logical_and.reduce([rv[k]>=HIGH for k in ("sa","sab","di_bl","di_blb")]))
    eval_ts,ei=choose(t,i,start,cap)
    tail1=crossing(eval_ts,abs(ei["xtail"]),MARKER,True)
    pre=t[(t>=case["base_ns"]-.2)&(t<=case["base_ns"]-.05)]
    require(len(pre)>0,"no reset nodes before read")
    all_high=all(np.min(np.interp(pre,t,v[k]))>=HIGH for k in ("sa","sab","di_bl","di_blb"))
    cond=float(pre[-1])
    curr_phases={}
    overlap={}
    for label,a,b in (("evaluation",start,cap),("shutdown_reset",fall80,end)):
        ts_p,ip=choose(t,i,a,b)
        curr_phases[label]={k:metric(ts_p,j) for k,j in ip.items()}
        overlap[label]=current_overlap(ts_p,ip["xtail"],{k:ip[k] for k in RESET_NAMES},
                                       np.interp(ts_p,t,v["sclk"]))
    times={"initial":cond,"sclk20":rise20,"sclk50":rise50,"sclk80":rise80,
           "capture":cap,"after_capture":cap+.5,"reset_end":end}
    if len(tail1):
        times["tail_1ua"]=float(tail1[0])
    if combined_stable is not None:
        times["decision_stable"]=combined_stable
    observations={name:dict(time_ns=u,voltage=at(t,v,u),current=at(t,i,u)) for name,u in times.items()}
    evaluations={
        "di_difference_favorable_crossings_ns":crossing(ev,(e["di_blb"]-e["di_bl"])*(1 if expected else -1),0,True).tolist(),
        "sa_difference_unfavorable_crossings_ns":crossing(ev,(e["sa"]-e["sab"])*(1 if expected else -1),0,False).tolist(),
        "wrong_stable_from_ns":opposite_stable,
    }
    return dict(expected=expected,d_stable_from_ns=d_stable,complement_stable_from_ns=pair_stable,
                combined_stable_from_ns=combined_stable,
                d_margin_ns=(cap-d_stable if d_stable is not None else None),
                d_delay_from_rise20_ps=(1e3*(d_stable-rise20) if d_stable is not None else None),
                d_delay_from_rise50_ps=(1e3*(d_stable-rise50) if d_stable is not None else None),
                q_stable_after_capture_from_ns=q_stable,
                expected_continuous_to_capture=combined_stable is not None and combined_stable<cap,
                q_captured=bool(q_stable is not None and logic(q["q"][-1],expected)),
                reset_ok=all_high and first_reset is not None and first_reset<end,
                reset_all_nodes_high_from_ns=first_reset,
                reset_logic_true_before=all_high,
                currents=curr_phases,tail_reset_overlap=overlap,
                phases=dict(capture_ns=cap,rise_ns=[rise20,rise50,rise80],
                            fall_ns=[fall80,fall50,fall20],end_reset_ns=end,
                            prech_fall80_ns=crossing(ts,rv["prech"],HIGH,False).tolist()),
                first_polarity=evaluations,observations=observations)


def model_envelope(v,devices):
    nodes = {k.lower():x for k,x in v.items()}
    nodes["vss"]=np.zeros_like(v["vdd"])
    checks={}
    for name,card in devices.items():
        d,g,s,b=(nodes[card[k].lower()] for k in "dgsb")
        nmos="nfet" in card["model"]
        derivatives={"vgs_v":g-s,"vgd_v":g-d,"vds_v":d-s,"vbs_v":b-s}
        checks[name]=dict({label:[float(np.min(vals)),float(np.max(vals))] for label,vals in derivatives.items()},
              magnitude_ok=all(np.max(np.abs(values))<=MODEL_BOUND for values in derivatives.values()) and
              (not nmos or float(np.max(b-np.minimum(s,d)))<=.3))
    return checks


def main():
    out=Path(sys.argv[1])
    gate=read(out/"preflight.json")
    simulation=read(out/"simulation.json")
    try:
        run=out/"run"
        require(simulation["returncode"]==0 and all(k in simulation["hashes"] for k in ("waveform.dat","currents.dat")),
                "simulation did not reach result export")
        require(all(sha(run/k)==h for k,h in simulation["hashes"].items()), "result hash mismatch")
        t,v=table(run/"waveform.dat",VOLTAGES)
        ti,i=table(run/"currents.dat",CURRENTS)
        require(np.array_equal(t,ti),"voltage and current timestamps differ")
        ref=np.loadtxt(out/"replay.csv",delimiter=",",skiprows=1)
        fidelity={name:float(np.max(abs(v[name]-np.interp(t,ref[:,0],ref[:,k]))))
                  for k,name in enumerate(("bl","blb","sclk","capture","read_q","prech"),1)}
        require(max(fidelity.values())<2e-5,"stimulus differs from archived replay")
        cycles={c:evaluate(t,v,i,row,int(c)) for c,row in gate["cycles"].items()}
        voltage_checks=model_envelope(v,gate["topology"])
        functional=all(c["expected_continuous_to_capture"] and c["q_captured"] for c in cycles.values())
        recovery=all(c["reset_ok"] for c in cycles.values())
        risks=[]
        if not recovery:
            risks.append("incomplete reconditioning")
        if not all(x["magnitude_ok"] for x in voltage_checks.values()):
            risks.append("voltage excursion outside model magnitude screening")
        overlap=[x["tail_reset_overlap"] for x in cycles.values()]
        if any(phase["duration_at_sclk_high_ps"]>0 for case in overlap for phase in case.values()):
            risks.append("tail and reset currents both measurable after the SCLK80 marker")
        # Even overlap confined to transition can affect shared rails with the long archived slew.
        if any(x["evaluation"]["tail_charge_during_overlap_fc"] >
               0.5*cycles[c]["currents"]["evaluation"]["xtail"]["abs_charge_fc"]
               for c,x in zip(cycles,overlap)):
            risks.append("most evaluation-tail charge occurs during simultaneous reset/tail conduction")
        if not functional:
            verdict="STRONGARM_FUNCTIONAL_FAIL"
        elif risks:
            verdict="STRONGARM_FUNCTIONAL_WITH_RISK"
        else:
            verdict="STRONGARM_FUNCTIONAL_PROTOTYPE"
        outcome=dict(verdict=verdict,waveform_rows=len(t),functional=functional,recovery=recovery,
                     risks=risks,cycles=cycles,model_voltage_screen=voltage_checks,
                     voltage_extrema_v={k:[float(np.min(vals)),float(np.max(vals))] for k,vals in v.items()},
                     replay_max_diff_v=fidelity)
        np.savetxt(out/"measurements.csv",np.column_stack((t,*v.values(),*i.values())),delimiter=",",
                   header="time_ns,"+",".join(v)+","+",".join("current_"+k+"_a" for k in i),
                   comments="",fmt="%.10e")
    except (ValueError,KeyError,OSError) as exc:
        outcome=dict(verdict="SIMULATION_INCONCLUSIVE",error=str(exc))
    write(out/"analysis.json",outcome)
    print(outcome["verdict"],outcome.get("error",""))


if __name__=="__main__":
    main()

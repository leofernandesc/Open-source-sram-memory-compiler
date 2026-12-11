"""Evaluate complete-macro StrongARM contrasts on the frozen C250 fixture."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

from prepare_virtual_eco import ACTIVE, CURRENT, C250, PRECH, REF, ROOT, write
from prepare_capture import digest

sys.path.insert(0,str(REF.parent.resolve()))
from analyze_capture import (CELLS, HIGH, LEVELS, LOW, PAD, ROW_WL, WRITES, edge, stable_start,
                             table as reference_table, value, win, word)
sys.path.insert(0,str((ACTIVE.parent/"sense3_strongarm_tt_20261121").resolve()))
from analyze import current_overlap, metric

READS = {14:(170,1,0xAA),15:(190,2,0x0F),16:(210,3,0xF0),17:(230,3,0xF0)}
CAPTURE_PINS = ("rc5909","rc6336","rc6337","rc6338","rc6339","rc6340","rc6341","rc6342")
D_PINS = ("rc6365","rc6368","rc6370","rc6372","rc6386","rc6387","rc6388","rc6402")
Q_PINS = ("rc6460","rc6470","rc6371","rc6380","rc6502","rc6513","rc6393","rc6519")
SENSE_PINS = ("rc6015","rc6010","rc6002","rc5991","rc5986","rc5975","rc5970","rc5962")
SCLK_PINS = ("rc8605","rc8578","rc8581","rc8585","rc8588","rc8591","rc8594","rc8597")
CORE = ("eco_sa","eco_sab","eco_di_bl","eco_di_blb","rc7187")
CLK_OBS = {
    "tap80":"rc8464","read_q_n":"rc6252","read_q_p":"rc6253","nand_y":"rc7285",
    "sclk_out_trunk":"rc8562","r87_branch":"rc8571","strongarm_gate":"rc8585",
    "prech_plate":"rc8467",
    **{f"bit{n}_sclk":k for n,k in enumerate(SCLK_PINS)}
}
V = lambda node: f"v(xdut.{node})"
CURRENT_NAMES = {f"@m.xdut.xeco_{k}.msky130_fd_pr__{m}[id]":k for k,m in CURRENT.items()}
CURRENT_NAMES.update({f"@m.xdut.{k}.msky130_fd_pr__pfet_01v8[id]":k for k in PRECH})
RESET_KEYS = tuple(k for k in CURRENT if k.startswith("xr_"))



def table(path):
    """Accept a repeated export alias only after verifying both traces are identical."""
    with path.open() as stream:
        names=stream.readline().lower().split()
        vectors=np.loadtxt(stream,ndmin=2)
    assert names[0]=="time" and vectors.shape[1]==len(names) and np.isfinite(vectors).all()
    t=vectors[:,0]*1e9
    assert t[0]==0 and abs(t[-1]-250.)<1e-5 and np.all(np.diff(t)>0)
    out={}
    for name,y in zip(names[1:],vectors[:,1:].T):
        if name in out:
            assert name=="v(xdut.rc5874)" and np.array_equal(out[name],y), (
                f"nonidentical duplicate observation {name}")
        out[name]=y
    return t,out

def state(v):
    return 1 if v >= HIGH else 0 if v <= LOW else None



def selected_window(t,s,start,row,write_mode=False):
    """Find the observed native valid plateau during the command's high phase."""
    idx=win(t,start,start+10)
    a0,a1=(s[V(k)][idx] for k in ("rc6413","rc6451"))
    wl=s[V(ROW_WL[row])][idx]
    we=s[V("rc8657")][idx]
    address_valid=(a0>=HIGH if row&1 else a0<=LOW)&(a1>=HIGH if row&2 else a1<=LOW)
    valid=(wl>=HIGH)&address_valid
    if write_mode:
        valid &= we>=HIGH
    starts_ends=np.flatnonzero(np.diff(np.r_[False,valid,False])).reshape(-1,2)
    intervals=[[float(t[idx[i]]),float(t[idx[j-1]])] for i,j in starts_ends if j-i>=2]
    witness=(sum(intervals[0])/2.) if intervals else None
    return {
        "window_criteria":"Selected WL above 1.44 V and latched address valid during public clock-high.",
        "qualifies_simultaneous_we":write_mode, "observed_windows_ns":intervals,
        "witness_ns":witness,"address":word(t,s,witness,(V("rc6413"),V("rc6451"))) if witness is not None else None,
        "write_enable_v_at_witness":value(t,s[V("rc8657")],witness) if witness is not None else None,
        "wordline_v_at_witness":value(t,s[V(ROW_WL[row])],witness) if witness is not None else None,
        "old_fixed_5ns_waveform_v":{"wordline":value(t,s[V(ROW_WL[row])],start+5),
                                  "we":value(t,s[V("rc8657")],start+5)},
    }


def inspect_writes(t,s):
    records = []
    for c,(a,row,expected) in WRITES.items():
        observation=selected_window(t,s,a,row,write_mode=True)
        data=word(t,s,a+.025)
        records.append(dict(cycle=c,address=observation["address"],payload=data,
                            control_observation=observation,
                            matches=observation["witness_ns"] is not None and data==expected))
    return records

def sample_currents(t,i,sclk,lo,hi):
    base = t[(t>lo)&(t<hi)]
    ts = np.r_[lo,base,hi]
    data = {k:np.interp(ts,t,v) for k,v in i.items()}
    clk = np.interp(ts,t,sclk)
    return {
        "window_ns":[lo,hi],"native_drain_current_metrics":{k:metric(ts,v) for k,v in data.items()},
        "tail_reset":current_overlap(ts,data["xtail"],{k:data[k] for k in RESET_KEYS},clk),
        "tail_array_precharge":current_overlap(ts,data["xtail"],{k:data[k] for k in PRECH},clk),
    }


def timing(t,s,t0,s0,a):
    measures = {}
    for label,node in CLK_OBS.items():
        vals = s[V(node)]
        record = {"at_start_v":value(t,vals,a-.1),"min_v":float(min(vals[win(t,a-.1,a+19)])),
                  "max_v":float(max(vals[win(t,a-.1,a+19)]))}
        for direction,positive in (("rise",True),("fall",False)):
            levels = {}
            for pct,threshold in LEVELS:
                now = edge(t,vals,a-.1,a+19,threshold,positive)
                before = edge(t0,s0[V(node)],a-.1,a+19,threshold,positive) if V(node) in s0 else None
                delta = 1000*(now[0]["mid_ns"]-before[0]["mid_ns"]) if len(now)==1 and before and len(before)==1 else None
                levels[pct]={"eco":now or [],"native_c":before,"delta_eco_minus_native_ps":delta}
            record[direction]=levels
        measures[label]=record
    return measures


def evaluate_read(t,s,i,t0,s0,cycle, start,row,expected):
    probe = start+11.5
    end = start+19.9
    wp = word(t,s,probe)
    at_fixture = word(t,s,start+11.)
    selection = selected_window(t,s,start,row)
    a_addr, a_wl = selection["address"], selection["wordline_v_at_witness"]
    lanes = []
    failures, gaps = [],[]
    capture=None
    for bit,(clk,d,q,a,sclk) in enumerate(zip(CAPTURE_PINS,D_PINS,Q_PINS,SENSE_PINS,SCLK_PINS)):
        exp = (expected>>bit)&1
        capture_edge = edge(t,s[V(clk)],start+9.95,start+11.5,.9,True)
        nt={"bit":bit,"expected":exp,"capture":capture_edge}
        if len(capture_edge)!=1:
            gaps.append(f"b{bit}: capture event not unique")
            lanes.append(nt)
            continue
        now = capture_edge[0]["mid_ns"]
        if bit==3:
            capture=now
        dv,qv = value(t,s[V(d)],now),value(t,s[V(q)],start+11.)
        received = state(dv),state(qv)
        stable_d=stable_start(t,s[V(d)],start,now,exp)
        stable_d_wrong=stable_start(t,s[V(d)],start,now,1-exp)
        stable_data=stable_start(t,s[PAD[bit]],start+10,probe,exp)
        wrong_data=stable_start(t,s[PAD[bit]],start+10,probe,1-exp)
        nt.update(d_v=dv,d_state=received[0],q_v=qv,q_state=received[1],
                  q_at_capture_plus_0p5ns_v=value(t,s[V(q)],now+.5),
                  data_v=value(t,s[PAD[bit]],probe),sense_buffer_v=value(t,s[V(a)],now),
                  bit_sclk20=edge(t,s[V(sclk)],start,now,LOW,True),
                  d_correct_margin_ns=now-stable_d if stable_d is not None else None,
                  d_wrong_margin_ns=now-stable_d_wrong if stable_d_wrong is not None else None,
                  data_stable_correct_from_ns=stable_data,data_stable_wrong_from_ns=wrong_data)
        # An opposite plate value at a transition near the interpolated clock
        # is distinguished from a stable wrong decision spanning the bracket.
        d_stable_opposite = received[0] == 1-exp and stable_d_wrong is not None and (
            stable_d_wrong < capture_edge[0]["bracket_ns"][0])
        if d_stable_opposite or received[1] == 1-exp or state(nt["data_v"]) == 1-exp:
            failures.append(f"b{bit}: valid opposite logic observed in D, Q or DATA")
        elif received != (exp,exp) or stable_d is None or stable_data is None:
            gaps.append(f"b{bit}: incomplete logic validity evidence")
        lanes.append(nt)
    if a_addr != row or selection["witness_ns"] is None:
        gaps.append("missing expected selected address or wordline observation")
    if wp != expected and wp is not None:
        failures.append(f"word at original observation {wp:#04x} differs from {expected:#04x}")
    if at_fixture is not None and at_fixture!=expected:
        failures.append(f"word at C250 protocol sample {at_fixture:#04x} differs from {expected:#04x}")
    if at_fixture is None or wp is None:
        gaps.append("invalid voltage band at the public word sample or original observation")
    if not all(x.get("data_stable_correct_from_ns") is not None and
               x["data_stable_correct_from_ns"] <= start+11 for x in lanes):
        gaps.append("full word not continuously valid from the fixture sample through the original observation")

    pre_interval = win(t,start-.75,start-.1)
    reset_nodes = CORE[:4]
    recovery_start = {key:stable_start(t,s[V(key)],start+10,end,1) for key in
                      (*reset_nodes,"rc8210","rc8222")}
    reset_prior = {key:float(np.min(s[V(key)][pre_interval])) for key in reset_nodes}
    if any(v is None for v in recovery_start.values()):
        gaps.append("one or more modelled nodes outside the recovery bands before the next edge")
    cell = {}
    if row==3:
        samples = win(t,start-.1,start+15.55)
        q,qb = (s[CELLS[k]][samples] for k in ("q","qb"))
        cell={"row3_bit3_q_range_v":[float(min(q)),float(max(q))],
              "row3_bit3_qb_range_v":[float(min(qb)),float(max(qb))]}
        if state(q[-1])==1 and state(qb[-1])==0:
            failures.append("row 3 bit 3 ended in the opposite state")
        elif not (max(q)<=LOW and min(qb)>=HIGH):
            gaps.append("row 3 bit 3 retention leaves historical voltage bands")
    else:
        cell={"scope":"selected word read back; individual cell nodes not instrumented"}
    result={"cycle":cycle,"row":row,"expected_word":expected,"word_at_c250_fixture":at_fixture,
            "word_at_weak_enable_edge":wp,"address_at_evaluation":a_addr,"wl_at_evaluation_v":a_wl,
            "control_observation":selection,
            "lanes":lanes,"retention":cell,"reset_minima_before_read_v":reset_prior,
            "recovery_stable_from_ns":recovery_start,"definite_failures":failures,"evidence_gaps":gaps,
            "clock_measurements":timing(t,s,t0,s0,start)}
    if capture is not None:
        gate_v = s[V("rc8585")]
        raise20 = edge(t,gate_v,start,capture,LOW,True)
        fall80 = edge(t,gate_v,capture,end,HIGH,False)
        tail_mark = edge(t,np.abs(i["xtail"]),start,capture,1e-6,True)
        pair_exp = (expected>>3)&1
        pair = (s[V("eco_sa")]-s[V("eco_sab")])*(1 if pair_exp else -1)
        intermediate = (s[V("eco_di_blb")]-s[V("eco_di_bl")])*(1 if pair_exp else -1)
        di_crossings = edge(t,intermediate,start,capture,0.,True)
        sa_crossings = edge(t,pair,start,capture,0.,True)
        sa_reverse = edge(t,pair,start,capture,0.,False)
        if not (len(raise20)==1 and len(fall80)==1):
            gaps.append("gate rise20 or fall80 is not uniquely observable")
        times={"before_evaluation":start-.1,"capture":capture,"after_capture":capture+.5,
               "recovered":end}
        if raise20:
            times["sclk20"]=raise20[0]["mid_ns"]
        if tail_mark:
            times["tail_1ua"]=tail_mark[0]["mid_ns"]
        if sa_crossings:
            times["first_favorable_sa"]=sa_crossings[0]["mid_ns"]
        if sa_reverse:
            times["first_unfavorable_sa"]=sa_reverse[0]["mid_ns"]
        if di_crossings:
            times["first_favorable_intermediate"]=di_crossings[0]["mid_ns"]
        samples={}
        for label,now in times.items():
            snap={key:value(t,s[V(key)],now) for key in (*CORE,"rc8210","rc8222","rc8585","rc8467",
                                                               "rc5993","rc8025","rc6372","rc6380",
                                                               "rc1713","rc5874","rc6960","rc6955")}
            snap["blb_minus_bl_v"]=snap["rc8222"]-snap["rc8210"]
            snap["local_rail_delta_v"]=snap["rc1713"]-snap["rc5874"]
            samples[label]={"t_ns":now,"voltage_v":snap,"id_a":{k:value(t,v,now) for k,v in i.items()}}
        decision={"capture":capture,"snapshots":samples,"di_favorable_crossings":di_crossings,
                  "sa_favorable_crossings":sa_crossings,"sa_unfavorable_crossings":sa_reverse,
                  "eval_currents":sample_currents(t,i,gate_v,start+1,capture)}
        if fall80:
            decision["shutdown_currents"]=sample_currents(t,i,gate_v,fall80[0]["mid_ns"],end)
        first = max((m for key,m in
                     (("sa",stable_start(t,s[V("eco_sa")],start,capture,pair_exp)),
                      ("sab",stable_start(t,s[V("eco_sab")],start,capture,1-pair_exp)),
                      ("d",stable_start(t,s[V("rc6372")],start,capture,pair_exp)))
                     if m is not None), default=None)
        vc = samples["capture"]["voltage_v"]
        pair_levels = state(vc["eco_sa"]),state(vc["eco_sab"])
        decision["pair_at_capture"]=list(pair_levels)
        decision["stable_pair_and_d_margin_ns"]=capture-first if (first is not None and
               pair_levels==(pair_exp,1-pair_exp) and state(vc["rc6372"])==pair_exp) else None
        if pair_levels==(1-pair_exp,pair_exp):
            failures.append("regenerating pair has the opposite rail-to-rail decision at capture")
        elif pair_levels!=(pair_exp,1-pair_exp):
            gaps.append("regenerating pair validity not established at capture")
        result["strongarm"]=decision
    return result



def compare_active_column(reads):
    earlier = json.loads((ACTIVE/"analysis.json").read_text())
    result={}
    for e in reads[1:]:
        prev=earlier["cycles"][str(e["cycle"])]
        new=e.get("strongarm")
        if not new:
            continue
        snap=new["snapshots"]
        oldmark=prev["markers"]
        if "sclk20" not in snap:
            continue
        row = {
            "historical_verdict":earlier["verdict"],
            "ideal_col_sclk20_ns":oldmark["sclk20"]["time_ns"],
            "eco_full_sclk20_ns":snap["sclk20"]["t_ns"],
            "eco_minus_column_ps":(snap["sclk20"]["t_ns"]-oldmark["sclk20"]["time_ns"])*1000,
            "ideal_col_delta_blb_bl_at_sclk20_v":oldmark["sclk20"]["values"]["blb_minus_bl"],
            "eco_full_delta_blb_bl_at_sclk20_v":snap["sclk20"]["voltage_v"]["blb_minus_bl_v"],
            "ideal_col_combined_margin_ns":prev["margin_to_capture_ns"],
            "eco_combined_margin_ns":new["stable_pair_and_d_margin_ns"],
            "ideal_col_tail_reset_overlap_ps":prev["tail_reset_evaluation"]["duration_ps"],
            "eco_full_tail_reset_overlap_ps":new["eval_currents"]["tail_reset"]["duration_ps"],
            "ideal_col_tail_peak_uA":prev["evaluation_tail"]["peak_abs_ua"],
            "eco_full_tail_peak_uA":new["eval_currents"]["native_drain_current_metrics"]["xtail"]["peak_abs_ua"],
        }
        if "tail_1ua" in snap and "tail_1ua" in oldmark:
            old=oldmark["tail_1ua"]
            now=snap["tail_1ua"]
            row.update(ideal_col_tail_1ua_ns=old["time_ns"],eco_full_tail_1ua_ns=now["t_ns"],
                       ideal_col_tail_delta_bl_v=old["values"]["blb_minus_bl"],
                       eco_full_tail_delta_bl_v=now["voltage_v"]["blb_minus_bl_v"])
        result[e["cycle"]]=row
    return result


def verify_corner(run):
    result = json.loads((run/"simulation.json").read_text())
    by = run.name.lower()
    assert by in ("tt","ss","ff")
    if result["status"]!="COMPLETED":
        data={"corner":by,"verdict":"VIRTUAL_ECO_INCONCLUSIVE","simulation":result}
        write(run/"analysis.json",data)
        return data
    assert digest(run/"waveform.dat")==result["waveform_sha256"]
    try:
        t,s=table(run/"waveform.dat")
    except (AssertionError, OSError, ValueError) as exc:
        data={"corner":by,"verdict":"VIRTUAL_ECO_INCONCLUSIVE","simulation":result,
              "observability_gap":f"invalid full voltage waveform: {exc}"}
        write(run/"analysis.json",data)
        return data
    try:
        u,curr=table(run/"currents.dat")
        assert np.array_equal(u,t)
        i={k:curr[name] for name,k in CURRENT_NAMES.items()}
    except (KeyError,AssertionError,OSError,ValueError) as exc:
        data={"corner":by,"verdict":"VIRTUAL_ECO_INCONCLUSIVE","simulation":result,
              "observability_gap":f"unusable current export: {exc}"}
        write(run/"analysis.json",data)
        return data
    assert digest(REF/"waveform.dat")==json.loads((REF/"simulation.json").read_text())["waveform_sha256"]
    t0,s0=reference_table(REF/"waveform.dat")
    wr=inspect_writes(t,s)
    reads=[evaluate_read(t,s,i,t0,s0,c,*cfg) for c,cfg in READS.items()]
    defects=[f"c{e['cycle']}: {w}" for e in reads for w in e["definite_failures"]]
    gaps=[f"c{e['cycle']}: {w}" for e in reads for w in e["evidence_gaps"]]
    gaps.extend(f"c{r['cycle']}: write control/data mismatch" for r in wr if not r["matches"])
    reten = win(t,120.55,245.55)
    cell_q,cell_b = [s[CELLS[n]][reten] for n in ("q","qb")]
    retained=bool(max(cell_q)<=LOW and min(cell_b)>=HIGH)
    if not retained:
        gaps.append("continuous row 3/bit 3 retention not established")
    suffix = "TT" if by=="tt" else by.upper()
    verdict=f"VIRTUAL_ECO_{suffix}_FAIL" if defects else "VIRTUAL_ECO_INCONCLUSIVE" if gaps else f"VIRTUAL_ECO_{suffix}_PASS"
    data={"corner":by,"verdict":verdict,"samples":len(t),"horizon_ns":float(t[-1]),
          "stimulus_corner_comparison":"TT C250 is comparison reference; SS/FF operate the actual extracted distribution.",
          "simulation":result,"writes":wr,"reads":reads,"continuous_row3_bit3_retention":retained,
          "failures":defects,"evidence_gaps":gaps,"currents_sha256":digest(run/"currents.dat"),
          "comparison_to_active_column_TT_ideal":compare_active_column(reads)}
    write(run/"analysis.json",data)
    with (run/"lanes.csv").open("w",newline="") as file:
        fields=("corner","cycle","bit","expected","d_v","q_v","data_v","d_correct_margin_ns",
                "d_wrong_margin_ns","data_stable_correct_from_ns")
        writer=csv.DictWriter(file,fieldnames=fields,extrasaction="ignore")
        writer.writeheader()
        for read in reads:
            for lane in read["lanes"]:
                writer.writerow(dict(corner=by,cycle=read["cycle"],**lane))
    return data


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    args=p.parse_args()
    print(verify_corner(args.run)["verdict"])

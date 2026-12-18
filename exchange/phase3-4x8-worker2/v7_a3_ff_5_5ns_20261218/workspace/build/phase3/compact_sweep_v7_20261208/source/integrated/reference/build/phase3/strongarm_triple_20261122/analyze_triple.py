"""Apply the historical C250 word observer plus leaf and whole-array checks."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

from prepare_triple import BITS, BASE, ECO, NATIVE, digest, flatten, read, write

sys.path.insert(0, str(NATIVE.resolve()))
from compare_ff import (READS, D_PINS, Q_PINS, HIGH, LOW, LEVELS, ROW_WL, V, state, stable_start,
                        table, value, win, edge, read_cycles, inspect_writes, verify_waveform)
from analyze_eco import WRITES, current_overlap, metric

CLOCKS = {"tap80":"rc8464","read_n":"rc6252","read_p":"rc6253","nand":"rc7285",
          "trunk":"rc8562","precharge_plate":"rc8467"}
TT = BASE/"strongarm_physical_sclk_campaign_20261121/A_capture"


def both_endpoints(t, signal, indices):
    return float(min(signal[indices])), float(max(signal[indices]))


def edges(t, y, start, stop):
    return {direction:{pct:edge(t,y,start,stop,threshold,direction=="up")
                       for pct,threshold in LEVELS} for direction in ("up","down")}


def instant(data, direction, level):
    observed = data[direction][level]
    return observed[0]["mid_ns"] if len(observed)==1 else None


def clock_metrics(t, y, start, stop):
    crossings = edges(t,y,start,stop)
    up20,up80 = (instant(crossings,"up",level) for level in ("20","80"))
    down20,down80 = (instant(crossings,"down",level) for level in ("20","80"))
    return dict(crossings=crossings, up_slew_ps=1000*(up80-up20) if None not in (up20,up80) else None,
                down_slew_ps=1000*(down20-down80) if None not in (down20,down80) else None)


def references(corner):
    refs={"single_eco":ECO/corner}
    if corner in ("FF","TT"):
        refs["native_c"]=NATIVE/"FF_native" if corner=="FF" else TT
    return {role:verify_waveform(run) for role,run in refs.items()}


def state_range(t,s,pins,begin,end,expected):
    q,qb=s[pins["q"]],s[pins["qb"]]
    ii=win(t,begin,end)
    qb_pair=lambda at:[state(value(t,g,at)) for g in (q,qb)]
    want=[expected,1-expected]
    pair_start,pair_end=qb_pair(begin),qb_pair(end)
    wrong=(((q[ii]<=LOW)&(qb[ii]>=HIGH)) if expected else ((q[ii]>=HIGH)&(qb[ii]<=LOW)))
    valid=int(np.sum(((q[ii]>=HIGH)&(qb[ii]<=LOW)) if expected else ((q[ii]<=LOW)&(qb[ii]>=HIGH))))
    return dict(begin_ns=begin,end_ns=end,start_pair=pair_start,end_pair=pair_end,
          endpoints_correct=(pair_start==want and pair_end==want),opposite_pair_at_end=(pair_end==want[::-1]),
          wrong_sample_count=int(np.sum(wrong)),out_of_band_samples=int(len(ii)-valid-wrong.sum()),
          q_range=both_endpoints(t,q,ii),qb_range=both_endpoints(t,qb,ii))


def retention(t,s,columns):
    result = {}
    history = list(WRITES.items())
    for slot,(cycle,(start,row,payload)) in enumerate(history):
        next_write=next((a for _,(a,r,_) in history[slot+1:] if r==row),None)
        lo=start+10.55
        hi=next_write-.1 if next_write is not None else 245.55
        bits={}
        for b,col in columns.items():
            bits[b]=state_range(t,s,col["voltages"]["cells"][str(row)],lo,hi,(payload>>int(b))&1)
        result[cycle]=dict(row=row,payload=payload,retention=bits)
    return result


def decision(t,sig,nodes,begin,cap,logic):
    if cap is None:
        return None
    sa=stable_start(t,sig[nodes[0]],begin,cap,logic)
    sab=stable_start(t,sig[nodes[1]],begin,cap,1-logic)
    return max(sa,sab) if None not in (sa,sab) else None


def compare_clk(t,s,cols,start,refs):
    observed={}
    stop=start+19.9
    windows = dict((k,V(v)) for k,v in CLOCKS.items())
    for i, c in cols.items():
        for lab in ("sclk","native_sampler_bl","native_sampler_blb","clk_tail","clk_reset_dibl",
                    "clk_reset_diblb","clk_reset_sa","clk_reset_sab"):
            if lab in c["voltages"]:
                windows[f"b{i}_{lab}"]=c["voltages"][lab]
    for name,key in windows.items():
        measurement=clock_metrics(t,s[key],start-.1,stop)
        cr=measurement["crossings"]
        deltas={}
        for label,(tb,sb) in refs.items():
            if key not in sb:
                continue
            ref=clock_metrics(tb,sb[key],start-.1,stop)
            other=ref["crossings"]
            def delta(direction, pct):
                p,q=instant(cr,direction,pct),instant(other,direction,pct)
                return 1000*(p-q) if None not in (p,q) else None
            deltas[label]=dict(reference=ref,delta_ps={d:{level:delta(d,level) for level,_ in LEVELS}
                                                       for d in ("up","down")})
        observed[name] = dict(triple=measurement,compared=deltas)
    return observed


def phases(clocks):
    def mark(name, direction="up"):
        return instant(clocks[name]["triple"]["crossings"],direction,"50")
    tap,nand,trunk=mark("tap80"),mark("nand","down"),mark("trunk")
    delta=lambda a,b:1000*(a-b) if None not in (a,b) else None
    gates={str(b):mark(f"b{b}_clk_tail") for b in BITS}
    high=[x for x in gates.values() if x is not None]
    return dict(tap80_to_nand_ps=delta(nand,tap),tap80_to_trunk_ps=delta(trunk,tap),
                nand_to_trunk_ps=delta(trunk,nand),tail_gates_50_ns=gates,
                tail_gate_skew_ps=1000*(max(high)-min(high)) if len(high)==len(BITS) else None,
                per_branch_delay_ps={str(b):delta(gates[str(b)],trunk) for b in BITS},
                native_sense_delay_ps={str(b):delta(mark(f"b{b}_sclk"),trunk) for b in range(8)
                                       if b not in BITS})


def active_read(t,s,i, lane, cell, timings, start, expected, row, bit):
    nodes=cell["voltages"]
    cur={key:i[n] for key,n in cell["currents"].items() if n in i}
    capture=lane["capture"]
    cap=None if not capture else capture["mid_ns"]
    core=bit in BITS
    sense_nodes=(nodes["core_sa"],nodes["core_sab"]) if core else (nodes["mux_sa"],nodes["sab"])
    correct=decision(t,s,sense_nodes,start,cap,expected)
    incorrect=decision(t,s,sense_nodes,start,cap,1-expected)
    measure=dict(row=row,bit=bit,expected=expected,architecture="StrongARM PEX" if core else "native",
                 pair_correct_from_ns=correct,pair_wrong_from_ns=incorrect,pins=dict(out_sa=sense_nodes[0],out_sab=sense_nodes[1]))
    if cap is not None:
        a,b = value(t,s[sense_nodes[0]],cap),value(t,s[sense_nodes[1]],cap)
        measure.update(capture_ns=cap,sa_v=a,sab_v=b,
                       stable_decision_margin_ns=cap-correct if correct is not None else None)
        d_at=lane.get("d_correct_margin_ns")
        measure["joint_d_sense_margin_ns"]=min(d_at,cap-correct) if None not in (d_at,correct) else None
    recovery={name:stable_start(t,s[nodes[name]],start+10,start+19.9,1) for name in ("bl","blb")}
    if core:
        recovery.update({name:stable_start(t,s[nodes[name]],start+10,start+19.9,1)
                         for name in ("core_sa","core_sab","di_bl","di_blb")})
    measure["recovery"]=recovery
    measure["recovery_final_v"]={key:value(t,s[nodes[key]],start+19.9) for key in recovery}
    clk=timings[f"b{bit}_sclk"]["triple"]["crossings"]
    centers={"before":start-.1,"capture":cap,"valid_pair":correct,"opposite_pair":incorrect}
    for level,_ in LEVELS:
        centers[f"clk{level}"]=instant(clk,"up",level)
    if core and cap is not None and len(cur)==len(cell["currents"]):
        end=start+19.9
        idx=win(t,start+1,cap)
        shut=win(t,cap,end)
        tail1=edge(t,np.abs(cur["tail"]),start,cap,1e-6,True)
        centers["tail_1ua"]=tail1[0]["mid_ns"] if tail1 else None
        have=lambda idx,keys:{k:cur[k][idx] for k in keys}
        reset=[k for k in cur if k.startswith("reset")]
        pre=[k for k in cur if k.startswith("X")]
        tail=lambda idx: cur["tail"][idx]
        clk_tail=lambda idx:s[nodes["clk_tail"]][idx]
        measure["currents"]=dict(tail_eval=metric(t[idx],tail(idx)),
             reset_eval={k:metric(t[idx],cur[k][idx]) for k in reset},
             reset_overlap_eval=current_overlap(t[idx],tail(idx),have(idx,reset),clk_tail(idx)),
             reset_overlap_end=current_overlap(t[shut],tail(shut),have(shut,reset),clk_tail(shut)),
             precharge_overlap_end=current_overlap(t[shut],tail(shut),have(shut,pre),clk_tail(shut)),
             tail_end=metric(t[shut],tail(shut)))
    def snapshot(when):
        vals={k:value(t,s[n],when) for k,n in nodes.items() if k!="cells"}
        vals["blb_minus_bl"]=vals["blb"]-vals["bl"]
        vals["rail_delta"]=vals["vdd"]-vals["vss"]
        vals["wl"]=value(t,s[V(ROW_WL[row])],when)
        return dict(time_ns=when,v=vals)
    measure["checkpoints"]={name:snapshot(when) for name,when in centers.items() if when is not None}
    return measure


def analysis_signals(s, map_record):
    aliases=map_record.get("analysis_aliases",{})
    assert set(aliases).isdisjoint(s), "post-layout marker collides with physical node"
    return {**s,**{out:s[actual] for out,actual in aliases.items()}}


def conclude(run):
    rec=read(run/"simulation.json")
    label=run.name.upper()
    failure=[]
    gaps=[]
    diagnostic=[]
    data=dict(corner=label,method="C250 lanes and full-array storage probes",simulation=rec)
    if rec["status"]!="COMPLETED":
        return dict(**data,verdict=f"TRIPLE_STRONGARM_{label}_INCONCLUSIVE",
                    observability_gap="missing complete 250 ns transient")
    try:
        record=read(run/"map.json")
        mapping=record["probes"]
        t,s=verify_waveform(run)
        s=analysis_signals(s,record)
        try:
            ti,i=table(run/"currents.dat")
            assert np.array_equal(t,ti),"voltage/current grid mismatch"
        except (AssertionError,OSError,ValueError) as exc:
            i={}
            diagnostic.append(f"drain current observation unavailable: {exc!r}")
        wanted=set(flatten(mapping))
        assert {v for v in wanted if not v.startswith("@")}<=set(s),"voltage observation missing"
        missing_currents=sorted(v for v in wanted if v.startswith("@") and v not in i)
        if missing_currents:
            diagnostic.append(f"{len(missing_currents)} MOS drain current observations missing")
        cmp=references(label)
        writes=inspect_writes(t,s)
        sig=mapping["columns"]
        stored=retention(t,s,sig)
        for w in writes:
            if not w["matches"]:
                gaps.append(f"c{w['cycle']} write control, address or payload invalid")
        for c,row in stored.items():
            for b,v in row["retention"].items():
                if v["opposite_pair_at_end"] or v["wrong_sample_count"]>=2:
                    failure.append(f"write c{c}, bit {b}: opposite stored pair in observation interval")
                elif not v["endpoints_correct"]:
                    gaps.append(f"write c{c}, bit {b}: unresolved storage endpoints")
        reads=read_cycles(t,s)
        for cyc,(start,row,expected) in READS.items():
            entry=reads[cyc]
            now=compare_clk(t,s,sig,start,cmp)
            entry["clocks"]=now
            entry["phase_summary"]=phases(now)
            entry["array"]={}
            entry["column_diagnostics"]={}
            for b,lane in enumerate(entry["lanes"]):
                exp=(expected>>b)&1
                cell=sig[str(b)]
                vals=state_range(t,s,cell["voltages"]["cells"][str(row)],start-.1,start+15.55,exp)
                entry["array"][b]=vals
                results=active_read(t,s,i,lane,cell,now,start,exp,row,b)
                entry["column_diagnostics"][b]=results
                if lane["evidence"]=="FAIL" or vals["opposite_pair_at_end"]:
                    failure.append(f"c{cyc}, bit {b}: wrong D/Q/DATA or stored pair")
                elif lane["evidence"]=="INCONCLUSIVE" or not vals["endpoints_correct"]:
                    gaps.append(f"c{cyc}, bit {b}: unresolved D/Q/DATA or storage")
                if results["pair_wrong_from_ns"] is not None:
                    failure.append(f"c{cyc}, bit {b}: sustained opposite sense decision")
                elif results["pair_correct_from_ns"] is None:
                    gaps.append(f"c{cyc}, bit {b}: correct sustained sense pair not established")
                if any(v is None for v in results["recovery"].values()):
                    recovery_endpoints=results["recovery_final_v"]
                    sink=f"c{cyc}, bit {b}: recovery before end of cycle"
                    (failure if any(v<=LOW for v in recovery_endpoints.values()) else gaps).append(sink)
                if b in BITS and any(now[f"b{b}_{k}"]["triple"]["up_slew_ps"] is None or
                                      now[f"b{b}_{k}"]["triple"]["down_slew_ps"] is None
                                      for k in ("sclk","clk_tail","clk_reset_dibl","clk_reset_diblb",
                                                "clk_reset_sa","clk_reset_sab")):
                    diagnostic.append(f"c{cyc}, bit {b}: one or more gate levels lack a unique edge")
            if entry["verdict"]=="FAIL":
                failure.append(f"c{cyc}: C250 observer found wrong word or lane")
            elif entry["verdict"]!="PASS":
                gaps.append(f"c{cyc}: C250 observer did not establish all deadlines")
            jj=win(t,start+1,start+19.9)
            observed={k:i[n][jj] for k,n in mapping["driver"].items() if n in i}
            entry["and2_output_fingers"]={k:metric(t[jj],v) for k,v in observed.items()}
            if len(observed)==len(mapping["driver"]):
                entry["and2_sum_abs_output_finger_id_peak_ua"]=float(
                    np.max(np.abs(list(observed.values())).sum(axis=0))*1e6)
        data.update(reads=reads,writes=writes,stored=stored,samples=len(t),
                    original_references={k:len(tv[0]) for k,tv in cmp.items()},
                    currents_sha256=digest(run/"currents.dat") if i else None,failures=failure,observability_gaps=gaps,
                    clock_diagnostic=diagnostic)
    except (AssertionError,KeyError,ValueError,OSError,TypeError) as exc:
        return dict(**data,verdict=f"TRIPLE_STRONGARM_{label}_INCONCLUSIVE",observability_gap=repr(exc))
    outcome="FAIL" if failure else "INCONCLUSIVE" if gaps else "PASS"
    return dict(**data,verdict=f"TRIPLE_STRONGARM_{label}_{outcome}")


def main(run):
    result=conclude(run)
    write(run/"analysis.json",result)
    with (run/"lanes.csv").open("w", newline="") as f:
        fields=["cycle","bit","expected","evidence","d_v","d_bit","q_v","q_bit","data_v","data_bit",
                "d_correct_margin_ns","d_opposite_margin_ns","stable_decision_margin_ns","joint_d_sense_margin_ns"]
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore")
        w.writeheader()
        for cycle, record in result.get("reads",{}).items():
            for lane in record["lanes"]:
                m=record["column_diagnostics"][lane["bit"]]
                w.writerow(dict(cycle=cycle,**lane,**{k:m.get(k) for k in fields[-2:]}))
    print(result["verdict"])
    for k in ("failures","observability_gaps","observability_gap"):
        if result.get(k):
            print(k,result[k])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    main(p.parse_args().run)

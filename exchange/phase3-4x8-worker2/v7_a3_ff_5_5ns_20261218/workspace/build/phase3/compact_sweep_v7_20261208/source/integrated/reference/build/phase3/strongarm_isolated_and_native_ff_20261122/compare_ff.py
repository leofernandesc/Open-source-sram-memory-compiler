"""Paired C250 observer for native C and ECO FF, independent of sense topology."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ECO_ROOT = Path("build/phase3/strongarm_virtual_eco_20261121")
sys.path.insert(0, str(ECO_ROOT.resolve()))
from analyze_eco import (
    CAPTURE_PINS, CELLS, D_PINS, HIGH, LEVELS, LOW, PAD, Q_PINS, READS, ROW_WL,
    SCLK_PINS, SENSE_PINS, V, edge, inspect_writes, selected_window,
    stable_start, state, table, value, win, word,
)

# These are corresponding physical PEX terminals in both variants.
BITLINE = {
    6: dict(bl="rc8282", blb="rc8294", sa="rc5970", sab="rc8044"),
    7: dict(bl="rc8306", blb="rc8318", sa="rc5962", sab="rc8050"),
}


def first_edge(t, y, lo, hi, level, rising=True):
    events = edge(t, y, lo, hi, level, rising)
    return events[0] if len(events) == 1 else None


def verify_waveform(run):
    receipt = json.loads((run / "simulation.json").read_text())
    assert receipt["returncode"] == 0, "simulation did not finish"
    assert receipt["status"] == "COMPLETED" and receipt["simulation_ns"] == 250.0
    for name, expected in {"waveform.dat": receipt["waveform_sha256"],
                           "ngspice.log": receipt["log_sha256"]}.items():
        digest = hashlib.sha256()
        with (run / name).open("rb") as stream:
            for block in iter(lambda: stream.read(1024*1024), b""):
                digest.update(block)
        assert expected == digest.hexdigest(), f"hash mismatch: {name}"
    return table(run / "waveform.dat")


def read_lane(t, s, start, expected_word, bit):
    expected = (expected_word >> bit) & 1
    crossing = first_edge(t, s[V(CAPTURE_PINS[bit])], start+9.95, start+11.5, .9)
    lane = {"bit": bit, "expected": expected, "capture": crossing}
    if crossing is None:
        return {**lane, "evidence": "INCONCLUSIVE", "reason": "capture edge not unique"}
    at = crossing["mid_ns"]
    d = s[V(D_PINS[bit])]
    q = s[V(Q_PINS[bit])]
    data = s[PAD[bit]]
    dv, qv, padv = value(t, d, at), value(t, q, start+11), value(t, data, start+11.5)
    correct_d = stable_start(t, d, start, at, expected)
    wrong_d = stable_start(t, d, start, at, 1-expected)
    correct_pad = stable_start(t, data, start+10, start+11.5, expected)
    stable_opposite = (state(dv) == 1-expected and wrong_d is not None and
                       wrong_d < crossing["bracket_ns"][0])
    if stable_opposite or state(qv) == 1-expected or state(padv) == 1-expected:
        verdict = "FAIL"
    elif ((state(dv), state(qv)) == (expected, expected) and correct_d is not None
          and correct_pad is not None and correct_pad <= start+11):
        verdict = "PASS"
    else:
        verdict = "INCONCLUSIVE"
    return {
        **lane, "d_v": dv, "d_bit": state(dv), "q_v": qv, "q_bit": state(qv),
        "data_v": padv, "data_bit": state(padv),
        "sense_sa_v_at_capture": value(t, s[V(SENSE_PINS[bit])], at),
        "d_correct_margin_ns": at-correct_d if correct_d is not None else None,
        "d_opposite_margin_ns": at-wrong_d if wrong_d is not None else None,
        "data_stable_correct_from_ns": correct_pad, "evidence": verdict,
    }


def read_cycles(t, s):
    reads = {}
    for cycle, (start, row, expected_word) in READS.items():
        selection = selected_window(t, s, start, row)
        lanes = [read_lane(t, s, start, expected_word, bit) for bit in range(8)]
        words = [word(t, s, start+offset) for offset in (11, 11.5)]
        if any(lane["evidence"] == "FAIL" for lane in lanes) or any(
                item is not None and item != expected_word for item in words):
            verdict = "FAIL"
        elif (selection["witness_ns"] is not None and selection["address"] == row and
              words == [expected_word]*2 and all(lane["evidence"] == "PASS" for lane in lanes)):
            verdict = "PASS"
        else:
            verdict = "INCONCLUSIVE"
        cell = {"scope": "individual storage nodes not observed for this row"}
        if row == 3:
            indices = win(t, start-.1, start+15.55)
            q, qb = (s[CELLS[k]][indices] for k in ("q", "qb"))
            cell = dict(q_range_v=[float(q.min()),float(q.max())],
                        qb_range_v=[float(qb.min()),float(qb.max())],
                        retained_row3_bit3=bool(q.max()<=LOW and qb.min()>=HIGH))
        reads[cycle] = dict(row=row, expected=expected_word, words=words, lanes=lanes,
                            selection=selection, verdict=verdict, cell=cell)
    return reads


def pair_decision(t, s, nodes, begin, capture, bit):
    sa = stable_start(t, s[V(nodes["sa"])], begin, capture, bit)
    sab = stable_start(t, s[V(nodes["sab"])], begin, capture, 1-bit)
    if sa is None or sab is None:
        return None
    return max(sa, sab)


def c15_paths(t, s, read):
    start, row, _ = READS[15]
    wl = s[V(ROW_WL[row])]
    edges = {pct: first_edge(t, wl, start, start+10, threshold) for pct, threshold in LEVELS}
    path = {}
    for bit, wires in BITLINE.items():
        nodes = dict(**wires, wl=ROW_WL[row], sclk=SCLK_PINS[bit], d=D_PINS[bit], q=Q_PINS[bit])
        lc = read["lanes"][bit]
        if lc["capture"] is None:
            path[bit] = {"evidence": "INCONCLUSIVE"}
            continue
        capture = lc["capture"]["mid_ns"]
        gate = s[V(nodes["sclk"])]
        markers = {
            "before_selection": start-.1, "capture": capture,
            "q_protocol": start+11, "data_reference": start+11.5,
        }
        clk = {pct: first_edge(t, gate, start, capture, val) for pct, val in LEVELS}
        markers.update({f"wl{pct}": e["mid_ns"] for pct,e in edges.items() if e})
        markers.update({f"sclk{pct}": e["mid_ns"] for pct,e in clk.items() if e})
        decided = {str(logic): pair_decision(t,s,nodes,start,capture,logic) for logic in (0,1)}
        markers.update({f"sustained_pair_{logic}": ts for logic,ts in decided.items() if ts is not None})
        observed = {}
        for label, ts in sorted(markers.items(), key=lambda item: item[1]):
            snap = {name: value(t,s[V(k)],ts) for name,k in nodes.items()}
            snap.update(data=value(t,s[PAD[bit]],ts),blb_minus_bl=snap["blb"]-snap["bl"])
            observed[label] = {"ns": ts, "volts": snap}
        delta = (clk["20"]["mid_ns"]-edges["80"]["mid_ns"]
                 if clk["20"] and edges["80"] else None)
        bracket = None
        if delta is not None:
            low_s, high_s = clk["20"]["bracket_ns"]
            low_w, high_w = edges["80"]["bracket_ns"]
            bracket = [1000*(low_s-high_w), 1000*(high_s-low_w)]
        path[bit] = dict(
            nodes=nodes, wl_rise=edges, sclk_rise=clk, samples=observed,
            stable_pair_until_capture_from_ns=decided, lane=lc,
            sclk20_minus_wl80_ps=1000*delta if delta is not None else None,
            sclk20_minus_wl80_sample_interval_ps=bracket,
            comparison_sclk20_relative_data_note="SCLK voltage marker, not sampler-current onset",
        )
    return path


def compare_events(native, eco):
    measurements = {}
    for bit in BITLINE:
        a, b = native[bit], eco[bit]
        if "wl_rise" not in a or "wl_rise" not in b:
            continue
        residuals = []
        for label in ("wl_rise", "sclk_rise"):
            for pct, _ in LEVELS:
                p, q = a[label][pct], b[label][pct]
                if p is None or q is None:
                    continue
                a0, a1 = p["bracket_ns"]
                b0, b1 = q["bracket_ns"]
                residuals.append(dict(signal=label, percent=pct,
                    native_ns=p["mid_ns"], eco_ns=q["mid_ns"],
                    eco_minus_native_ps=1000*(q["mid_ns"]-p["mid_ns"]),
                    delta_bracket_ps=[1000*(b0-a1),1000*(b1-a0)],
                    disjoint_brackets=bool(a1 < b0 or b1 < a0)))
        residuals.sort(key=lambda ev: min(ev["native_ns"], ev["eco_ns"]))
        measurements[bit] = dict(
            edge_residuals=residuals,
            earliest_marker_with_disjoint_brackets=next(
                (m for m in residuals if m["disjoint_brackets"]),None))
    return measurements


def residual_snapshots(tn, sn, te, se, native_paths):
    """Compare voltages at the same absolute time, anchored to native edge events."""
    out = {}
    for bit, data in native_paths.items():
        nodes = data.get("nodes")
        if not nodes:
            continue
        traces = {**{k:V(v) for k,v in nodes.items()},"data":PAD[bit]}
        residuals = {}
        for marker in ("wl20","wl50","wl80","sclk20","sclk50","sclk80",
                       "sustained_pair_0","sustained_pair_1","capture","q_protocol","data_reference"):
            if marker not in data["samples"]:
                continue
            now = data["samples"][marker]["ns"]
            native = {k:value(tn,sn[name],now) for k,name in traces.items()}
            eco = {k:value(te,se[name],now) for k,name in traces.items()}
            native["blb_minus_bl"] = native["blb"]-native["bl"]
            eco["blb_minus_bl"] = eco["blb"]-eco["bl"]
            residuals[marker] = dict(ns=now,native_v=native,eco_v=eco,
                eco_minus_native_mv={k:1000*(eco[k]-native[k]) for k in native})
        out[bit] = residuals
    return out


def classify(reads, both_writes, paths, eco_reads):
    if not both_writes or any(r[15]["selection"]["witness_ns"] is None for r in (reads, eco_reads)):
        return "FF_CONTROL_INCONCLUSIVE"
    # c15 drives the paired conclusion. Any distinct failures elsewhere remain in the matrix.
    virtual = paths["eco"]
    if any(virtual[b].get("stable_pair_until_capture_from_ns", {}).get("1") is None or
           virtual[b]["lane"]["d_bit"] != 1 or virtual[b]["lane"]["q_bit"] != 1
           for b in BITLINE) or eco_reads[15]["words"] != [0xCF]*2:
        return "FF_CONTROL_INCONCLUSIVE"
    native = reads[15]
    if all(word is not None for word in native["words"]) and all(
        paths["native"][b].get("stable_pair_until_capture_from_ns", {}).get("1") is not None and
        all(native["lanes"][b][key] == 1 for key in ("d_bit","q_bit","data_bit"))
        and all((word>>b)&1 for word in native["words"]) for b in BITLINE):
        return "FF_FAILURE_PREEXISTING"
    if native["verdict"] == "PASS":
        return "FF_ECO_ASSOCIATED_REGRESSION"
    if native["verdict"] == "FAIL" and all(w is not None for w in native["words"]):
        return "FF_DIFFERENT_FAILURE"
    return "FF_CONTROL_INCONCLUSIVE"


def analyze(native, eco):
    tn, sn = verify_waveform(native)
    te, se = verify_waveform(eco)
    reads_n, reads_e = read_cycles(tn, sn), read_cycles(te, se)
    writes_n, writes_e = inspect_writes(tn, sn), inspect_writes(te, se)
    paths = {"native": c15_paths(tn,sn,reads_n[15]),"eco": c15_paths(te,se,reads_e[15])}
    result = {
        "verdict": classify(reads_n, all(w["matches"] for w in writes_n+writes_e), paths, reads_e),
        "samples": {"native":len(tn),"eco":len(te)}, "profiles": {"native":reads_n,"eco":reads_e},
        "writes": {"native":writes_n,"eco":writes_e}, "c15_paths":paths,
        "c15_edge_differences":compare_events(paths["native"],paths["eco"]),
        "c15_same_time_residuals":residual_snapshots(tn,sn,te,se,paths["native"]),
        "read_criteria": "C250 bands 0.36/1.44 V, 50% local capture, fixture +11 ns and +11.5 ns",
    }
    (native.parent / "ff_paired.json").write_text(json.dumps(result,indent=2)+"\n")
    with (native.parent / "ff_paired_lanes.csv").open("w", newline="") as stream:
        report = csv.writer(stream)
        report.writerow(["variant","cycle","row","bit","expected","capture_ns","d_v","d_bit","q_v",
                         "q_bit","data_v","data_bit","d_correct_margin_ns","d_opposite_margin_ns","evidence"])
        for name, reads in result["profiles"].items():
            for cycle, rs in reads.items():
                for lane in rs["lanes"]:
                    report.writerow([name,cycle,rs["row"],lane["bit"],lane["expected"],
                        (lane["capture"] or {}).get("mid_ns"), *(lane.get(k) for k in
                        ("d_v","d_bit","q_v","q_bit","data_v","data_bit","d_correct_margin_ns",
                         "d_opposite_margin_ns","evidence"))])
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("native", type=Path)
    cli.add_argument("--eco", type=Path, default=ECO_ROOT/"FF")
    parsed = cli.parse_args()
    print(analyze(parsed.native, parsed.eco)["verdict"])

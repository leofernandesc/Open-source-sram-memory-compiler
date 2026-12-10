#!/usr/bin/env python3
"""Compare the instrumented 250 ns run to the sealed native-sense baseline."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from prepare_capture import digest

LOW, HIGH = .36, 1.44
ROOT = Path("build/phase3")
REF = ROOT / "data3_tt_20261120"
LEVELS = (("20", .36), ("50", .9), ("80", 1.44))
SHARED = {
    "public_clk": "v(clk)", "capture": "v(xdut.rc6338)", "tail_gate": "v(xdut.rc8585)",
    "prech_proxy": "v(xdut.rc8510)", "sclk_proxy": "v(xdut.rc8605)",
    "sampler_bl": "v(xdut.rc8584)", "sampler_blb": "v(xdut.rc8586)",
    "read_q_proxy": "v(xdut.rc6243)", "bitcell_wl": "v(xdut.rc7944)",
    "d": "v(xdut.rc6372)", "q": "v(xdut.rc6380)",
}
NEW = {"tap80": "rc8464", "read_n": "rc6252", "read_p": "rc6253",
       "nand_y": "rc7285", "prech_plate": "rc8467", "sclk_trunk": "rc8562"}
CELLS = {"q": "v(xdut.rc6960)", "qb": "v(xdut.rc6955)",
         "bl": "v(xdut.rc8210)", "blb": "v(xdut.rc8222)"}
WRITES = {2: (50, 0, 0xAA), 3: (70, 1, 0x55), 4: (90, 2, 0x0F),
          5: (110, 3, 0xF0), 8: (130, 0, 0x55), 10: (150, 1, 0xAA)}
READS = {14: (170, 0xAA), 15: (190, 0x0F), 16: (210, 0xF8), 17: (230, 0xF8)}
ROW_WL = ("rc8059", "rc8084", "rc8109", "rc7944")
PAD = [f"v(data{bit})" for bit in range(8)]


def table(path):
    with path.open() as stream:
        header = stream.readline().strip().lower().split()
        x = np.loadtxt(stream, ndmin=2)
    assert x.shape[1] == len(header) and header[0] == "time"
    assert len(set(header)) == len(header) and np.isfinite(x).all()
    t = x[:, 0] * 1e9
    assert t[0] == 0 and abs(t[-1] - 250) < 1e-5 and np.all(np.diff(t) > 0)
    return t, dict(zip(header[1:], x[:, 1:].T))


def win(t, begin, end):
    return np.flatnonzero((t >= begin) & (t <= end))


def edge(t, y, a, b, level, rising):
    x = win(t, a, b)
    mask = (y[:-1] < level) & (y[1:] >= level) if rising else (y[:-1] > level) & (y[1:] <= level)
    values = []
    for i in x[:-1][mask[x[:-1]]]:
        actual = t[i] + (t[i+1]-t[i]) * (level-y[i]) / (y[i+1]-y[i])
        values.append({"mid_ns": float(actual), "bracket_ns": [float(t[i]), float(t[i+1])]})
    return values


def value(t, y, ref):
    return float(np.interp(ref, t, y))


def word(t, signals, now, columns=PAD):
    seq = [value(t, signals[k], now) for k in columns]
    if any(LOW < y < HIGH for y in seq):
        return None
    return sum((y >= HIGH) << i for i, y in enumerate(seq))


def stable_start(t, y, begin, end, bit):
    times = t[win(t, begin, end)]
    times = np.unique(np.r_[begin, times, end])
    s = np.interp(times, t, y)
    valid = s >= HIGH if bit else s <= LOW
    if not valid[-1]:
        return None
    failures = np.flatnonzero(~valid)
    return float(times[failures[-1] + 1] if failures.size else times[0])


def common_comparison(t, s, t0, s0):
    common = list(s0)
    assert set(s) - set(s0) == {f"v(xdut.{v})" for v in NEW.values()}
    same_time = np.array_equal(t, t0)
    maximum_residuals = {
        probe: float(np.max(np.abs(s[probe] - (s0[probe] if same_time else np.interp(t,t0,s0[probe])))))
        for probe in common
    }
    # Exact grids are expected when only adding save vectors. Otherwise compare
    # each saved *voltage* with the local native sample envelope plus existing
    # VABSTOL/RELTOL, without applying voltage tolerances to current channels.
    prev = np.clip(np.searchsorted(t0, t, side="right") - 1, 0, len(t0)-2)
    within = {}
    for probe in common:
        if not probe.startswith("v("):
            continue
        base, observed = s0[probe], s[probe]
        low, high = (base, base) if same_time else (
            np.minimum(base[prev], base[prev+1]), np.maximum(base[prev], base[prev+1]))
        allowance = 1e-8 + 1e-4 * np.maximum(np.abs(low),np.abs(high))
        within[probe] = int(np.count_nonzero((observed < low-allowance) | (observed > high+allowance)))
    brackets = []
    for cycle, (a, _) in READS.items():
        if cycle == 14:
            continue
        for name, probe in SHARED.items():
            for rising in (True, False):
                for pct, limit in LEVELS:
                    current = edge(t, s[probe], a-.1, a+17, limit, rising)
                    reference = edge(t0, s0[probe], a-.1, a+17, limit, rising)
                    okay = len(current) == len(reference) and all(
                        max(u["bracket_ns"][0], v["bracket_ns"][0]) <=
                        min(u["bracket_ns"][1], v["bracket_ns"][1])
                        for u, v in zip(current, reference))
                    brackets.append({"cycle": cycle, "signal": name, "marker": pct,
                                     "direction": "rise" if rising else "fall", "compatible": okay,
                                     "reference": reference, "capture": current})
    return {"same_time_grid": same_time, "shared_vectors": len(common),
            "identical_shared_arrays": sum(v == 0 for v in maximum_residuals.values()) if same_time else 0,
            "largest_pointwise_or_interpolated_residual": max(maximum_residuals.values()),
            "maximum_residual_by_vector": maximum_residuals, "brackets": brackets,
            "samples_outside_native_voltage_envelope_by_vector":within}


def function_check(t, s):
    writes = []
    for cycle, (a, row, expected) in WRITES.items():
        now = a + 5.0
        addr = word(t, s, now, ("v(xdut.rc6413)", "v(xdut.rc6451)"))
        data = word(t, s, a+.025)
        we = value(t, s["v(xdut.rc8657)"], now)
        wl = value(t, s[f"v(xdut.{ROW_WL[row]})"], now)
        writes.append({"cycle": cycle, "address": addr, "data": data, "we_v": we, "wl_v": wl,
                       "matches": data == expected and addr == row and we >= HIGH and wl >= HIGH})
    reads = []
    events = []
    for cycle, (a, expected) in READS.items():
        capture, = edge(t, s[SHARED["capture"]], a + 10.025, a + 11.5, .9, True)
        when = capture["mid_ns"]
        bit = (expected >> 3) & 1
        start = stable_start(t, s[SHARED["d"]], a, when, bit)
        direct = {}
        for name,node in NEW.items():
            v = s[f"v(xdut.{node})"]
            i = win(t, a-.1, a+17)
            levels = {"rise": {}, "fall": {}}
            for rising in (True, False):
                direction = "rise" if rising else "fall"
                for pct, threshold in LEVELS:
                    levels[direction][pct] = edge(t, v, a-.1, a+17, threshold, rising)
                    for crossing in levels[direction][pct]:
                        b = crossing["bracket_ns"]
                        events.append({"cycle":cycle,"signal":name,"direction":direction,"threshold_pct":pct,
                                       "t_ns":crossing["mid_ns"],"bracket_begin_ns":b[0],"bracket_end_ns":b[1],
                                       "bracket_ps":(b[1]-b[0])*1000})
            direct[name] = {"before_v": value(t,v,a-.1), "at_capture_v":value(t,v,when),
                            "after_v":value(t,v,a+17), "min_v":float(min(v[i])),"max_v":float(max(v[i])),
                            **levels}
        i = win(t, a-.1, a+15.55)
        cell_ranges = {v: [float(min(s[CELLS[v]][i])), float(max(s[CELLS[v]][i]))] for v in ("q","qb")}
        data = word(t, s, a + 11.5)
        d = value(t, s[SHARED["d"]], when)
        q = value(t, s[SHARED["q"]], when + .5)
        order = True
        if cycle >= 15:
            if not all(len(direct[k][e]["50"]) == 1
                       for k,e in (("tap80","rise"),("nand_y","fall"),("sclk_trunk","rise"))):
                order = False
            else:
                b = direct["tap80"]["rise"]["50"][0]["mid_ns"]
                internal = direct["nand_y"]["fall"]["50"][0]["mid_ns"]
                out = direct["sclk_trunk"]["rise"]["50"][0]["mid_ns"]
                a_high = min(value(t,s[f"v(xdut.{NEW[k]})"],b) for k in ("read_n","read_p")) >= HIGH
                order = a_high and b < internal < out < when
        reads.append({"cycle":cycle, "capture_ns":when, "data_probe_ns":a+11.5, "word":data,
                      "d_v_at_capture":d, "q_v_after_capture":q, "cell_row3_ranges_v":cell_ranges,
                      "blb_minus_bl_at_capture_v":value(t,s[CELLS["blb"]]-s[CELLS["bl"]],when),
                      "d_matching_observed_bit_from_ns":start,
                      "d_matching_observed_bit_margin_ns":when-start if start is not None else None,
                      "physical_input_output_order":order,
                      "matches":data==expected and start is not None and ((q >= HIGH) if bit else (q <= LOW)),
                      "new_signals":direct})
    i = win(t,120.55,245.55)
    retention = bool(np.all(s[CELLS["q"]][i] <= LOW) and np.all(s[CELLS["qb"]][i] >= HIGH))
    tail = win(t,245,249.95)
    recovery = bool(max(s[SHARED["tail_gate"]][tail]) <= LOW and max(s["v(xdut.rc8562)"][tail]) <= LOW
                    and max(s["v(xdut.rc8467)"][tail]) <= LOW)
    bl_recovery = {k: {"min_v": float(min(s[CELLS[k]][tail])), "max_v": float(max(s[CELLS[k]][tail]))}
                   for k in ("bl","blb")}
    return {"writes":writes,"reads":reads,"row3_bit3_continuous_retention":retention,
            "c17_tail_sclk_and_precharge_return_to_low":recovery,
            "c17_bl_bitline_recovery": bl_recovery,
            "c17_bitlines_high_after_recovery": all(x["min_v"] >= HIGH for x in bl_recovery.values())},events


def assess(run, output):
    receipt = json.loads((run / "simulation.json").read_text())
    assert receipt["status"] == "COMPLETED" and digest(run/"waveform.dat") == receipt["waveform_sha256"]
    ref = json.loads((REF/"simulation.json").read_text())
    assert digest(REF/"waveform.dat") == ref["waveform_sha256"]
    t,s = table(run/"waveform.dat")
    t0,s0 = table(REF/"waveform.dat")
    comparison = common_comparison(t,s,t0,s0)
    functional,events = function_check(t,s)
    checks = [all(x["matches"] for x in functional["writes"]),
              all(x["matches"] and x["physical_input_output_order"] for x in functional["reads"]),
              functional["row3_bit3_continuous_retention"],
              functional["c17_tail_sclk_and_precharge_return_to_low"],
              all(e["compatible"] for e in comparison["brackets"]),
              functional["c17_bitlines_high_after_recovery"]]
    if not all(checks):
        verdict = "REFERENCE_CAPTURE_FAILED"
    elif any(comparison["samples_outside_native_voltage_envelope_by_vector"].values()):
        verdict = "REFERENCE_CAPTURE_INCONCLUSIVE"
    else:
        verdict = "REFERENCE_CAPTURE_VALIDATED"
    result = {"verdict":verdict, "samples":len(t), "transient_ns":float(t[-1]),
              "comparison":comparison,"functional":functional, "raw_sha256":receipt["waveform_sha256"]}
    (output/"validation.json").write_text(json.dumps(result,indent=2)+"\n")
    if events:
        with (output/"six_probe_edges.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(events[0]))
            writer.writeheader()
            writer.writerows(events)
    with (output/"new_probe_full_history_edges.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(("signal","threshold_pct","direction","t_ns","bracket_begin_ns","bracket_end_ns"))
        for name,node in NEW.items():
            for pct,threshold in LEVELS:
                for rising in (True, False):
                    for mark in edge(t,s[f"v(xdut.{node})"],0.,250.,threshold,rising):
                        writer.writerow((name,pct,"rise" if rising else "fall",mark["mid_ns"],
                                         *mark["bracket_ns"]))
    print(verdict)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    assess(args.run,args.output)

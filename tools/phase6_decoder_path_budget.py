#!/usr/bin/env python3
"""Measure paired 50% crossings on the isolated decoder PDN waveforms offline."""
import argparse
import csv
import json
import statistics
from pathlib import Path

import numpy as np

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase6_decoder_internal_probe import gate_paths, read_wave, verify_parent, window_crossing
from phase6_decoder_timing_diagnostics import inspect


def load(path):
    return json.loads(path.read_text())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def stats(values):
    valid = [v for v in values if v is not None]
    return dict(observed=len(valid), total=len(values), min=min(valid), median=statistics.median(valid),
                max=max(valid)) if valid else dict(observed=0, total=len(values))


def edge(wave, column, start, stop, rising):
    try:
        return window_crossing(wave, column, start, stop, rising)
    except ValueError as exc:
        if 'Missing 50% crossing' not in str(exc):
            raise
        return None


def delta(a, b):
    return None if a is None or b is None else a-b


def verified_layout(pex, depth):
    proof = load(pex/'manifest.json')
    check(proof['status'] == 'PASS_DECODER_RC_STRUCTURE' and proof['rows'] == depth
          and proof['capacitance_mismatches'] == 0, f'Invalid PEX: {pex}')
    for name, digest in proof['artifacts'].items():
        check(sha256(pex/name) == digest, f'PEX artifact changed: {pex/name}')
    def netlist(raw, restored):
        return (pex/(restored if restored in proof['artifacts'] else raw)).read_text()
    rc = netlist('extracted_rc.spice', 'rc_restored.spice')
    cap = netlist('c_only.spice', 'c_only_restored.spice')
    paths = gate_paths(rc, cap, depth, proof['raw_extraction']['mos'])
    # Choose the gate of the transistor that drives DEC in each direction.
    physical = {c.split()[0]: c.split() for c in logical_cards(rc) if c.startswith('X')}
    gates = {}
    for card in (c.split() for c in logical_cards(cap) if c.startswith('X')):
        for pin, rail in [(1, 3), (3, 1)]:
            if card[pin].startswith('DEC') and card[rail] in ('VSS', 'VDD'):
                key = (int(card[pin][3:]), 'evaluation' if card[rail] == 'VDD' else 'release')
                check(key not in gates, f'Ambiguous output driver: {key}')
                gates[key] = physical[card[0]][2]
    check(len(gates) == 2*depth, 'Missing output driver')
    return proof, paths, gates


def measure(folder, parent, info, paths, gates):
    report = load(folder/'diagnostic.json')
    check(report['status'] == 'DIAGNOSTIC_ONLY' and report['returncode'] == 0
          and report['manifest_sha256'] == sha256(folder/'manifest.json'), 'Invalid probe receipt')
    for name in ('internal.dat', 'waveform.dat', 'ngspice.log'):
        check(report['artifacts'][name] == sha256(folder/name), f'Probe output changed: {name}')
    probes = load(folder/'probes.json')
    check(probes['paths'] == paths, 'Probe paths differ from extracted physical topology')
    depth = info['depth']
    internal = read_wave(folder/'internal.dat', probes['vectors'], depth)
    external = read_wave(folder/'waveform.dat', ['v(PCLK)', *[f'v(DEC{i})' for i in range(depth)]], depth)
    check(np.array_equal(internal[:, 0], external[:, 0]) and len(internal) == report['samples'],
          'Probe waveform time bases differ')
    cols = {v: i for i, v in enumerate(probes['vectors'], 1)}
    results = []
    for path in paths:
        r = path['row']
        cycle = 8*r
        signals = path['signals']
        for phase in ('evaluation', 'release'):
            up = phase == 'evaluation'
            start = cycle + (4 if up else 7.95)
            stop = min(cycle + (7.8 if up else 10), external[-1, 0]*1e9)
            def crossing(node, rising):
                vector = probes.get('node_vectors', {}).get(node, f'v(xdut.{node})')
                return edge(internal, cols[vector], start, stop, rising)

            def taps(role, peers):
                nodes = {node for p in peers for node in p['signals'][role]}
                times = [crossing(n, up) for n in nodes]
                return None if None in times else max(times)-min(times)

            clk = edge(external, 1, start, stop, up)
            local_clk, = signals['clock_at_group_pfet']
            group, = signals['group_at_final_pfet']
            lane, = signals['lane_at_final_pfet']
            g, l = crossing(group, up), crossing(lane, up)
            check(None not in (clk, g, l), 'Missing selected input edge in observation interval')
            # Both inputs enable the NAND discharge. Either input enables recharge.
            relevant = max(g, l) if up else min(g, l)
            which = 'tie' if g == l else ('group' if relevant == g else 'lane')
            gate = gates[r, phase]
            check(gate in signals['row_n_at_inverter'], 'Missing physical output-driver gate')
            rn = crossing(gate, not up)
            dec = edge(external, r+2, start, stop, up)
            results.append(dict(depth=depth, corner=info['corner'], row=r, phase=phase,
                                observed_until_ns_after_clk=stop-clk, reference_input=which,
                                port_to_clock_tap_ns=delta(crossing(local_clk, up), clk),
                                port_to_group_ns=g-clk, port_to_lane_ns=l-clk,
                                port_to_reference_input_ns=relevant-clk,
                                reference_input_to_row_n_ns=delta(rn, relevant),
                                row_n_to_dec_ns=delta(dec, rn), port_to_dec_ns=delta(dec, clk),
                                row_n_minus_dec_deadline_ns=delta(rn, cycle+8.8) if not up else None,
                                dec_minus_deadline_ns=delta(dec, cycle+8.8) if not up else None,
                                lane_tap_skew_ns=taps('lane_at_final_pfet', [p for p in paths if p['row']%4 == r%4]),
                                group_tap_skew_ns=taps('group_at_final_pfet', [p for p in paths if p['group_net'] == path['group_net']])))
    return results, dict(samples=len(internal), diagnostic_sha256=sha256(folder/'diagnostic.json'),
                         repeat_audit=report['repeat_audit'], external_wave_identical=(
                             report['artifacts']['waveform.dat'] == sha256(parent/'waveform.dat')))


def analyze(build):
    timing = build/'phase6_decoder_timing_diagnostics_20261129/pdn_v2.json'
    original = load(timing)
    parents = []
    probes = []
    rows = []
    for depth in (8, 16, 32):
        pex = build/f'phase6_decoder_rc_20261129/pdn_{depth}'
        proof, paths, gates = verified_layout(pex, depth)
        rc_name = 'rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice'
        for corner in ('TT', 'SS', 'FF'):
            case_id = Path(f'{depth}x8')/corner
            parent = build/'phase6_decoder_timing_20261129_pdn'/case_id
            case = inspect(parent)
            check(case in original['cases'] and case['gds_sha256'] == proof['gds_sha256']
                  and case['pex_manifest_sha256'] == sha256(pex/'manifest.json')
                  and sha256(parent/'extracted.spice') == proof['artifacts'][rc_name],
                  f'PDN timing provenance mismatch: {case_id}')
            late = [r.get('late_fall_ns') for r in case['rows'] if r['fall_crossing_ns'] is None]
            parents.append(dict(depth=depth, corner=corner, audit=case['original_status'],
                                failed_falls=case['missing_falls'], bad_evaluation_rows=case['bad_evaluation_rows'],
                                observed_lateness_ns=stats(late), audit_sha256=case['audit_sha256'],
                                pex_manifest_sha256=case['pex_manifest_sha256'], gds_sha256=case['gds_sha256']))
            retry = build/'phase6_decoder_internal_probe_20261202'/case_id
            folder = retry if (retry/'diagnostic.json').is_file() else build/'phase6_decoder_internal_probe_20261129'/case_id
            if not folder.is_dir():
                continue
            info = load(folder/'manifest.json')
            check(all(sha256(folder/n) == d for n, d in info['inputs'].items()), 'Probe inputs changed')
            verify_parent(parent, info, folder)
            evidence = dict(depth=depth, corner=corner, probe_manifest_sha256=sha256(folder/'manifest.json'))
            if (folder/'diagnostic.json').is_file():
                data, details = measure(folder, parent, info, paths, gates)
                rows.extend(data)
                evidence.update(status='DIAGNOSTIC_ONLY', **details)
                for phase in ('evaluation', 'release'):
                    events = [e for e in data if e['phase'] == phase]
                    evidence[phase] = {k:stats([e[k] for e in events]) for k in events[0] if k.endswith('_ns')}
                    evidence[phase]['reference_input_counts'] = {k:sum(e['reference_input'] == k for e in events)
                                                                for k in ('lane', 'group', 'tie')}
            else:
                evidence['status'] = 'NO_COMPLETED_RECEIPT'
            probes.append(evidence)
    return dict(status='DIAGNOSTIC_ONLY', qualification='NOT_CHARACTERIZED',
                runner_sha256=sha256(Path(__file__)), parent_diagnostics_sha256=sha256(timing),
                parents=parents, probes=probes), rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='fresh decoder result directory under build')
    args = parser.parse_args()
    output = args.output.resolve()
    build = ROOT/'build'
    check(output.parent == build and output.name.startswith('phase6_decoder_') and not output.exists(),
          'Fresh build/phase6_decoder_* directory required')
    summary, events = analyze(build)
    check(events, 'No completed probe')
    output.mkdir()
    with (output/'events.csv').open('x') as f:
        writer = csv.DictWriter(f, fieldnames=events[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(events)
    summary['events_sha256'] = sha256(output/'events.csv')
    (output/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n')

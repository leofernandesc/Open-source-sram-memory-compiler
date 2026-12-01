#!/usr/bin/env python3
"""Measure full-cycle energy and observed CLK50 to valid DATA on audited public RC."""
import argparse
import json
from pathlib import Path

import numpy as np

from phase3_power_integrated_pilot import energy_window
from phase6_public_fixture import PUBLIC_MEASURE_VECTORS, sha, validate


def measure(waveform, plan):
    with waveform.open() as stream:
        columns = stream.readline().lower().split()
    if columns != ['time', *[v.lower() for v in plan['vectors']]]:
        raise ValueError('Waveform header differs from the sealed plan')
    # Wordline checks are covered by the functional audit. Read only the probes
    # needed to reconstruct external ownership, the read value and supply energy.
    owner_cols = [i for group in plan['gate_groups'] for i in group]
    aux_cols = [columns.index(name.lower()) for name in PUBLIC_MEASURE_VECTORS]
    selected = [*range(11), *aux_cols, *owner_cols]
    data = np.loadtxt(waveform, skiprows=1, usecols=selected, ndmin=2)
    time_s = data[:, 0]
    if (len(time_s) < 3 or not np.isfinite(data).all() or np.any(np.diff(time_s) <= 0)
            or abs(time_s[-1] - plan['stop_ns'] * 1e-9) > 1e-14):
        raise ValueError('Invalid or incomplete waveform')
    ns = time_s * 1e9
    host, weak = data[:, 1], data[:, 2]
    clk, csb, oeb, web, vdd, current = data[:, 11:17].T
    power = -vdd * current
    records = []
    for index, cycle in enumerate(plan['cycles']):
        rise = cycle['rise_ns']
        start, end = rise - 5, rise + 15
        item = dict(cycle=index, operation=cycle['operation'], address=cycle['address'],
                    nominal_energy_window_ns=[start, end],
                    energy_pj=energy_window(time_s, power, start*1e-9, end*1e-9)*1e12)
        if cycle['operation'] == 'read':
            edges = np.flatnonzero((clk[:-1] < .9) & (clk[1:] >= .9) &
                                   (ns[1:] >= rise) & (ns[:-1] <= rise + .05))
            if len(edges) != 1:
                raise ValueError(f'Expected one rising CLK50 edge at cycle {index}')
            k = edges[0]
            edge = ns[k] + (.9-clk[k])*(ns[k+1]-ns[k])/(clk[k+1]-clk[k])
            window = np.flatnonzero((ns >= edge) & (ns <= cycle['sample_end_ns']))
            pads = data[window, 3:11]
            ones = [(cycle['expected'] >> bit) & 1 for bit in range(8)]
            valid = np.all(np.where(ones, pads >= 1.44, pads <= .36), axis=1)
            valid &= np.all(data[window, 17:] <= .36, axis=1)
            valid &= (host[window] <= .36) & (weak[window] <= .36)
            valid &= (csb[window] <= .36) & (oeb[window] <= .36) & (web[window] >= 1.44)
            invalid = np.flatnonzero(~valid)
            first = invalid[-1] + 1 if len(invalid) else 0
            if len(window) - first < 3 or ns[window[first]] > cycle['sample_start_ns']:
                raise ValueError(f'No sustained public read plateau at cycle {index}')
            item.update(clk50_ns=float(edge), first_sustained_sample_ns=float(ns[window[first]]),
                        observed_read_valid_upper_ns=float(ns[window[first]] - edge),
                        valid_from_first_observed_sample=not len(invalid))
        records.append(item)
    return records


def analyze(folder):
    info, plan = validate(folder)
    if (plan.get('public_measure_vectors') != PUBLIC_MEASURE_VECTORS or
            not info.get('physical_identity') or info.get('diagnostic_reduction')):
        raise ValueError('Original instrumented public RC fixture required')
    proof_path, receipt_path = folder/'audit.json', folder/'receipt.json'
    proof = json.loads(proof_path.read_text())
    receipt = json.loads(receipt_path.read_text())
    waveform = folder/'waveform.dat'
    if (proof['status'] != 'PASS_PUBLIC_RC' or proof['physical_identity'] != info['physical_identity']
            or proof['receipt_sha256'] != sha(receipt_path) or receipt['returncode'] != 0
            or receipt['manifest_sha256'] != sha(folder/'manifest.json')
            or receipt['log_sha256'] != sha(folder/'ngspice.log')
            or receipt['waveform_sha256'] != sha(waveform)):
        raise ValueError('Complete passing public RC audit and matching artifacts required')
    return dict(status='PROVISIONAL', physical_identity=info['physical_identity'],
                depth=info['depth'], corner=info['corner'], coverage=plan['coverage'],
                conditions=dict(vdd_v=1.8, temp_c=27, load_ff_per_bit=10, period_ns=20),
                audit_sha256=sha(proof_path), waveform_sha256=receipt['waveform_sha256'],
                analyzer_sha256=sha(Path(__file__)), cycles=measure(waveform, plan))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = analyze(args.folder)
    with args.output.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')

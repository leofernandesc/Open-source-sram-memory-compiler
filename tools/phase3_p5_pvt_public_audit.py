#!/usr/bin/env python3
"""Measure exploratory public-port read timing and supply energy at explicit PVT."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phase3_p5_pvt_sweep import validate, validate_source, check_models, require, sha
from phase3_replay_v6_integrated import INPUT
from phase3_power_integrated_pilot import analyze as supply_energy

CURRENT_LIMIT_A = 50e-6
WITNESS_NS = .05
MIN_SAMPLES = 3


def edge_times(time, voltage, vdd, rising):
    levels = (.2, .5, .8) if rising else (.8, .5, .2)
    crossings, brackets = [], []
    for level in levels:
        delta = (voltage - level*vdd) * (1 if rising else -1)
        require(delta[0] < 0 <= delta[-1], 'Incomplete edge')
        indices = np.flatnonzero((delta[:-1] < 0) & (delta[1:] >= 0))
        require(len(indices) == 1, 'Ambiguous edge')
        i = indices[0]
        crossings.append(float(time[i]-delta[i]*(time[i+1]-time[i])/(delta[i+1]-delta[i])))
        brackets.append([float(time[i]), float(time[i+1])])
    require(crossings[0] < crossings[1] < crossings[2], 'Unordered threshold crossings')
    return crossings, brackets


def clipped(time, values, begin, end):
    require(time[0] <= begin < end <= time[-1], 'Incomplete observation window')
    native = (time > begin) & (time < end)
    grid = np.concatenate(([begin], time[native], [end]))
    columns = np.column_stack([np.interp(grid,time,column) for column in values.T])
    return grid, columns


def suffix(time, margins, native_time):
    """Latest threshold crossing into a continuous all-constraints-valid suffix."""
    if np.any(margins[-1] < 0):
        return None
    starts = [float(time[0])]
    for margin in margins.T:
        bad = np.flatnonzero(margin < 0)
        if len(bad):
            i = bad[-1]
            starts.append(float(time[i]-margin[i]*(time[i+1]-time[i])/(margin[i+1]-margin[i])))
    start = max(starts)
    count = int(np.count_nonzero((native_time >= start) & (native_time <= time[-1])))
    if time[-1]-start < WITNESS_NS-1e-9 or count < MIN_SAMPLES:
        return None
    return dict(valid_from_ns=start, native_samples=count, duration_ns=float(time[-1]-start))


def inspect_read(time, signals, cycle, vdd):
    """Public DATA, control and host-current witnesses only; no DUT drive claim."""
    begin, end = cycle['fall_ns']-.1, cycle['sample_ns']
    t, s = clipped(time, signals, begin, end)
    low, high = .2*vdd, .8*vdd
    # Columns: clock, DATA0..7, VDD, host gates, CSb/OEb/WEb, host/weak currents.
    controls = np.column_stack((low-s[:,10:14], s[:,14]-high))
    controls_valid = bool(np.all(controls >= 0))
    quiet = CURRENT_LIMIT_A-np.abs(s[:,15:31])
    lane_results = []
    clock = None
    try:
        crossings, brackets = edge_times(t, s[:,0], vdd, False)
        clock = dict(clk50_ns=crossings[1], brackets_ns=brackets)
    except ValueError:
        pass
    for bit in range(8):
        wanted = (cycle['expected'] >> bit) & 1
        data = s[:,1+bit]
        margin = data-high if wanted else low-data
        witness = suffix(t, np.column_stack((margin, controls, quiet)), time)
        item = dict(bit=bit, expected=wanted, witness=witness,
                    status='PASS_PUBLIC_SAMPLE' if controls_valid and witness and clock else 'FAIL_PUBLIC_SAMPLE',
                    tclk_to_data_ps=None, data_slew_ps=None)
        if item['status'] == 'PASS_PUBLIC_SAMPLE':
            if np.all(margin >= 0):
                item['timing_status'] = 'STABLE_DATA'
            else:
                try:
                    edges, brackets = edge_times(t,data,vdd,bool(wanted))
                    require(clock['clk50_ns'] < edges[0] and edges[2] <= witness['valid_from_ns']+1e-9,
                            'Edge outside public read witness')
                    item.update(timing_status='MEASURED_EXPLORATORY',
                                tclk_to_data_ps=1000*(edges[1]-clock['clk50_ns']),
                                data_slew_ps=1000*(edges[2]-edges[0]), brackets_ns=brackets)
                except ValueError as exc:
                    item.update(timing_status='UNMEASURED', reason=str(exc))
        lane_results.append(item)
    return dict(cycle=cycle['cycle'], row=cycle['row'], expected=cycle['expected'],
                controls_valid=controls_valid, clock=clock, lanes=lane_results,
                status='PASS_PUBLIC_SAMPLE' if all(l['status']=='PASS_PUBLIC_SAMPLE' for l in lane_results)
                else 'FAIL_PUBLIC_SAMPLE')


def analyze(run):
    pre = json.loads((run/'preflight.json').read_text())
    corner = pre['corner'].upper()
    if run == INPUT/corner:
        pre = validate_source(run,corner)
    else:
        pre = validate(run,corner)
    models = check_models(run)
    receipt = json.loads((run/'simulation.json').read_text())
    require(receipt['corner'] == corner.lower() and receipt['model_check'] == models,
            'Receipt corner or models changed')
    power = supply_energy(run)
    conditions = pre['conditions']
    vdd = conditions['vdd_v']
    # The sealed energy calculator integrates actual V*I at native samples.
    # Its historical metadata hardcodes 1.8 V; publish the actual setpoint instead.
    power['conditions'].pop('nominal_vdd_v')
    power['conditions']['supply_setpoint_v'] = vdd
    probes = ['time','v(CLK)',*(f'v(DATA{i})' for i in range(8)), 'v(VDD)',
              'v(HOST_EN)','v(HOST_WEAK_EN)','v(CSb)','v(OEb)','v(WEb)',
              *(f'i(v_sense_host{i})' for i in range(8)),
              *(f'i(v_sense_weak{i})' for i in range(8))]
    with (run/'waveform.dat').open() as stream:
        header = stream.readline().split()
    require(all(header.count(name)==1 for name in probes), 'Missing unique public probes')
    data = np.loadtxt(run/'waveform.dat',skiprows=1,usecols=[header.index(p) for p in probes],ndmin=2)
    time, signals = data[:,0]*1e9, data[:,1:]
    require(np.isfinite(data).all() and np.all(np.diff(time)>0) and abs(time[-1]-370)<1e-5,
            'Invalid native waveform')
    steady = signals[time >= 10,9]
    require(len(steady) and np.max(np.abs(steady-vdd)) <= .001*vdd, 'Supply differs from setpoint')
    clocks = []
    for i in range(1,37):
        center = i*10+.025
        window = (time>=center-.125)&(time<=center+.125)
        edges, brackets = edge_times(time[window],signals[window,0],vdd,bool(i%2))
        slew = 1000*(edges[2]-edges[0])
        require(abs(edges[1]-center)*1000<=.1 and
                abs(slew-.6*conditions.get('clock_slew_full_ps',conditions['slew_ps']))<=.1,
                'Clock stimulus differs from preflight')
        clocks.append(dict(index=i, clk50_ns=edges[1], slew_20_80_ps=slew, brackets_ns=brackets))
    fixture = json.loads((run/'fixture.json').read_text())
    reads = [inspect_read(time,signals,c,vdd) for c in fixture['cycles'] if c['operation']=='read']
    return dict(qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',signoff_achieved=False,
                scope='PUBLIC_READ_SAMPLE_AND_FULL_CYCLE_SUPPLY_ENERGY_ONLY',conditions=conditions,
                thresholds_v=dict(low=.2*vdd,mid=.5*vdd,high=.8*vdd),
                current_limit_a=CURRENT_LIMIT_A, witness_ns=WITNESS_NS,min_native_samples=MIN_SAMPLES,
                preflight_sha256=sha(run/'preflight.json'), waveform_sha256=receipt['waveform_sha256'],
                receipt_sha256=sha(run/'simulation.json'), analyzer_sha256=sha(Path(__file__)),
                power_analyzer_sha256=sha(Path(__file__).with_name('phase3_power_integrated_pilot.py')),
                clocks=clocks, reads=reads, power=power,
                pending=['internal read path','write proof','DUT drive/release and ownership','idle and static power'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    run,out = args.run.resolve(strict=True),args.output.resolve()
    require(not out.exists() and not out.is_relative_to(run),'Output must be new and separate')
    report = analyze(run)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print(f'{run}: {sum(r["status"]=="PASS_PUBLIC_SAMPLE" for r in report["reads"])}/9 public read samples')


if __name__ == '__main__':
    main()

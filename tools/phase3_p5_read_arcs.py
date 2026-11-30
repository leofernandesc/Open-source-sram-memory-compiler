#!/usr/bin/env python3
"""Measure public CLK50 read timing and DATA slew on the sealed 4x8 v6 replays."""
import argparse
import json
import math
from pathlib import Path

from phase3_p5_power_quiet import BINDING
from phase3_timing_v6_transition_pilot import (
    CORNERS, GDS_SHA256, PEX_SHA256, ROOT, VDD, require, sha256,
)

BUILD = ROOT / 'build/phase3'
PILOT = BUILD / 'timing_v6_tclk_to_data.json'
PILOT_SHA = '8d829a325346dd593857e76cbb744d6e9361ba32df416f7cbcbb907fad3fc68a'
OUTPUT = BUILD / 'p5_read_arcs_v6_20261130.json'


def edge_times(trace, rising):
    """Interpolate a single directed 20/50/80% transition; reject threshold recrossings."""
    levels = (.2, .5, .8) if rising else (.8, .5, .2)
    require(len(trace) >= 2, 'Insufficient native samples')
    times, brackets = [], []
    for fraction in levels:
        threshold = fraction * VDD
        oriented = [(t, (v - threshold) if rising else (threshold - v)) for t, v in trace]
        require(oriented[0][1] < 0 and oriented[-1][1] >= 0, 'Incomplete edge')
        crossings = []
        for (t0, a), (t1, b) in zip(oriented, oriented[1:]):
            require(t1 > t0 and math.isfinite(a) and math.isfinite(b), 'Invalid sample')
            if a < 0 <= b:
                crossings.append((t0 - a * (t1 - t0) / (b - a), [t0, t1]))
        require(len(crossings) == 1, 'Ambiguous edge')
        time, bracket = crossings[0]
        times.append(time)
        brackets.append(bracket)
    require(times[0] < times[1] < times[2], 'Unordered thresholds')
    return times, brackets


def read_windows(path, reads):
    # Keep only the active clock edges and the public read up to its functional sample.
    windows = []
    for cycle in reads:
        for edge, end in [('rise', cycle['rise_ns'] + .1), ('fall', cycle['sample_ns'])]:
            windows.append((cycle[edge + '_ns'] - .1, end, (cycle['cycle'], edge)))
    selected = {key: [] for _, _, key in windows}
    columns = ['time', 'v(CLK)', 'v(HOST_EN)', 'v(HOST_WEAK_EN)', 'v(CSb)', 'v(OEb)', 'v(WEb)']
    columns += [f'v(DATA{i})' for i in range(8)]
    with path.open() as stream:
        header = stream.readline().split()
        indices = [header.index(col) for col in columns]
        require(indices[0] == 0, 'Expected time as the first column')
        pending = iter(windows)
        start, end, key = next(pending)
        for line in stream:
            time_ns = float(line.split(None, 1)[0]) * 1e9
            if time_ns < start:
                continue
            while time_ns > end:
                interval = next(pending, None)
                if interval is None:
                    return selected
                start, end, key = interval
            if time_ns >= start:
                fields = line.split(None, max(indices) + 1)
                selected[key].append((time_ns, *[float(fields[i]) for i in indices[1:]]))
    return selected


def measure_event(cycle, windows, reference, observed):
    number = cycle['cycle']
    fall_samples = windows[number, 'fall']
    require(all(max(row[2:6]) <= .2 * VDD and row[6] >= .8 * VDD for row in fall_samples),
            'Host/probe active or public controls outside read state')
    clocks = {}
    for edge in ('rise', 'fall'):
        rows = windows[number, edge]
        crossings, brackets = edge_times([(r[0], r[1]) for r in rows], edge == 'rise')
        clocks[edge] = dict(native_brackets_ns=brackets, clk50_ns=crossings[1], slew_ps=1000 * (crossings[2] - crossings[0]),
                            fixture_to_clk50_ps=1000 * (crossings[1] - cycle[edge + '_ns']))
    require(reference['cycle'] == number and observed['verdict'] == 'PASS', 'Unverified read')
    require(len(observed['lanes']) == len(reference['lanes']) == 8, 'Incomplete read')
    lanes = []
    valid_times = []
    for bit, (prior, lane) in enumerate(zip(reference['lanes'], observed['lanes'])):
        expected = (cycle['expected'] >> bit) & 1
        require(prior['expected'] == lane['expected'] == expected and prior['bit'] == lane['bit'] == bit
                and lane['verdict'] == 'PASS', 'Observer/fixture mismatch')
        valid_times.append(lane['verified_from_ns']['data'])
        trace = [(r[0], r[7 + bit]) for r in fall_samples]
        item = dict(bit=bit, expected=expected, tclk_to_data_ps=None, data_slew_ps=None)
        if prior['status'] == 'NOT_CHARACTERIZED':
            stable = all(v >= .8 * VDD if expected else v <= .2 * VDD for _, v in trace)
            require(stable, 'Previously stable DATA left expected rail')
            item.update(status='NOT_CHARACTERIZED', reason='STABLE_DATA')
        else:
            require(prior['status'] == 'MEASURED', 'Unknown transition verdict')
            (start, middle, end), brackets = edge_times(trace, expected)
            require(clocks['fall']['clk50_ns'] < start and end <= valid_times[-1] + 1e-9,
                    'DATA edge outside verified read interval')
            require(abs(middle - prior['data50_ns']) < 1e-8, 'DATA50 differs from sealed pilot')
            item.update(status='PROVISIONAL', data50_ns=middle,
                        threshold_times_ns=[start, middle, end], native_brackets_ns=brackets,
                        tclk_to_data_ps=1000 * (middle - clocks['fall']['clk50_ns']),
                        data_slew_ps=1000 * (end - start))
        lanes.append(item)
    word_valid = max(valid_times)
    require(clocks['fall']['clk50_ns'] <= word_valid <= cycle['sample_ns'], 'Invalid word timing')
    return dict(cycle=number, row=cycle['row'], expected=cycle['expected'], clocks=clocks,
                word_valid_ns=word_valid, taccess_ns=word_valid-clocks['rise']['clk50_ns'], lanes=lanes)


def analyze_corner(corner, reference):
    run = BUILD / 'integrated_v6_idle_247p5' / corner
    observer = BUILD / 'integrated_v6_observed_247p5' / corner / 'analysis.json'
    inputs = dict(reference['inputs'])
    for path, digest in inputs.items():
        require(sha256(ROOT/path) == digest, f'Changed input: {path}')
    simulation = json.loads((run/'simulation.json').read_text())
    preflight = run/'preflight.json'
    inputs[str(preflight.relative_to(ROOT))] = sha256(preflight)
    require(inputs[str(preflight.relative_to(ROOT))] == simulation['preflight_sha256'], 'Changed preflight')
    pre = json.loads(preflight.read_text())
    require(pre['gate'] == 'READY' and pre['topology'] == 'PHYSICAL_V6_READY' and
            pre['corner'] == simulation['corner'] == corner.lower() and
            pre['physical_pex_sha256'] == PEX_SHA256 and pre['gds_sha256'] == GDS_SHA256 and
            pre['outputs']['binding.spice'] == BINDING, 'Unexpected physical identity')
    for name, digest in pre['outputs'].items():
        require(sha256(run/name) == digest, f'{corner}: changed {name}')
    reads = [c for c in json.loads((run/'fixture.json').read_text())['cycles'] if c['operation'] == 'read']
    analysis = json.loads(observer.read_text())['cycles']
    windows = read_windows(run/'waveform.dat', reads)
    require(len(reads) == len(reference['events']) == 9, 'Missing read events')
    events = [measure_event(c, windows, prior, analysis[str(c['cycle'])])
              for c, prior in zip(reads, reference['events'])]
    return dict(conditions=pre['conditions'], inputs=inputs, events=events)


def measure():
    require(sha256(PILOT) == PILOT_SHA, 'Changed sealed transition report')
    reference = json.loads(PILOT.read_text())
    return dict(schema='phase3-v6-read-arcs-v1', status='PROVISIONAL',
                electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                physical_pex_sha256=PEX_SHA256, binding_sha256=BINDING, gds_sha256=GDS_SHA256,
                reference_sha256=PILOT_SHA, analyzer_sha256=sha256(Path(__file__)),
                thresholds_pct=[20, 50, 80],
                method='Linear interpolation on native samples. Timing origins are public CLK50; '
                       'word validity is the latest of the eight observer-valid DATA times. '
                       'Threshold times and brackets follow edge order.',
                corners={c: analyze_corner(c, reference['corners'][c]) for c in CORNERS})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    report = measure()
    with args.output.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(args.output)

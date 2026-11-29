#!/usr/bin/env python3
"""Measure provisional internal read timing and capture envelopes on sealed v6 traces."""
import argparse
from bisect import bisect_left, bisect_right
import json
import math
from pathlib import Path
from statistics import mean

from phase3_timing_v6_transition_pilot import ROOT, CORNERS, PEX_SHA256, require, sha256
from phase3_rc_read_path import LOCAL_CLOCKS, WORDLINES

BINDING_SHA = '3b6f7205476b79d02754ba081a7d2eb2ef9d372670daf26067d3d0cb5745e76d'


class Signal:
    def __init__(self, times, values):
        self.times = times
        self.values = values

    def at(self, t):
        i = bisect_left(self.times, t)
        require(0 < i < len(self.times), 'Point outside sampled waveform')
        if self.times[i] == t:
            return self.values[i]
        a, b = self.times[i-1:i+1]
        x, y = self.values[i-1:i+1]
        return x + (y-x)*(t-a)/(b-a)

    def points(self, start, end):
        lo, hi = bisect_right(self.times, start), bisect_left(self.times, end)
        return [(start, self.at(start)), *zip(self.times[lo:hi], self.values[lo:hi]),
                (end, self.at(end))]

    def crossings(self, start, end, threshold, rising):
        points = self.points(start, end)
        edges = []
        for (a, x), (b, y) in zip(points, points[1:]):
            if (x < threshold <= y) if rising else (x > threshold >= y):
                edges.append(a+(b-a)*(threshold-x)/(y-x))
        return edges

    def edge(self, start, end):
        edges = self.crossings(start, end, .9, True)
        require(len(edges) == 1, f'Expected one rising 50% edge in {start:g}–{end:g} ns; found {len(edges)}')
        return edges[0]

    def envelope(self, start, capture, end, expected):
        threshold = 1.44 if expected else .36
        valid = (lambda v: v >= threshold) if expected else (lambda v: v <= threshold)
        require(valid(self.at(capture)), 'Incorrect logic at local capture')
        entries = self.crossings(start, capture, threshold, bool(expected))
        exits = self.crossings(capture, end, threshold, not expected)
        entry = entries[-1] if entries else start
        require(entries or valid(self.at(start)), 'Missing validity entry')
        exit_time = exits[0] if exits else end
        return dict(valid_from_ns=entry, valid_through_ns=exit_time,
                    entry_left_censored=not entries, exit_right_censored=not exits,
                    setup_envelope_ns=capture-entry, hold_envelope_ns=exit_time-capture)


def summarize(values):
    return dict(count=len(values), min_ns=min(values), mean_ns=mean(values), max_ns=max(values)) if values else dict(count=0)


def corner_report(corner):
    run = ROOT/'build/phase3/integrated_v6_idle_247p5'/corner
    observed = ROOT/'build/phase3/integrated_v6_observed_247p5'/corner
    inputs = {name: run/name for name in ('simulation.json','preflight.json','fixture.json',
              'probes.json','internals.json','binding.spice','waveform.dat')}
    inputs['analysis.json'] = observed/'analysis.json'
    hashes = {name: sha256(path) for name,path in inputs.items()}
    def load(name):
        return json.loads(inputs[name].read_text())
    sim, pre, fixture, probes, internals, analysis = map(load, ('simulation.json','preflight.json',
        'fixture.json','probes.json','internals.json','analysis.json'))
    require(sim['status']=='COMPLETED' and sim['returncode']==0 and sim['model_check']['sha256_matches']==319,
            f'{corner}: invalid simulation receipt')
    require(sim['preflight_sha256']==hashes['preflight.json'] and pre['physical_pex_sha256']==PEX_SHA256
            and hashes['binding.spice']==BINDING_SHA, f'{corner}: physical identity mismatch')
    require(sim['waveform_sha256']==analysis['waveform_sha256']==hashes['waveform.dat'],
            f'{corner}: waveform integrity mismatch')
    for name in ('fixture.json','probes.json','internals.json','binding.spice'):
        require(pre['outputs'][name]==hashes[name], f'{corner}: preflight mismatch: {name}')
    def node(alias):
        return f'v(xdut.{probes[alias]})'
    raw = [node(f'_{43-b}_.A1') for b in range(8)]
    d = [node(f'_{75+b}_.D') for b in range(8)]
    capture = [node(alias) for alias in LOCAL_CLOCKS]
    wl = [node(alias) for alias in WORDLINES]
    sclk = [internals['probes']['columns'][str(b)]['voltages']['sclk'] for b in range(8)]
    names = list(dict.fromkeys(['v(CLK)',*raw,*d,*capture,*wl,*sclk]))
    times, values = [], {name:[] for name in names}
    with inputs['waveform.dat'].open() as stream:
        header = stream.readline().split()
        indices = {name:header.index(name) for name in names}
        for line in stream:
            fields = line.split()
            require(len(fields)==len(header), 'Incomplete waveform row')
            t = float(fields[0])*1e9
            require(not times or t>times[-1], 'Nonmonotonic waveform')
            times.append(t)
            for name,index in indices.items():
                value = float(fields[index])
                require(math.isfinite(value), f'Nonfinite {name}')
                values[name].append(value)
    require(len(times)==analysis['samples'], 'Sample count mismatch')
    traces = {name:Signal(times, v) for name,v in values.items()}
    events = []
    for cycle in fixture['cycles']:
        if cycle['operation']!='read':
            continue
        number, row, word = (cycle[k] for k in ('cycle','row','expected'))
        obs = analysis['cycles'][str(number)]
        require(obs['verdict']=='PASS' and obs['selection']=='PASS', f'{corner} c{number}: functional read failed')
        rise = traces['v(CLK)'].edge(cycle['rise_ns']-.1, cycle['rise_ns']+.1)
        fall = obs['selection_observation']['fall']*1e9
        wl50 = traces[wl[row]].edge(rise, fall)
        end = cycle['calibration']['weak_on_ns']-.05
        lanes = []
        for bit, lane in enumerate(obs['lanes']):
            expected = (word>>bit)&1
            require(lane['bit']==bit and lane['expected']==expected and lane['verdict']=='PASS', 'Lane mismatch')
            local = traces[capture[bit]].edge(fall, cycle['sample_ns'])
            require(abs(local-lane['capture']['mid_ns'])<1e-6, 'Capture observer mismatch')
            sense50 = traces[sclk[bit]].edge(rise, fall)
            raw_env = traces[raw[bit]].envelope(rise, local, end, expected)
            d_env = traces[d[bit]].envelope(rise, local, end, expected)
            lanes.append(dict(bit=bit, expected=expected, architecture=lane['internal']['architecture'],
                raw_probe=raw[bit], d_probe=d[bit], local_clock_probe=capture[bit], sclk_probe=sclk[bit],
                local_capture_ns=local, sclk50_ns=sense50, tWL_TO_SCLK_ns=sense50-wl50,
                tREAD_INTERNAL_ns=None if raw_env['entry_left_censored'] else raw_env['valid_from_ns']-rise,
                raw_envelope=raw_env, ff_d_envelope=d_env))
        require(len(lanes)==8, 'Incomplete lane coverage')
        latest = max(l['raw_envelope']['valid_from_ns'] for l in lanes)
        earliest_capture = min(l['local_capture_ns'] for l in lanes)
        require(latest<=earliest_capture, 'No common word-valid interval before capture')
        events.append(dict(cycle=number,row=row,word=f'0x{word:02X}',clk_rise50_ns=rise,wl50_ns=wl50,
            raw_word_valid_from_ns=latest,raw_word_valid_through_ns=earliest_capture,
            tREAD_INTERNAL_word_ns=None if latest==rise else latest-rise,lanes=lanes))
    require(len(events)==9, 'Expected nine reads')
    lanes = [l for e in events for l in e['lanes']]
    return dict(status='PROVISIONAL', conditions=pre['conditions'], inputs={k:dict(path=str(inputs[k].relative_to(ROOT)),sha256=v) for k,v in hashes.items()},
        summary=dict(lanes=len(lanes),tREAD_INTERNAL_word=summarize([e['tREAD_INTERNAL_word_ns'] for e in events if e['tREAD_INTERNAL_word_ns'] is not None]),
            tREAD_INTERNAL_lane=summarize([l['tREAD_INTERNAL_ns'] for l in lanes if l['tREAD_INTERNAL_ns'] is not None]),
            tWL_TO_SCLK=summarize([l['tWL_TO_SCLK_ns'] for l in lanes]),
            raw_setup_envelope=summarize([l['raw_envelope']['setup_envelope_ns'] for l in lanes]),
            raw_hold_envelope=summarize([l['raw_envelope']['hold_envelope_ns'] for l in lanes]),
            ff_d_setup_envelope=summarize([l['ff_d_envelope']['setup_envelope_ns'] for l in lanes]),
            ff_d_hold_envelope=summarize([l['ff_d_envelope']['hold_envelope_ns'] for l in lanes]),
            ff_d_hold_right_censored=sum(l['ff_d_envelope']['exit_right_censored'] for l in lanes)), events=events)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    report=dict(schema='phase3-v6-internal-timing-pilot-v1',qualification='NOT_CHARACTERIZED',
        status='PROVISIONAL',pex_sha256=PEX_SHA256,script_sha256=sha256(Path(__file__)),
        method='Public CLK and selected WL/local sense clocks use 50% rising crossings. DOUT_RAW observer uses mapped wrapper A1 pin, not internal StrongARM core. Final 20/80 valid interval around local capture, observed through 50 ps before weak probe. Censored endpoints are observation bounds; capture envelopes are not setup/hold constraints.',
        corners={c:corner_report(c) for c in CORNERS})
    with args.output.open('x') as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write('\n')
    for c,r in report['corners'].items():
        print(c,json.dumps(r['summary']))


if __name__=='__main__':
    main()

"""Supplementary READ_Q timing review of the archived 8×8 P1 pilots."""
import argparse
from pathlib import Path

import numpy as np

from generate import save, sha
from pilot import load, verify, vectors

HIGH = 1.44
LOW = .36


def edges(t, v, threshold, begin, end, rising=True):
    y = (v - threshold) * (1 if rising else -1)
    ids = np.flatnonzero((y[:-1] < 0) & (y[1:] >= 0))
    for i in ids:
        crossing = t[i] - y[i] * (t[i + 1] - t[i]) / (y[i + 1] - y[i])
        if begin <= crossing <= end:
            yield (float(t[i]), float(crossing), float(t[i + 1]))


def review_cycle(t, wave, probes, case, previous_read):
    v = lambda key: wave[f'v({probes[key].lower()})']
    clk, q = v('clock'), v('read_q')
    rise = case['public_clk50_ns']
    falls = list(edges(t, clk, .9, rise + 9, rise + 11, False))
    captures = case['capture_clk50_ns']
    if len(falls) != 1 or len(captures) != 1:
        return {'pass': False, 'reason': 'Borda pública ou captura interna ambígua.'}
    fall = falls[0][1]
    cap = captures[0]
    end = fall + 8  # ends before the next public capture and covers phase deassertion
    phases = {}
    for key in ('pclk', 'sclk'):
        if np.interp(rise, t, v(key)) > LOW:
            return {'pass': False, 'reason': f'Fase {key} já ativa na borda pública.'}
        starts = list(edges(t, v(key), LOW, rise, fall))
        stops = list(edges(t, v(key), LOW, rise, end, False))
        if len(starts) != 1 or len(stops) != 1 or starts[0][1] >= stops[0][1]:
            return {'pass': False, 'reason': f'Fase {key} ausente, ambígua ou não liberada.'}
        phases[key] = {'rise20_ns': starts[0][1], 'fall20_ns': stops[0][1],
                       'before_rise20_sample_ns': starts[0][0],
                       'after_fall20_sample_ns': stops[0][2]}
    first = min(p['before_rise20_sample_ns'] for p in phases.values())
    until = max(fall + 2, *(p['after_fall20_sample_ns'] for p in phases.values()))
    at_cap = float(np.interp(cap, t, q))
    q_edges = list(edges(t, q, HIGH, cap, first))
    carried = previous_read and at_cap >= HIGH
    needs_fresh_edge = not previous_read
    if carried:
        ready, ready_sample = cap, float(t[np.searchsorted(t, cap)])
    elif needs_fresh_edge and at_cap <= LOW and len(q_edges) == 1:
        _, ready, ready_sample = q_edges[0]
    else:
        return {'pass': False, 'reason': 'READ_Q sem transição causal única ou sem retenção válida.',
                'q_at_capture_v': at_cap, 'q80_crossings': q_edges}
    native = q[(t >= ready_sample) & (t <= until)]
    q_min = min(float(np.interp(until, t, q)), float(native.min())) if native.size else None
    margins = {key: p['before_rise20_sample_ns'] - ready_sample for key, p in phases.items()}
    ok = (cap < first and min(margins.values()) > 0 and q_min is not None and q_min >= HIGH
          and case['checks']['read_select_at_capture'] and case['checks']['read_sequence'])
    return {'pass': bool(ok), 'retained_from_previous_read': carried,
            'read_q_at_ff_clk50_v': at_cap, 'ff_clk50_ns': cap,
            'q80_ns': None if carried else ready, 'ff_clk50_to_q80_ns': None if carried else ready - cap,
            'first_valid_sample_ns': ready_sample, 'stable_through_ns': until,
            'read_q_min_v': q_min, 'read_q_at_public_clk_plus_1ns_v': float(np.interp(rise + 1, t, q)),
            'margins_native_ns': margins, 'phases': phases,
            'min_signed_bl_differential_v_at_sclk50': min(
                (2 * b['expected'] - 1) * b['bl_minus_blb_at_sclk50_v'] for b in case['lanes'])
                if all(b['bl_minus_blb_at_sclk50_v'] is not None for b in case['lanes']) else None}


def review(path, corner, clips=None):
    run = path / corner
    receipt = load(run / 'receipt.json')
    verify(run, receipt['files'])
    verify(path, load(path / 'manifest.json')['files'])
    raw = load(run / 'result.json')
    sim = load(run / 'simulation.json')
    if receipt['deck_sha256'] != sha(path / f'{corner}.spice') or receipt['status'] != raw['status']:
        raise ValueError(f'{corner}: recibo incompatível com o deck ou resultado.')
    m = load(path / 'probes.json')
    with (run / 'waveform.dat').open() as f:
        header = f.readline().lower().split()
        data = np.loadtxt(f, ndmin=2)
    if header != ['time', *vectors(m)] or data.shape != (raw['samples'], len(header)):
        raise ValueError(f'{corner}: formato da onda divergente.')
    t = data[:, 0] * 1e9
    if not np.isfinite(data).all() or np.any(np.diff(t) <= 0) or t[-1] < 169.995 or sim['returncode']:
        raise ValueError(f'{corner}: transiente inválido ou incompleto.')
    wave = dict(zip(header, data.T, strict=True))
    cycles = []
    previous_read = False
    for c in raw['cases']:
        is_read = c['operation'] == 'read'
        check = review_cycle(t, wave, m, c, previous_read) if is_read else None
        retained = {k: v for k, v in c['checks'].items() if not (is_read and k == 'read_q')}
        lane_ok = all(v for b in c['lanes'] for k, v in b.items() if k.endswith('_ok'))
        d_margins = [b['d50_to_clk50_ps'] for b in c['lanes'] if b.get('d50_to_clk50_ps') is not None]
        cycles.append(dict(clock_ns=c['clock_ns'], operation=c['operation'], row=c['row'], word=c['word'],
                           original_status=c['status'], original_read_q_checkpoint=c['checks']['read_q'],
                           preserved_checks=retained, lanes_ok=lane_ok, min_observed_write_d50_to_clk50_ps=min(d_margins, default=None),
                           read_q_sequence=check,
                           complementary_pass=all(retained.values()) and lane_ok and (not is_read or check['pass'])))
        if is_read and clips is not None:
            keys = ('clock', 'read_capture_clk', 'read_select', 'read_q', 'pclk', 'sclk')
            names = [f'v({m[k].lower()})' for k in keys]
            mask = (t >= c['clock_ns'] - .1) & (t <= c['clock_ns'] + 18.1)
            np.savetxt(clips / f'{corner}_{c["clock_ns"]}ns.csv',
                       np.column_stack([t[mask], *(wave[name][mask] for name in names)]),
                       fmt='%.15g', delimiter=',', header=','.join(('time_ns', *keys)), comments='')
        previous_read = is_read
    return {'corner': corner, 'wall_s': sim['wall_s'], 'samples': raw['samples'], 'last_ns': raw['last_ns'],
            'raw_status': raw['status'], 'receipt_sha256': sha(run / 'receipt.json'),
            'waveform_sha256': receipt['files']['waveform.dat'],
            'supplementary_verdict': 'PASS_CAUSAL_PILOT' if all(c['complementary_pass'] for c in cycles)
            else 'FAIL_CAUSAL_PILOT', 'cycles': cycles}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tt_ss', type=Path)
    p.add_argument('ff', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--clips', type=Path)
    args = p.parse_args()
    if args.clips:
        args.clips.mkdir(parents=True, exist_ok=False)
    summaries = [review(args.tt_ss, c, args.clips) for c in ('TT', 'SS')]
    summaries.append(review(args.ff, 'FF', args.clips))
    save(args.output, {'scope': 'P1 schematic lumped loads only; preserved raw verdicts',
                       'script_sha256': sha(Path(__file__)), 'corners': summaries})

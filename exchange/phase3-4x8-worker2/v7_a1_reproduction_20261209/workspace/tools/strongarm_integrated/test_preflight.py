"""Offline checks using the historical wave and the three sealed decks."""
from collections import Counter
import json
import os
from pathlib import Path
import sys

import numpy as np

from integrated_analyzer import observers
from prepare_integrated import CORNERS, HIST, OUT, ROOT, load, sha, shifted_idle, verify


def main(archive_root):
    verify(OUT)
    reference = OUT/'reference'
    observer = observers(reference)
    assert observer.active_read.__globals__['BITS'] == tuple(range(8))
    old = load(reference/'fixture.json')
    revised = load(OUT/'TT/fixture.json')
    assert revised == old | {'cycles': [c | {'control_start_ns': 247.5} if c['cycle']==12 else c
                                        for c in old['cycles']]}
    original = reference/'bench.spice'
    shifted = shifted_idle(original.read_text(), old)
    from integrated_deck import electrical_lines
    for corner in CORNERS:
        deck = (OUT/corner/'bench.spice').read_text()
        assert electrical_lines(deck.replace(f'sky130.lib.spice" {corner.lower()}', 'sky130.lib.spice" ss')) == electrical_lines(shifted)
        assert sha(OUT/corner/'fixture.json') == sha(observer.HISTORICAL/'fixture.json')
    print('TT/SS/FF: exact electrical diff (corner and c12 request), pattern and binding seals verified')

    trace_run = archive_root/HIST
    sim = load(trace_run/'simulation.json')
    validated = load(trace_run/'validation.json')
    assert sha(trace_run/'waveform.dat') == sim['waveform_sha256'] == validated['source_waveform_sha256']
    from review_phase3_bus_ss import EXTRA, waveform
    trace = waveform(trace_run, sim, EXTRA)
    trace_fixture = load(trace_run/'fixture.json')['cycles']
    raw = observer.legacy_analysis(trace.rows, trace.cols, trace_fixture)
    for key, expected in raw.items():
        assert json.loads(json.dumps(expected)) == validated[key], key
    revised_ownership = observer.review_cycles(trace, trace_fixture, raw)
    assert Counter(c['verdict'] for c in revised_ownership) == {'PASS':18}
    assert Counter(c['ownership_status'] for c in raw['cycles']) == {'PASS':15, 'INCONCLUSIVO':3}
    assert sum(c['status']=='FAIL' for c in raw['historical_window']) == 7
    print('Historical SS replay: raw verdict and 7 window FAILs preserved, revised ownership 18/18')

    times = np.linspace(0,12,1201)
    high = np.full_like(times,1.8)
    clk = np.clip((times-10)*18,0,1.8)
    signals = dict(clock=clk, sense=high, d=high, q=high, data=np.where(times<11.06,0,1.8))
    assert observer.read_lane(times,signals,1,0,11.5)['verdict']=='PASS'
    assert observer.read_lane(times,signals|{'q':np.zeros_like(times)},1,0,11.5)['first_divergence']=='q'
    assert observer.read_lane(times,signals|{'data':np.full_like(times,.9)},1,0,11.5)['verdict']=='INCONCLUSIVO'
    os.chdir(ROOT)
    from integrated_runner import phase
    assert phase(b'',250.)=='TRANSIENT' and phase(b'',369.999)=='EXPORT_OR_COMPLETION'
    print('Read-lane and 370 ns progress-stage checks passed. No new transients.')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())

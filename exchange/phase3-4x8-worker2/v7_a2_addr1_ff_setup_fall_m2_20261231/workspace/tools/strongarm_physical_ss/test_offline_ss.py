"""Check the new diagnostics and replay the archived uniform SS decision."""
import argparse
from pathlib import Path

import numpy as np

from analyze_ss import existing_observers, intervals, rail_analysis
from analyze_variant import qualification, summary
from build_variant import load, sha

def run_tests(source, virtual, physical):
    assert intervals(np.array([0.,1.,2.]),np.array([0.,2.,0.]),1.) == [[.5,1.5]]
    assert intervals(np.array([0.,1.]),np.array([2.,2.]),1.) == [[0.,1.]]
    assert intervals(np.array([0.,1.]),np.array([0.,0.]),1.) == []
    print('PASS: interpolated excursion time')
    frozen_simulation = load(virtual/'simulation.json')
    assert sha(virtual/'currents.dat') == frozen_simulation['currents_sha256']
    replay = qualification(source,virtual)
    expected = load(virtual/'qualification.json')
    measured = summary(replay)
    for key in ('verdict','writes','retained_pairs','lane_evidence_counts','joint_margin_ns','reads'):
        assert measured[key] == expected[key], key
    print('PASS: historical virtual SS archived C250 outputs reproduced with adapted observer')
    observer,_ = existing_observers(source)
    times,signals = observer.verify_waveform(virtual)
    mapping = load(virtual/'map.json')
    signals = observer.analysis_signals(signals,mapping)
    rails = rail_analysis(observer,times,signals,{str(c):r for c,r in replay['reads'].items()},mapping)
    for cycle, windows in rails['cycles'].items():
        assert len(windows['clock_active']['lanes']) == 8, cycle
        lo,hi = windows['clock_active']['interval_ns']
        assert hi > lo and lo >= 170 and hi <= 250, (cycle,lo,hi)
        for rail in windows['clock_active']['lanes'].values():
            assert rail['vdd_drop']['total_ps'] <= (hi-lo)*1000
    print('PASS: eight local rail pairs measured on all four archived SS cycles')
    identity = load(physical/'topology.json')
    assert identity['clock']['legacy_name'] != identity['clock']['physical_name']
    assert identity['clock']['coordinates_5nm'] == [86408,32904]
    print('PASS: physical SCLK observation corresponds to the historical location')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('reference_phase3','virtual','run'):
        parser.add_argument(name,type=Path)
    a=parser.parse_args()
    run_tests(a.reference_phase3,a.virtual,a.run)

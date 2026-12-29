"""Run the frozen integrated observers against the audited macro_r05 binding."""
import argparse
import os
from pathlib import Path
import sys

from prepare_integrated import CAPTURE, CLOSURE, OUT, load, save, sha


def observers(reference):
    os.chdir(reference)
    sys.path[:0] = [str(reference/path) for path in (CLOSURE, Path('tools'), CAPTURE)]
    import integrated_review
    import analyze_triple
    # The historical observer selects StrongARM-specific probes by column.
    analyze_triple.BITS = tuple(range(8))
    return integrated_review


def analyze(run):
    run = run.resolve()
    reference = run.parent/'reference'
    observer = observers(reference)
    # Give the archived observer the sealed input for this explicit fixture revision.
    observer.HISTORICAL = reference/'build/phase3/integrated_ss_20261119_preflight'
    assert sha(observer.HISTORICAL/'fixture.json') == sha(run/'fixture.json')
    sim = load(run/'simulation.json')
    if sim['status'] == 'COMPLETED':
        assert sha(run/'currents.dat') == sim['currents_sha256']
    status = observer.analyze(run)
    result = load(run/'analysis.json')
    summary = dict(verdict=status, electrical_qualification='NOT_CHARACTERIZED')
    if 'cycles' in result:
        cycles = result['cycles'].values()
        reads = [c for c in cycles if c['operation'] == 'read']
        writes = [c for c in cycles if c['operation'] == 'write']
        lanes = [lane for c in reads for lane in c['lanes']]
        storage = [lane for c in writes for lane in c['write']['storage'].values()]
        assert (len(reads), len(writes), len(lanes), len(storage), len(cycles)) == (9, 6, 72, 48, 18)
        historical = load(run/'historical_observer.json')
        summary.update(historical_raw=historical['functional_status'],
            read_words_pass=sum(c['verdict']=='PASS' for c in reads),
            write_readback_pass=sum(c['verdict']=='PASS' for c in writes),
            retention_pass=sum(lane['verdict']=='PASS' for lane in storage),
            read_paths_pass=sum(lane['verdict']=='PASS' and lane.get('hold_until_next_capture')=='PASS' for lane in lanes),
            recovery_pass=sum(lane['recovery_verdict']=='PASS' for lane in lanes),
            ownership_pass=sum(c['ownership']=='PASS' for c in cycles))
    save(run/'qualification.json', summary)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('corner', choices=('TT','SS','FF'))
    print(analyze(OUT/parser.parse_args().corner))

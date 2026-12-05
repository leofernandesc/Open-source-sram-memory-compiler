#!/usr/bin/env python3
"""Audit new load-sweep waveforms with independently derived inputs and native edges."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from phase3_p5_load_sweep import expected, LOADS, CORNERS, sha, require
from phase3_p5_read_arcs import edge_times, read_windows
from phase3_power_integrated_pilot import analyze as measure_power

REPO = Path(__file__).resolve().parents[1]
ARCHIVE = REPO.parent/'phase3_evidence_20261124'
SOURCE = REPO/'build/phase3/integrated_v6_idle_247p5'
WRAPPER = REPO/'tools/run_phase3_integrated_review_compat.py'


def validate_candidate(run: Path) -> tuple[dict, Path]:
    pre = json.loads((run/'preflight.json').read_text())
    corner = pre['corner'].upper()
    load = pre['conditions']['load_ff_per_bit']
    require(corner in CORNERS and load in LOADS, 'Invalid exploratory load/corner')
    source = SOURCE/corner
    reference, deck = expected(source, corner, load)
    require((run/'bench.spice').read_text() == deck, 'Deck is not the verified load transformation')
    reference['outputs'] = {**reference['outputs'], 'bench.spice': sha(run/'bench.spice')}
    require(reference == pre, 'Preflight differs from the derived reference')
    require(all(sha(run/name) == digest for name, digest in reference['outputs'].items()),
            'Input artifact changed')
    return reference, source


def read_timing(run: Path, analysis: dict) -> list:
    fixture = json.loads((run/'fixture.json').read_text())
    reads = [cycle for cycle in fixture['cycles'] if cycle['operation'] == 'read']
    windows = read_windows(run/'waveform.dat', reads)
    events = []
    for cycle in reads:
        number = cycle['cycle']
        observed = analysis['cycles'][str(number)]
        event = dict(cycle=number, row=cycle['row'], expected=cycle['expected'],
                     functional=observed['verdict'], ownership=observed['ownership'], lanes=[])
        events.append(event)
        if observed['verdict'] != 'PASS' or observed['ownership'] != 'PASS':
            event.update(status='INCONCLUSIVE', reason='Functional or ownership observation not PASS')
            continue
        try:
            fall = windows[number,'fall']
            require(fall and all(max(row[2:6]) <= .36 and row[6] >= 1.44 for row in fall),
                    'Host or control state outside read')
            clocks = {}
            for edge in ('rise','fall'):
                crossings, brackets = edge_times([(r[0],r[1]) for r in windows[number,edge]], edge=='rise')
                clocks[edge] = dict(clk50_ns=crossings[1], slew_ps=1000*(crossings[2]-crossings[0]),
                                    brackets_ns=brackets)
            event['clocks'] = clocks
            require(len(observed['lanes']) == 8, 'Missing lanes')
            valid = []
            for bit, lane in enumerate(observed['lanes']):
                wanted = (cycle['expected'] >> bit) & 1
                require(lane['bit'] == bit and lane['expected'] == wanted and lane['verdict'] == 'PASS',
                        'Lane observation differs from fixture')
                valid_ns = lane['verified_from_ns']['data']
                valid.append(valid_ns)
                trace = [(r[0],r[7+bit]) for r in fall]
                item = dict(bit=bit, expected=wanted, valid_ns=valid_ns, tclk_to_data_ps=None, data_slew_ps=None)
                if all(v >= 1.44 if wanted else v <= .36 for _,v in trace):
                    item.update(status='NOT_CHARACTERIZED', reason='STABLE_DATA')
                else:
                    try:
                        (start,middle,end), brackets = edge_times(trace,bool(wanted))
                        require(clocks['fall']['clk50_ns'] < start and end <= valid_ns+1e-9,
                                'Edge outside verified read interval')
                        item.update(status='PROVISIONAL', threshold_times_ns=[start,middle,end],
                                    brackets_ns=brackets, tclk_to_data_ps=1000*(middle-clocks['fall']['clk50_ns']),
                                    data_slew_ps=1000*(end-start))
                    except ValueError as exc:
                        item.update(status='NOT_CHARACTERIZED', reason=str(exc))
                event['lanes'].append(item)
            word_valid = max(valid)
            require(clocks['fall']['clk50_ns'] <= word_valid <= cycle['sample_ns'], 'Invalid word timing')
            event.update(status='PROVISIONAL', word_valid_ns=word_valid,
                         taccess_ns=word_valid-clocks['rise']['clk50_ns'])
        except (ValueError, KeyError, IndexError) as exc:
            event.update(status='INCONCLUSIVE', reason=str(exc), lanes=[])
    return events


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run, out = args.run.resolve(strict=True), args.output.resolve()
    require(not out.exists() and not out.is_relative_to(run) and not run.is_relative_to(out),
            'Output must be new and separate from the run')
    pre, nominal = validate_candidate(run)
    power = measure_power(run)  # Validates complete waveform, current and receipt hashes.
    out.mkdir(parents=True, exist_ok=False)
    # The historical wrapper requires an exact fixture/preflight reference.
    # Construct it independently from the verified nominal source plus the
    # isolated load change, rather than treating the run as its own reference.
    reference = out/'derived_reference'
    reference.mkdir()
    (reference/'preflight.json').write_text(json.dumps(pre,indent=2)+'\n')
    shutil.copyfile(nominal/'fixture.json',reference/'fixture.json')
    observed = out/'observed'
    with (out/'observer.log').open('x') as log:
        subprocess.run([sys.executable,str(WRAPPER),str(run),'--archive-root',str(ARCHIVE),
                        '--topology','v6','--output-run',str(observed),'--fixture-reference',str(reference)],
                       check=True,stdout=log,stderr=subprocess.STDOUT)
    analysis = json.loads((observed/'analysis.json').read_text())
    classification = json.loads((observed/'topology_classification.json').read_text())
    require(classification['p1_replay_gate']=='PASS' and analysis['waveform_sha256']==power['waveform_sha256'],
            'Observer receipt integrity failed')
    timing = read_timing(run,analysis)
    result = dict(qualification='PROVISIONAL', electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                  conditions=pre['conditions'], preflight_sha256=sha(run/'preflight.json'),
                  observer_wrapper_sha256=sha(WRAPPER), archive_manifest_sha256=sha(ARCHIVE/'manifest.json'),
                  analysis_sha256=sha(observed/'analysis.json'), classification_sha256=sha(observed/'topology_classification.json'),
                  analyzer_sha256=sha(Path(__file__)), integrated_verdict=analysis['verdict'],
                  functional_cycles={k:dict(verdict=v['verdict'],ownership=v['ownership']) for k,v in analysis['cycles'].items()},
                  timing=timing,power=power)
    with (out/'metrics.json').open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print(f'{pre["corner"]} {pre["conditions"]["load_ff_per_bit"]} fF {analysis["verdict"]}: {out/"metrics.json"}')


if __name__ == '__main__':
    main()

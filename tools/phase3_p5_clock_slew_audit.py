#!/usr/bin/env python3
"""Replay and measure the clock-only slew sweep with native clock crossings."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from phase3_p5_clock_slew_sweep import expected, CORNERS, SLEWS, require, sha
from phase3_p5_load_sweep_audit import SOURCE, ARCHIVE, WRAPPER, read_timing, measure_power
from phase3_p5_read_arcs import edge_times


def validate_candidate(run: Path) -> tuple[dict,Path]:
    pre = json.loads((run/'preflight.json').read_text())
    corner = pre['corner'].upper()
    slew = pre['conditions']['clock_slew_full_ps']
    require(corner in CORNERS and slew in SLEWS,'Invalid clock-slew case')
    nominal = SOURCE/corner
    reference,deck = expected(nominal,corner,slew)
    require((run/'bench.spice').read_text()==deck,'Unexpected clock-only deck')
    reference['outputs']={**reference['outputs'],'bench.spice':sha(run/'bench.spice')}
    require(pre==reference,'Unexpected preflight identity')
    require(all(sha(run/name)==digest for name,digest in reference['outputs'].items()),'Changed input')
    return pre,nominal


def measure_clock(path: Path, slew_ps: int) -> list:
    traces = [[] for _ in range(36)]
    with path.open() as stream:
        header = stream.readline().split()
        require(header.count('time')==1 and header.count('v(CLK)')==1,'Missing unique clock/time probes')
        ti,vi = header.index('time'),header.index('v(CLK)')
        require(ti==0,'Expected time as first column')
        for line in stream:
            fields = line.split(None,max(ti,vi)+1)
            t = float(fields[ti])*1e9
            index = round(t/10)
            if 1<=index<=36 and abs(t-10*index-.025)<=.125:
                traces[index-1].append((t,float(fields[vi])))
    events = []
    for index,trace in enumerate(traces,1):
        times,brackets=edge_times(trace,index%2==1)
        measured=1000*(times[2]-times[0])
        require(abs(times[1]-(10*index+.025))*1000<=.1 and abs(measured-.6*slew_ps)<=.1,
                f'Clock crossing differs from specified ramp at edge {index}')
        events.append(dict(index=index,direction='rise' if index%2 else 'fall',
                           clk50_ns=times[1],slew_20_80_ps=measured,native_brackets_ns=brackets))
    return events


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run,out=args.run.resolve(strict=True),args.output.resolve()
    require(not out.exists() and not out.is_relative_to(run) and not run.is_relative_to(out),'Output must be new and separate')
    pre,nominal=validate_candidate(run)
    power=measure_power(run)
    clocks=measure_clock(run/'waveform.dat',pre['conditions']['clock_slew_full_ps'])
    out.mkdir(parents=True,exist_ok=False)
    reference=out/'derived_reference'
    reference.mkdir()
    (reference/'preflight.json').write_text(json.dumps(pre,indent=2)+'\n')
    shutil.copyfile(nominal/'fixture.json',reference/'fixture.json')
    observed=out/'observed'
    with (out/'observer.log').open('x') as log:
        subprocess.run([sys.executable,str(WRAPPER),str(run),'--archive-root',str(ARCHIVE),
                        '--topology','v6','--output-run',str(observed),'--fixture-reference',str(reference)],
                       check=True,stdout=log,stderr=subprocess.STDOUT)
    analysis=json.loads((observed/'analysis.json').read_text())
    classification=json.loads((observed/'topology_classification.json').read_text())
    require(classification['p1_replay_gate']=='PASS' and analysis['waveform_sha256']==power['waveform_sha256'],
            'Observer receipt integrity failed')
    timing=read_timing(run,analysis)
    result=dict(qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',signoff_achieved=False,
                conditions=pre['conditions'],preflight_sha256=sha(run/'preflight.json'),
                observer_wrapper_sha256=sha(WRAPPER),archive_manifest_sha256=sha(ARCHIVE/'manifest.json'),
                analysis_sha256=sha(observed/'analysis.json'),classification_sha256=sha(observed/'topology_classification.json'),
                analyzer_sha256=sha(Path(__file__)),shared_timing_analyzer_sha256=sha(Path(__file__).with_name('phase3_p5_load_sweep_audit.py')),
                integrated_verdict=analysis['verdict'],functional_cycles={k:dict(verdict=v['verdict'],ownership=v['ownership']) for k,v in analysis['cycles'].items()},
                clocks=clocks,timing=timing,power=power)
    with (out/'metrics.json').open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print(f'{pre["corner"]} {pre["conditions"]["clock_slew_full_ps"]} ps {analysis["verdict"]}: {out/"metrics.json"}')


if __name__=='__main__':
    main()

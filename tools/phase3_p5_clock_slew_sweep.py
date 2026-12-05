#!/usr/bin/env python3
"""Prepare physical v6 clock-slew controls with identical CLK50 times."""
from __future__ import annotations

import argparse
from decimal import Decimal
import json
from pathlib import Path
import shutil

from phase3_p5_load_sweep import CORNERS, require, sha
from phase3_replay_v6_integrated import INPUT, validate as validate_source
from phase3_replay_integrated_idle import check_models, execute

SLEWS = (25, 100)  # Full rail-to-rail ramp, 15/60 ps at 20–80%.
ROOT = Path('/work/build/phase3/p5_clock_slew_sweep_20261205')


def clock_line(slew_ps: int) -> str:
    require(slew_ps in (*SLEWS, 50), 'Unsupported clock slew')
    half = Decimal(slew_ps)/2000
    points = [('0n', '0')]
    for index in range(1, 37):
        center = Decimal(10*index)+Decimal('.025')
        before, after = ('0', '1.8') if index % 2 else ('1.8', '0')
        points.extend([(f'{center-half:g}n', before), (f'{center+half:g}n', after)])
    return 'V_CLK CLK 0 PWL('+' '.join(f'{t} {v}' for t,v in points)+')\n'


def transform_deck(text: str, slew_ps: int) -> str:
    require(slew_ps in SLEWS, 'Unsupported exploratory clock slew')
    lines = text.splitlines(keepends=True)
    indexes = [i for i,line in enumerate(lines) if line.startswith('V_CLK ')]
    require(len(indexes) == 1, 'Expected a unique public clock source')
    index = indexes[0]
    # The frozen source spells integral ns without trailing decimal zeros.
    nominal = clock_line(50).replace('.000n','n').replace('.050n','.05n')
    require(lines[index] == nominal, 'Unexpected nominal clock waveform')
    lines[index] = clock_line(slew_ps)
    return ''.join(lines)


def expected(source: Path, corner: str, slew_ps: int) -> tuple[dict,str]:
    nominal = validate_source(source,corner)
    require(nominal['conditions']['slew_ps'] == 50 and nominal['conditions']['load_ff_per_bit'] == 10,
            'Unexpected nominal conditions')
    deck = transform_deck((source/'bench.spice').read_text(),slew_ps)
    # Preserve the existing slew field as the nominal non-clock input ramp.
    conditions = {**nominal['conditions'], 'clock_slew_full_ps': slew_ps,
                  'clock_slew_20_80_ps': .6*slew_ps, 'clock50_offset_ps': 25}
    pre = {**nominal, 'conditions':conditions, 'source_preflight_sha256':sha(source/'preflight.json'),
           'clock_slew_runner_sha256':sha(Path(__file__)), 'scope':'ISOLATED_EXPLORATORY_CLOCK_SLEW',
           'qualification':'PROVISIONAL','electrical_qualification':'NOT_CHARACTERIZED','signoff_achieved':False}
    return pre,deck


def validate(folder: Path, corner: str) -> dict:
    pre = json.loads((folder/'preflight.json').read_text())
    reference, deck = expected(INPUT/corner,corner,pre['conditions']['clock_slew_full_ps'])
    require((folder/'bench.spice').read_text() == deck, 'Deck differs from clock-only transformation')
    reference['outputs'] = {**reference['outputs'],'bench.spice':sha(folder/'bench.spice')}
    require(pre == reference, 'Unexpected preflight identity')
    require(all(sha(folder/name)==digest for name,digest in reference['outputs'].items()),'Changed input')
    return pre


def prepare(corner: str, slew_ps: int, folder: Path) -> dict:
    source = INPUT/corner
    pre,deck = expected(source,corner,slew_ps)
    models = check_models(source)
    folder.mkdir(parents=True,exist_ok=False)
    for name in pre['outputs']:
        if name != 'bench.spice':
            shutil.copyfile(source/name,folder/name)
    (folder/'bench.spice').write_text(deck)
    pre['outputs'] = {**pre['outputs'],'bench.spice':sha(folder/'bench.spice')}
    with (folder/'preflight.json').open('x') as stream:
        json.dump(pre,stream,indent=2)
        stream.write('\n')
    validate(folder,corner)
    require(check_models(folder)==models,'Model closure changed')
    return pre


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','check','run'))
    parser.add_argument('corner',choices=(*CORNERS,'all'))
    parser.add_argument('--slew-ps',type=int,choices=SLEWS)
    parser.add_argument('--timeout',type=int,default=14400)
    args = parser.parse_args()
    require(args.timeout>0,'Invalid timeout')
    for corner in CORNERS if args.corner=='all' else (args.corner,):
        for slew in SLEWS if args.slew_ps is None else (args.slew_ps,):
            folder=ROOT/corner/f'{slew}ps'
            if args.action=='prepare':
                prepare(corner,slew,folder)
            else:
                validate(folder,corner)
                check_models(folder)
            print(f'{args.action.upper()} {corner} {slew} ps: {sha(folder/"preflight.json")}',flush=True)
            if args.action=='run':
                require(not any((folder/name).exists() for name in ('attempt.json','ngspice.log','waveform.dat','currents.dat','simulation.json')),'Existing attempt')
                receipt=execute(folder,corner,args.timeout,validator=validate)
                require(receipt['status']=='COMPLETED','Simulation incomplete')


if __name__=='__main__':
    main()

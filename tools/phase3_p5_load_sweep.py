#!/usr/bin/env python3
"""Prepare isolated 4x8 physical v6 load-sweep replays, preserving nominal inputs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil

from phase3_replay_v6_integrated import INPUT, validate as validate_source
from phase3_replay_integrated_idle import check_models, execute, sha
from phase3_p5_control_pilot import require

CORNERS = ('TT', 'SS', 'FF')
LOADS = (5, 20)
ROOT = Path('/work/build/phase3/p5_load_sweep_20261205')


def transform_deck(text: str, load_ff: int) -> str:
    require(load_ff in LOADS, 'Unsupported exploratory load')
    seen = set()
    result = []
    for line in text.splitlines(keepends=True):
        if re.match(r'^C_PHASE3_LOAD', line, re.I):
            match = re.fullmatch(r'C_PHASE3_LOAD([0-7]) DATA([0-7]) 0 10f\n', line)
            require(match is not None and match[1] == match[2], 'Unexpected nominal load element')
            bit = int(match[1])
            require(bit not in seen, 'Duplicate nominal load element')
            seen.add(bit)
            line = f'C_PHASE3_LOAD{bit} DATA{bit} 0 {load_ff}f\n'
        result.append(line)
    require(seen == set(range(8)), 'Incomplete nominal load elements')
    return ''.join(result)


def expected(source: Path, corner: str, load_ff: int) -> tuple[dict, str]:
    nominal = validate_source(source, corner)
    require(nominal['conditions']['load_ff_per_bit'] == 10, 'Unexpected nominal load')
    deck = transform_deck((source/'bench.spice').read_text(), load_ff)
    pre = {**nominal, 'conditions': {**nominal['conditions'], 'load_ff_per_bit': load_ff},
           'source_preflight_sha256': sha(source/'preflight.json'),
           'load_sweep_runner_sha256': sha(Path(__file__)),
           'qualification': 'PROVISIONAL', 'electrical_qualification': 'NOT_CHARACTERIZED',
           'signoff_achieved': False, 'scope': 'ISOLATED_EXPLORATORY_LOAD_SWEEP'}
    return pre, deck


def validate(folder: Path, corner: str) -> dict:
    pre = json.loads((folder/'preflight.json').read_text())
    load_ff = pre['conditions']['load_ff_per_bit']
    source = INPUT/corner
    reference, deck = expected(source, corner, load_ff)
    require((folder/'bench.spice').read_text() == deck, 'Deck differs from the isolated load transformation')
    for name, digest in reference['outputs'].items():
        if name != 'bench.spice':
            require(sha(folder/name) == digest, f'Changed source input: {name}')
    reference['outputs'] = {**reference['outputs'], 'bench.spice': sha(folder/'bench.spice')}
    require(pre == reference, 'Preflight identity or conditions changed')
    return pre


def prepare(corner: str, load_ff: int, folder: Path) -> dict:
    source = INPUT/corner
    pre, deck = expected(source, corner, load_ff)
    models = check_models(source)
    folder.mkdir(parents=True, exist_ok=False)
    for name in pre['outputs']:
        if name != 'bench.spice':
            shutil.copyfile(source/name, folder/name)
    (folder/'bench.spice').write_text(deck)
    pre['outputs'] = {**pre['outputs'], 'bench.spice': sha(folder/'bench.spice')}
    with (folder/'preflight.json').open('x') as stream:
        json.dump(pre, stream, indent=2)
        stream.write('\n')
    validate(folder, corner)
    require(check_models(folder) == models, 'Model closure mismatch')
    return pre


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'check', 'run'))
    parser.add_argument('corner', choices=(*CORNERS, 'all'))
    parser.add_argument('--load-ff', type=int, choices=LOADS)
    parser.add_argument('--timeout', type=int, default=14400)
    args = parser.parse_args()
    require(args.timeout > 0, 'Invalid timeout')
    for corner in CORNERS if args.corner == 'all' else (args.corner,):
        for load in LOADS if args.load_ff is None else (args.load_ff,):
            folder = ROOT/corner/f'{load}ff'
            if args.action == 'prepare':
                prepare(corner, load, folder)
            else:
                validate(folder, corner)
                check_models(folder)
            print(f'{args.action.upper()} {corner} {load} fF: {sha(folder/"preflight.json")}', flush=True)
            if args.action == 'run':
                require(not any((folder/name).exists() for name in ('attempt.json','ngspice.log','waveform.dat','currents.dat','simulation.json')), 'Existing attempt')
                receipt = execute(folder, corner, args.timeout, validator=validate)
                require(receipt['status'] == 'COMPLETED', 'Simulation incomplete')


if __name__ == '__main__':
    main()

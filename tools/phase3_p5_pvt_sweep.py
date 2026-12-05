#!/usr/bin/env python3
"""Prepare exploratory 4x8 PVT/clock-slew/load decks from the sealed physical v6 source."""
from __future__ import annotations

import argparse
from decimal import Decimal
import json
from pathlib import Path
import re
import shutil

from phase3_p5_load_sweep import CORNERS, require, sha, transform_deck as change_load
from phase3_p5_clock_slew_sweep import transform_deck as change_clock
from phase3_replay_v6_integrated import INPUT, validate as validate_source
from phase3_replay_integrated_idle import check_models, execute

# Historical decoder screen, explicitly exploratory for the full SRAM macro.
VOLTAGES = (Decimal('1.62'), Decimal('1.8'))
TEMPERATURES = (-40, 27, 125)
CLOCK_SLEWS = (25, 50, 100)
LOADS = (5, 10, 20)
ROOT = Path('/work/build/phase3/p5_pvt_sweep_20261205')
RAIL_SOURCES = {'VDD_SRC', 'V_CLK', 'V_CSb', 'V_OEb', 'V_WEb', 'V_ADDR0', 'V_ADDR1',
                'V_HOST_EN', 'V_HOST_WEAK_EN', *(f'V_HOST{i}' for i in range(8)),
                *(f'V_WPAY{i}' for i in range(8))}
ZERO_SOURCES = {'VSS_SRC', *(f'V_DUT{i}' for i in range(8)),
                *(f'v_sense_host{i}' for i in range(8)), *(f'v_sense_weak{i}' for i in range(8))}
SWITCH_MODELS = {'.model HOST_SWITCH sw ron=1 roff=1e12 vt=.9 vh=.1',
                 '.model HOST_WEAK_SWITCH sw ron=1k roff=1e12 vt=.9 vh=.1'}


def transform_deck(text, vdd, temp, clock_slew, load):
    require(vdd in VOLTAGES and temp in TEMPERATURES and clock_slew in CLOCK_SLEWS and load in LOADS,
            'Outside the historical exploratory parameter grid')
    if clock_slew != 50:
        text = change_clock(text, clock_slew)
    if load != 10:
        text = change_load(text, load)
    rails, zero, switches = set(), set(), set()
    temperatures = 0
    lines = []
    for line in text.splitlines(keepends=True):
        fields = line.split()
        if fields and fields[0][0].lower() == 'v':
            name = fields[0]
            if name in RAIL_SOURCES:
                require(name not in rails, 'Duplicate rail stimulus')
                rails.add(name)
                match = re.fullmatch(r'([^\n]+ PWL\()([^\n]+)\)\n', line)
                require(match is not None, 'Invalid rail source')
                pairs = match[2].split()
                require(len(pairs) >= 4 and len(pairs)%2 == 0, 'Invalid PWL pairs')
                values = [Decimal(value) for value in pairs[1::2]]
                require(set(values) <= {Decimal(0), Decimal('1.8')}, 'Unexpected nominal stimulus voltage')
                require(all(re.fullmatch(r'(?:0|\d+(?:\.\d+)?n)', t) for t in pairs[::2]), 'Unexpected stimulus time')
                if vdd != Decimal('1.8'):
                    pairs[1::2] = [str(vdd) if value else '0' for value in values]
                    line = match[1] + ' '.join(pairs) + ')\n'
            elif name in ZERO_SOURCES:
                require(name not in zero and len(fields) == 4 and fields[-1] == '0', 'Invalid zero-volt meter')
                zero.add(name)
            else:
                raise ValueError(f'Unexpected voltage source: {name}')
        elif line.startswith('.temp '):
            require(line == '.temp 27\n', 'Unexpected nominal temperature')
            temperatures += 1
            line = f'.temp {temp}\n'
        elif line.startswith('.model '):
            original = line.rstrip('\n')
            require(original in SWITCH_MODELS and original not in switches, 'Unexpected switch model')
            switches.add(original)
            if vdd != Decimal('1.8'):
                # Scale threshold and hysteresis together to retain switch timing fractions.
                line = line.replace('vt=.9 vh=.1', f'vt={vdd/2:g} vh={vdd/18:g}')
        lines.append(line)
    require(rails == RAIL_SOURCES and zero == ZERO_SOURCES and switches == SWITCH_MODELS and temperatures == 1,
            'Incomplete stimulus or fixture switch coverage')
    return ''.join(lines)


def expected(corner, vdd, temp, clock_slew, load):
    source = INPUT / corner
    nominal = validate_source(source, corner)
    require(nominal['conditions']['vdd_v'] == 1.8 and nominal['conditions']['temp_c'] == 27 and
            nominal['conditions']['load_ff_per_bit'] == 10 and nominal['conditions']['slew_ps'] == 50,
            'Unexpected nominal conditions')
    deck = transform_deck((source/'bench.spice').read_text(), vdd, temp, clock_slew, load)
    conditions = {**nominal['conditions'], 'vdd_v':float(vdd), 'temp_c':temp, 'load_ff_per_bit':load,
                  'clock_slew_full_ps':clock_slew, 'clock_slew_20_80_ps':.6*clock_slew,
                  'clock50_offset_ps':25, 'nonclock_slew_full_ps':50}
    pre = {**nominal, 'conditions':conditions, 'source_preflight_sha256':sha(source/'preflight.json'),
           'pvt_sweep_runner_sha256':sha(Path(__file__)), 'scope':'EXPLORATORY_PVT_CLOCK_SLEW_LOAD',
           'qualification':'PROVISIONAL', 'electrical_qualification':'NOT_CHARACTERIZED', 'signoff_achieved':False,
           'domain_approved':False, 'voltage_thresholds_v':{'low':float(vdd/5), 'mid':float(vdd/2), 'high':float(vdd*4/5)},
           'observer_scope':'RAW_SIMULATION_ONLY_PENDING_PARAMETERIZED_ELECTRICAL_AUDIT'}
    return pre, deck


def validate(folder, corner):
    pre = json.loads((folder/'preflight.json').read_text())
    c = pre['conditions']
    reference, deck = expected(corner, Decimal(str(c['vdd_v'])), c['temp_c'], c['clock_slew_full_ps'], c['load_ff_per_bit'])
    require((folder/'bench.spice').read_text() == deck, 'Deck differs from the parameter transformation')
    reference['outputs'] = {**reference['outputs'], 'bench.spice':sha(folder/'bench.spice')}
    require(pre == reference, 'Unexpected preflight identity')
    require(all(sha(folder/name)==digest for name,digest in reference['outputs'].items()), 'Changed input')
    return pre


def prepare(corner, vdd, temp, clock_slew, load, folder):
    source = INPUT / corner
    pre, deck = expected(corner, vdd, temp, clock_slew, load)
    models = check_models(source)
    folder.mkdir(parents=True, exist_ok=False)
    for name in pre['outputs']:
        if name != 'bench.spice':
            shutil.copyfile(source/name, folder/name)
    (folder/'bench.spice').write_text(deck)
    pre['outputs'] = {**pre['outputs'], 'bench.spice':sha(folder/'bench.spice')}
    with (folder/'preflight.json').open('x') as stream:
        json.dump(pre, stream, indent=2)
        stream.write('\n')
    validate(folder, corner)
    require(check_models(folder) == models, 'Model closure changed')
    return pre


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare','check','run'))
    parser.add_argument('corner', choices=CORNERS)
    parser.add_argument('--vdd-v', type=Decimal, choices=VOLTAGES, required=True)
    parser.add_argument('--temp-c', type=int, choices=TEMPERATURES, required=True)
    parser.add_argument('--clock-slew-ps', type=int, choices=CLOCK_SLEWS, default=50)
    parser.add_argument('--load-ff', type=int, choices=LOADS, default=10)
    parser.add_argument('--timeout', type=int, default=14400)
    args = parser.parse_args()
    require(args.timeout > 0, 'Invalid timeout')
    vdd = args.vdd_v.normalize()
    folder = ROOT/args.corner/f'{vdd:g}v_{args.temp_c:+d}c_{args.clock_slew_ps}ps_{args.load_ff}ff'
    if args.action == 'prepare':
        prepare(args.corner, vdd, args.temp_c, args.clock_slew_ps, args.load_ff, folder)
    else:
        validate(folder, args.corner)
        check_models(folder)
    print(f'{args.action.upper()} {folder}: {sha(folder/"preflight.json")}', flush=True)
    if args.action == 'run':
        require(not any((folder/name).exists() for name in ('attempt.json','ngspice.log','waveform.dat','currents.dat','simulation.json')), 'Existing attempt')
        receipt = execute(folder, args.corner, args.timeout, validator=validate)
        require(receipt['status'] == 'COMPLETED', 'Simulation incomplete')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Prepare isolated nominal public-control timing diagnostics on physical v6."""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from phase3_p5_power_quiet import ROOT, SOURCE, NGSPICE, PEX, BINDING, sha
from phase3_p5_csb_pilot import measure_waveform, OUTPUT_ENABLES, require
from phase3_replay_integrated_idle import check_models

CONTROLS = ('CSb', 'OEb', 'WEb')
STOP_NS = 166.95


def parse_pwl(line):
    prefix, payload = line.split('PWL(', 1)
    tokens = re.fullmatch(r'(.+)\)', payload).group(1).split()
    require(len(tokens) % 2 == 0, 'Invalid PWL')
    require(all(t.endswith('n') for t in tokens[::2]), 'Expected nanosecond PWL')
    points = [(float(t[:-1]), float(v)) for t, v in zip(tokens[::2], tokens[1::2])]
    require(points and all(a[0] < b[0] for a, b in zip(points, points[1:])), 'Nonmonotonic PWL')
    return prefix, points


def value_at(points, instant):
    for (a, u), (b, v) in zip(points, points[1:]):
        if a <= instant <= b:
            return u if a == b else u + (v-u)*(instant-a)/(b-a)
    require(instant >= points[-1][0], 'PWL starts after observation')
    return points[-1][1]


def replace_window(points, start, end, replacement):
    return [(t,v) for t,v in points if t < start] + replacement + [(t,v) for t,v in points if t > end]


def make_deck(text, control, events, pins):
    require(control in CONTROLS, 'Unsupported control')
    vectors = ['v(CLK)', *[f'v(DATA{bit})' for bit in range(8)],
               'v(CSb)', 'v(OEb)', 'v(WEb)', 'v(HOST_EN)', 'v(HOST_WEAK_EN)',
               *[f'i({prefix}{bit})' for prefix in ('v_sense_host', 'v_dut', 'v_sense_weak') for bit in range(8)],
               *[f'v(xdut.{pins[label]})' for label in OUTPUT_ENABLES]]
    lines = []
    for line in text.splitlines():
        if line.startswith('V_') and ' PWL(' in line:
            prefix, points = parse_pwl(line)
            name = prefix.split()[0][2:]
            for event in events:
                cal = event['calibration']
                mask, restore, weak_on, weak_off = (cal[key] for key in ('mask_ns','restore_ns','weak_on_ns','weak_off_ns'))
                if name in ('CSb', control):
                    active = 1.8 if name == 'WEb' else 0.
                    disabled = (1.8-active) if name == control else active
                    points = replace_window(points, mask, restore+.05,
                        [(mask,active),(mask+.05,disabled),(restore,disabled),(restore+.05,active)])
                if name == 'HOST_WEAK_EN':
                    # Keep the opposing probe on for 2.8 ns after restore.
                    original_end = event['source_weak_off_ns']
                    points = replace_window(points, weak_on, max(original_end,weak_off)+.05,
                        [(weak_on,0.),(weak_on+.05,1.8),(weak_off,1.8),(weak_off+.05,0.)])
            end_value = value_at(points, STOP_NS)
            points = [(t,v) for t,v in points if t < STOP_NS] + [(STOP_NS,end_value)]
            line = prefix + 'PWL(' + ' '.join(f'{t:g}n {v:g}' for t,v in points) + ')'
            parse_pwl(line)
        if line.startswith('.save '):
            line = '.save ' + ' '.join(vectors)
        elif line == 'tran 10p 370n 0 25p':
            line = f'tran 10p {STOP_NS:g}n 0 25p'
        elif line.startswith('wrdata waveform.dat '):
            line = 'wrdata waveform.dat ' + ' '.join(vectors)
        elif line.startswith('wrdata currents.dat '):
            continue
        lines.append(line)
    result = '\n'.join(lines)+'\n'
    require(result.count(f'tran 10p {STOP_NS:g}n 0 25p') == 1, 'Missing transient')
    require(result.count('.include "binding.spice"') == 1, 'Missing binding')
    return result


def prepare(corner, control, output):
    source = SOURCE / corner
    pre = json.loads((source/'preflight.json').read_text())
    require(pre['gate']=='READY' and pre['topology']=='PHYSICAL_V6_READY', 'Wrong topology')
    require(pre['corner']==corner.lower() and pre['physical_pex_sha256']==PEX and pre['outputs']['binding.spice']==BINDING, 'Wrong identity')
    require(all(sha(source/name)==digest for name,digest in pre['outputs'].items()), 'Source hash mismatch')
    models = check_models(source)
    fixture = json.loads((source/'fixture.json').read_text())
    events = [e for e in fixture['cycles'] if e['cycle'] in (6,7)]
    require([e['expected'] for e in events]==[0xAA,0x55], 'Wrong read polarities')
    for e in events:
        e['source_weak_off_ns'] = e['weak_off_ns']
        e['calibration']['weak_off_ns'] = e['calibration']['restore_ns'] + 2.8
    pins = json.loads((source/'probes.json').read_text())
    deck = make_deck((source/'bench.spice').read_text(), control, events, pins)
    output.mkdir(parents=True, exist_ok=False)
    for name in ('binding.spice','fabric.spice','model_hashes.json','probes.json'):
        shutil.copyfile(source/name, output/name)
    (output/'bench.spice').write_text(deck)
    (output/'events.json').write_text(json.dumps(events,indent=2)+'\n')
    receipt = dict(status='PREPARED', control=control, corner=corner,
                   conditions={**pre['conditions'], 'stop_ns': STOP_NS},
                   stop_ns=STOP_NS, physical_pex_sha256=PEX, binding_sha256=BINDING,
                   source_preflight_sha256=sha(source/'preflight.json'), model_check=models,
                   input_hashes={p.name:sha(p) for p in output.iterdir()},
                   qualification='PROVISIONAL', electrical_qualification='NOT_CHARACTERIZED')
    (output/'preflight.json').write_text(json.dumps(receipt,indent=2)+'\n')


def validate_prepared(output):
    pre = json.loads((output/'preflight.json').read_text())
    require(pre['status']=='PREPARED' and pre['physical_pex_sha256']==PEX and pre['binding_sha256']==BINDING, 'Wrong identity')
    require(pre['corner'] in ('TT', 'SS', 'FF') and pre['control'] in CONTROLS, 'Wrong control or corner')
    require(sha(output/'binding.spice')==BINDING, 'Wrong binding contents')
    require(all(sha(output/name)==digest for name,digest in pre['input_hashes'].items()), 'Input hash mismatch')
    models = check_models(output)
    require(models==pre['model_check'], 'Model closure changed')
    return pre


def run(output, timeout_s):
    pre = validate_prepared(output)
    require(timeout_s > 0, 'Timeout must be positive')
    command = [NGSPICE, '-n', '-b', 'bench.spice']
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for name in ('attempt.json', 'ngspice.log', 'exitcode.txt', 'waveform.dat', 'audit.json'):
            require(not (output/name).exists(), f'Existing attempt artifact: {name}')
        attempt = dict(command=command, timeout_s=timeout_s, corner=pre['corner'],
                       control=pre['control'], stop_ns=pre['stop_ns'],
                       preflight_sha256=sha(output/'preflight.json'),
                       simulator_sha256=sha(Path(NGSPICE)),
                       runner_sha256=sha(Path(__file__)), started_unix_s=time.time())
        with (output/'attempt.json').open('x') as stream:
            json.dump(attempt, stream, indent=2); stream.write('\n')
        with (output/'ngspice.log').open('xb') as log:
            try:
                result = subprocess.run(command, cwd=output, stdin=subprocess.DEVNULL,
                                        stdout=log, stderr=subprocess.STDOUT,
                                        timeout=timeout_s,
                                        env={**os.environ, 'OMP_NUM_THREADS': '1'})
                code = result.returncode
            except subprocess.TimeoutExpired:
                code = 124
        with (output/'exitcode.txt').open('x') as stream:
            stream.write(f'{code}\n')
        require(code == 0, f'Simulator exit code {code}')
        audit(output)


def audit(output):
    pre = validate_prepared(output)
    require((output/'exitcode.txt').read_text().strip()=='0', 'Simulator exit failure')
    log = (output/'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and not re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)',log,re.I|re.M), 'Incomplete simulation')
    events = json.loads((output/'events.json').read_text())
    pins = json.loads((output/'probes.json').read_text())
    measurements = measure_waveform(output/'waveform.dat',pins,events,pre['control'],pre['stop_ns'])
    bits = [bit for event in measurements for bit in event['bits']]
    summary = {}
    for metric in ('tdis_upper_ps','ten_upper_ps'):
        values = [b[metric] for b in bits if b[metric] is not None]
        summary[metric] = dict(measured=len(values), total=len(bits), max_ps=max(values,default=None),
                               bit_polarities=len({(b['bit'],b['data_bit']) for b in bits if b[metric] is not None}))
    result = dict(control=pre['control'], corner=pre['corner'], qualification='PROVISIONAL',
                  electrical_qualification='NOT_CHARACTERIZED', preflight_sha256=sha(output/'preflight.json'),
                  waveform_sha256=sha(output/'waveform.dat'), log_sha256=sha(output/'ngspice.log'),
                  summary=summary, events=measurements)
    with (output/'audit.json').open('x') as stream:
        json.dump(result,stream,indent=2); stream.write('\n')
    print(json.dumps(summary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action',required=True)
    p = sub.add_parser('prepare'); p.add_argument('corner',choices=('TT','SS','FF')); p.add_argument('control',choices=CONTROLS); p.add_argument('output',type=Path)
    p = sub.add_parser('audit'); p.add_argument('output',type=Path)
    p = sub.add_parser('run'); p.add_argument('output',type=Path); p.add_argument('--timeout-s',type=int,default=7200)
    args = parser.parse_args()
    if args.action=='prepare':
        prepare(args.corner,args.control,args.output)
    elif args.action=='audit':
        audit(args.output)
    else:
        run(args.output, args.timeout_s)


if __name__=='__main__':
    main()

#!/usr/bin/env python3
"""Nominal address read setup/hold matrix, retaining samples bracketing observation windows."""
from __future__ import annotations

import argparse
import fcntl
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from phase3_p5_control_pilot import parse_pwl, value_at, require
from phase3_p5_power_quiet import ROOT, SOURCE, NGSPICE, PEX, BINDING, sha
from phase3_replay_integrated_idle import check_models
from review_phase3_bus_ss import Trace, ge, le

STOP_NS = 161.45
CLOCK50_NS = 150.025
CORNERS = ('TT', 'SS', 'FF')
WL_LABELS = tuple(f'macro_core.array_and_peripherals.wl_driver_{i}.WL' for i in range(3)) + ('macro_core.array_and_peripherals.bitcell_6t_24.WL',)


def write_json(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')


def signals(pins, include_addr=True):
    return ['v(CLK)', *(['v(ADDR0)', 'v(ADDR1)'] if include_addr else []),
            'v(CSb)', 'v(OEb)', 'v(WEb)', 'v(HOST_EN)', 'v(HOST_WEAK_EN)',
            *(f'v(DATA{i})' for i in range(8)),
            *(f'v(xdut.{pins[k]})' for k in WL_LABELS)]


WORDS = (0xAA, 0x55, 0x0F, 0xF0)


def rows_for(pin, direction, mode):
    require(pin in (0, 1) and direction in ('rise', 'fall'), 'Invalid pin or direction')
    require(mode in ('setup', 'hold'), 'Invalid mode')
    low, high = 0, 1 << pin
    before, after = (low, high) if direction == 'rise' else (high, low)
    return (before, after) if mode == 'setup' else (after, before)


def make_deck(text, pins, mode, offset_ps, pin, direction):
    prior, target = rows_for(pin, direction, mode)
    require(math.isfinite(offset_ps) and -1000 <= offset_ps <= 3000, 'Offset outside pilot domain')
    edge = CLOCK50_NS + (-1 if mode == 'setup' else 1)*offset_ps/1000
    start, end = edge-.025, edge+.025
    vectors = ' '.join(signals(pins))
    lines = []
    changed = set()
    for line in text.splitlines():
        if line.startswith('V_') and ' PWL(' in line:
            prefix, points = parse_pwl(line)
            name = prefix.split()[0]
            if name in ('V_ADDR0', 'V_ADDR1'):
                bit = int(name[-1])
                require((127., 1.8) in points, 'Wrong initial address fixture')
                before = value_at(points, 127.)
                prior_v = 1.8 if prior & (1 << bit) else 0.
                target_v = 1.8 if target & (1 << bit) else 0.
                points = [(t,v) for t,v in points if t < 127.]
                points += [(127.,before), (127.05,prior_v)]
                if bit == pin:
                    if mode == 'hold':
                        points += [(147.,prior_v), (147.05,target_v), (start,target_v), (end,prior_v)]
                    else:
                        points += [(start,prior_v), (end,target_v)]
                points.append((STOP_NS, points[-1][1]))
                changed.add(name)
            else:
                if re.fullmatch(r'V_HOST[0-7]', name):
                    # Preserve the weak-drive calibration opposite the prior read word.
                    bit = int(name[-1])
                    require({141.25, 161.2, 161.25} <= {t for t,_ in points}, 'Missing calibration')
                    prior_load = 0. if WORDS[prior] & (1 << bit) else 1.8
                    target_load = 0. if WORDS[target] & (1 << bit) else 1.8
                    points = [(t, prior_load if t in (141.25, 161.2) else
                               target_load if t == 161.25 else v) for t,v in points]
                    # The second calibration begins after the truncated observation.
                last = value_at(points, STOP_NS)
                points = [(t,v) for t,v in points if t < STOP_NS] + [(STOP_NS,last)]
            line = prefix + 'PWL(' + ' '.join(f'{t:.9g}n {v:g}' for t,v in points) + ')'
            parse_pwl(line)
        if line == '.control':
            lines.append(line)
            lines.append('set numdgt=17')
            continue
        if line.startswith('.save '):
            line = '.save ' + vectors
        elif line == 'tran 10p 370n 0 25p':
            line = f'tran 10p {STOP_NS:g}n 0 25p'
        elif line.startswith('wrdata waveform.dat '):
            line = 'wrdata waveform.dat ' + vectors
        elif line.startswith('wrdata currents.dat '):
            continue
        lines.append(line)
    deck = '\n'.join(lines)+'\n'
    require(changed == {'V_ADDR0', 'V_ADDR1'} and deck.count(f'tran 10p {STOP_NS:g}n 0 25p') == 1, 'Wrong source deck')
    return deck


def measure(path, pins, mode, offset_ps, pin, direction):
    names = ['time', *signals(pins, include_addr=True)]
    cols = {name:i for i,name in enumerate(names)}
    rows = []
    last = -1.
    with path.open() as stream:
        header = stream.readline().split()
        indices = [header.index(name) for name in names]
        for line in stream:
            fields = line.split()
            require(len(fields)==len(header), 'Malformed waveform')
            t = float(fields[0])*1e9
            require(math.isfinite(t) and t>last, 'Invalid waveform time')
            last=t
            # Retain native samples before the 129 ns observation boundary.
            if 128 <= t <= 162:
                row = tuple(float(fields[i]) for i in indices)
                require(all(math.isfinite(v) for v in row), 'Nonfinite waveform')
                rows.append(row)
    require(last >= STOP_NS-1e-6, 'Incomplete waveform')
    trace = Trace(rows, cols)
    def level(name, high):
        return (ge if high else le)(cols[name], 1.44 if high else .36)
    def word(value):
        return [level(f'v(DATA{i})', bool(value & (1<<i))) for i in range(8)]
    def read(start, row, expected):
        wl = [f'v(xdut.{pins[k]})' for k in WL_LABELS]
        other = [level(name,False) for i,name in enumerate(wl) if i!=row]
        stable = trace.through(start+10.95,start+11.4,word(expected))
        selected = trace.signal_window(start+.05,start+10,[level(wl[row],True),*other],suffix=True)
        exclusive = trace.through(start+.05,start+10,other)
        host = trace.through(start+.05,start+11.4,[level('v(HOST_EN)',False),level('v(HOST_WEAK_EN)',False)])
        controls = trace.through(start+.05,start+11.4,[level('v(CSb)',False),level('v(OEb)',False),level('v(WEb)',True)])
        return dict(expected=expected, stable_word=stable, selected_wordline=selected, exclusive=exclusive, host_quiet=host, controls_valid=controls,
                    passed=bool(stable and selected and exclusive and host and controls))
    prior_row, target_row = rows_for(pin, direction, mode)
    prior, target = read(130,prior_row,WORDS[prior_row]), read(150,target_row,WORDS[target_row])
    result = dict(prior=prior, target=target,
                  status='PASS' if prior['passed'] and target['passed'] else 'FAIL' if prior['passed'] and target['host_quiet'] and target['controls_valid'] else 'INCONCLUSIVE')
    if mode is not None:
        center = CLOCK50_NS + (-1 if mode=='setup' else 1)*offset_ps/1000
        clk = trace.edge('v(CLK)',149.9,150.15,.9,True)
        addr = trace.edge(f'v(ADDR{pin})',center-.075,center+.075,.9,direction=='rise')
        actual = (clk-addr if mode=='setup' else addr-clk)*1000
        require(abs(actual-offset_ps)<.1, 'Measured offset differs from requested offset')
        require(trace.through(129,160,[level(f'v(ADDR{1-pin})',False)]), 'Non-target address changed')
        require(trace.through(129,140,[level(f'v(ADDR{pin})',bool(prior_row & (1 << pin)))]), 'Prior address is not stable')
        result.update(pin=pin, direction=direction, prior_row=prior_row, target_row=target_row, mode=mode, requested_offset_ps=offset_ps, measured_offset_ps=actual, clock50_ns=clk, addr50_ns=addr)
    return result


def prepare(corner, mode, offset_ps, pin, direction, output):
    source=SOURCE/corner
    pre=json.loads((source/'preflight.json').read_text())
    require(pre['gate']=='READY' and pre['topology']=='PHYSICAL_V6_READY' and pre['corner']==corner.lower(), 'Wrong source identity')
    require(pre['physical_pex_sha256']==PEX and pre['outputs']['binding.spice']==BINDING, 'Wrong physical identity')
    require(all(sha(source/name)==digest for name,digest in pre['outputs'].items()), 'Source hash mismatch')
    models=check_models(source)
    pins=json.loads((source/'probes.json').read_text())
    fixture=json.loads((source/'fixture.json').read_text())
    require([(c['row'],c['expected']) for c in fixture['cycles'][2:6]]==list(enumerate(WORDS)), 'Wrong initialization words')
    deck=make_deck((source/'bench.spice').read_text(),pins,mode,offset_ps,pin,direction)
    output.mkdir(parents=True,exist_ok=False)
    for name in ('binding.spice','fabric.spice','model_hashes.json','probes.json'):
        shutil.copyfile(source/name,output/name)
    (output/'bench.spice').write_text(deck)
    write_json(output/'preflight.json',dict(status='PREPARED',corner=corner,mode=mode,offset_ps=offset_ps,pin=pin,direction=direction,
        conditions={**pre['conditions'],'stop_ns':STOP_NS},physical_pex_sha256=PEX,binding_sha256=BINDING,
        source_preflight_sha256=sha(source/'preflight.json'),model_check=models,runner_sha256=sha(Path(__file__)),
        input_hashes={p.name:sha(p) for p in output.iterdir()},qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED'))


def validate(output):
    pre=json.loads((output/'preflight.json').read_text())
    require(pre['status']=='PREPARED' and pre['physical_pex_sha256']==PEX and pre['binding_sha256']==BINDING, 'Wrong identity')
    require(pre['corner'] in CORNERS and sha(SOURCE/pre['corner']/'preflight.json')==pre['source_preflight_sha256'], 'Source identity changed')
    rows_for(pre['pin'],pre['direction'],pre['mode'])
    require(sha(output/'binding.spice')==BINDING and sha(Path(__file__))==pre['runner_sha256'], 'Wrong binding or runner')
    require(all(sha(output/name)==digest for name,digest in pre['input_hashes'].items()), 'Input hash mismatch')
    require(check_models(output)==pre['model_check'], 'Model closure changed')
    return pre


def audit_result(output, validator=validate):
    pre=validator(output)
    attempt=json.loads((output/'attempt.json').read_text())
    require(attempt['preflight_sha256']==sha(output/'preflight.json') and
            attempt['simulator_sha256']==sha(Path(NGSPICE)), 'Attempt provenance mismatch')
    require((output/'exitcode.txt').read_text().strip()=='0', 'Simulator exit failure')
    log=(output/'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and not re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)',log,re.I|re.M), 'Incomplete simulator log')
    result=measure(output/'waveform.dat',json.loads((output/'probes.json').read_text()),pre['mode'],pre['offset_ps'],pre['pin'],pre['direction'])
    result.update(corner=pre['corner'],qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',preflight_sha256=sha(output/'preflight.json'),waveform_sha256=sha(output/'waveform.dat'),log_sha256=sha(output/'ngspice.log'))
    return result


def audit(output):
    result = audit_result(output)
    write_json(output/'audit.json',result)
    print(json.dumps(result))


def run(output, timeout_s):
    pre=validate(output)
    require(timeout_s>0,'Invalid timeout')
    command=[NGSPICE,'-n','-b','bench.spice']
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        require(not any((output/name).exists() for name in ('attempt.json','ngspice.log','exitcode.txt','waveform.dat','audit.json')), 'Existing attempt')
        write_json(output/'attempt.json',dict(command=command,timeout_s=timeout_s,preflight_sha256=sha(output/'preflight.json'),simulator_sha256=sha(Path(NGSPICE)),started_unix_s=time.time()))
        with (output/'ngspice.log').open('xb') as log:
            try:
                code=subprocess.run(command,cwd=output,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=timeout_s,env={**os.environ,'OMP_NUM_THREADS':'1'}).returncode
            except subprocess.TimeoutExpired:
                code=124
        with (output/'exitcode.txt').open('x') as stream:
            stream.write(f'{code}\n')
        require(code==0,f'Simulator exit code {code}')
        audit(output)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    p=sub.add_parser('prepare'); p.add_argument('corner',choices=CORNERS); p.add_argument('mode',choices=('setup','hold')); p.add_argument('offset_ps',type=float); p.add_argument('pin',type=int,choices=(0,1)); p.add_argument('direction',choices=('rise','fall')); p.add_argument('output',type=Path)
    p=sub.add_parser('run'); p.add_argument('output',type=Path); p.add_argument('--timeout-s',type=int,default=14400)
    p=sub.add_parser('audit'); p.add_argument('output',type=Path)
    args=parser.parse_args()
    if args.action=='prepare':
        prepare(args.corner,args.mode,args.offset_ps,args.pin,args.direction,args.output)
    elif args.action=='run':
        run(args.output,args.timeout_s)
    elif args.action=='audit':
        audit(args.output)


if __name__=='__main__':
    main()

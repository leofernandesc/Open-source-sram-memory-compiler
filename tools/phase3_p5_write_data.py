#!/usr/bin/env python3
"""Provisional DATA setup/hold pilot with physical readback on sealed v6 PEX."""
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

from phase3_p5_addr_matrix import CORNERS, WL_LABELS, write_json
from phase3_p5_control_pilot import parse_pwl, require, value_at
from phase3_p5_power_quiet import ROOT, SOURCE, NGSPICE, PEX, BINDING, sha
from phase3_replay_integrated_idle import check_models
from review_phase3_bus_ss import Trace, ge, le, inspect_strong, bounded_current, currents, OUTPUT_ENABLES

STOP_NS = 341.45
CLOCK50_NS = 250.025
WORDS = (0x55, 0xAA, 0x0F, 0xF0)


def rail(word, bit):
    return 1.8 if word & (1 << bit) else 0.


def stimulus(bit, direction, mode, offset):
    require(bit in range(8) and direction in ('rise', 'fall') and mode in ('setup', 'hold'), 'Invalid DATA arc')
    require(math.isfinite(offset) and -1000 <= offset <= 1000, 'Offset outside write pilot domain')
    captured_high = (direction == 'rise') == (mode == 'setup')
    row = next(row for row in (0, 1) if bool(WORDS[row] & (1 << bit)) != captured_high)
    target = WORDS[row] ^ (1 << bit)
    before, after = (WORDS[row], target) if mode == 'setup' else (target, WORDS[row])
    edge = CLOCK50_NS + (-1 if mode == 'setup' else 1)*offset/1000
    return row, target, before, after, edge


def vectors(pins):
    return ['v(CLK)', *(f'v(DATA{i})' for i in range(8)), 'v(ADDR0)', 'v(ADDR1)',
            'v(CSb)', 'v(OEb)', 'v(WEb)', 'v(HOST_EN)', 'v(HOST_WEAK_EN)',
            *(f'i({prefix}{bit})' for prefix in ('v_sense_host', 'v_dut', 'v_sense_weak') for bit in range(8)),
            *(f'v(xdut.{pins[label]})' for label in (*OUTPUT_ENABLES, *WL_LABELS))]


def make_deck(text, pins, bit, direction, mode, offset):
    row, target, before, after, edge = stimulus(bit, direction, mode, offset)
    result, changed = [], set()
    for line in text.splitlines():
        if line.startswith('V_') and ' PWL(' in line:
            prefix, points = parse_pwl(line)
            name = prefix.split()[0]
            def replace(start, end, new):
                return [(t,v) for t,v in points if t < start] + new + [(t,v) for t,v in points if t > end]
            if name in ('V_CSb', 'V_WEb'):
                start = 247.5 if name == 'V_CSb' else 247.
                points = replace(start, start+.05, [(start,value_at(points,start)), (start+.05,0.)])
                # The original read at 270 ns restores WEb; CSb stays asserted.
                points = [(t,0. if t==267. else v) for t,v in points]
                changed.add(name)
            elif name == 'V_ADDR0':
                points = [(t,rail(row,0) if t in (247.05,267.) else v) for t,v in points]
                changed.add(name)
            elif name == 'V_HOST_EN':
                points = replace(248.5,266.55,[(248.5,0.),(248.55,1.8),(266.5,1.8),(266.55,0.)])
                changed.add(name)
            elif name == 'V_HOST_WEAK_EN':
                require((266.5,1.8) in points and (266.55,0.) in points, 'Wrong source weak interval')
                points = replace(266.5,266.55,[(248.4,1.8),(248.45,0.)])
                changed.add(name)
            elif re.fullmatch(r'V_HOST[0-7]',name):
                lane = int(name[-1])
                pre, post = rail(before,lane), rail(after,lane)
                points = replace(247.1,266.55,[(247.1,value_at(points,247.1)),(247.15,pre),
                    (edge-.025,pre),(edge+.025,post),(266.55,post)])
                changed.add(name)
            elif re.fullmatch(r'V_WPAY[0-7]',name):
                lane = int(name[-1])
                start = 281.25 + row*20
                # Weak probe must oppose the new expected word of the tested row.
                points = [(t,1.8-rail(target,lane) if t==start+.05 or t==start+20 else v) for t,v in points]
                changed.add(name)
            last = value_at(points,STOP_NS)
            points = [(t,v) for t,v in points if t<STOP_NS]+[(STOP_NS,last)]
            line = prefix+'PWL('+' '.join(f'{t:.9f}n {v:g}' for t,v in points)+')'
            parse_pwl(line)
        if line == '.control':
            result.extend([line,'set numdgt=17'])
            continue
        if line.startswith('.save '):
            line = '.save '+' '.join(vectors(pins))
        elif line == 'tran 10p 370n 0 25p':
            line = f'tran 10p {STOP_NS}n 0 25p'
        elif line.startswith('wrdata waveform.dat '):
            line = 'wrdata waveform.dat '+' '.join(vectors(pins))
        elif line.startswith('wrdata currents.dat '):
            continue
        result.append(line)
    require(len(changed)==21 and f'tran 10p {STOP_NS}n 0 25p' in result, 'Unexpected source deck')
    return '\n'.join(result)+'\n'


def measure(path, pins, bit, direction, mode, offset):
    row, target, before, after, edge = stimulus(bit,direction,mode,offset)
    names = ['time',*vectors(pins)]
    columns = {name:i for i,name in enumerate(names)}
    rows, last = [], -1.
    with path.open() as stream:
        header = stream.readline().split()
        indices = [header.index(name) for name in names]
        for line in stream:
            fields = line.split()
            require(len(fields)==len(header), 'Malformed waveform')
            instant = float(fields[0])*1e9
            require(math.isfinite(instant) and instant>last, 'Invalid waveform time')
            last = instant
            if 189 <= instant <= STOP_NS:
                values = tuple(float(fields[i]) for i in indices)
                require(all(math.isfinite(v) for v in values), 'Nonfinite waveform')
                rows.append(values)
    require(last >= STOP_NS-1e-6, 'Incomplete waveform')
    # Keep DATA at positions 2..9; existing ownership inspector relies on that.
    for label in (*OUTPUT_ENABLES,*WL_LABELS):
        columns[label]=columns[f'v(xdut.{pins[label]})']
    trace = Trace(rows,columns)
    def level(name,high):
        return (ge if high else le)(columns[name],1.44 if high else .36)
    def word(value):
        return [level(f'v(DATA{i})',bool(value & (1<<i))) for i in range(8)]
    def controls(write):
        return [level('v(CSb)',False),level('v(OEb)',write),level('v(WEb)',not write)]
    def selection(start,selected):
        others=[level(label,False) for i,label in enumerate(WL_LABELS) if i!=selected]
        return dict(selected=trace.signal_window(start+.05,start+10,[level(WL_LABELS[selected],True),*others],suffix=True),
                    exclusive=trace.through(start+.05,start+10,others))
    def read(start,selected,expected):
        selected_wl=selection(start,selected)
        quiet=[level('v(HOST_EN)',False),level('v(HOST_WEAK_EN)',False)]
        for lane in range(8):
            host,_,weak=currents(columns,lane,False)
            quiet.extend([*bounded_current(host),*bounded_current(weak)])
        record=dict(row=selected,expected=expected,stable=trace.through(start+10.95,start+11.4,word(expected)),
                    host_quiet=trace.through(start+.05,start+11.4,quiet),
                    controls=trace.through(start+.05,start+11.4,controls(False)),**selected_wl)
        record['passed']=all(record[k] for k in ('stable','host_quiet','controls','selected','exclusive'))
        return record
    # An unresolved public input edge is a fixture failure, not a setup/hold limit.
    try:
        clock=trace.edge('v(CLK)',249.9,250.15,.9,True)
        pad=trace.edge(f'v(DATA{bit})',edge-.15,edge+.15,.9,direction=='rise')
        actual=(clock-pad if mode=='setup' else pad-clock)*1000
        # Record actual pad slew and offset; the pilot tolerance allows RC delay.
        thresholds=(.36,1.44) if direction=='rise' else (1.44,.36)
        slew=(trace.edge(f'v(DATA{bit})',edge-.15,edge+.15,thresholds[1],direction=='rise')-
              trace.edge(f'v(DATA{bit})',edge-.15,edge+.15,thresholds[0],direction=='rise'))*1000
    except ValueError as error:
        return dict(status='INCONCLUSIVE',row=row,bit=bit,expected=target,mode=mode,direction=direction,
                    requested_offset_ps=offset,fixture_valid=False,reason=str(error))
    ownership=inspect_strong(trace,248.9,259.95,payload_event=edge-.025,payload=after)
    initial=[read(190,0,WORDS[0]),read(230,1,WORDS[1])]
    readbacks=[read(270+20*i,i,target if i==row else value) for i,value in enumerate(WORDS)]
    write_controls=trace.through(249.,259.95,controls(True))
    address=trace.through(249.,259.95,[level('v(ADDR0)',bool(row)),level('v(ADDR1)',False)])
    before_ok=trace.through(248.9,edge-.025,word(before)) if edge-.025>248.9 else False
    after_ok=trace.through(edge+.15,259.95,word(after))
    fixture_ok=(all(r['passed'] for r in initial) and write_controls and address and ownership['isolated']
                and before_ok and after_ok and abs(actual-offset)<=100 and slew>0
                and all(r['host_quiet'] and r['controls'] for r in readbacks))
    selected_wl=selection(250,row)
    passed=fixture_ok and all(selected_wl.values()) and all(r['passed'] for r in readbacks)
    return dict(status='PASS' if passed else 'FAIL' if fixture_ok else 'INCONCLUSIVE',row=row,bit=bit,
                expected=target,mode=mode,direction=direction,requested_offset_ps=offset,measured_offset_ps=actual,
                data_slew_20_80_ps=slew,clock50_ns=clock,data50_ns=pad,fixture_valid=fixture_ok,
                initial=initial,write_controls=write_controls,address_valid=address,before_valid=before_ok,
                after_valid=after_ok,ownership=ownership,write_wordline=selected_wl,readbacks=readbacks)


def prepare(corner,bit,direction,mode,offset,output):
    source=SOURCE/corner
    pre=json.loads((source/'preflight.json').read_text())
    require(pre['gate']=='READY' and pre['topology']=='PHYSICAL_V6_READY' and pre['corner']==corner.lower(), 'Wrong source identity')
    require(pre['physical_pex_sha256']==PEX and pre['outputs']['binding.spice']==BINDING, 'Wrong physical identity')
    require(all(sha(source/name)==digest for name,digest in pre['outputs'].items()), 'Source hash mismatch')
    models=check_models(source)
    pins=json.loads((source/'probes.json').read_text())
    fixture=json.loads((source/'fixture.json').read_text())
    require([(c['row'],c['expected']) for c in fixture['cycles'][13:17]]==list(enumerate(WORDS)), 'Wrong readback words')
    require(fixture['cycles'][12]['operation']=='idle', 'Wrong pilot insertion cycle')
    deck=make_deck((source/'bench.spice').read_text(),pins,bit,direction,mode,offset)
    output.mkdir(parents=True,exist_ok=False)
    for name in ('binding.spice','fabric.spice','model_hashes.json','probes.json'):
        shutil.copyfile(source/name,output/name)
    (output/'bench.spice').write_text(deck)
    write_json(output/'preflight.json',dict(status='PREPARED',corner=corner,bit=bit,direction=direction,mode=mode,offset_ps=offset,
        conditions={**pre['conditions'],'stop_ns':STOP_NS},physical_pex_sha256=PEX,binding_sha256=BINDING,
        source_preflight_sha256=sha(source/'preflight.json'),model_check=models,runner_sha256=sha(Path(__file__)),
        input_hashes={p.name:sha(p) for p in output.iterdir()},qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED'))


def validate(output):
    pre=json.loads((output/'preflight.json').read_text())
    require(pre['status']=='PREPARED' and pre['physical_pex_sha256']==PEX and pre['binding_sha256']==BINDING, 'Wrong identity')
    require(pre['corner'] in CORNERS and sha(SOURCE/pre['corner']/'preflight.json')==pre['source_preflight_sha256'], 'Source identity changed')
    require(sha(output/'binding.spice')==BINDING and sha(Path(__file__))==pre['runner_sha256'], 'Wrong binding or runner')
    require(all(sha(output/name)==digest for name,digest in pre['input_hashes'].items()), 'Input hash mismatch')
    require(check_models(output)==pre['model_check'], 'Model closure changed')
    return pre


def audit_result(output):
    pre=validate(output)
    attempt=json.loads((output/'attempt.json').read_text())
    require(attempt['preflight_sha256']==sha(output/'preflight.json') and attempt['simulator_sha256']==sha(Path(NGSPICE)), 'Attempt provenance mismatch')
    require((output/'exitcode.txt').read_text().strip()=='0', 'Simulator exit failure')
    log=(output/'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and not re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)',log,re.I|re.M), 'Incomplete simulator log')
    result=measure(output/'waveform.dat',json.loads((output/'probes.json').read_text()),pre['bit'],pre['direction'],pre['mode'],pre['offset_ps'])
    result.update(corner=pre['corner'],qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',preflight_sha256=sha(output/'preflight.json'),waveform_sha256=sha(output/'waveform.dat'),log_sha256=sha(output/'ngspice.log'))
    return result


def run(output,timeout):
    validate(output)
    require(timeout>0,'Invalid timeout')
    command=[NGSPICE,'-n','-b','bench.spice']
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        require(not any((output/name).exists() for name in ('attempt.json','ngspice.log','exitcode.txt','waveform.dat','audit.json')), 'Existing attempt')
        write_json(output/'attempt.json',dict(command=command,timeout_s=timeout,preflight_sha256=sha(output/'preflight.json'),simulator_sha256=sha(Path(NGSPICE)),started_unix_s=time.time()))
        with (output/'ngspice.log').open('xb') as log:
            try:
                code=subprocess.run(command,cwd=output,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=timeout,env={**os.environ,'OMP_NUM_THREADS':'1'}).returncode
            except subprocess.TimeoutExpired:
                code=124
        with (output/'exitcode.txt').open('x') as stream:
            stream.write(f'{code}\n')
        require(code==0,f'Simulator exit code {code}')
        write_json(output/'audit.json',audit_result(output))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    p=sub.add_parser('prepare');p.add_argument('corner',choices=CORNERS);p.add_argument('bit',type=int,choices=range(8));p.add_argument('direction',choices=('rise','fall'));p.add_argument('mode',choices=('setup','hold'));p.add_argument('offset',type=float);p.add_argument('output',type=Path)
    p=sub.add_parser('run');p.add_argument('output',type=Path);p.add_argument('--timeout-s',type=int,default=14400)
    p=sub.add_parser('audit');p.add_argument('output',type=Path)
    args=parser.parse_args()
    if args.action=='prepare':prepare(args.corner,args.bit,args.direction,args.mode,args.offset,args.output)
    elif args.action=='run':run(args.output,args.timeout_s)
    else:print(json.dumps(audit_result(args.output)))


if __name__=='__main__':
    main()

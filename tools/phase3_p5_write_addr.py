#!/usr/bin/env python3
"""Provisional write ADDR constraints with independent four-row readback."""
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

import phase3_p5_write_data as data
from phase3_p5_addr_matrix_v3 import rows_for
from phase3_p5_control_pilot import parse_pwl, require, value_at
from phase3_p5_power_quiet import ROOT, SOURCE, NGSPICE, PEX, BINDING, sha
from phase3_replay_integrated_idle import check_models
from review_phase3_bus_ss import Trace, ge, le, currents, bounded_current, inspect_strong, strong_closure, isolated_gap, OUTPUT_ENABLES

PAYLOAD = 0x3C


def stimulus(pin, direction, mode, offset):
    prior, target = rows_for(pin, direction, mode)
    require(math.isfinite(offset) and -1000 <= offset <= 2000, 'Offset outside pilot domain')
    before, after = (prior, target) if mode == 'setup' else (target, prior)
    edge = data.CLOCK50_NS + (-1 if mode == 'setup' else 1)*offset/1000
    return before, after, target, edge


def make_deck(text, pins, pin, direction, mode, offset):
    before, after, target, edge = stimulus(pin, direction, mode, offset)
    original = {line.split()[0]:parse_pwl(line)[1] for line in text.splitlines()
                if line.startswith('V_') and ' PWL(' in line}
    # Reuse the sealed DATA pilot's idle-to-write handoff and four readbacks.
    template = data.make_deck(text, pins, 0, 'rise', 'setup', 1000)
    changed, lines = set(), []
    for line in template.splitlines():
        if line.startswith('V_') and ' PWL(' in line:
            prefix, points = parse_pwl(line)
            name = prefix.split()[0]
            if name in ('V_ADDR0', 'V_ADDR1'):
                bit = int(name[-1])
                points = [(t,v) for t,v in original[name] if t<247.]
                points += [(247.,value_at(original[name],247.)),(247.05,data.rail(before,bit))]
                if bit == pin:
                    points += [(edge-.025,data.rail(before,bit)),(edge+.025,data.rail(after,bit))]
                points += [(267.,data.rail(after,bit))]
                points += [(t,v) for t,v in original[name] if 267.<t<data.STOP_NS]
                points.append((data.STOP_NS,value_at(original[name],data.STOP_NS)))
                changed.add(name)
            elif re.fullmatch(r'V_HOST[0-7]',name):
                bit = int(name[-1])
                points = [(t,v) for t,v in original[name] if t<247.1]
                points += [(247.1,value_at(original[name],247.1)),(247.15,data.rail(PAYLOAD,bit)),(266.55,data.rail(PAYLOAD,bit))]
                points += [(t,v) for t,v in original[name] if 266.55<t<data.STOP_NS]
                points.append((data.STOP_NS,value_at(original[name],data.STOP_NS)))
                changed.add(name)
            elif re.fullmatch(r'V_WPAY[0-7]',name):
                bit = int(name[-1])
                start = 281.25+20*target
                points = [(t,1.8-data.rail(PAYLOAD,bit) if abs(t-(start+.05))<1e-8 or abs(t-(start+20))<1e-8 else v)
                          for t,v in original[name] if t<data.STOP_NS]
                points.append((data.STOP_NS,points[-1][1]))
                changed.add(name)
            line = prefix+'PWL('+' '.join(f'{t:.9f}n {v:g}' for t,v in points)+')'
            parse_pwl(line)
        lines.append(line)
    require(len(changed)==18, 'Unexpected source deck')
    return '\n'.join(lines)+'\n'


def measure(path, pins, pin, direction, mode, offset):
    before, after, target, edge = stimulus(pin,direction,mode,offset)
    names = ['time',*data.vectors(pins)]
    cols = {name:i for i,name in enumerate(names)}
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
            if 189<=instant<=data.STOP_NS:
                values = tuple(float(fields[i]) for i in indices)
                require(all(math.isfinite(v) for v in values), 'Nonfinite waveform')
                rows.append(values)
    require(last>=data.STOP_NS-1e-6, 'Incomplete waveform')
    for label in (*OUTPUT_ENABLES,*data.WL_LABELS):
        cols[label]=cols[f'v(xdut.{pins[label]})']
    trace = Trace(rows,cols)
    def level(name,high):
        return (ge if high else le)(cols[name],1.44 if high else .36)
    def word(value):
        return [level(f'v(DATA{i})',bool(value&(1<<i))) for i in range(8)]
    def controls(write):
        return [level('v(CSb)',False),level('v(OEb)',write),level('v(WEb)',not write)]
    def address(row):
        return [level(f'v(ADDR{i})',bool(row&(1<<i))) for i in range(2)]
    def selection(start,row):
        others=[level(label,False) for i,label in enumerate(data.WL_LABELS) if i!=row]
        return dict(selected=trace.signal_window(start+.05,start+10,[level(data.WL_LABELS[row],True),*others],suffix=True),
                    exclusive=trace.through(start+.05,start+10,others))
    def read(start,row,expected):
        quiet=[level('v(HOST_EN)',False),level('v(HOST_WEAK_EN)',False)]
        for bit in range(8):
            host,_,weak=currents(cols,bit,False)
            quiet.extend([*bounded_current(host),*bounded_current(weak)])
        result=dict(row=row,expected=expected,stable=trace.through(start+10.95,start+11.4,word(expected)),
                    address=trace.through(start+.05,start+11.4,address(row)),
                    host_quiet=trace.through(start+.05,start+11.4,quiet),
                    controls=trace.through(start+.05,start+11.4,controls(False)),**selection(start,row))
        result['passed']=all(result[k] for k in ('stable','address','host_quiet','controls','selected','exclusive'))
        return result
    clock=trace.edge('v(CLK)',249.9,250.15,.9,True)
    crossing=trace.edge(f'v(ADDR{pin})',edge-.075,edge+.075,.9,direction=='rise')
    actual=(clock-crossing if mode=='setup' else crossing-clock)*1000
    require(abs(actual-offset)<.1, 'Measured offset differs from request')
    closure=strong_closure(trace,248.5)
    opening=trace.edge('v(HOST_WEAK_EN)',248.4,248.5,.8,False)
    bridge=isolated_gap(trace,opening,closure['time_ns'])
    ownership=inspect_strong(trace,closure['time_ns'],259.95,payload_event=closure['time_ns'],payload=PAYLOAD)
    initial=[read(190,0,data.WORDS[0]),read(230,1,data.WORDS[1])]
    readbacks=[read(270+20*i,i,PAYLOAD if i==target else value) for i,value in enumerate(data.WORDS)]
    write_controls=trace.through(249.,259.95,controls(True))
    address_valid=trace.through(247.05,edge-.025,address(before)) and trace.through(edge+.025,259.95,address(after))
    payload_valid=trace.through(249.,259.95,word(PAYLOAD))
    fixture_ok=bool(all(r['passed'] for r in initial) and write_controls and address_valid and payload_valid and bridge and ownership['isolated']
                    and all(r['host_quiet'] and r['controls'] and r['address'] for r in readbacks))
    selected=selection(250,target)
    passed=fixture_ok and all(selected.values()) and all(r['passed'] for r in readbacks)
    status='FAIL' if ownership['overlap'] else 'PASS' if passed else 'FAIL' if fixture_ok else 'INCONCLUSIVE'
    return dict(status=status,pin=pin,direction=direction,mode=mode,requested_offset_ps=offset,measured_offset_ps=actual,
                clock50_ns=clock,addr50_ns=crossing,target_row=target,before_row=before,after_row=after,payload=PAYLOAD,
                fixture_valid=fixture_ok,initial=initial,write_controls=write_controls,address_valid=address_valid,
                payload_valid=payload_valid,host_closure=closure,handoff_gap=bridge,ownership=ownership,write_wordline=selected,readbacks=readbacks)


def source_hashes():
    return {p.name:sha(p) for p in (Path(__file__),Path(data.__file__),Path(__file__).with_name('phase3_p5_addr_matrix_v3.py'),Path(__file__).with_name('review_phase3_bus_ss.py'))}


def prepare(corner,pin,direction,mode,offset,output):
    source=SOURCE/corner
    pre=json.loads((source/'preflight.json').read_text())
    require(pre['gate']=='READY' and pre['topology']=='PHYSICAL_V6_READY' and pre['corner']==corner.lower(), 'Wrong source identity')
    require(pre['physical_pex_sha256']==PEX and pre['outputs']['binding.spice']==BINDING, 'Wrong physical identity')
    require(all(sha(source/name)==digest for name,digest in pre['outputs'].items()), 'Source hash mismatch')
    models=check_models(source)
    pins=json.loads((source/'probes.json').read_text())
    fixture=json.loads((source/'fixture.json').read_text())
    require([(c['row'],c['expected']) for c in fixture['cycles'][13:17]]==list(enumerate(data.WORDS)), 'Wrong readback words')
    require(fixture['cycles'][12]['operation']=='idle', 'Wrong pilot insertion cycle')
    deck=make_deck((source/'bench.spice').read_text(),pins,pin,direction,mode,offset)
    output.mkdir(parents=True,exist_ok=False)
    for name in ('binding.spice','fabric.spice','model_hashes.json','probes.json'):
        shutil.copyfile(source/name,output/name)
    (output/'bench.spice').write_text(deck)
    data.write_json(output/'preflight.json',dict(status='PREPARED',corner=corner,pin=pin,direction=direction,mode=mode,offset_ps=offset,
        conditions={**pre['conditions'],'stop_ns':data.STOP_NS},physical_pex_sha256=PEX,binding_sha256=BINDING,
        source_preflight_sha256=sha(source/'preflight.json'),model_check=models,runner_hashes=source_hashes(),
        input_hashes={p.name:sha(p) for p in output.iterdir()},qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED'))


def validate(output):
    pre=json.loads((output/'preflight.json').read_text())
    require(pre['status']=='PREPARED' and pre['physical_pex_sha256']==PEX and pre['binding_sha256']==BINDING, 'Wrong identity')
    require(pre['corner'] in data.CORNERS and sha(SOURCE/pre['corner']/'preflight.json')==pre['source_preflight_sha256'], 'Source identity changed')
    stimulus(pre['pin'],pre['direction'],pre['mode'],pre['offset_ps'])
    require(pre['runner_hashes']==source_hashes() and sha(output/'binding.spice')==BINDING, 'Runner or binding changed')
    require(all(sha(output/name)==digest for name,digest in pre['input_hashes'].items()), 'Input hash mismatch')
    require(check_models(output)==pre['model_check'], 'Model closure changed')
    return pre


def audit(output):
    pre=validate(output)
    attempt=json.loads((output/'attempt.json').read_text())
    require(attempt['preflight_sha256']==sha(output/'preflight.json') and attempt['simulator_sha256']==sha(Path(NGSPICE)), 'Attempt provenance mismatch')
    require((output/'exitcode.txt').read_text().strip()=='0', 'Simulator exit failure')
    log=(output/'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and not re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)',log,re.I|re.M), 'Incomplete simulator log')
    result=measure(output/'waveform.dat',json.loads((output/'probes.json').read_text()),pre['pin'],pre['direction'],pre['mode'],pre['offset_ps'])
    result.update(corner=pre['corner'],qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',preflight_sha256=sha(output/'preflight.json'),waveform_sha256=sha(output/'waveform.dat'),log_sha256=sha(output/'ngspice.log'))
    return result


def run(output,timeout):
    validate(output)
    require(timeout>0,'Invalid timeout')
    command=[NGSPICE,'-n','-b','bench.spice']
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        require(not any((output/name).exists() for name in ('attempt.json','ngspice.log','exitcode.txt','waveform.dat','audit.json')), 'Existing attempt')
        data.write_json(output/'attempt.json',dict(command=command,timeout_s=timeout,preflight_sha256=sha(output/'preflight.json'),simulator_sha256=sha(Path(NGSPICE)),started_unix_s=time.time()))
        with (output/'ngspice.log').open('xb') as log:
            try:
                code=subprocess.run(command,cwd=output,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=timeout,env={**os.environ,'OMP_NUM_THREADS':'1'}).returncode
            except subprocess.TimeoutExpired:
                code=124
        with (output/'exitcode.txt').open('x') as stream:
            stream.write(f'{code}\n')
        require(code==0,f'Simulator exit code {code}')
        data.write_json(output/'audit.json',audit(output))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    p=sub.add_parser('prepare');p.add_argument('corner',choices=data.CORNERS);p.add_argument('pin',type=int,choices=(0,1));p.add_argument('direction',choices=('rise','fall'));p.add_argument('mode',choices=('setup','hold'));p.add_argument('offset',type=float);p.add_argument('output',type=Path)
    p=sub.add_parser('run');p.add_argument('output',type=Path);p.add_argument('--timeout-s',type=int,default=14400)
    p=sub.add_parser('audit');p.add_argument('output',type=Path)
    args=parser.parse_args()
    if args.action=='prepare':prepare(args.corner,args.pin,args.direction,args.mode,args.offset,args.output)
    elif args.action=='run':run(args.output,args.timeout_s)
    else:print(json.dumps(audit(args.output)))


if __name__=='__main__':
    main()

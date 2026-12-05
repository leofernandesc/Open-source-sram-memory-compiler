#!/usr/bin/env python3
"""Provisional CSb/OEb/WEb capture constraints, separate from live enable arcs."""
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

import phase3_p5_write_addr as addr
import phase3_p5_write_data as data
from phase3_p5_control_pilot import CONTROLS, parse_pwl, require, value_at
from phase3_p5_power_quiet import ROOT, SOURCE, NGSPICE, PEX, BINDING, sha
from phase3_replay_integrated_idle import check_models
from review_phase3_bus_ss import Trace, ge, le, currents, bounded_current, inspect_strong, strong_closure, isolated_gap, OUTPUT_ENABLES
from phase3_p5_pvt_ownership_audit import Ownership

MODE_Q = ('_83_.Q','_84_.Q')
READ_Q = tuple('_75_.Q' if bit==0 else f'_{87+bit}_.A' for bit in range(8))
ACTIVE = {'read':dict(CSb=0.,OEb=0.,WEb=1.8), 'write':dict(CSb=0.,OEb=1.8,WEb=0.)}


def stimulus(operation, control, direction, mode, offset):
    require(operation in ACTIVE and control in CONTROLS and direction in ('rise','fall') and mode in ('setup','hold'), 'Invalid control arc')
    require(math.isfinite(offset) and -1000<=offset<=1000, 'Offset outside control pilot domain')
    before,after=(0.,1.8) if direction=='rise' else (1.8,0.)
    captured=after if mode=='setup' else before
    expected_active=captured==ACTIVE[operation][control]
    edge=data.CLOCK50_NS+(-1 if mode=='setup' else 1)*offset/1000
    return before,after,expected_active,edge


def vectors(pins):
    result=[*data.vectors(pins),*(f'v(xdut.{pins[label]})' for label in (*MODE_Q,*READ_Q))]
    require(len(set(result))==len(result),'Duplicate probe')
    return result


def make_deck(text,pins,operation,control,direction,mode,offset):
    before,after,active,edge=stimulus(operation,control,direction,mode,offset)
    original={line.split()[0]:parse_pwl(line)[1] for line in text.splitlines() if line.startswith('V_') and ' PWL(' in line}
    template=addr.make_deck(text,pins,0,'fall','setup',1000)
    write=operation=='write'
    lines=[]; changed=set()
    for line in template.splitlines():
        if line.startswith('V_') and ' PWL(' in line:
            prefix,points=parse_pwl(line); name=prefix.split()[0]; src=original[name]
            if name in ('V_ADDR0','V_ADDR1'):
                points=src
                changed.add(name)
            elif name[2:] in CONTROLS:
                key=name[2:]; live=ACTIVE[operation][key]
                initial=before if key==control else live
                points=[(t,v) for t,v in src if t<247.]
                points += [(247.,value_at(src,247.)),(247.05,initial)]
                if key==control:
                    points += [(edge-.025,before),(edge+.025,after),(254.,after),(254.05,live)]
                if not write and active and key=='CSb':
                    points += [(262.5,live),(262.55,1.8),(267.,1.8)]
                else:
                    points += [(267.,live)]
                points += [(t,v) for t,v in src if t>267.]
                changed.add(name)
            elif name=='V_HOST_EN' and not write:
                points=src; changed.add(name)
            elif name=='V_HOST_WEAK_EN' and not write:
                points=[(t,v) for t,v in src if t<246.5]
                points += [(246.5,1.8),(246.55,0.),(261.5,0.),(261.55,1.8),(266.5,1.8),(266.55,0.)]
                points += [(t,v) for t,v in src if t>266.55]; changed.add(name)
            elif re.fullmatch(r'V_WPAY[0-7]',name):
                bit=int(name[-1])
                if write and active:
                    # The write-address template updates row zero's probe word.
                    pass
                elif write:
                    points=src
                else:
                    probe_word=data.WORDS[0]^255 if active else data.WORDS[1]^255
                    value=data.rail(probe_word,bit)
                    points=[(t,v) for t,v in src if t<261.2]
                    points += [(261.2,value_at(src,261.2)),(261.25,value),(266.55,value)]
                    points += [(t,v) for t,v in src if t>266.55]
                changed.add(name)
            if points[-1][0]>data.STOP_NS:
                last=value_at(points,data.STOP_NS)
                points=[(t,v) for t,v in points if t<data.STOP_NS]+[(data.STOP_NS,last)]
            line=prefix+'PWL('+' '.join(f'{t:.9f}n {v:g}' for t,v in points)+')'
            parse_pwl(line)
        if line.startswith('.save '): line='.save '+' '.join(vectors(pins))
        elif line.startswith('wrdata waveform.dat '): line='wrdata waveform.dat '+' '.join(vectors(pins))
        lines.append(line)
    require(len(changed)==(13 if write else 15),'Unexpected source deck')
    return '\n'.join(lines)+'\n'


def measure(path,pins,operation,control,direction,mode,offset):
    before,after,active,edge=stimulus(operation,control,direction,mode,offset)
    write=operation=='write'
    names=['time',*vectors(pins)]; cols={name:i for i,name in enumerate(names)}; rows=[]; last=-1.
    with path.open() as stream:
        header=stream.readline().split(); indices=[header.index(name) for name in names]
        for line in stream:
            fields=line.split(); require(len(fields)==len(header),'Malformed waveform')
            instant=float(fields[0])*1e9; require(math.isfinite(instant) and instant>last,'Invalid waveform time'); last=instant
            if 189<=instant<=data.STOP_NS:
                values=tuple(float(fields[i]) for i in indices); require(all(math.isfinite(v) for v in values),'Nonfinite waveform'); rows.append(values)
    require(last>=data.STOP_NS-1e-6,'Incomplete waveform')
    for label in (*OUTPUT_ENABLES,*data.WL_LABELS,*MODE_Q,*READ_Q): cols[label]=cols[f'v(xdut.{pins[label]})']
    trace=Trace(rows,cols); owner=Ownership(trace,1.8)
    def level(name,high): return (ge if high else le)(cols[name],1.44 if high else .36)
    def word(value,labels=None):
        if labels is None: labels=tuple(f'v(DATA{i})' for i in range(8))
        return [level(label,bool(value&(1<<bit))) for bit,label in enumerate(labels)]
    def command(values): return [level(f'v({key})',value==1.8) for key,value in values.items()]
    def address(row): return [level(f'v(ADDR{i})',bool(row&(1<<i))) for i in (0,1)]
    def quiet(start,end):
        terms=[level('v(HOST_EN)',False),level('v(HOST_WEAK_EN)',False)]
        for bit in range(8):
            host,_,weak=currents(cols,bit,False); terms.extend([*bounded_current(host),*bounded_current(weak)])
        return trace.through(start,end,terms)
    def selection(start,row):
        others=[level(label,False) for i,label in enumerate(data.WL_LABELS) if i!=row]
        return dict(selected=trace.signal_window(start+.05,start+10,[level(data.WL_LABELS[row],True),*others],suffix=True),exclusive=trace.through(start+.05,start+10,others))
    def read(start,row,expected):
        rec=dict(row=row,expected=expected,stable=trace.through(start+10.95,start+11.4,word(expected)),address=trace.through(start+.05,start+11.4,address(row)),
                 host_quiet=quiet(start+.05,start+11.4),controls=trace.through(start+.05,start+11.4,command(ACTIVE['read'])),**selection(start,row))
        rec['passed']=all(rec[k] for k in ('stable','address','host_quiet','controls','selected','exclusive')); return rec
    clock=trace.edge('v(CLK)',249.9,250.15,.9,True)
    crossing=trace.edge(f'v({control})',edge-.075,edge+.075,.9,direction=='rise')
    actual=(clock-crossing if mode=='setup' else crossing-clock)*1000
    require(abs(actual-offset)<.1,'Measured offset differs from requested offset')
    initial=[read(190,0,data.WORDS[0]),read(230,1,data.WORDS[1])]
    readbacks=[read(270+20*i,i,addr.PAYLOAD if write and active and i==0 else value) for i,value in enumerate(data.WORDS)]
    prior={**ACTIVE[operation],control:before}; after_command={**ACTIVE[operation],control:after}
    controls_valid=(trace.through(247.05,edge-.025,command(prior)) and trace.through(edge+.025,254.,command(after_command))
                    and trace.through(254.05,259.95,command(ACTIVE[operation])))
    address_valid=trace.through(247.05,259.95,address(0))
    mode_valid=trace.through(254.5,259.95,[level(MODE_Q[0],write and active),level(MODE_Q[1],not write and active)])
    selected=selection(250,0) if active else dict(all_inactive=trace.through(250.05,260.,[level(label,False) for label in data.WL_LABELS]))
    expected_q=data.WORDS[0] if active and not write else data.WORDS[1]
    output_q=trace.through(260.95,261.4,word(expected_q,READ_Q))
    if write:
        closure=strong_closure(trace,248.5); opening=trace.edge('v(HOST_WEAK_EN)',248.4,248.5,.8,False)
        bridge=isolated_gap(trace,opening,closure['time_ns'])
        ownership=inspect_strong(trace,closure['time_ns'],259.95,payload_event=closure['time_ns'],payload=addr.PAYLOAD)
        ownership_valid=bool(bridge and ownership['isolated']); overlap=ownership['overlap']
        input_valid=trace.through(249.,259.95,word(addr.PAYLOAD)); public_result=True
        ownership.update(handoff_gap=bridge,host_closure=closure)
    else:
        input_valid=quiet(249.,261.4)
        public_result=trace.through(260.95,261.4,word(data.WORDS[0])) if active else trace.through(254.5,261.4,[level(label,True) for label in OUTPUT_ENABLES])
        probe_word=data.WORDS[0]^255 if active else data.WORDS[1]^255
        ownership=owner.probe(probe_word,261.55,262.5 if active else 261.55,266.5,drive_required=active)
        ownership_valid=ownership['status']=='PASS'; overlap=False
    fixture_valid=bool(all(r['passed'] for r in initial) and controls_valid and address_valid and input_valid
                       and all(r['host_quiet'] and r['controls'] and r['address'] for r in readbacks))
    function_valid=bool(mode_valid and all(selected.values()) and output_q and public_result and all(r['passed'] for r in readbacks))
    status='FAIL' if overlap or (fixture_valid and (not write or ownership_valid) and not function_valid) else 'PASS' if fixture_valid and function_valid and ownership_valid else 'INCONCLUSIVE'
    return dict(status=status,operation=operation,control=control,direction=direction,mode=mode,expected_active=active,
                requested_offset_ps=offset,measured_offset_ps=actual,clock50_ns=clock,control50_ns=crossing,fixture_valid=fixture_valid,
                controls_valid=controls_valid,address_valid=address_valid,input_valid=input_valid,mode_valid=mode_valid,selection=selected,
                output_q_valid=output_q,public_result=public_result,function_valid=function_valid,ownership_valid=ownership_valid,ownership=ownership,initial=initial,readbacks=readbacks)


def source_hashes():
    paths=[Path(__file__),Path(addr.__file__),Path(data.__file__),Path(__file__).with_name('phase3_p5_addr_matrix_v3.py'),Path(__file__).with_name('review_phase3_bus_ss.py'),Path(__file__).with_name('phase3_p5_pvt_ownership_audit.py')]
    return {p.name:sha(p) for p in paths}


def prepare(corner,operation,control,direction,mode,offset,output):
    source=SOURCE/corner; pre=json.loads((source/'preflight.json').read_text())
    require(pre['gate']=='READY' and pre['topology']=='PHYSICAL_V6_READY' and pre['corner']==corner.lower(),'Wrong source identity')
    require(pre['physical_pex_sha256']==PEX and pre['outputs']['binding.spice']==BINDING,'Wrong physical identity')
    require(all(sha(source/name)==digest for name,digest in pre['outputs'].items()),'Source hash mismatch')
    models=check_models(source); pins=json.loads((source/'probes.json').read_text()); fixture=json.loads((source/'fixture.json').read_text())
    require([(c['row'],c['expected']) for c in fixture['cycles'][13:17]]==list(enumerate(data.WORDS)) and fixture['cycles'][12]['operation']=='idle','Wrong source fixture')
    deck=make_deck((source/'bench.spice').read_text(),pins,operation,control,direction,mode,offset)
    output.mkdir(parents=True,exist_ok=False)
    for name in ('binding.spice','fabric.spice','model_hashes.json','probes.json'): shutil.copyfile(source/name,output/name)
    (output/'bench.spice').write_text(deck)
    data.write_json(output/'preflight.json',dict(status='PREPARED',corner=corner,operation=operation,control=control,direction=direction,mode=mode,offset_ps=offset,
        conditions={**pre['conditions'],'stop_ns':data.STOP_NS},physical_pex_sha256=PEX,binding_sha256=BINDING,
        source_preflight_sha256=sha(source/'preflight.json'),model_check=models,runner_hashes=source_hashes(),input_hashes={p.name:sha(p) for p in output.iterdir()},qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED'))


def validate(output):
    pre=json.loads((output/'preflight.json').read_text())
    require(pre['status']=='PREPARED' and pre['physical_pex_sha256']==PEX and pre['binding_sha256']==BINDING,'Wrong identity')
    require(pre['corner'] in data.CORNERS and sha(SOURCE/pre['corner']/'preflight.json')==pre['source_preflight_sha256'],'Source identity changed')
    stimulus(pre['operation'],pre['control'],pre['direction'],pre['mode'],pre['offset_ps'])
    require(pre['runner_hashes']==source_hashes() and sha(output/'binding.spice')==BINDING,'Runner or binding changed')
    require(all(sha(output/name)==digest for name,digest in pre['input_hashes'].items()),'Input hash mismatch')
    require(check_models(output)==pre['model_check'],'Model closure changed'); return pre


def audit(output):
    pre=validate(output); attempt=json.loads((output/'attempt.json').read_text())
    require(attempt['preflight_sha256']==sha(output/'preflight.json') and attempt['simulator_sha256']==sha(Path(NGSPICE)),'Attempt provenance mismatch')
    require((output/'exitcode.txt').read_text().strip()=='0','Simulator exit failure')
    log=(output/'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and not re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)',log,re.I|re.M),'Incomplete simulator log')
    result=measure(output/'waveform.dat',json.loads((output/'probes.json').read_text()),pre['operation'],pre['control'],pre['direction'],pre['mode'],pre['offset_ps'])
    result.update(corner=pre['corner'],qualification='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',preflight_sha256=sha(output/'preflight.json'),waveform_sha256=sha(output/'waveform.dat'),log_sha256=sha(output/'ngspice.log')); return result


def run(output,timeout):
    validate(output); require(timeout>0,'Invalid timeout'); command=[NGSPICE,'-n','-b','bench.spice']
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        require(not any((output/name).exists() for name in ('attempt.json','ngspice.log','exitcode.txt','waveform.dat','audit.json')),'Existing attempt')
        data.write_json(output/'attempt.json',dict(command=command,timeout_s=timeout,preflight_sha256=sha(output/'preflight.json'),simulator_sha256=sha(Path(NGSPICE)),started_unix_s=time.time()))
        with (output/'ngspice.log').open('xb') as log:
            try: code=subprocess.run(command,cwd=output,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=timeout,env={**os.environ,'OMP_NUM_THREADS':'1'}).returncode
            except subprocess.TimeoutExpired: code=124
        with (output/'exitcode.txt').open('x') as stream: stream.write(f'{code}\n')
        require(code==0,f'Simulator exit code {code}'); data.write_json(output/'audit.json',audit(output))


def main():
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest='action',required=True)
    p=sub.add_parser('prepare'); p.add_argument('corner',choices=data.CORNERS); p.add_argument('operation',choices=ACTIVE); p.add_argument('control',choices=CONTROLS); p.add_argument('direction',choices=('rise','fall')); p.add_argument('mode',choices=('setup','hold')); p.add_argument('offset',type=float); p.add_argument('output',type=Path)
    p=sub.add_parser('run'); p.add_argument('output',type=Path); p.add_argument('--timeout-s',type=int,default=14400)
    p=sub.add_parser('audit'); p.add_argument('output',type=Path)
    args=parser.parse_args()
    if args.action=='prepare': prepare(args.corner,args.operation,args.control,args.direction,args.mode,args.offset,args.output)
    elif args.action=='run': run(args.output,args.timeout_s)
    else: print(json.dumps(audit(args.output)))


if __name__=='__main__': main()

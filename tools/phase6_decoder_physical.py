#!/usr/bin/env python3
"""Standalone exact-transistor decoder routing experiment for Phase 6."""
from __future__ import annotations

import argparse
from collections import defaultdict
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

from phase6_array_physical import receipt
from phase6_decoder_devices import terminals
from phase6_decoder_electrical import circuit, LEAF
from run_direct_abutment import ROOT, helpers, physical_checks, sha
from run_phase2_physical_pilot import normal_mos

LOW = ROOT/'build/phase6_decoder_inputs_20261129/row_decoder.mag'
DEVICES = ROOT/'build/phase6_decoder_devices_20261129/v3'
VIA45 = '''proc via45 {x y} {
    rect metal4 [expr {$x-140}] [expr {$y-140}] [expr {$x+140}] [expr {$y+140}]
    rect metal5 [expr {$x-180}] [expr {$y-200}] [expr {$x+180}] [expr {$y+200}]
    box values [expr {$x-118}] [expr {$y-118}] [expr {$x+118}] [expr {$y+118}]
    contact via4
}'''


def reference(depth, top):
    source = circuit(depth).splitlines()
    ports = source[0].split()[2:]
    leaf = LEAF.read_text().splitlines()
    formal = next(line.split()[2:] for line in leaf if line.startswith('.subckt '))
    bindings = dict(zip(formal, source[1].split()[1:-1], strict=True))
    cards = []
    for line in leaf:
        if line.startswith('X'):
            fields = line.split()
            nodes = [bindings.get(net, 'low_'+net) for net in fields[1:5]]
            cards.append('XLOW_'+fields[0][1:]+' '+' '.join(nodes+fields[5:]))
    upper = [line.split() for line in source[2:] if line.startswith('X')]
    text = '\n'.join(['.subckt '+top+' '+' '.join(ports), *cards,
                      *[' '.join(card) for card in upper], '.ends '+top])+'\n'
    normalized, count = normal_mos(text, top)
    assert len(cards)==33 and count==33+len(upper)
    return normalized, ports, upper, count


def layout(top, ports, upper):
    lines = ['snap internal','path search +.',f'load {top}',helpers(),VIA45,
             'getcell row_decoder child 0 0 parent 0 0']
    tracks = defaultdict(list)
    def escape(net, x, y, dest):
        if x != dest:
            lines.append(f'rect metal4 {min(x,dest)-48} {y-48} {max(x,dest)+48} {y+48}')
        tracks[net].append((dest,y))
    # Lower ports escape to progressively shorter left-side tracks, preserving
    # the order of the original M3 pin rows. Lane outputs escape straight up.
    for idx,(net,y) in enumerate((('VSS',-1700),('A0',200),('A1',500),('VDD',1700),('PCLK',3200))):
        lines.append(f'promote34 500 {y}')
        escape(net,500,y,-3600+idx*650)
    for idx,x in enumerate((8800,12100,16500,19800)):
        lines.append(f'promote34 {x} 2600')
        escape(f'L{idx}',x,2600,x)
    for idx,card in enumerate(upper):
        kind='p' if '__pfet_' in card[5] else 'n'
        width=int(float(re.search(r'\bW=([\d.]+)', ' '.join(card), re.I)[1]))
        x=24000+idx*2400
        lines.append(f'getcell decoder_mos_{kind}{width} child 0 0 parent {x} 0')
        for (pin,(dx,y)),net in zip(terminals(kind,width).items(),card[1:5],strict=True):
            escape(net,x+dx,y,x+{'D':-600,'G':0,'S':600,'B':1200}[pin])
    # One horizontal M5 bus per net, with disjoint vertical M4 access tracks.
    # Bus lengths are limited to the actual endpoints; this layout is a
    # connectivity pilot and requires PEX before electrical qualification.
    locations={}
    for idx,(net,points) in enumerate(tracks.items()):
        y=7000+idx*800
        xs=[x for x,_ in points]
        for x,start in points:
            lines += [f'rect metal4 {x-48} {start} {x+48} {y}',f'via45 {x} {y}']
        lines.append(f'rect metal5 {min(xs)-220} {y-200} {max(xs)+220} {y+200}')
        locations[net]=(min(xs),y)
    for idx,net in enumerate(ports):
        x,y=locations[net]
        lines += [f'box values {x-10} {y-10} {x+10} {y+10}',f'label {net} center metal5',f'port make {idx+1} n']
    return '\n'.join(lines)+'\n', {net:locations[net] for net in ports}


def generate(depth,output,compact=False,power_stripes=False):
    output.mkdir(parents=True,exist_ok=False)
    top=f'decoder_{depth}'
    build=Path(tempfile.mkdtemp(prefix=top+'-',dir=ROOT/'build/direct_abutment'))
    result=dict(status='FAIL',depth=depth,scope='standalone exact-transistor decoder; routing pilot')
    try:
        if sha(LOW)!='7073e936176c2e0f887bee8b41dce13621860a23b3da937d9dcf61d0f858eb38':
            raise ValueError('Frozen v6 decoder input hash mismatch')
        shutil.copyfile(LOW,build/'row_decoder.mag')
        inputs={str(LOW):sha(LOW),str(LEAF):sha(LEAF),str(Path(__file__)):sha(Path(__file__))}
        for folder in sorted(DEVICES.iterdir()):
            report=json.loads((folder/'results.json').read_text())
            if report['status']!='PASS_NATIVE_DECODER_MOS':
                raise ValueError(f'Unqualified device {folder}')
            mag=folder/f'decoder_mos_{folder.name}.mag'
            if sha(mag)!=report['artifacts'][mag.name]:
                raise ValueError(f'Modified device {mag}')
            shutil.copyfile(mag,build/mag.name)
            inputs[str(mag)]=sha(mag)
        ref,ports,upper,count=reference(depth,top)
        if compact or power_stripes:
            from phase6_decoder_rows import compact_layout
            source = Path(__file__).with_name('phase6_decoder_rows.py')
            inputs[str(source)] = sha(source)
            result['placement'] = 'row_slices'
            result['power_stripes'] = power_stripes
            script,points = compact_layout(top,ports,upper,power_stripes)
        else:
            script,points=layout(top,ports,upper)
        result.update(inputs=inputs,port_locations_internal=points)
        (output/'reference.spice').write_text(ref)
        (build/'generate.tcl').write_text(script)
        result.update(physical_checks(build,top,ports,count,output),status='PASS_NATIVE_DECODER')
    except Exception as exc:
        result['error']=f'{type(exc).__name__}: {exc}'
        result['build_directory']=str(build.relative_to(ROOT))
    receipt(output,result)
    print(result['status'],result.get('error',''),output)
    return result['status']=='PASS_NATIVE_DECODER'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth',type=int,choices=(8,16,32))
    parser.add_argument('output',type=Path)
    parser.add_argument('--compact',action='store_true',help='Align decoded outputs to the WL driver pitch')
    parser.add_argument('--power-stripes',action='store_true',help='Use compact rows with 2.2 um M4 supply trunks')
    args=parser.parse_args()
    output=(ROOT/args.output).resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        raise SystemExit(0 if generate(args.depth,output,args.compact,args.power_stripes) else 1)

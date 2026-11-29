#!/usr/bin/env python3
"""Create exact-width SKY130A MOS tiles for the experimental row decoder."""
from __future__ import annotations

import argparse
import fcntl
from pathlib import Path
import tempfile

from phase6_array_physical import receipt
from run_direct_abutment import ROOT, helpers, physical_checks, sha
from run_phase2_physical_pilot import normal_mos

SPECS = (('n',1),('n',2),('n',3),('n',4),('p',2))


def terminals(kind,width):
    return {'D':(-300,-360),'G':(0,width*100+(28 if kind=='p' else 24)+520),
            'S':(300,-360),'B':(600,-width*100-(131 if kind=='p' else 126)-360)}


def geometry(kind,width,top):
    gen = f'sky130::sky130_fd_pr__{kind}fet_01v8'
    pins=terminals(kind,width)
    body_y=pins['B'][1]+360
    gate_y=pins['G'][1]-520
    lines=['snap internal','path search +.',f'load {top}',helpers(),'box values 0 0 0 0',
           f'set params [dict merge [{gen}_defaults] [dict create w {width} l 0.15 topc 1 botc 0 viagb 100]]',
           f'{gen}_draw $params','rect metal1 -334 -34 -21 34','rect metal1 21 -34 334 34',
           f'rect metal1 -34 {body_y-34} 634 {body_y+34}',
           f'rect metal1 -29 {gate_y} 29 {gate_y+160}']
    for idx,(pin,(x,y)) in enumerate(pins.items()):
        direction=1 if pin=='G' else -1
        first=y-360*direction
        second=y-180*direction
        lines += [f'via12 {x} {first}',
                  f'rect metal2 {x-34} {min(first,second)} {x+34} {max(first,second)}',
                  f'via23 {x} {second}',
                  f'rect metal3 {x-48} {min(second,y)} {x+48} {max(second,y)}',
                  f'promote34 {x} {y}',
                  f'box values {x-10} {y-10} {x+10} {y+10}',f'label {pin} center metal4',f'port make {idx+1} n']
    return '\n'.join(lines)+'\n'


def generate(kind,width,out):
    out.mkdir(parents=True,exist_ok=False)
    top=f'decoder_mos_{kind}{width}'
    build=Path(tempfile.mkdtemp(prefix=top+'-',dir=ROOT/'build/direct_abutment'))
    result=dict(status='FAIL',kind=kind,width_um=width,length_um=.15,terminals=terminals(kind,width))
    try:
        ref,_=normal_mos(f'.subckt {top} D G S B\nX1 D G S B sky130_fd_pr__{kind}fet_01v8 w={width} l=.15\n.ends\n',top)
        (out/'reference.spice').write_text(ref)
        (build/'generate.tcl').write_text(geometry(kind,width,top))
        result.update(physical_checks(build,top,list(terminals(kind,width)),1,out),status='PASS_NATIVE_DECODER_MOS')
    except Exception as exc:
        result['error']=f'{type(exc).__name__}: {exc}'
    receipt(out,result)
    print(result['status'],result.get('error',''),out)
    return result['status'].startswith('PASS')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    output=(ROOT/args.output).resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        success=[generate(kind,width,output/f'{kind}{width}') for kind,width in SPECS]
        raise SystemExit(0 if all(success) else 1)

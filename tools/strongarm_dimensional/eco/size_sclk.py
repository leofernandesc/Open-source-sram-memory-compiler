"""Estimate the SCLK edge ECO with TT NLDM and the archived RC/TT reference."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

import numpy as np


def tables(text, name, pin):
    cell = re.search(rf'(?ms)^    cell \("sky130_fd_sc_hd__{name}"\) \{{(.*?)(?=^    cell |\Z)', text)[1]
    for timing in cell.split('            timing () {')[1:]:
        if f'related_pin : "{pin}"' in timing and 'cell_rise (' in timing:
            return {key: [np.asarray([float(v) for v in row.split(',')]) for row in
                          re.findall(r'"([0-9., e+-]+)"', re.search(rf'{key} \([^\n]*\) \{{([^}}]+)',timing)[1])]
                    for key in ('cell_rise','cell_fall','rise_transition','fall_transition')}
    raise ValueError(f'Arco ausente: {name}.{pin}')


def lookup(table, slew, load_ff):
    x, y, *values = table
    if not x[0]<=slew<=x[-1] or not y[0]<=load_ff/1000<=y[-1]:
        raise ValueError('Slew/capacitância fora da tabela TT.')
    return float(np.interp(slew,x,[np.interp(load_ff/1000,y,row) for row in values]))


def phase_wire_loads(path):
    parent = {}
    def find(n):
        parent.setdefault(n,n)
        while n!=parent[n]:
            parent[n]=parent[parent[n]]
            n=parent[n]
        return n
    caps = []
    for line in (path/'extracted_rc.spice').read_text().splitlines():
        if line.startswith('R'):
            _,a,b,*_=line.split()
            parent[find(a)]=find(b)
        elif line.startswith('C'):
            _,a,b,v,*_=line.split()
            ff=float(v[:-1])*{'a':.001,'f':1,'p':1000}[v[-1]] if v[-1].isalpha() else float(v)*1e15
            caps.append((a,b,ff))
    totals=defaultdict(float)
    for a,b,ff in caps:
        ia,ib=find(a),find(b)
        if ia!=ib:
            totals[ia]+=ff
            totals[ib]+=ff
    aliases={b:a for a,b in re.findall(r'(?m)^equiv "([^"]+)" "([^"]+)"$',(path/'phase3_rc_flat.ext').read_text())}
    nodes=[]
    for i in range(12806,12826):
        label=f'Xmapped{i}.Y'
        for n in (label,aliases.get(label,'')):
            at=next((p for p in parent if p==n or p.startswith(n+'.')),None)
            if at:
                nodes.append(totals[find(at)])
                break
        else:
            raise ValueError(f'Nó ausente: {label}')
    return nodes


def size(reference, liberty):
    tt=reference/'tt'
    read=lambda path: json.loads(path.read_text())
    manifest=read(tt/'receipt.json')['files']
    for name in ('internal.dat','observations.json'):
        if hashlib.sha256((tt/name).read_bytes()).hexdigest()!=manifest[name]:
            raise ValueError(f'Onda de referência divergente: {name}')
    cfg=read(tt/'observations.json')
    table=np.loadtxt(tt/'internal.dat',skiprows=1)
    t=table[:,0]*1e9
    def signal(name):
        return table[:,1+cfg['internal'].index(f'v({cfg["labels"][name]})')]
    def edge(name, level=.9, rising=True):
        y=signal(name)
        ok=(y[:-1]<level)&(y[1:]>=level) if rising else (y[:-1]>=level)&(y[1:]<level)
        i,=np.flatnonzero(ok & (t[:-1]>50)&(t[1:]<69))
        return float(t[i]+(level-y[i])*(t[i+1]-t[i])/(y[i+1]-y[i]))
    slews={e:abs(edge('sclk_phase',1.44,e)-edge('sclk_phase',.36,e)) for e in (True,False)}
    phase_fall=edge('sclk_phase',rising=False)
    load=read(reference/'pex_verified/parasites.json')['eco']['controls']['SCLK']['incident_ff']
    wire=phase_wire_loads(reference/'pex_verified')
    q=np.percentile(wire,[10,50,90])
    inv=tables(liberty,'inv_1','A')
    old=tables(liberty,'and2_4','B')
    rise_gate=tables(liberty,'and3_4','C')
    fall_gate=tables(liberty,'and3_4','B')
    def chain(start_slew,rising,pairs,w):
        total=0
        for stage in range(2*pairs):
            rising=not rising
            transition='rise' if rising else 'fall'
            cap=w+(2.407 if stage==2*pairs-1 else 2.302)
            total+=lookup(inv['cell_'+transition],start_slew,cap)
            start_slew=lookup(inv[transition+'_transition'],start_slew,cap)
        return total,start_slew
    up=edge('sclk_local0')
    down=edge('sclk_local0',rising=False)
    post_precharge=edge('prech',rising=False)
    capture=edge('output_capture_clk0')
    candidates=[]
    for pairs in range(1,33):
        spread=[]
        down_raw=[]
        for w in q:
            delay,slew=chain(slews[True],True,pairs,w)
            spread.append(up+delay+lookup(rise_gate['cell_rise'],slew,load)
                          -lookup(old['cell_rise'],slews[True],load))
            down_raw.append(down+chain(slews[False],False,pairs,w)[0])
        candidates.append(dict(pairs=pairs,sclk_rise_ns=spread,unclamped_fall_ns=down_raw))
    choice=min(candidates,key=lambda c:abs(56.5-c['sclk_rise_ns'][1]))
    clipped_fall=down+lookup(fall_gate['cell_fall'],slews[False],load)-lookup(old['cell_fall'],slews[False],load)
    return dict(selected=choice,wire_ff_q10_q50_q90=q.tolist(),sclk_net_incident_ff=load,
                phase_slew_ns={'rise':slews[True],'fall':slews[False]},simulated_phase_fall_ns=phase_fall,
                archived_sclk50_ns={'rise':up,'fall':down},prech_fall_ns=post_precharge,
                predicted_clamped_fall_ns=clipped_fall,capture50_ns=capture,
                estimated_resolution_window_ns=[capture-x for x in reversed(choice['sclk_rise_ns'])],
                differential_min_v={str(ns):min(float(np.interp(ns,t,signal(f'bl{i}')-signal(f'blb{i}'))*
                               (2*((0xA4>>i)&1)-1)) for i in range(8)) for ns in (55.75,56,57)},
                source_hashes={key:manifest[key] for key in ('internal.dat','observations.json')},
                candidates=candidates)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference',type=Path)
    p.add_argument('liberty',type=Path)
    a=p.parse_args()
    print(json.dumps(size(a.reference,a.liberty.read_text()),indent=2))

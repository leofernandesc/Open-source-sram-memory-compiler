"""Seal coordinated 8x8 identity and derive bounded nominal metrics offline."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from corner_checks import Trace, LOW, MID, HIGH

ROOT=Path(__file__).resolve().parents[3]
PH=ROOT/'build/phase3'
PHYS=PH/'sram8x8_clock_eco_coordinated'
RUN=PH/'sram8x8_clock_eco_coordinated_regression_continuous'
OUT=PH/'sram8x8_coordinated_closure'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text())


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def audit_files(root, files):
    for name,h in files.items():
        require(sha(root/name)==h,name)


def table(name, rows):
    with (OUT/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def geometric(path):
    graph=defaultdict(set)
    caps=[]
    for line in path.read_text().splitlines():
        fields=line.split(';')[0].split()
        if not fields:
            continue
        name=fields[0]
        if name=='.subckt':
            pins=fields[2:]
        if name[0] in 'RC' and len(fields)==4:
            _,a,b,value=fields
            if name[0]=='R':
                graph[a].add(b)
                graph[b].add(a)
            elif name[0]=='C':
                scale={'f':1,'p':1000,'a':.001}.get(value[-1].lower())
                ff=float(value[:-1])*scale if scale else float(value)*1e15
                caps.append((a,b,ff))
    require(len(pins)==17,'public pins')
    rows=[]
    for pin in pins:
        nodes,stack=set(),[pin]
        while stack:
            n=stack.pop()
            if n not in nodes:
                nodes.add(n)
                stack.extend(graph[n]-nodes)
        require(nodes.intersection(pins)=={pin},pin)
        boundary=[v for a,b,v in caps if (a in nodes)!=(b in nodes)]
        rows.append(dict(pin=pin,resistive_nodes=len(nodes),boundary_ff=sum(boundary),
                         boundary_cards=len(boundary)))
    return rows


def extract(case, verdict, digest):
    cfg=load(case/'observations.json')
    wave=Trace(case/'waveform.dat')
    require(abs(wave.t[-1]-690)<1e-6,'horizon')
    rows,bits=[],[]
    for index,c in enumerate(verdict['cycles']):
        if c['operation']!='read':
            continue
        r=c['rise_ns']
        v=cfg['vectors']
        rise,=wave.edges(v['clk'],r-1,r+1)
        fall,=wave.edges(v['clk'],r+9,r+11,False)
        pclk,=wave.edges(v['pclk'],r,r+12)
        ready=wave.valid_since(v['readq'],r,pclk,1)
        end=r+15
        same=dict(corner=case.name,cycle=index,address=c['address'],word=c['expected'],waveform_sha256=digest)
        latest=[]
        for lane in c['lanes']:
            b=lane['bit']
            expected=(c['expected']>>b)&1
            data=v[f'data{b}']
            _, enable=wave.window(v[f'te{b}'],fall-.25,end)
            enabled=bool(enable.max()<=LOW)
            valid=wave.valid_since(data,fall,end,expected)
            cap=lane['capture_ns']
            if valid is not None and enabled:
                latest.append(max(valid,cap))
            direction='rise' if expected else 'fall'
            first=[wave.edges(data,fall,end,bool(expected),threshold)
                   for threshold in ((LOW,MID,HIGH) if expected else (HIGH,MID,LOW))]
            prior=wave.bounds(data,fall-.25,fall,1-expected)['passed']
            delay=slew=None
            status='NO_CLEAN_CAPTURED_TRANSITION'
            if (prior and enabled and valid is not None and all(len(x)==1 for x in first)
                    and cap<=first[0][0]<first[1][0]<first[2][0] and valid<=first[2][0]+1e-6):
                delay=first[1][0]-fall
                slew=first[2][0]-first[0][0]
                status='MEASURED'
            elif enabled and wave.bounds(data,fall-.25,end,expected)['passed']:
                status='STABLE_NO_EDGE'
            bits.append(same | dict(bit=b,expected=expected,direction=direction,status=status,
                       clk_to_data_ns=delay,slew_ns=slew,wl_to_sclk_ns=lane['sclk_ns']-lane['wl_ns'],
                       sclk_to_capture_ns=cap-lane['sclk_ns'],d_before_capture_ns=lane['d_margin_ns'],
                       precharge_gap_ns=lane['precharge_margin_ns'],signed_bl_diff_v=lane['bl_diff_v']))
        rows.append(same | dict(clk_up_ns=rise,clk_down_ns=fall,
                    access_ns=max(latest)-rise if len(latest)==8 else None,
                    fall_to_word_ns=max(latest)-fall if len(latest)==8 else None,
                    readq_to_pclk_ns=pclk-ready if ready is not None else None))
    return rows,bits


def main():
    physical=load(PHYS/'physical/results.json')
    pex=load(PHYS/'pex/audit.json')
    freeze=load(RUN/'freeze.json')
    audit_files(PHYS/'physical',physical['artifacts'])
    audit_files(PHYS,freeze['frozen'])
    gds=physical['artifacts']['sram_8x8_wrapper.gds']
    require(gds==pex['gds_sha256']==freeze['gds_sha256'],'GDS mismatch')
    require(sha(PHYS/'pex/extracted_rc.spice')==pex['extracted_sha256'],'PEX mismatch')
    audit_files(ROOT,freeze['scripts'])
    caps=geometric(PHYS/'pex/extracted_rc.spice')
    OUT.mkdir(exist_ok=True)
    words,lanes,stats=[],[],{}
    for corner in ('SS','FF','TT'):
        case=RUN/corner
        receipt=load(case/'receipt.json')
        audit_files(case,receipt['files'])
        require(receipt['status']=='TRANSIENT_COMPLETED','simulation')
        require(sha(case/'manifest.json')==freeze['manifests'][corner],'corner manifest')
        verdict=load(case/'verdict.json')
        require(verdict['receipt_sha256']==sha(case/'receipt.json') and
                verdict['status']=='PASS_REGRESSION' and verdict['read_polarities']==128
                and len(verdict['cycles'])==34 and all(c['passed'] for c in verdict['cycles'])
                and len(verdict['ownership'])==8 and all(c['passed'] for c in verdict['ownership']),'functional verdict')
        digest=receipt['files']['waveform.dat']
        w,b=extract(case,verdict,digest)
        words.extend(w)
        lanes.extend(b)
        def ranges(items,keys):
            values={k:[r[k] for r in items if r[k] is not None] for k in keys}
            return {k:dict(n=len(a),min=min(a),max=max(a)) for k,a in values.items() if a}
        stats[corner]=dict(cycles=34,bitcell_polarities=128,read_status=Counter(b0['status'] for b0 in b),
                           wall_s=load(case/'result.json')['wall_s'],waveform_sha256=digest,
                           verdict_sha256=sha(case/'verdict.json'),receipt_sha256=sha(case/'receipt.json'),
                           word=ranges(w,['access_ns','fall_to_word_ns','readq_to_pclk_ns']),
                           bit=ranges(b,['clk_to_data_ns','slew_ns','wl_to_sclk_ns','sclk_to_capture_ns',
                                        'd_before_capture_ns','precharge_gap_ns','signed_bl_diff_v']))
    table('reads.csv',words)
    table('bits.csv',lanes)
    table('geometric_caps.csv',caps)
    result=dict(candidate='sram8x8_clock_eco_coordinated',state='FROZEN_FOR_DIMENSIONAL_CONTINUITY',
                gds_sha256=gds, footprint_um=physical['footprint_um'],
                lec=physical['verification'],pex=pex, binding_sha256=freeze['binding_sha256'],
                eco=load(PHYS/'preparation.json')['eco'],simulator_sha256=freeze['simulator_sha256'],
                conditions=dict(vdd_v=1.8,temp_c=27,period_ns=20,duty_cycle=.5,
                                threshold_v=[LOW,MID,HIGH]),
                corners=stats, functional=dict(cycles=102,bitcell_polarities=384),
                definition=dict(access='CLK rising 50% to later of last local capture and DATA word stable at 20/80% through CLK rise +15ns. Output enabled from CLK fall -0.25ns.',
                    propagation='CLK falling 50% to unique DATA 50%, previously opposite, thresholds ordered after local capture.',
                    slew='Unique DATA 20 to 80% or 80 to 20%, same validity guards.',
                    caps='Sum of C cards crossing the boundary of each R-connected component. Coupling may contribute to both pins, no effective cin.'))
    (OUT/'freeze.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main()

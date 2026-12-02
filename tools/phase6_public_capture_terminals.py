#!/usr/bin/env python3
"""Bind public capture waveforms to MOS terminals within placed cells."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import shlex

import numpy as np

from phase3_rc_extraction import logical_cards, sha256
from phase6_public_capture_analysis import edges
from phase6_public_fixture import validate
from phase6_public_internal_probe import check, load, read_wave


def key(model, bulk, gate, source, drain):
    return model, bulk, gate, tuple(sorted((source, drain)))


def extract_devices(ext):
    devices = defaultdict(list)
    for line in ext.splitlines():
        if not line.startswith('device msubckt '):
            continue
        v = shlex.split(line)
        check(len(v) == 19, 'Unsupported extracted MOS record')
        devices[key(v[2],v[9],v[10],v[13],v[16])].append((int(v[3]),int(v[4]),int(v[7][2:]),int(v[8][2:])))
    return devices


def cell_boxes(stream):
    layout = (stream/'final.def').read_text()
    lef = (stream/'used.lef').read_text()
    dbu, = re.findall(r'UNITS DISTANCE MICRONS (\d+) ;',layout)
    sizes = {name:(float(w),float(h)) for name,w,h in re.findall(r'(?ms)^MACRO (\S+)\s+.*?^\s*SIZE\s+([\d.]+)\s+BY\s+([\d.]+)\s*;',lef)}
    boxes = {}
    for name,cell,x,y,orientation in re.findall(r'(?m)^\s*- (Xmapped\d+) (\S+) \+ PLACED \( (\d+) (\d+) \) (\S+) ;',layout):
        if cell not in sizes:
            continue
        check(orientation in ('N','FS','FN','S'),f'Unexpected orientation {name}')
        x,y = int(x)/int(dbu),int(y)/int(dbu)
        w,h = sizes[cell]
        boxes[name] = (x,y,x+w,y+h)
    return boxes


def bounds(wave, columns, group, start, stop):
    times = wave[:, 0] * 1e9
    check(times[0] <= start <= stop <= times[-1], "Capture interval outside waveform")
    indices = [columns[v] for v in group["vectors"]]
    native = wave[np.ix_((times >= start) & (times <= stop), indices)]
    boundaries = [[np.interp(t, times, wave[:, i]) for i in indices] for t in (start, stop)]
    values = np.vstack([native, boundaries])
    return dict(min_v=float(values.min()), max_v=float(values.max()),
                logic=1 if values.min() >= 1.44 else 0 if values.max() <= .36 else None)

def mos_key(card):
    params = dict(v.split("=", 1) for v in card[6:])
    return (*key(card[5], card[4], card[2], card[1], card[3]),
            round(float(params["l"])/.005), round(float(params["w"])/.005))

def report(pex, stream, folder, output):
    proof, physical = load(pex/'manifest.json'), load(stream/'results.json')
    info,plan = validate(folder)
    internal,receipt = load(folder/'internal_audit.json'),load(folder/'receipt.json')
    check(proof['status']=='PASS_PUBLIC_RC_STRUCTURE' and physical['status']=='PASS_PUBLIC_STREAM_DRC_LVS' and
          sha256(stream/'results.json')==proof['source_receipt_sha256'] and
          sha256(pex/'manifest.json')==info['physical_identity']['pex_receipt_sha256'] and
          proof['gds_sha256']==physical['public_gds_sha256']==info['physical_identity']['gds_sha256'], 'Physical source chain mismatch')
    for base,record in ((pex,proof),(stream,physical),(folder,internal)):
        for n,d in record['artifacts'].items():
            check(sha256(base/n)==d,f'Artifact mismatch {n}')
    check(receipt['returncode']==0 and receipt['manifest_sha256']==sha256(folder/'manifest.json')==internal['manifest_sha256'] and
          internal['public_audit_sha256']==sha256(folder/'audit.json') and load(folder/'audit.json')['receipt_sha256']==sha256(folder/'receipt.json') and
          receipt['waveform_sha256']==sha256(folder/'waveform.dat') and receipt['log_sha256']==sha256(folder/'ngspice.log'), 'Unverified capture receipt')
    for n,d in receipt['checkpoint_sha256'].items():
        check(sha256(folder/n)==d, f'Checkpoint mismatch {n}')
    cap = [c.split() for c in logical_cards((pex/'c_only_restored.spice').read_text()) if c.startswith('X')]
    rc = {c.split()[0]:c.split() for c in logical_cards((pex/'rc_restored.spice').read_text()) if c.startswith('X')}
    check(len(cap)==len(rc)==proof['raw_extraction']['mos'], 'MOS count differs')
    cards_by_key = defaultdict(list)
    for card in cap:
        cards_by_key[mos_key(card)].append(card[0])
    ext = extract_devices((pex/'phase3_rc_flat.ext').read_text())
    boxes = cell_boxes(stream)
    node_map = load(folder/'probe_map.json')['nodes']
    probes = load(folder/'internal_probes.json')
    wave = read_wave(folder/'internal.dat',probes['vectors'])
    columns = {v:i for i,v in enumerate(probes['vectors'],1)}
    def terminals(group,instance,gate_only=False):
        x0,y0,x1,y1=boxes[instance]
        matches=[]
        for c in cap:
            indices=[i for i in ([2] if gate_only else [1,2,3]) if c[i]==group['c_only_net']]
            if not indices:
                continue
            params=dict(v.split('=',1) for v in c[6:])
            positions=[p for p in ext[key(c[5],c[4],c[2],c[1],c[3])] if
                       abs(p[2]*.005-float(params['l']))<1e-9 and abs(p[3]*.005-float(params['w']))<1e-9]
            inside=[p for p in positions if x0<=p[0]*.005<x1 and y0<=p[1]*.005<y1]
            if not inside:
                continue
            equivalent_cards = cards_by_key[mos_key(c)]
            check(len(inside)==len(positions)==len(equivalent_cards),
                  f'Ambiguous device location {c[0]} in {instance}: {len(inside)}/{len(positions)} positions, {len(equivalent_cards)} cards')
            for i in indices:
                node=rc[c[0]][i]
                check(node in group['rc_nodes'],f'Missing RC terminal {node}')
                vector=group['vectors'][group['rc_nodes'].index(node)]
                check(vector in columns and node_map[node] in vector, f'Missing capture vector {node}')
                matches.append(dict(mos=c[0],terminal=i,rc_node=node,vector=vector,candidate_positions_um=[[v*.005 for v in p[:2]] for p in inside], equivalent_cards=equivalent_cards, unique_position=len(inside)==1))
        check(matches,f'No MOS terminals for {instance} {group["c_only_net"]}')
        return dict(instance=instance,terminals=matches,vectors=sorted({m['vector'] for m in matches}))
    results=[]
    for bit in probes['bits']:
        i=bit['bit']; g=bit['groups']
        wff=f'Xmapped{12708+i}'; rff=f'Xmapped{12716+i}'; mux=f'Xmapped{12686+i}'
        spec={'write_clk':('WRITE_CAPTURE_CLK',wff,True),'write_d':('WRITE_CAPTURE_D',wff,True),
              'write_q':('WRITE_DATA',wff,False),'write_select':('WRITE_CAPTURE_SELECT',mux,True),
              'write_input':('INPUT_PORT',mux,False),'read_clk':('READ_CAPTURE_CLK',rff,True),
              'read_d':('READ_CAPTURE_D',rff,True),'read_q':('READ_CAPTURE_Q',rff,False)}
        resolved={n:terminals(g[k],instance,gate) for n,(k,instance,gate) in spec.items()}
        result=dict(bit=i,groups=resolved)
        for stage,lo,hi in [('write',28,35),('read',55,65)]:
            times={v:edges(wave,columns[v],lo,hi) for v in resolved[stage+'_clk']['vectors']}
            rise=[e['time_ns'] for es in times.values() for e in es if e['upward']]
            check(rise,f'Missing {stage} clock crossing bit {i}')
            envelope=[min(rise),max(rise)]
            result[stage]=dict(clock_edges=times,clock_envelope_ns=envelope,values_at_clock={n:bounds(wave,columns,group,*envelope) for n,group in resolved.items() if n.startswith(stage) and n!=stage+'_clk'},guard_values={n:bounds(wave,columns,group,envelope[0]-.25,envelope[1]+.25) for n,group in resolved.items() if n.startswith(stage) and n!=stage+'_clk'})
        results.append(result)
        print(i,'write',result['write']['clock_envelope_ns'],result['write']['values_at_clock'],'read',result['read']['clock_envelope_ns'],result['read']['values_at_clock'])
    report=dict(status='DIAGNOSTIC_ONLY',qualification='NOT_CHARACTERIZED',coordinate_um_per_ext_unit=.005,guard_ns=.25,pex_manifest_sha256=sha256(pex/'manifest.json'),stream_receipt_sha256=sha256(stream/'results.json'),internal_audit_sha256=sha256(folder/'internal_audit.json'),runner_sha256=sha256(Path(__file__)),bits=results)
    with output.open('x') as f:
        json.dump(report,f,indent=2,allow_nan=False); f.write('\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('pex','stream','folder','output'):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    report(args.pex,args.stream,args.folder,args.output)

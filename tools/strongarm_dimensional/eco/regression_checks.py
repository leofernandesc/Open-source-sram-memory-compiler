"""Causal and coverage checks for the frozen eight-row regression."""
from collections import defaultdict
import numpy as np
from corner_checks import Trace


def schedule():
    words=[(0xA4+29*i)&255 for i in range(8)]
    ops=[('idle',0,0)]
    for invert in (0,255):
        ops.extend(('write',a,words[a]^invert) for a in range(8))
        ops.extend(('read',a,words[a]^invert) for a in reversed(range(8)))
    ops.append(('idle',0,words[0]))
    return [dict(operation=op,address=a,expected=w,rise_ns=10+20*i)
            for i,(op,a,w) in enumerate(ops)]


def analyze(case,cfg):
    wave=Trace(case/'waveform.dat')
    plan=cfg['cycles']
    t=wave.t
    if abs(t[-1]-cfg['stop_ns'])>1e-6:
        raise ValueError('Onda incompleta.')
    vec=lambda n:cfg['vectors'][n]
    def bounds(n,a,b,bit):
        return wave.bounds(vec(n),a,b,bit)['passed']
    def edge(n,a,b,up=True):
        result=wave.edges(vec(n),a,b,up)
        return result[0] if len(result)==1 else None
    def ordered(*times):
        return None not in times and all(x<y for x,y in zip(times,times[1:]))
    def at(n,time):
        return float(np.interp(time,t,wave.nodes[vec(n).lower()]))
    retained={}
    coverage=defaultdict(set)
    cycles=[]
    ownership=[]
    for i,c in enumerate(plan):
        r=c['rise_ns']
        op,row,word=c['operation'],c['address'],c['expected']
        lo,hi=r+12,r+15
        clock=edge('clk',r-1,r+1)
        checks={'clock':clock is not None}
        lane=[]
        wl_rises={a:wave.edges(vec(f'wl{a}'),r,r+12) for a in range(8)}
        selected=[a for a,edges in wl_rises.items() if edges]
        checks['selected_wl']=selected==([] if op=='idle' else [row]) and all(len(x)<=1 for x in wl_rises.values())
        checks['unselected_wl_low']=all(bounds(f'wl{a}',r,r+16,0) for a in range(8) if op=='idle' or a!=row)
        if op=='write':
            retained[row]=word
        for addr,value in retained.items():
            start=lo if op=='write' and addr==row else r
            checks[f'storage_r{addr}']=all(
                bounds(f'{n}{addr}_{b}',start,min(r+20,float(t[-1])),((value>>b)&1)^flip)
                for b in range(8) for n,flip in (('q',0),('qb',1)))
        if op=='read' and checks.get(f'storage_r{row}',False):
            for b in range(8):
                if bounds(f'data{b}',lo,hi,(word>>b)&1):
                    coverage[(row,b)].add((word>>b)&1)
        wl=edge(f'wl{row}',r,r+12) if op!='idle' else None
        for b in range(8):
            bit=(word>>b)&1
            checks[f'data{b}']=bounds(f'data{b}',lo,hi,bit)
            checks[f'bus{b}']=bounds(f'te{b}',lo,hi,int(op!='read'))
            _,current=wave.window(vec(f'i_host{b}'),lo,hi)
            peak=float(np.max(np.abs(current)))
            checks[f'current{b}']=peak<=50e-6
            if op=='read':
                s,cap=edge(f'sclk{b}',r,r+12),edge(f'capture{b}',r,r+12)
                sf=edge(f'sclk{b}',r+10,r+19,False)
                gates=[k for k in cfg['vectors'] if k.startswith(f'pre{b}_')]
                pre_off=[edge(n,r,r+12) for n in gates]
                pre_on=[edge(n,r+10,r+19,False) for n in gates]
                pr=min(pre_on) if pre_on and None not in pre_on else None
                access=[edge(f'wl_{side}{row}_{b}',r,r+12)
                        for side in ('l','r') if f'wl_{side}{row}_{b}' in cfg['vectors']]
                local_wl=max(access+[wl]) if None not in access+[wl] else None
                valid=wave.valid_since(vec(f'd{b}'),s,cap,bit) if ordered(s,cap) else None
                diff=(at(f'bl{b}',s)-at(f'blb{b}',s))*(2*bit-1) if s is not None else None
                recovery=pr is not None and all(wave.valid_since(vec(n),max(pre_on),r+19,1) is not None
                                                  for n in (f'bl{b}',f'blb{b}'))
                ok=(ordered(local_wl,s,cap,sf,pr) and ordered(valid,cap)
                    and diff is not None and diff>=.005 and recovery
                    and bool(pre_off) and all(ordered(x,local_wl) for x in pre_off))
                lane.append(dict(bit=b,wl_ns=local_wl,sclk_ns=s,capture_ns=cap,bl_diff_v=diff,
                                 d_margin_ns=cap-valid if valid is not None else None,
                                 precharge_margin_ns=pr-sf if None not in (sf,pr) else None,
                                 recovered=bool(recovery),passed=bool(ok)))
            else:
                checks[f'sclk_inactive{b}']=bounds(f'sclk{b}',r,r+16,0)
        checks['host_mode']=bounds('host',lo,hi,int(op=='write')) and bounds('weak',lo,hi,int(op=='idle'))
        if op=='write':
            we=edge('we',r,r+12)
            checks['write_sequence']=ordered(we,wl) and all(
                ordered(edge(n,r,r+12),wl) for n in cfg['vectors'] if n.startswith('pre') and '_' in n)
        elif op=='read':
            pclk=edge('pclk',r,r+12)
            valid_q=(pclk is not None and wave.valid_since(vec('readq'),r,pclk,1) is not None)
            checks['read_sequence']=valid_q and ordered(pclk,wl)
        cycles.append(dict(c,selected_rows=selected,checks=checks,lanes=lane,
                           passed=all(checks.values()) and all(x['passed'] for x in lane)))
    # Entire waveform ownership handoff. Partition at threshold crossings,
    # including interpolated endpoints, so narrow overlaps are visible.
    end=float(t[-1])
    transitions=defaultdict(list)
    for key in ('host','weak'):
        for up,threshold in ((True,1.0),(False,.8)):
            for when in wave.edges(vec(key),3,end,up,threshold):
                transitions[when].append((key,up))
    for b in range(8):
        edges=sorted({3.,end,*transitions,*(x for up in (True,False)
                        for x in wave.edges(vec(f'te{b}'),3,end,up,.9))})
        enabled={key:at(key,3.)>=1 for key in ('host','weak')}
        overlaps=[]
        for a,z in zip(edges,edges[1:]):
            enabled.update(transitions.get(a,()))
            output=at(f'te{b}',(a+z)/2)<.9
            if ((enabled['host'] or enabled['weak']) and output
                    or enabled['host'] and enabled['weak']):
                overlaps.append([a,z])
        ownership.append(dict(bit=b,overlap_intervals_ns=overlaps,passed=not overlaps))
    covered=sum(len(x) for x in coverage.values())
    return dict(status='PASS_REGRESSION' if covered==128 and all(c['passed'] for c in cycles+ownership)
                else 'FAIL_REGRESSION',cycles=cycles,ownership=ownership,read_polarities=covered,
                expected_read_polarities=128,coverage={f'r{a}_b{b}':sorted(coverage[(a,b)])
                                                      for a in range(8) for b in range(8)})

"""Extract and compare signed native samples without running a simulator."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import zipfile

import numpy as np

ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'build/phase3/strongarm_nominal_access_power_20261203'
RESULT=OLD.with_name('strongarm_nominal_ss_investigation_20261203')
LEGACY=ROOT/'build/phase3/strongarm_compact_revalidation_20261203'
ARCHIVE=Path.home()/'Downloads/phase3_candidate_480_v7_revalidacao_resultados_20261203.zip'


def load(p):
    return json.loads(p.read_text())


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def checked(root,*names):
    receipt=load(root/'receipt.json')
    hashes={n:sha(root/n) for n in names}
    assert all(receipt['files'][n]==v for n,v in hashes.items()),root
    return dict(files=hashes,receipt=sha(root/'receipt.json'))


def labels(run,row=2):
    aliases=load(run/'probes.json')
    columns=load(run/'internals.json')['probes']['columns']
    signals=dict(time='time',clk='v(clk)',host_en='v(host_en)',weak_en='v(host_weak_en)',
        csb='v(csb)',oeb='v(oeb)',web='v(web)',vdd='v(vdd)')
    for k,alias in [('we','macro_core.write_drive.X'),('wl2','macro_core.array_and_peripherals.wl_driver_2.WL'),
                    ('write_q','_83_.Q'),('read_q','_84_.Q'),('addr0_q','_85_.Q'),('addr1_q','_86_.Q')]:
        signals[k]='v(xdut.'+aliases[alias]+')'
    for b in range(8):
        pair=columns[str(b)]['voltages']['cells'][str(row)]
        names=dict(data=f'v(data{b})',host=f'i(v_sense_host{b})',dut=f'i(v_dut{b})',
                   weak=f'i(v_sense_weak{b})',din=f'v(xdut.{aliases[f"_{67+b}_.Q"]})',
                   te=f'v(xdut.{aliases[("_87_.TE_B" if b==0 else "_35_.Y" if b==7 else f"_{59-b}_.Y")]})',
                   q=pair['q'],qb=pair['qb'],bl=columns[str(b)]['voltages']['bl'],
                   blb=columns[str(b)]['voltages']['blb'])
        signals.update({f'{k}{b}':v for k,v in names.items()})
    return signals


def extract(stream,names,windows):
    h=hashlib.sha256()
    line=stream.readline()
    h.update(line)
    tags=line.decode().lower().split()
    indices={k:tags.index(v.lower()) for k,v in names.items() if v.lower() in tags}
    out=[[] for _ in windows]
    for line in stream:
        h.update(line)
        t=float(line.split(None,1)[0])*1e9
        for i,(lo,hi) in enumerate(windows):
            if lo<=t<=hi:
                parts=line.split()
                out[i].append([float(parts[j]) for j in indices.values()])
    views=[]
    for points in out:
        d=dict(zip(indices,np.array(points).T))
        d['time']*=1e9
        views.append(d)
    return views,h.hexdigest(),[x for x in names if x not in indices]


def savecsv(path,view):
    with path.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow([k if k!='time' else 'time_ns' for k in view])
        w.writerows(zip(*view.values()))


def edges(x,y,level,up):
    q=(y[:-1]<level)&(y[1:]>=level) if up else (y[:-1]>level)&(y[1:]<=level)
    i=np.flatnonzero(q)
    return (x[i]+(x[i+1]-x[i])*(level-y[i])/(y[i+1]-y[i])).tolist()


def vals(d,time,names):
    return {n:float(np.interp(time,d['time'],d[n])) for n in names if n in d}


def span(table,n,lo,hi):
    q=(table['time']>=lo)&(table['time']<=hi)
    a=table[n][q]
    return [float(min(a)),float(max(a))]


def write_metrics(d,rise,payload):
    x=d['time']
    w0=next(e for e in edges(x,d['we'],.36,True) if e>rise)
    wl=next(e for e in edges(x,d['wl2'],1.44,True) if e>rise)
    wlf=next(e for e in edges(x,d['wl2'],1.44,False) if e>wl)
    host=edges(x,d['host_en'],1,True)
    edge=next(e for e in edges(x,d['clk'],.9,True) if e>=rise)
    check=[k for k in d if k!='time']
    snap={p:vals(d,t,check) for p,t in [('clk50',edge),('we20',w0),('wl80',wl),('wl80_plus_2ns',wl+2),
                                      ('fall_plus_.55ns',rise+10.55)]}
    lanes={}
    for bit in range(8):
        wanted=(payload>>bit)&1
        data,din=f'data{bit}',f'din{bit}'
        lanes[str(bit)]=dict(data_pre_clk_window_v=span(d,data,edge-1,edge),
            last_data_threshold_entry_before_clk_ns=next(
                (e for e in reversed(edges(x,d[data],1.44 if wanted else .36,bool(wanted))) if e<edge),None),
            din_during_write_v=span(d,din,w0,min(wlf,rise+10)) if din in d else None,
            qb_q_before_after={k:vals(d,t,[f'q{bit}',f'qb{bit}']) for k,t in
                               [('before',edge-.1),('after',rise+10.55)]})
    return dict(clk50_ns=edge,host_enable50_switch_ns=host[-1] if host else None,we20_ns=w0,wl80_ns=wl,
                wl80_end_ns=wlf,wl80_in_public_high_ns=min(wlf,rise+10)-wl,
                samples=snap,lanes=lanes)


def enables(d,c):
    x=d['time']; anchor=c['enable_ns']+.025; end=c['probe_off_ns']-.05
    report={}
    for b in range(8):
        keys=[f'{k}{b}' for k in ('data','dut','weak','te')]
        te=edges(x,d[f'te{b}'],.36,False)
        fall=next((e for e in te if e>anchor),None)
        report[str(b)]=dict(te20_ns=fall,delay_te20_ns=fall-anchor if fall else None,
                          available_after_te20_ps=(end-fall)*1000 if fall else None,
                          end=vals(d,end,keys),probe_off_minus_1ps=vals(d,c['probe_off_ns']-.001,keys))
        positive=not ((c['expected']>>b)&1)
        direction=1 if positive else -1
        support=(x>=anchor)&(x<=end)&(d[f'te{b}']<=.36)&(d['weak_en']>=.8)&(d['host_en']<=.8)
        support &= ((d[f'weak{b}']*direction>=50e-6)&(d[f'dut{b}']*direction<=-50e-6)&
                    (d[f'data{b}']<=1.75 if positive else d[f'data{b}']>=.05))
        report[str(b)]['native_samples_joint_at_original_end']=int(support.sum())
    return dict(cycle=c['cycle'],expected=c['expected'],control=c['control'],anchor_ns=anchor,end_ns=end,lanes=report)


def main():
    RESULT.mkdir(exist_ok=True)
    ss=OLD/'SS'
    info={c:checked(OLD/c,'qualification.json','simulation.json') for c in ('TT','SS','FF')}
    info['SS']=checked(ss,'bench.spice','observations.json','qualification.json','simulation.json','waveform.dat','schedule.json')
    plan=load(ss/'schedule.json')['cycles']
    windows=[(plan[c]['probe_on_ns']-.2,plan[c]['probe_off_ns']+1.2) for c in (15,16,17,40,41,42)]
    windows += [(527.8,546.4),(587.5,606.4),(778,785.1),(798,805.1),(68,86.4)]
    views={}; missing={}
    for corner in ('SS','TT','FF'):
        with (OLD/corner/'waveform.dat').open('rb') as f:
            samples,h,gaps=extract(f,labels(ss),windows if corner=='SS' else [windows[6]])
        assert h==load(OLD/corner/'simulation.json')['waveform_sha256']
        views[corner]=samples
        missing[corner]=gaps
    for i,c in enumerate((15,16,17,40,41,42,26,29,38,39,3)):
        savecsv(RESULT/f'nominal_SS_c{c}.csv',views['SS'][i])
    for c in ('TT','FF'):
        savecsv(RESULT/f'nominal_{c}_c26.csv',views[c][0])
    compare={}
    assert sha(ARCHIVE)==ARCHIVE.with_suffix('.zip.sha256').read_text().split()[0]
    with zipfile.ZipFile(ARCHIVE) as z:
        for stage in ('c250','integrated'):
            folder=LEGACY/stage/'SS'
            case=load(folder/'receipt.json')
            assert sha(folder/'analysis.json')==case['files']['analysis.json']
            with z.open(str((folder/'waveform.dat').relative_to(ROOT))) as f:
                (data,),h,gaps=extract(f,labels(ss),[(86.6,106.4)])
            assert h==case['files']['waveform.dat']==load(folder/'simulation.json')['waveform_sha256']
            savecsv(RESULT/f'{stage}_SS_c4.csv',data)
            compare[stage]=dict(waveform_sha256=h,receipt_sha256=sha(folder/'receipt.json'),
                analysis_sha256=sha(folder/'analysis.json'),missing=gaps,metrics=write_metrics(data,90,15))
    s=views['SS']
    report=dict(provenance=info,historical_comparison=compare,unobserved=missing,
        nominal_c26={c:write_metrics(v[6] if c=='SS' else v[0],530,0) for c,v in views.items()},
        same_address_SS_c3=write_metrics(s[10],70,255),
        outputs=[enables(s[i],plan[c]) for i,c in enumerate((15,16,17,40,41,42))])
    (RESULT/'evidence.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main()

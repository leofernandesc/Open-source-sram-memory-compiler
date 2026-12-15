#!/usr/bin/env python3
"""Independent SS falling hold diagnostics, using one exclusive EDA job per tick."""
from contextlib import contextmanager
from pathlib import Path
import math
import sys
import phase3_4x8_supervisor as s
import phase3_4x8_v7_hold_bits_pilot as p
import phase3_4x8_v7_hold_bits_queue as q
import phase3_4x8_v7_hold_observer_bits as observer

OUT=s.BASE/'v7_a2_hold_ss_bits_20261214'
PLAN=OUT/'plan.json'
BITS=range(1,8)
INITIAL=(250,0)
SCRIPTS=(Path(__file__),Path(p.__file__),Path(q.__file__),Path(observer.__file__))

@contextmanager
def allocation(bit,offset):
    original=p.OUT,p.OFFSETS,p.BIT,q.ADMISSION
    folder=OUT/f'DATA{bit}'/f'offset-{offset:+d}ps'
    try:
        p.OUT,p.OFFSETS,p.BIT=folder,(offset,),bit
        q.ADMISSION=folder/'admission.json'
        p.prepare()
        q.validate()
        yield folder
    finally:
        p.OUT,p.OFFSETS,p.BIT,q.ADMISSION=original

def point(folder,bit,offset):
    run=folder/f'SS-DATA{bit}-fall-hold-{offset:+d}ps'/'SS'
    path=run/'hold-observation.json'
    x=s.read(path)
    s.require(x['candidate']==s.V7_PEX_SHA and x['programmed_hold_ps']==offset and s.read(run/'schedule.json')['target_bit']==bit, 'Hold point identity')
    s.require(x['observer_sha256']==s.sha(Path(observer.__file__)) and all(x[k]==s.sha(run/n) for n,k in [('preflight.json','preflight_sha256'),('simulation.json','simulation_sha256'),('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256')]),'Hold evidence identity')
    valid=x['status'] in ('PASS','FAIL') and all(x['gates'].values()) and x['actual_hold_ps'] is not None and math.isfinite(x['actual_hold_ps']) and (x['status']=='PASS' or x['target_old_state_proven'])
    return dict(offset=offset,hold=x['actual_hold_ps'],status=x['status'] if valid else 'INCONCLUSIVE',observation_sha256=s.sha(path),waveform_sha256=x['waveform_sha256'])

def choose(points):
    points=sorted(points,key=lambda x:x['offset'])
    result=dict(points=points,qualification='PROVISIONAL',signoff_achieved=False)
    def stop(reason):
        return None,dict(result,status='REVIEW_REQUIRED',reason=reason)
    if any(x['status']=='INCONCLUSIVE' for x in points):return stop('Inconclusive electrical observation')
    if any(a['hold']>=b['hold'] for a,b in zip(points,points[1:])):return stop('Nonmonotonic measured hold')
    offsets={x['offset'] for x in points}
    for offset in INITIAL:
        if offset not in offsets:return offset,dict(result,status='REFINING')
    bad=[x for x in points if x['status']=='FAIL']; good=[x for x in points if x['status']=='PASS']
    if not bad:
        for offset in (-250,-1000):
            if offset not in offsets:return offset,dict(result,status='REFINING')
        return stop('No observed failing endpoint in diagnostic range')
    if not good:
        if 2000 not in offsets:return 2000,dict(result,status='REFINING')
        return stop('No observed passing endpoint in diagnostic range')
    a=max(bad,key=lambda x:x['offset']); b=min(good,key=lambda x:x['offset'])
    if a['offset']>=b['offset']:return stop('Nonmonotonic electrical verdict')
    width=b['hold']-a['hold']; result.update(fail_point=a,pass_point=b,width_ps=width)
    if width<=50:return None,dict(result,status='BRACKET_OBSERVED')
    offset=(a['offset']+b['offset'])//2
    if offset in offsets:return stop('Cannot refine further with integer programmed offsets')
    return offset,dict(result,status='REFINING')

def prepare():
    cases={}
    for bit in BITS:
        for offset in INITIAL:
            with allocation(bit,offset) as folder:
                cases[str(folder.relative_to(OUT))]=s.sha(folder/'manifest.json')
    result=dict(candidate=s.V7_PEX_SHA,owner='M1',qualification='DIAGNOSTIC_ONLY',scripts={x.name:s.sha(x) for x in SCRIPTS},cases=cases,signoff_achieved=False)
    if PLAN.exists():s.require(s.read(PLAN)==result,'Plan drift')
    else:s.write(PLAN,result)
    print('Prepared',len(cases),'cases',s.sha(PLAN))

def validate_plan():
    plan=s.read(PLAN)
    s.require(plan['candidate']==s.V7_PEX_SHA and plan['owner']=='M1' and plan['scripts']=={x.name:s.sha(x) for x in SCRIPTS},'Plan identity')
    s.require(all(s.sha(OUT/n/'manifest.json')==h for n,h in plan['cases'].items()),'Prepared manifest drift')

def step():
    validate_plan()
    for bit in BITS:
        folder=OUT/f'DATA{bit}'; points=[]
        for f in sorted(folder.glob('offset-*ps')):
            offset=int(f.name.removeprefix('offset-').removesuffix('ps'))
            if (f/f'SS-DATA{bit}-fall-hold-{offset:+d}ps'/'SS'/'hold-observation.json').exists():points.append(point(f,bit,offset))
        offset,result=choose(points)
        s.write(folder/'status.json',result)
        if offset is None:
            receipt=folder/'decision.json'
            if not receipt.exists():
                s.write(receipt,result)
                s.checkpoint(f'A2 SS DATA{bit} hold: {result["status"]}; recibo {s.sha(receipt)}. {result.get("reason",str(result.get("width_ps"))+" ps")}')
            else:s.require(s.read(receipt)==result,'Decision drift')
            continue
        with allocation(bit,offset) as f:
            if not q.ADMISSION.exists():q.admit()
            s.require(q.step(),'Expected hold case')
            x=point(f,bit,offset)
            _,result=choose(points+[x]);s.write(folder/'status.json',result)
            s.checkpoint(f'A2 SS DATA{bit} hold {offset:+d} ps: {x["status"]}; recibo {x["observation_sha256"]}.')
            return True
    return False

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:raise SystemExit('Use prepare; execution via supervisor only')

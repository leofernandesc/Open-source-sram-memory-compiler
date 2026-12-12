#!/usr/bin/env python3
"""Refine SS DATA0 hold from sealed PASS/FAIL anchors, one case per tick."""
from contextlib import contextmanager
from pathlib import Path
import math
import phase3_4x8_supervisor as s
import phase3_4x8_v7_hold_queue_v2 as q
import phase3_4x8_v7_hold_pilot_v2 as p
import phase3_4x8_v7_hold_observer_v2 as observer

OUT = s.BASE/'v7_a2_data0_hold_ss_bracket_20261212'
ANCHORS = {
    0: s.BASE/'v7_a2_data0_hold_ss_v2_20261212/SS-DATA0-fall-hold-+0ps/SS',
    250: s.BASE/'v7_a2_data0_hold_ss_20261211/SS-DATA0-fall-hold-+250ps/SS',
}

def point(run, offset, replay=False):
    path = run/'hold-observation.json'
    x = s.read(path)
    s.require(x['candidate']==s.V7_PEX_SHA and x['programmed_hold_ps']==offset
        and all(x[k]==s.sha(run/n) for n,k in [('preflight.json','preflight_sha256'),
            ('simulation.json','simulation_sha256'),('waveform.dat','waveform_sha256'),
            ('currents.dat','currents_sha256')]), 'Hold evidence identity')
    if replay:
        receipt = OUT/f'anchor-{offset:+d}ps-replay.json'
        if not receipt.exists():
            s.write(receipt, observer.audit(run))
        y = s.read(receipt)
        s.require(all(y[k]==x[k] for k in ('candidate','programmed_hold_ps','status',
            'actual_hold_ps','preflight_sha256','simulation_sha256','waveform_sha256','currents_sha256')),
            'Anchor replay differs')
        x = y
    s.require(x['observer_sha256']==s.sha(Path(observer.__file__)) and all(x['gates'].values())
        and x['status'] in ('PASS','FAIL') and math.isfinite(x['actual_hold_ps'])
        and (x['status']=='PASS' or x['target_old_state_proven']), 'Hold point needs review')
    return dict(offset=offset, hold=x['actual_hold_ps'], status=x['status'],
        observation_sha256=s.sha(path), waveform_sha256=x['waveform_sha256'])

def next_offset(points):
    points = sorted(points,key=lambda x:x['offset'])
    s.require(all(a['hold']<b['hold'] for a,b in zip(points,points[1:])), 'Nonmonotonic measured hold')
    bad = max((x for x in points if x['status']=='FAIL'),key=lambda x:x['offset'])
    good = min((x for x in points if x['status']=='PASS'),key=lambda x:x['offset'])
    s.require(bad['offset']<good['offset'], 'Nonmonotonic hold verdict')
    width=good['hold']-bad['hold']
    result=dict(status='BRACKET_OBSERVED' if width<=50 else 'REFINING',
        fail_point=bad, pass_point=good,width_ps=width,points=points,
        qualification='PROVISIONAL',signoff_achieved=False)
    return (None if width<=50 else (good['offset']+bad['offset'])//2),result

@contextmanager
def allocation(offset):
    original=p.OUT,p.OFFSETS,q.ADMISSION
    folder=OUT/f'offset-{offset:+d}ps'
    try:
        p.OUT,p.OFFSETS=folder,(offset,)
        q.ADMISSION=folder/'admission.json'
        p.prepare()
        if not q.ADMISSION.exists():
            q.admit()
        yield folder
    finally:
        p.OUT,p.OFFSETS,q.ADMISSION=original

def step():
    OUT.mkdir(parents=True,exist_ok=True)
    points=[point(run,offset,replay=True) for offset,run in ANCHORS.items()]
    while True:
        offset,result=next_offset(points)
        s.write(OUT/'status.json',result)
        if offset is None:
            receipt=OUT/'bracket-receipt.json'
            if not receipt.exists():
                s.write(receipt,result)
                s.checkpoint(f'A2 SS DATA0 hold: fronteira {result["width_ps"]:.3f} ps; recibo {s.sha(receipt)}. Outros arcos e condições pendentes.')
            return False
        with allocation(offset) as folder:
            run=folder/f'SS-DATA0-fall-hold-{offset:+d}ps'/'SS'
            if not (run/'hold-observation.json').exists():
                s.require(q.step(),'Expected hold allocation')
                x=point(run,offset)
                points.append(x)
                _,result=next_offset(points)
                s.write(OUT/'status.json',result)
                s.checkpoint(f'M1 hold SS DATA0 {offset:+d} ps: {x["status"]}; hold {x["hold"]:.6f} ps; largura {result["width_ps"]:.3f} ps; recibo {x["observation_sha256"]}.')
                return True
            points.append(point(run,offset))

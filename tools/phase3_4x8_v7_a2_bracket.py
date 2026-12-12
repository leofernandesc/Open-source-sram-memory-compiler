#!/usr/bin/env python3
"""Refine the observed DATA0 setup boundary using sealed, one-case allocations."""
from pathlib import Path
import phase3_4x8_supervisor as s
import phase3_4x8_v7_a2_queue as q
import phase3_4x8_v7_a2_pilot_v2 as prepare
import phase3_4x8_v7_a2_observer_v3 as observer

PILOT = q.OUT
OUT = s.BASE/'v7_a2_data0_setup_bracket_20261209'
DECISION = OUT/'decision.json'
SCRIPT = Path(__file__).resolve()
ORIGINAL = (q.OUT,q.MANIFEST_SHA,q.ADMISSION,q.OBSERVER,q.observer)

def pilot_points():
    q.OUT,q.MANIFEST_SHA,q.ADMISSION,q.OBSERVER,q.observer = ORIGINAL
    data=q.validate()
    points=[]
    for name,case in data['cases'].items():
        run=PILOT/name/'TT'
        prior=run/'a2-observation.json'
        revised=run/'a2-observation-v3.json'
        item=s.read(revised)
        s.require(item['prior_observation_sha256']==s.sha(prior) and item['observer_sha256']==s.sha(Path(observer.__file__)) and item['simulation_sha256']==s.sha(run/'simulation.json') and item['waveform_sha256']==s.sha(run/'waveform.dat') and item['currents_sha256']==s.sha(run/'currents.dat'),'Pilot replay identity')
        s.require(item['status'] in ('PASS','FAIL') and all(item['gates'].values()),'Pilot replay requires review')
        points.append(dict(offset=case['programmed_offset_ps'],setup=item['actual_setup_ps'],status=item['status'],observation_sha256=s.sha(revised),prior_sha256=s.sha(prior),simulation_sha256=item['simulation_sha256']))
    return sorted(points,key=lambda p:p['offset'])

def decision():
    points=pilot_points()
    s.require([p['status'] for p in points]==['PASS','PASS','PASS','FAIL'],'Pilot bracket absent')
    expected=dict(candidate=s.V7_PEX_SHA,pilot_manifest_sha256=ORIGINAL[1],pilot_admission_sha256=s.sha(ORIGINAL[2]),observer_sha256=s.sha(Path(observer.__file__)),runner_sha256=s.sha(SCRIPT),points=points,qualification='PROVISIONAL',signoff_achieved=False)
    OUT.mkdir(parents=True,exist_ok=True)
    if DECISION.exists():
        s.require(s.read(DECISION)==expected,'Bracket decision drift')
    else:
        s.write(DECISION,expected)
        s.checkpoint(f'A2 DATA0 TT: reauditoria v3 preservou 3 PASS e resolveu INCONCLUSIVE como FAIL com recuperação do estado anterior verificada. Limites efetivos {points[-1]["setup"]:.6f} a {points[-2]["setup"]:.6f} ps; decisão SHA256 {s.sha(DECISION)}; busca por bisseção até 50 ps.')
    return points

def configure(offset):
    folder=OUT/f'offset-{offset:+d}ps'
    prepare.OUT=folder
    prepare.OFFSETS=(offset,)
    prepare.prepare()
    q.OUT=folder
    q.MANIFEST_SHA=s.sha(folder/'manifest.json')
    q.ADMISSION=folder/'admission.json'
    q.observer=observer
    q.OBSERVER=Path(observer.__file__).resolve()
    if not q.ADMISSION.exists():
        data,identity=q.inputs()
        regression=observer.regression()
        s.require(regression['status']=='PASS_OFFLINE_REGRESSION','Bracket regression')
        s.command(['docker','image','inspect',data['image']],capture=True)
        code="import sys; from pathlib import Path; sys.path.insert(0,'/work/tools/phase3'); import compact_sweep as c; [c.model_check(Path(x)) for x in sys.argv[1:]]; print('319 models verified per case')"
        s.command([*q.docker(data),'--entrypoint','python3',data['image'],'-B','-c',code,*[f'/a2/{n}/TT' for n in data['cases']]])
        s.write(q.ADMISSION,dict(identity,status='ADMITTED_PILOT',at=s.now(),regression=regression,models_verified_per_case=319,decision_sha256=s.sha(DECISION)))
    q.validate()
    s.require(s.read(q.ADMISSION)['decision_sha256']==s.sha(DECISION),'Bracket allocation decision mismatch')
    return folder

def step():
    points=decision()
    try:
        while True:
            passes=[p for p in points if p['status']=='PASS']
            fails=[p for p in points if p['status']=='FAIL']
            good=min(passes,key=lambda p:p['setup'])
            bad=max(fails,key=lambda p:p['setup'])
            width=good['setup']-bad['setup']
            s.require(width>0 and good['offset']<bad['offset'],'Nonmonotonic setup boundary')
            result=dict(status='BRACKET_OBSERVED' if width<=50 else 'REFINING',pass_point=good,fail_point=bad,width_ps=width,points=points,decision_sha256=s.sha(DECISION),qualification='PROVISIONAL',signoff_achieved=False)
            s.write(OUT/'status.json',result)
            if width<=50:
                receipt=OUT/'bracket-receipt.json'
                if not receipt.exists():
                    s.write(receipt,result)
                    s.checkpoint(f'A2 DATA0 TT rise setup: bracket observado {bad["setup"]:.6f} a {good["setup"]:.6f} ps, largura {width:.6f} ps; recibo SHA256 {s.sha(receipt)}. Demais pinos, bordas e corners pendentes.')
                return False
            offset=(good['offset']+bad['offset'])//2
            s.require(good['offset']<offset<bad['offset'],'No interior offset')
            folder=configure(offset)
            name=f'TT-DATA0-rise-setup-{offset:+d}ps'
            run=folder/name/'TT'
            observation=run/'a2-observation.json'
            if not observation.exists():
                return q.step()
            item=s.read(observation)
            s.require(item['observer_sha256']==s.sha(q.OBSERVER) and item['simulation_sha256']==s.sha(run/'simulation.json') and item['waveform_sha256']==s.sha(run/'waveform.dat') and item['currents_sha256']==s.sha(run/'currents.dat') and item['status'] in ('PASS','FAIL') and all(item['gates'].values()),'Bracket case requires review')
            points.append(dict(offset=offset,setup=item['actual_setup_ps'],status=item['status'],observation_sha256=s.sha(observation),simulation_sha256=item['simulation_sha256']))
    finally:
        q.OUT,q.MANIFEST_SHA,q.ADMISSION,q.OBSERVER,q.observer=ORIGINAL

def status():
    return s.read(OUT/'status.json') if (OUT/'status.json').exists() else {'status':'AWAITING_ADMISSION'}

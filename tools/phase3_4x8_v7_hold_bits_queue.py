#!/usr/bin/env python3
"""Admit and execute an isolated v7 hold pilot under the shared EDA lock."""
import fcntl,os,shutil,sys
from pathlib import Path
import phase3_4x8_supervisor as s
import phase3_4x8_v7_hold_bits_pilot as p
import phase3_4x8_v7_hold_observer_bits as observer

ADMISSION=p.OUT/'admission.json'

def validate():
    data=s.read(p.OUT/'manifest.json')
    s.require(data['candidate']==s.V7_PEX_SHA and data['runner_sha256']==s.sha(p.SCRIPT) and data['owner']=='M1' and data['target_bit']==p.BIT,'Manifest identity')
    s.require(data['source_receipt_sha256']==s.sha(p.source.SOURCE/'receipt.json') and data['model_manifest_sha256']==s.sha(p.source.SOURCE/'model_hashes.json'),'Source identity')
    for name,case in data['cases'].items():
        run=p.OUT/name/'SS';pre=s.read(run/'preflight.json')
        s.require(s.sha(run/'preflight.json')==case['preflight_sha256'] and pre['physical_pex_sha256']==s.V7_PEX_SHA and all(s.sha(run/n)==h for n,h in pre['outputs'].items()),'Case drift '+name)
        s.require(s.sha(run/'model_hashes.json')==data['model_manifest_sha256'] and len(s.read(run/'model_hashes.json'))==319,'Model closure')
    return data

def docker(data):
    return ['docker','run','--rm','--pull','never','--network','none','--mount',f'type=bind,source={s.V7},target=/work','--mount',f'type=bind,source={p.OUT},target=/hold','-w','/work','--user',f'{os.getuid()}:{os.getgid()}']

def admit():
    data=validate()
    s.require(not s.busy() and not (s.STATE/'m1-pause.json').exists(),'M1 busy or paused')
    s.command(['docker','image','inspect',data['image']],capture=True)
    code="import sys; from pathlib import Path; sys.path.insert(0,'/work/tools/phase3'); import compact_sweep as c; [c.model_check(Path(x)) for x in sys.argv[1:]]; print('319 models verified per case')"
    s.command([*docker(data),'--entrypoint','python3',data['image'],'-B','-c',code,*[f'/hold/{n}/SS' for n in data['cases']]])
    reference=observer.regression();s.require(reference['status']=='PASS_OFFLINE_REGRESSION','Observer reference')
    expected=dict(manifest_sha256=s.sha(p.OUT/'manifest.json'),queue_sha256=s.sha(Path(__file__)),observer_sha256=s.sha(Path(observer.__file__)),reference_regression_sha256=reference['source_waveform_sha256'],owner='M1',status='ADMITTED_DIAGNOSTIC_PILOT',model_files_verified=319)
    if ADMISSION.exists():s.require(s.read(ADMISSION)==expected,'Admission drift')
    else:s.write(ADMISSION,expected)
    print('Admitted',s.sha(ADMISSION))

def step():
    data=validate();a=s.read(ADMISSION)
    s.require(a['manifest_sha256']==s.sha(p.OUT/'manifest.json') and a['observer_sha256']==s.sha(Path(observer.__file__)) and a['queue_sha256']==s.sha(Path(__file__)),'Admission identity')
    for offset in sorted(p.OFFSETS,reverse=True):
        name=f'SS-DATA{p.BIT}-fall-hold-{offset:+d}ps';run=p.OUT/name/'SS';out=run/'hold-observation.json'
        if out.exists():
            x=s.read(out);s.require(x['simulation_sha256']==s.sha(run/'simulation.json') and x['observer_sha256']==s.sha(Path(observer.__file__)),'Observation drift')
            s.require(x['status'] in ('PASS','FAIL','INCONCLUSIVE'),'Unknown observation')
            continue
        with (s.BASE/'.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if not (run/'simulation.json').exists():
                s.require(not any((run/n).exists() for n in ('attempt.json','waveform.dat','currents.dat','ngspice.log')),'Interrupted attempt requires review')
                s.require(shutil.disk_usage(p.OUT).free>=24*2**30,'Disk reserve')
                s.command([*docker(data),'--mount',f'type=bind,source={s.V7_OMP_TOOL},target=/opt/phase3_omp.py,readonly','--init','--cpus','8','--memory','3g','--memory-swap','3584m','--entrypoint','python3',data['image'],'-B','/opt/phase3_omp.py','monitor',f'/hold/{name}/SS'])
            x=observer.audit(run);s.write(out,x);print(name,x['status'],s.sha(out));return True
    return False

if __name__=='__main__':
    if sys.argv[1]=='admit':
        with (s.STATE/'scheduler.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);admit()
    elif sys.argv[1]=='step': print(step())
    else: raise SystemExit('Use admit|step')

#!/usr/bin/env python3
"""Independent low-width diagnostic after reviewed, preserved high-width inconclusive case."""
import fcntl, shutil
from pathlib import Path
import phase3_4x8_supervisor as s
import phase3_4x8_v7_a3_queue as q
from phase3_4x8_v7_a3_observer import audit, shared

REVIEW = q.OUT/'low-width-review.json'
CASES = {'SS-high10ns-low10ns': ('PASS','c9287429a145e9c46cc13be42ccd1a1b60fe12d5fe42cf5d1094a16ddd661f55'), 'SS-high8ns-low10ns': ('INCONCLUSIVE','070b6dd67b7e044eb3af731560a5d228a05b3741f9d680b7615841682caa4a97')}
TARGET = 'SS-high10ns-low8ns'

def validate():
    data=q.prepare(); a=s.read(q.ADMISSION)
    s.require(a['manifest_sha256']==s.sha(q.OUT/'manifest.json') and a['regression_sha256']==s.sha(q.OUT/'regression.json') and a['queue_sha256']==s.sha(Path(q.__file__)) and a['observer_sha256']==s.sha(Path(q.observer.__file__)),'Original admission identity')
    for name,(status,digest) in CASES.items():
        run=q.OUT/name/'SS'; p=run/'a3-observation.json'; x=s.read(p)
        s.require(s.sha(p)==digest and x['status']==status,'Original observation identity')
        s.require(x['simulation_sha256']==s.sha(run/'simulation.json') and x['preflight_sha256']==s.sha(run/'preflight.json') and x['observer_sha256']==a['observer_sha256'],'Original observation provenance')
        sim=shared.verify(run,s.read(run/'schedule.json')['stop_ns'])
        s.require(all(x[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'Original output provenance')
        if status=='INCONCLUSIVE':
            s.require(all(x['gates'][k] for k in ('clock','no_artificial_ic','address_mode_wl','protocol','retention')) and not x['gates']['reads'] and not x['gates']['write_readback'],'High-width diagnostic review')
            s.require(sum(v['pass'] for v in x['reads'].values())==1 and len(x['reads'])==8,'High-width read review')
    return data

def admit():
    validate(); expected=dict(status='ADMITTED_INDEPENDENT_DIAGNOSTIC',owner='M1',target=TARGET,source_admission_sha256=s.sha(q.ADMISSION),reviewer_sha256=s.sha(Path(__file__)),original_observations={k:v[1] for k,v in CASES.items()},reason='High-width 8/10 remains INCONCLUSIVE: 1/8 reads passed with valid clock, mode, protocol and retention; independent 10/8 tests low width with nominal high. Combined 8/8 requires review.',signoff_achieved=False)
    if REVIEW.exists(): s.require(s.read(REVIEW)==expected,'Review drift')
    else:s.write(REVIEW,expected)
    print('Low-width admission',s.sha(REVIEW),flush=True)

def step():
    admit(); data=q.prepare(); run=q.OUT/TARGET/'SS'; out=run/'a3-observation.json'
    if out.exists():
        x=s.read(out); sim=shared.verify(run,s.read(run/'schedule.json')['stop_ns']); s.require(x['simulation_sha256']==s.sha(run/'simulation.json') and x['preflight_sha256']==s.sha(run/'preflight.json') and x['observer_sha256']==s.sha(Path(q.observer.__file__)) and all(x[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'Low-width observation drift'); return False
    with (s.BASE/'.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if not (run/'simulation.json').exists():
            s.require(not any((run/n).exists() for n in ('attempt.json','waveform.dat','currents.dat','ngspice.log','progress.jsonl')),'Interrupted attempt requires review')
            s.require(shutil.disk_usage(q.OUT).free>=24*2**30,'Disk reserve')
            s.require(int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))>=4*1024**2,'RAM reserve')
            s.command([*q.docker(data),'--mount',f'type=bind,source={s.V7_OMP_TOOL},target=/opt/phase3_omp.py,readonly','--init','--cpus','8','--memory','3g','--memory-swap','3584m','--entrypoint','python3',data['image'],'-B','/opt/phase3_omp.py','monitor',f'/a3/{TARGET}/SS'])
        x=audit(run);s.write(out,x);s.checkpoint(f'M1 A3 independente {TARGET}: {x["status"]}; recibo {s.sha(out)}. 8/10 permanece INCONCLUSIVE; 8/8 exige revisão.');return True

if __name__=='__main__':
    with (s.STATE/'scheduler.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        s.require(not s.busy() and not (s.STATE/'m1-pause.json').exists(),'M1 busy or paused'); admit()

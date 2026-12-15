#!/usr/bin/env python3
"""Versioned A3 diagnostic queue. Preserve source decks and admit only verified inputs."""
import fcntl,os,shutil,sys
from pathlib import Path
import phase3_4x8_supervisor as s
import phase3_4x8_v7_a3_combined85low8_pilot as p
import phase3_4x8_v7_a3_observer as observer

OUT=s.BASE/'v7_a3_clock_combined85low8_admitted_20261213'
ADMISSION=OUT/'admission.json'
SOURCE_SHA='69debaa5cc842e16de74ba8a49b27b8df8acdfdf9a317ae6ee4d151ddae4fa91'
ORDER=[f'SS-high{h}ns-low{l}ns' for h,l in p.WIDTHS]


def validate_source():
    # Preserve the original observations and require the independent low-width PASS.
    import phase3_4x8_v7_a3_low_width as prior
    prior.validate()
    run=prior.q.OUT/prior.TARGET/'SS'
    obs=s.read(run/'a3-observation.json')
    sim=prior.shared.verify(run,s.read(run/'schedule.json')['stop_ns'])
    s.require(obs['status']=='PASS' and obs['simulation_sha256']==s.sha(run/'simulation.json') and obs['preflight_sha256']==s.sha(run/'preflight.json') and obs['observer_sha256']==s.sha(Path(observer.__file__)) and all(obs[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'Independent 10/8 result provenance')
    import phase3_4x8_v7_a3_high9_queue as high9
    high9.prepare()
    a=s.read(high9.ADMISSION)
    s.require(a['manifest_sha256']==s.sha(high9.OUT/'manifest.json') and a['regression_sha256']==s.sha(high9.OUT/'regression.json') and a['queue_sha256']==s.sha(Path(high9.__file__)) and a['observer_sha256']==s.sha(Path(observer.__file__)),'Prior 9/10 admission identity')
    run=high9.OUT/'SS-high9ns-low10ns'/'SS'
    obs=s.read(run/'a3-observation.json'); sim=observer.shared.verify(run,s.read(run/'schedule.json')['stop_ns'])
    s.require(obs['status']=='PASS' and obs['simulation_sha256']==s.sha(run/'simulation.json') and obs['preflight_sha256']==s.sha(run/'preflight.json') and obs['observer_sha256']==s.sha(Path(observer.__file__)) and all(obs[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'Prior 9/10 result provenance')
    import phase3_4x8_v7_a3_high85_queue as high85
    high85.prepare()
    a=s.read(high85.ADMISSION)
    s.require(a['manifest_sha256']==s.sha(high85.OUT/'manifest.json') and a['regression_sha256']==s.sha(high85.OUT/'regression.json') and a['queue_sha256']==s.sha(Path(high85.__file__)) and a['observer_sha256']==s.sha(Path(observer.__file__)),'Prior 8.5/10 admission identity')
    run=high85.OUT/'SS-high8.5ns-low10ns'/'SS'
    obs=s.read(run/'a3-observation.json'); sim=observer.shared.verify(run,s.read(run/'schedule.json')['stop_ns'])
    s.require(obs['status']=='PASS' and obs['simulation_sha256']==s.sha(run/'simulation.json') and obs['preflight_sha256']==s.sha(run/'preflight.json') and obs['observer_sha256']==s.sha(Path(observer.__file__)) and all(obs[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'Prior 8.5/10 result provenance')
    # Independent replay confirmed incomplete read capture at 8.25 ns.
    # Retain INCONCLUSIVE; the new midpoint is exploratory.
    import phase3_4x8_v7_a3_high825_queue as high825
    high825.prepare()
    a=s.read(high825.ADMISSION)
    s.require(a['manifest_sha256']==s.sha(high825.OUT/'manifest.json') and a['regression_sha256']==s.sha(high825.OUT/'regression.json') and a['queue_sha256']==s.sha(Path(high825.__file__)) and a['observer_sha256']==s.sha(Path(observer.__file__)),'Prior 8.25/10 admission identity')
    run=high825.OUT/'SS-high8.25ns-low10ns'/'SS'
    obs=s.read(run/'a3-observation.json'); sim=observer.shared.verify(run,s.read(run/'schedule.json')['stop_ns'])
    s.require(s.sha(run/'a3-observation.json')=='e165bcd367d8cc8211201bb8c97b1a0f2b20487e19be6a9f4fbe00129b267f3a' and obs['status']=='INCONCLUSIVE' and obs['simulation_sha256']==s.sha(run/'simulation.json') and obs['preflight_sha256']==s.sha(run/'preflight.json') and obs['observer_sha256']==s.sha(Path(observer.__file__)) and all(obs[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'Reviewed 8.25/10 provenance')
    s.require(obs['gates']==dict(clock=True,no_artificial_ic=True,address_mode_wl=True,protocol=True,retention=True,reads=False,write_readback=False),'Reviewed 8.25/10 gates')
    # 8.375/10 remains inconclusive after independent replay. Test interaction
    # of two independently passing widths (8.5 high, 8 low), diagnostic only.
    import phase3_4x8_v7_a3_high8375_queue as high8375
    high8375.prepare()
    a=s.read(high8375.ADMISSION)
    s.require(a['manifest_sha256']==s.sha(high8375.OUT/'manifest.json') and a['regression_sha256']==s.sha(high8375.OUT/'regression.json') and a['queue_sha256']==s.sha(Path(high8375.__file__)) and a['observer_sha256']==s.sha(Path(observer.__file__)),'Prior 8.375/10 admission identity')
    run=high8375.OUT/'SS-high8.375ns-low10ns'/'SS'
    obs=s.read(run/'a3-observation.json'); sim=observer.shared.verify(run,s.read(run/'schedule.json')['stop_ns'])
    s.require(s.sha(run/'a3-observation.json')=='788112b02ef96f0760d39990f12dff040f2848903a81ac595bd5d0f2636f2b66' and obs['status']=='INCONCLUSIVE' and obs['simulation_sha256']==s.sha(run/'simulation.json') and obs['preflight_sha256']==s.sha(run/'preflight.json') and obs['observer_sha256']==s.sha(Path(observer.__file__)) and all(obs[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'Reviewed 8.375/10 provenance')
    s.require(obs['gates']==dict(clock=True,no_artificial_ic=True,address_mode_wl=True,protocol=True,retention=True,reads=False,write_readback=False),'Reviewed 8.375/10 gates')
    src=s.read(p.OUT/'manifest.json')
    s.require(s.sha(p.OUT/'manifest.json')==SOURCE_SHA and src['candidate']==s.V7_PEX_SHA and src['runner_sha256']==s.sha(Path(p.__file__)),'Source manifest identity')
    s.require(src['waveform_source_sha256']==s.sha(s.V7/'tools/strongarm_nominal/nominal_prepare.py'),'Waveform generator identity')
    for name,c in src['cases'].items():
        run=p.OUT/name/'SS';pre=s.read(run/'preflight.json')
        s.require(s.sha(run/'preflight.json')==c['preflight_sha256'] and pre['physical_pex_sha256']==s.V7_PEX_SHA and all(s.sha(run/n)==h for n,h in pre['outputs'].items()),'Source case '+name)
        s.require(s.sha(run/'model_hashes.json')==src['model_manifest_sha256'] and len(s.read(run/'model_hashes.json'))==319,'Model identity')
    return src


def prepare():
    src=validate_source();cases={}
    for name in ORDER:
        original=p.OUT/name/'SS';run=OUT/name/'SS';run.mkdir(parents=True,exist_ok=True)
        pre=s.read(original/'preflight.json')
        s.require('set num_threads=8' in (original/'bench.spice').read_text().splitlines(),'OMP8 card')
        for n,h in pre['outputs'].items():
            if not (run/n).exists(): shutil.copyfile(original/n,run/n)
            s.require(s.sha(run/n)==h,'Derived input '+n)
        ready=dict(pre,gate='READY',active_strongarm=8,execution_eligible=True,source_preflight_sha256=s.sha(original/'preflight.json'))
        if (run/'preflight.json').exists():s.require(s.read(run/'preflight.json')==ready,'Derived preflight drift')
        else:s.write(run/'preflight.json',ready)
        cases[name]=dict(src['cases'][name],source_preflight_sha256=src['cases'][name]['preflight_sha256'],preflight_sha256=s.sha(run/'preflight.json'))
    data=dict(candidate=s.V7_PEX_SHA,image=src['image'],source_manifest_sha256=SOURCE_SHA,owner='M1',qualification='DIAGNOSTIC_ONLY',signoff_achieved=False,cases=cases,monitor_sha256=s.sha(s.V7_OMP_TOOL),queue_sha256=s.sha(Path(__file__)),observer_sha256=s.sha(Path(observer.__file__)))
    m=OUT/'manifest.json'
    if m.exists():s.require(s.read(m)==data,'Derived manifest drift')
    else:s.write(m,data)
    return data


def docker(data):
    return ['docker','run','--rm','--pull','never','--network','none','--mount',f'type=bind,source={s.V7},target=/work','--mount',f'type=bind,source={OUT},target=/a3','-w','/work','--user',f'{os.getuid()}:{os.getgid()}']


def admit():
    s.require(not s.busy() and not (s.STATE/'m1-pause.json').exists(),'M1 busy or paused')
    s.require(s.v7_openmp_qualified(),'OMP8 not qualified')
    data=prepare()
    s.command(['docker','image','inspect',data['image']],capture=True)
    code="import sys; from pathlib import Path; sys.path.insert(0,'/work/tools/phase3'); import compact_sweep as c; [c.model_check(Path(x)) for x in sys.argv[1:]]; print('319 models verified per case')"
    s.command([*docker(data),'--entrypoint','python3',data['image'],'-B','-c',code,*[f'/a3/{n}/SS' for n in ORDER]])
    reg=observer.regression();s.require(reg['status']=='PASS_OFFLINE_REGRESSION','Observer regression')
    r=OUT/'regression.json'
    if r.exists():s.require(s.read(r)==reg,'Regression drift')
    else:s.write(r,reg)
    expected=dict(manifest_sha256=s.sha(OUT/'manifest.json'),regression_sha256=s.sha(r),queue_sha256=s.sha(Path(__file__)),observer_sha256=s.sha(Path(observer.__file__)),status='ADMITTED_DIAGNOSTIC_PILOT',owner='M1',model_files_verified=319)
    if ADMISSION.exists():s.require(s.read(ADMISSION)==expected,'Admission drift')
    else:s.write(ADMISSION,expected)
    print('Admitted',s.sha(ADMISSION),flush=True)


def step():
    data=prepare();a=s.read(ADMISSION)
    s.require(a['manifest_sha256']==s.sha(OUT/'manifest.json') and a['regression_sha256']==s.sha(OUT/'regression.json') and a['queue_sha256']==s.sha(Path(__file__)) and a['observer_sha256']==s.sha(Path(observer.__file__)),'Admission identity')
    for name in ORDER:
        run=OUT/name/'SS';out=run/'a3-observation.json'
        if out.exists():
            x=s.read(out);s.require(x['simulation_sha256']==s.sha(run/'simulation.json') and x['preflight_sha256']==s.sha(run/'preflight.json') and x['observer_sha256']==s.sha(Path(observer.__file__)),'Observation drift')
            s.require(x['status']=='PASS',f'{name} requires A3 review ({x["status"]})')
            continue
        with (s.BASE/'.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if not (run/'simulation.json').exists():
                s.require(not any((run/n).exists() for n in ('attempt.json','waveform.dat','currents.dat','ngspice.log','progress.jsonl')),'Interrupted attempt requires review')
                s.require(shutil.disk_usage(OUT).free>=24*2**30,'Disk reserve')
                s.require(int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))>=4*1024**2,'RAM reserve')
                s.command([*docker(data),'--mount',f'type=bind,source={s.V7_OMP_TOOL},target=/opt/phase3_omp.py,readonly','--init','--cpus','8','--memory','3g','--memory-swap','3584m','--entrypoint','python3',data['image'],'-B','/opt/phase3_omp.py','monitor',f'/a3/{name}/SS'])
            x=observer.audit(run);s.write(out,x);s.checkpoint(f'M1 A3 {name}: {x["status"]}; recibo {s.sha(out)}. Piloto diagnóstico, sem limite Fmax qualificado.');print(name,x['status'],flush=True);return True
    return False

if __name__=='__main__':
    if sys.argv[1]=='admit':
        with (s.STATE/'scheduler.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);admit()
    else: raise SystemExit('Use admit; execution via supervisor')

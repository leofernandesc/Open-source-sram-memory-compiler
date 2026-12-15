#!/usr/bin/env python3
"""Cross-corner 8.5/8 ns diagnostic; preserve the sealed SS pilot."""
import fcntl
import json
import shutil
import sys
from pathlib import Path
import phase3_4x8_supervisor as s
import phase3_4x8_v7_a3_combined85low8_queue as prior
import phase3_4x8_v7_a2_pilot_v2 as tt
import phase3_4x8_v7_a2_ss_pilot as ff

OUT=s.BASE/'v7_a3_cross_corner_20261213'
ADMISSION=OUT/'admission.json'
ORDER=('TT','FF')
observer=prior.observer


def frozen(path, value):
    if path.exists():
        s.require(s.read(path)==value, f'Drift: {path}')
    else: s.write(path,value)


def prepare():
    r=prior.OUT/prior.ORDER[0]/'SS'
    a=s.read(prior.ADMISSION)
    s.require(s.sha(prior.ADMISSION)=='4c1ac19349c47c3b1df15367f23027a499e18c87e313ce8cc3b8d4f611fcb9d1' and a['manifest_sha256']==s.sha(prior.OUT/'manifest.json') and a['observer_sha256']==s.sha(Path(observer.__file__)),'SS admission')
    obs=s.read(r/'a3-observation.json');sim=observer.shared.verify(r,253)
    s.require(s.sha(r/'a3-observation.json')=='0ff9b82e9c549971bfb774061e2930b680640f3c93c1cbe89afe60a26cc6378d' and obs['status']=='PASS' and all(obs['gates'].values()) and obs['simulation_sha256']==s.sha(r/'simulation.json') and obs['preflight_sha256']==s.sha(r/'preflight.json') and all(obs[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'SS result')
    sys.path.insert(0,str(s.V7/'tools/strongarm_nominal'))
    from nominal_prepare import waveform_sources
    plan=prior.p.schedule(8.5,8); points=waveform_sources(plan)
    clk=points['CLK']; rises=[b[0]-.025 for a,b in zip(clk,clk[1:]) if a[1]==0 and b[1]==1]; falls=[b[0]-.025 for a,b in zip(clk,clk[1:]) if a[1]==1 and b[1]==0]
    s.require(len(rises)==len(falls)==len(plan['cycles']) and all(abs(b-a-8.5)<1e-9 for a,b in zip(rises,falls)) and all(abs(b-a-8)<1e-9 for a,b in zip(falls,rises[1:])),'Clock stimulus')
    cases={}; image=None
    for c,src,batch,review in [('TT',tt,s.V7_BATCH,'TT-50ps-5ff.json'),('FF',ff,s.V7_OMP_BATCH,'FF-50ps-5ff-omp8-grid.json')]:
        key=f'{c}-50ps-5ff'; orig=batch/key/c; m=s.read(batch/'manifest.json'); pre=s.read(orig/'preflight.json'); rev=s.read(s.V7_REVIEW/review)
        s.require(s.sha(batch/'manifest.json')==src.V7_MANIFEST_SHA and s.sha(orig/'preflight.json')==m['cases'][key]['preflight_sha256'] and pre['physical_pex_sha256']==s.V7_PEX_SHA and all(s.sha(orig/n)==h for n,h in pre['outputs'].items()),'Source identity '+c)
        s.require(rev['status']=='OBSERVED' and rev['coverage']=={'PASS':516,'ALREADY_VALID':32} and rev['source_sha256']['receipt']==s.sha(orig/'receipt.json'),'Source review '+c)
        config=s.read(orig/'config.json');s.require(config['vdd_v']==1.8 and config['temp_c']==27 and config['slew_ps']==50 and config['load_ff']==5,'Source conditions '+c)
        deck=src.replace_sources((orig/'bench.spice').read_text(),points,plan['stop_ns'])
        s.require(deck.splitlines().count(f'.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" {c.lower()}')==1 and deck.splitlines().count('.temp 27')==1 and deck.splitlines().count('set num_threads=8')==1,'Corner/OMP8 '+c)
        s.require(len(s.read(orig/'model_hashes.json'))==319,'Model count')
        run=OUT/c;run.mkdir(parents=True,exist_ok=True)
        for n in src.INPUTS:
            if not (run/n).exists():shutil.copyfile(orig/n,run/n)
            s.require(s.sha(run/n)==s.sha(orig/n),'Input '+n)
        if (run/'bench.spice').exists():s.require((run/'bench.spice').read_text()==deck,'Deck drift')
        else:(run/'bench.spice').write_text(deck)
        frozen(run/'schedule.json',plan);frozen(run/'config.json',dict(**plan['conditions'],timeout_s=9000,memory_mb=3072))
        ready=dict(gate='READY',active_strongarm=8,execution_eligible=True,physical_pex_sha256=s.V7_PEX_SHA,stop_ns=plan['stop_ns'],outputs={n:s.sha(run/n) for n in (*src.INPUTS,'bench.spice','schedule.json','config.json')},source_preflight_sha256=s.sha(orig/'preflight.json'))
        frozen(run/'preflight.json',ready)
        cases[c]=dict(preflight_sha256=s.sha(run/'preflight.json'),source_manifest_sha256=s.sha(batch/'manifest.json'),source_review_sha256=s.sha(s.V7_REVIEW/review),source_receipt_sha256=s.sha(orig/'receipt.json'))
        s.require(image is None or image==m['image'],'Image drift');image=m['image']
    data=dict(candidate=s.V7_PEX_SHA,image=image,owner='M1',qualification='DIAGNOSTIC_ONLY',signoff_achieved=False,ss_observation_sha256=s.sha(r/'a3-observation.json'),ss_admission_sha256=s.sha(prior.ADMISSION),cases=cases,queue_sha256=s.sha(Path(__file__)),monitor_sha256=s.sha(s.V7_OMP_TOOL),observer_sha256=s.sha(Path(observer.__file__)),waveform_source_sha256=s.sha(s.V7/'tools/strongarm_nominal/nominal_prepare.py'))
    frozen(OUT/'manifest.json',data);return data


def docker(data):
    return [x.replace(str(prior.OUT),str(OUT)) for x in prior.docker(data)]


def admit():
    s.require(not s.busy() and not (s.STATE/'m1-pause.json').exists(),'M1 busy or paused');s.require(s.v7_openmp_qualified(),'OMP8 not qualified')
    data=prepare();s.command(['docker','image','inspect',data['image']],capture=True)
    code="import sys; from pathlib import Path; sys.path.insert(0,'/work/tools/phase3'); import compact_sweep as c; [c.model_check(Path(x)) for x in sys.argv[1:]]; print('319 models verified per case')"
    s.command([*docker(data),'--entrypoint','python3',data['image'],'-B','-c',code,*[f'/a3/{c}' for c in ORDER]])
    r=prior.OUT/prior.ORDER[0]/'SS';s.require(json.loads(json.dumps(observer.audit(r)))==s.read(r/'a3-observation.json'),'SS independent replay')
    reg=observer.regression();s.require(reg['status']=='PASS_OFFLINE_REGRESSION','Observer regression');frozen(OUT/'regression.json',reg)
    frozen(ADMISSION,dict(manifest_sha256=s.sha(OUT/'manifest.json'),regression_sha256=s.sha(OUT/'regression.json'),queue_sha256=s.sha(Path(__file__)),observer_sha256=s.sha(Path(observer.__file__)),status='ADMITTED_DIAGNOSTIC_PILOT',owner='M1',model_files_verified=319));print('Admitted',s.sha(ADMISSION),flush=True)


def step():
    data=prepare();a=s.read(ADMISSION)
    s.require(a['manifest_sha256']==s.sha(OUT/'manifest.json') and a['regression_sha256']==s.sha(OUT/'regression.json') and a['queue_sha256']==s.sha(Path(__file__)) and a['observer_sha256']==s.sha(Path(observer.__file__)),'Admission identity')
    for c in ORDER:
        run=OUT/c;out=run/'a3-observation.json'
        if out.exists():
            x=s.read(out);sim=observer.shared.verify(run,253);s.require(x['simulation_sha256']==s.sha(run/'simulation.json') and x['preflight_sha256']==s.sha(run/'preflight.json') and x['observer_sha256']==s.sha(Path(observer.__file__)) and all(x[k]==sim[k] for k in ('waveform_sha256','currents_sha256')),'Observation drift');continue
        with (s.BASE/'.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if not (run/'simulation.json').exists():
                s.require(not any((run/n).exists() for n in ('attempt.json','waveform.dat','currents.dat','ngspice.log','progress.jsonl')),'Interrupted attempt requires review')
                s.require(shutil.disk_usage(OUT).free>=24*2**30,'Disk reserve')
                s.require(int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))>=4*1024**2,'RAM reserve')
                s.command([*docker(data),'--mount',f'type=bind,source={s.V7_OMP_TOOL},target=/opt/phase3_omp.py,readonly','--init','--cpus','8','--memory','3g','--memory-swap','3584m','--entrypoint','python3',data['image'],'-B','/opt/phase3_omp.py','monitor',f'/a3/{c}'])
            x=observer.audit(run);s.write(out,x);s.checkpoint(f'M1 A3 {c} 8,5/8 ns: {x["status"]}; recibo {s.sha(out)}. Diagnóstico sem Fmax qualificado.');print(c,x['status'],flush=True);return True
    return False

if __name__=='__main__':
    with (s.STATE/'scheduler.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);admit()

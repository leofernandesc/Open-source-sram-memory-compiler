#!/usr/bin/env python3
"""Admit and supervise the versioned v7 DATA0 setup pilot on M1."""
import fcntl
import os
from pathlib import Path
import shutil
import sys

import phase3_4x8_supervisor as s
import phase3_4x8_v7_a2_observer as observer

OUT = s.BASE / 'v7_a2_data0_setup_pilot_v2_20261209'
MANIFEST_SHA = '3434131f5a5e7f13c7d2f14f02005c5538577941de2fb73b22d59ea3fafd5f8e'
ADMISSION = OUT / 'admission.json'
OBSERVER = Path(observer.__file__).resolve()


def inputs():
    s.require(s.sha(OUT/'manifest.json') == MANIFEST_SHA, 'A2 manifest identity')
    data = s.read(OUT/'manifest.json')
    source = s.v7_manifest()
    s.require(data['candidate'] == s.V7_PEX_SHA and data['image'] == source['image'] and data['source_manifest_sha256'] == s.V7_MANIFEST_SHA and data['threads'] == 8, 'A2 candidate/image')
    for name, digest in source['runtime'].items():
        s.require(s.sha(s.V7/name) == digest, 'Runtime: '+name)
    for name, digest in source['observers'].items():
        s.require(s.sha(observer.REFERENCE/name) == digest, 'Archived observer: '+name)
    qual = s.V7_OMP_BENCH/'qualification.json'
    s.require(s.read(qual)['status'] == 'QUALIFIED_OMP8' and s.read(qual)['controlled_electrical_equivalence'], 'OMP8 qualification')
    s.v7_manifest(s.V7_OMP_BATCH)
    for name, case in data['cases'].items():
        run = OUT/name/'TT'
        s.require(s.sha(run/'preflight.json') == case['preflight_sha256'], 'A2 case identity')
        pre = s.read(run/'preflight.json')
        s.require(pre['physical_pex_sha256'] == s.V7_PEX_SHA and pre['stop_ns'] == 305.5 and all(s.sha(run/n)==h for n,h in pre['outputs'].items()), 'A2 input identity')
        s.require(s.sha(run/'model_hashes.json') == data['model_manifest_sha256'] and len(s.read(run/'model_hashes.json')) == 319, 'A2 model identity')
    return data, dict(manifest_sha256=MANIFEST_SHA, observer_sha256=s.sha(OBSERVER), queue_sha256=s.sha(Path(__file__).resolve()), omp_monitor_sha256=s.sha(s.V7_OMP_TOOL), omp_qualification_sha256=s.sha(qual), owner='M1', qualification='DIAGNOSTIC_ONLY', signoff_achieved=False)


def docker(data):
    return ['docker','run','--rm','--pull','never','--network','none','--mount',f'type=bind,source={s.V7},target=/work','--mount',f'type=bind,source={OUT},target=/a2','-w','/work','--user',f'{os.getuid()}:{os.getgid()}']


def admit():
    data, identity = inputs()
    if ADMISSION.exists():
        validate()
        return
    regression = observer.regression()
    s.require(regression['status']=='PASS_OFFLINE_REGRESSION' and regression['observer_sha256']==identity['observer_sha256'], 'Observer regression')
    s.command(['docker','image','inspect',data['image']],capture=True)
    code = "import sys; from pathlib import Path; sys.path.insert(0,'/work/tools/phase3'); import compact_sweep as c; [c.model_check(Path(x)) for x in sys.argv[1:]]; print('319 models verified per case')"
    s.command([*docker(data),'--entrypoint','python3',data['image'],'-B','-c',code,*[f'/a2/{n}/TT' for n in data['cases']]])
    s.write(ADMISSION,dict(identity,status='ADMITTED_PILOT',at=s.now(),regression=regression,models_verified_per_case=319))
    s.checkpoint(f'A2 v7 DATA0 rise setup piloto TT, 4 casos preparados, admissão M1 SHA256 {s.sha(ADMISSION)}; manifesto {MANIFEST_SHA}; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 26/27, TT-25ps-5ff externo pendente; M2 7/7 TT coletados. GPU peso 0.')


def validate():
    data, identity = inputs()
    receipt = s.read(ADMISSION)
    s.require(receipt['status']=='ADMITTED_PILOT' and all(receipt[k]==v for k,v in identity.items()) and receipt['models_verified_per_case']==319 and receipt['regression']['status']=='PASS_OFFLINE_REGRESSION', 'A2 admission drift')
    return data


def status():
    data = s.read(OUT/'manifest.json')
    rows = {}
    for name in data['cases']:
        run = OUT/name/'TT'
        rows[name] = s.read(run/'a2-observation.json')['status'] if (run/'a2-observation.json').exists() else 'COMPLETED_UNAUDITED' if (run/'simulation.json').exists() else 'ATTEMPT' if (run/'attempt.json').exists() else 'PREPARED'
    return dict(owner='M1',admitted=ADMISSION.exists(),cases=rows,qualification='PROVISIONAL')


def step():
    if not ADMISSION.exists():
        return False
    data = validate()
    for name in sorted(data['cases'],key=lambda n:data['cases'][n]['programmed_offset_ps']):
        run = OUT/name/'TT'
        result = run/'a2-observation.json'
        if result.exists():
            item=s.read(result)
            s.require(item['observer_sha256']==s.sha(OBSERVER) and item['simulation_sha256']==s.sha(run/'simulation.json') and item['status'] in ('PASS','FAIL'), 'A2 pilot requires review: '+name)
            if data['cases'][name]['programmed_offset_ps']==-4000:
                s.require(item['status']=='PASS','A2 safe anchor requires review')
            continue
        with (s.BASE/'.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if not (run/'simulation.json').exists():
                s.require(not any((run/n).exists() for n in ('attempt.json','waveform.dat','currents.dat','ngspice.log')), 'A2 interrupted attempt requires review: '+name)
                s.require(shutil.disk_usage(OUT).free>=24*2**30,'A2 disk reserve')
                available=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))
                s.require(available>=4*2**20,'A2 RAM reserve')
                s.command([*docker(data),'--mount',f'type=bind,source={s.V7_OMP_TOOL},target=/opt/phase3_omp.py,readonly','--init','--cpus','8','--memory','3g','--memory-swap','3584m','--entrypoint','python3',data['image'],'-B','/opt/phase3_omp.py','monitor',f'/a2/{name}/TT'])
            item=observer.audit(run)
            s.write(result,item)
            s.checkpoint(f'A2 v7 {name}: {item["status"]}, setup efetivo {item["actual_setup_ps"]} ps, duração {item["elapsed_s"]:.2f} s, observação SHA256 {s.sha(result)}, simulação SHA256 {item["simulation_sha256"]}.')
            return True
    return False


if __name__=='__main__':
    if sys.argv[1]=='admit':
        with (s.STATE/'scheduler.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            s.require(not s.busy() and not (s.STATE/'m1-pause.json').exists(),'M1 not eligible')
            admit()
    elif sys.argv[1]=='status':
        print(status())

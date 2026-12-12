#!/usr/bin/env python3
"""Measure deselected, clock-stopped v7 supply power after initialization."""
import fcntl
import os
from pathlib import Path
import shutil
import sys

import phase3_4x8_supervisor as s
from phase3_4x8_v7_a2_ss_pilot import replace_sources, INPUTS

OUT = s.BASE / 'v7_a5_static_power_extended_20261211'
WINDOW = (270, 310)
SCRIPT = Path(__file__).resolve()


def prepare():
    sys.path.insert(0, str(s.V7/'tools/strongarm_nominal'))
    from nominal_prepare import waveform_sources
    cases = {}
    for corner in ('TT', 'SS', 'FF'):
        batch = s.V7_BATCH if corner == 'TT' else s.V7_OMP_BATCH
        name = f'{corner}-50ps-5ff'
        source = batch/name/corner
        manifest = s.v7_manifest(batch)
        pre = s.read(source/'preflight.json')
        s.require(s.sha(source/'preflight.json') == manifest['cases'][name]['preflight_sha256'] and
                  pre['physical_pex_sha256'] == s.V7_PEX_SHA and
                  all(s.sha(source/n) == h for n,h in pre['outputs'].items()) and
                  len(s.read(source/'model_hashes.json')) == 319, 'A5 source identity')
        review = s.v7_review_case(batch,name)
        s.require(review['status'] == 'OBSERVED' and review['coverage'] == {'PASS':516,'ALREADY_VALID':32}, 'A5 source review')
        plan = s.read(source/'schedule.json')
        plan['cycles'] = [c for c in plan['cycles'][:15] if c['cycle'] not in (6,7,8,9)]
        plan['stop_ns'] = 425.5
        for c in plan['cycles']:
            if c['cycle'] >= 10:
                for key in ('rise_ns','fall_ns','start_ns','end_ns','control_start_ns','host_enable_ns','host_off_ns','host_payload_ns'):
                    if isinstance(c.get(key),(int,float)):
                        c[key] += 120
                if 'calibration' in c:
                    c['calibration']['weak_on_ns'] += 120
        plan['conditions']['load_ff'] = 10
        plan['static_window_ns'] = list(WINDOW)
        plan['static_clock_state'] = 0
        plan['static_address'] = 3
        plan['static_contents'] = [255,0,255,0]
        points = waveform_sources(plan)
        s.require(all(not 120.05 < t < 327 for t,_ in points['CLK']), 'Clock toggles during static hold')
        s.require(all(not WINDOW[0] <= t <= WINDOW[1] for samples in points.values() for t,_ in samples), 'Stimulus toggles during measurement')
        run = OUT/corner
        run.mkdir(parents=True,exist_ok=True)
        for n in INPUTS:
            if not (run/n).exists():
                shutil.copyfile(source/n,run/n)
            s.require(s.sha(run/n)==s.sha(source/n),'Copied input drift')
        deck = (source/'bench.spice').read_text()
        if corner == 'TT':
            s.require(deck.splitlines().count('set num_threads=1')==1,'Thread card')
            deck = deck.replace('set num_threads=1\n','set num_threads=8\n')
        deck = replace_sources(deck,points,plan['stop_ns'])
        if not (run/'bench.spice').exists():
            (run/'bench.spice').write_text(deck)
        s.require((run/'bench.spice').read_text()==deck,'Existing deck drift')
        for n,data in [('schedule.json',plan),('config.json',dict(**plan['conditions'],timeout_s=9000,memory_mb=3072))]:
            if not (run/n).exists():
                s.write(run/n,data)
            s.require(s.read(run/n)==data,'Existing input drift')
        preflight = dict(gate='READY',active_strongarm=8,physical_pex_sha256=s.V7_PEX_SHA,stop_ns=plan['stop_ns'],
                         outputs={n:s.sha(run/n) for n in (*INPUTS,'bench.spice','schedule.json','config.json')})
        if not (run/'preflight.json').exists():
            s.write(run/'preflight.json',preflight)
        s.require(s.read(run/'preflight.json')==preflight,'Existing preflight drift')
        cases[corner] = dict(preflight_sha256=s.sha(run/'preflight.json'),source_preflight_sha256=s.sha(source/'preflight.json'),
                             source_receipt_sha256=s.sha(source/'receipt.json'),model_manifest_sha256=s.sha(run/'model_hashes.json'))
    result = dict(candidate=s.V7_PEX_SHA,image=manifest['image'],runner_sha256=s.sha(SCRIPT),
                  stimulus_renderer_sha256=s.sha(s.ROOT/'tools/phase3_4x8_v7_a2_ss_pilot.py'),
                  waveform_source_sha256=s.sha(s.V7/'tools/strongarm_nominal/nominal_prepare.py'),
                  observer_sha256=s.sha(s.ROOT/'tools/phase3_4x8_v7_a2_observer_v3.py'),
                  omp_monitor_sha256=s.sha(s.V7_OMP_TOOL),omp_qualification_sha256=s.sha(s.V7_OMP_BENCH/'qualification.json'),
                  cases=cases,window_ns=list(WINDOW),owner='M1',qualification='DIAGNOSTIC_ONLY',signoff_achieved=False)
    path=OUT/'manifest.json'
    if not path.exists():
        s.write(path,result)
    s.require(s.read(path)==result,'A5 manifest drift')
    print(path,s.sha(path))


def validate():
    data=s.read(OUT/'manifest.json')
    for path,key in ((SCRIPT,'runner_sha256'),(s.ROOT/'tools/phase3_4x8_v7_a2_ss_pilot.py','stimulus_renderer_sha256'),
                     (s.V7/'tools/strongarm_nominal/nominal_prepare.py','waveform_source_sha256'),
                     (s.ROOT/'tools/phase3_4x8_v7_a2_observer_v3.py','observer_sha256'),
                     (s.V7_OMP_TOOL,'omp_monitor_sha256'),(s.V7_OMP_BENCH/'qualification.json','omp_qualification_sha256')):
        s.require(s.sha(path)==data[key],'A5 runtime drift: '+key)
    s.require(data['candidate']==s.V7_PEX_SHA and data['owner']=='M1' and set(data['cases'])=={'TT','SS','FF'} and
              s.read(s.V7_OMP_BENCH/'qualification.json')['status']=='QUALIFIED_OMP8','A5 manifest identity')
    for corner,case in data['cases'].items():
        run=OUT/corner
        pre=s.read(run/'preflight.json')
        s.require(s.sha(run/'preflight.json')==case['preflight_sha256'] and pre['physical_pex_sha256']==s.V7_PEX_SHA and
                  all(s.sha(run/n)==h for n,h in pre['outputs'].items()) and
                  s.sha(run/'model_hashes.json')==case['model_manifest_sha256'] and len(s.read(run/'model_hashes.json'))==319,'A5 case drift')
    return data


def audit(run):
    import numpy as np
    import phase3_4x8_v7_a2_observer_v3 as observer
    plan=s.read(run/'schedule.json')
    sim=observer.verify(run,plan['stop_ns'])
    replay,trace,t,signals=observer.load_trace(run)
    from review_phase3_bus_ss import le, bounded_current, currents
    cols=trace.cols
    start,end=plan['static_window_ns']
    gates={}
    gates['deselected_clock_low']=trace.through(start,end,[le(cols['v(CLK)'],.36),
                 le(cols['v(HOST_EN)'],.36),le(cols['v(HOST_WEAK_EN)'],.36)])
    arr=np.asarray(trace.rows)
    mask=(t>=start)&(t<=end)
    s.require(np.count_nonzero(mask)>100,'Insufficient static samples')
    gates['controls_high']=all(float(np.min(arr[mask,cols['v('+pin+')']]))>=1.44 for pin in ('CSb','OEb','WEb'))
    ownership=[]
    for b in range(8):
        host,_,weak=currents(cols,b,False)
        ownership+=bounded_current(host)+bounded_current(weak)
    gates['host_disconnected']=trace.through(start,end,ownership)
    cells=s.read(run/'internals.json')['probes']['columns']
    gates['retention_32_bits']=all(replay.result_range(replay.state_range(t,signals,cells[str(b)]['voltages']['cells'][str(row)],start,end,(word>>b)&1))=='PASS'
                                    for row,word in enumerate(plan['static_contents']) for b in range(8))
    gates['post_hold_readback']=all(observer.compact.nominal.read_metrics(trace,c,observer.compact.nominal.Results(run))[0]
                                  for c in plan['cycles'] if c['kind'] in ('read','prime'))
    raw=np.loadtxt(run/'currents.dat',skiprows=1)
    tt=raw[:,0]*1e9
    p=-raw[:,1]*raw[:,2]
    s.require(np.all(np.isfinite(raw)) and np.all(np.diff(tt)>0) and tt[0]<start<end<tt[-1],'Invalid current trace')
    def mean(a,b):
        tx=np.r_[a,tt[(tt>a)&(tt<b)],b]
        px=np.interp(tx,tt,p)
        return float(np.sum(np.diff(tx)*(px[1:]+px[:-1])/2)/(b-a))
    first,second=mean(start,(start+end)/2),mean((start+end)/2,end)
    return dict(status='MEASURED' if all(gates.values()) else 'INCONCLUSIVE',gates=gates,corner=run.name,
                candidate=s.V7_PEX_SHA,window_ns=[start,end],mean_power_w=mean(start,end),half_window_power_w=[first,second],
                elapsed_s=sim['elapsed_s'],simulation_sha256=s.sha(run/'simulation.json'),preflight_sha256=s.sha(run/'preflight.json'),
                waveform_sha256=s.sha(run/'waveform.dat'),currents_sha256=s.sha(run/'currents.dat'),qualification='DIAGNOSTIC_ONLY',signoff_achieved=False)


def status():
    if not (OUT/'manifest.json').exists():
        return {'status':'NOT_PREPARED'}
    return {c:s.read(OUT/c/'static-audit.json')['status'] if (OUT/c/'static-audit.json').exists() else
            'ATTEMPT' if (OUT/c/'attempt.json').exists() else 'PREPARED' for c in ('TT','SS','FF')}


def step():
    if not (OUT/'manifest.json').exists():
        return False
    data=validate()
    for corner in ('TT','SS','FF'):
        run=OUT/corner
        result=run/'static-audit.json'
        if result.exists():
            s.require(s.read(result)==audit(run),'A5 replay drift')
            continue
        with (s.BASE/'.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if not (run/'simulation.json').exists():
                s.require(not any((run/n).exists() for n in ('attempt.json','waveform.dat','currents.dat','ngspice.log')),'Interrupted A5 attempt preserved')
                s.require(shutil.disk_usage(OUT).free>=24*2**30,'A5 disk reserve')
                available=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))
                s.require(available>=4*2**20,'A5 RAM reserve')
                s.command(['docker','run','--rm','--pull','never','--network','none','--mount',f'type=bind,source={s.V7},target=/work',
                           '--mount',f'type=bind,source={OUT},target=/a5','--mount',f'type=bind,source={s.V7_OMP_TOOL},target=/opt/phase3_omp.py,readonly',
                           '-w','/work','--user',f'{os.getuid()}:{os.getgid()}','--init','--cpus','8','--memory','3g','--memory-swap','3584m',
                           '--entrypoint','python3',data['image'],'-B','/opt/phase3_omp.py','monitor',f'/a5/{corner}'])
            item=audit(run)
            s.write(result,item)
            s.checkpoint(f'A5 v7 potência estática {corner}: {item["status"]}, {item["mean_power_w"]*1e6:.6f} µW; gates {item["gates"]}; recibo {s.sha(result)}. Capacitância efetiva e domínio pendentes.')
            return True
    return False


if __name__=='__main__':
    if sys.argv[1]=='step':
        print(step())
    elif sys.argv[1]=='prepare':
        prepare()
    elif sys.argv[1]=='validate':
        print('Validated',len(validate()['cases']),'decks')
    elif sys.argv[1]=='status':
        print(status())
    else:
        raise SystemExit('Use prepare, validate or status; supervisor owns simulation.')

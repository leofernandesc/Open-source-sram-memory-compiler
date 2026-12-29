"""One SS-only operating-point experiment, built from the sealed nominal and follow-up decks."""
import argparse
import fcntl
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools/strongarm_nominal'))
from nominal_prepare import OUT, PEX, DIGEST, IMAGE, BRANCH, git, load, sha, render
from phase3_transfer.archive import pack, verify
from integrated_analyzer import observers

PARENT=OUT.with_name('strongarm_nominal_ss_investigation_20261203')
FOLLOW=PARENT/'followup/SS'
WORK=OUT.with_name('strongarm_nominal_ss_antecedencia_20261203')
RUN=WORK/'SS'
REF=OUT/'source/integrated/reference'


def module(name,p):
    spec=spec_from_file_location(name,p)
    obj=module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


arch=module('ss_advance_supervisor',ROOT/'tools/strongarm_integrated/campaign.py')
save=arch.atomic_json


def prefix_evidence():
    rec=load(FOLLOW/'receipt.json')
    for n in ('waveform.dat','followup_result.json','instrumentation.json','simulation.json','schedule.json'):
        assert sha(FOLLOW/n)==rec['files'][n],n
    q=load(FOLLOW/'followup_result.json')
    assert q['readback27']['word_hex']=='0xF0' and q['waveform_sha256']==rec['files']['waveform.dat']
    ten=[p for p in q['measurements'] if p['metric']=='tDATA_ENABLE' and p['status']=='PASS']
    assert len(ten)==q['valid_probe_count']==24
    lanes=[]
    for b in range(8):
        d,=q['write_path'][f'latch_d{b}']['crossing50_s']['fall']
        clk,=q['write_path'][f'latch_clk{b}']['crossing50_s']['rise']
        a=(clk-d)*1e12
        assert (140<=a<=151 if b<4 else 47<=a<=56),a
        lanes.append(dict(bit=b,setup_at_probes_ps=a,d50_s=d,clk50_s=clk,
                          storage=q['stored26'][str(b)],din=q['din_checks26'][b]))
    return dict(source_receipt_sha256=sha(FOLLOW/'receipt.json'),waveform_sha256=q['waveform_sha256'],
                lanes=lanes,ten=ten,readback=q['readback27'])


def schedule():
    states=[None]*4
    cycles=[]
    def add(kind,row,expected=None,*,advance=0,epoch=0,tag=None,pair=None,origin=None,old=None):
        i=len(cycles); rise=10+20*i
        fall=rise+10
        rec=dict(cycle=i,row=row,kind=kind,operation='read' if kind in ('read','prime') else kind,
                 rise_ns=rise,fall_ns=fall,control_start_ns=rise-3-advance,
                 start_ns=rise-3.5-epoch,end_ns=rise+16.5-epoch,
                 initial_contents=states.copy(),advance_ns=advance,tag=tag)
        if expected is not None:
            rec['expected']=expected
        if pair is not None:
            rec['energy_ref']=pair['cycle']
        if rec['operation']=='read':
            rec['calibration']=dict(weak_on_ns=fall+5)
        if kind=='read':
            rec.update(previous_word=old,write_cycle=origin['cycle'])
        if kind=='write':
            rec.update(host_enable_ns=rise-1.5-advance,host_off_ns=rise+14,
                       host_payload_ns=rise-2.9-advance)
            # Release the host inside the shifted energy window, after CLK↓.
            if epoch:
                rec['host_off_ns']=min(rec['host_off_ns'],rec['end_ns']-.5)
            states[row]=expected
        cycles.append(rec)
        return rec
    add('idle',0)
    for b in range(4):
        add('write',b,255 if b%2==0 else 0)
    add('prime',3,0)
    add('idle',0)
    init0=add('write',0,0)
    add('idle',1)
    init1=add('write',1,255)
    add('idle',2)
    i26=add('idle',2,epoch=2,tag='idle_c25_advanced_window')
    c26=add('write',2,0,advance=2,epoch=2,tag='c26_plus_2ns',pair=i26)
    add('idle',3)
    i29=add('idle',3,tag='idle_c28')
    c29=add('write',3,255,tag='c29_nominal',pair=i29)
    add('idle',3)
    refs=[add('idle',b,tag=f'idle_c{31+b}') for b in range(4)]
    add('prime',3,255)
    origins=(init0,init1,c26,c29)
    for b in range(4):
        rd=add('read',b,0 if not b%2 else 255,tag=f'c{36+b}',pair=refs[b],origin=origins[b],
               old=255 if not b%2 else 0)
        origins[b]['readback_cycle']=rd['cycle']
    # Restore target cell and previously captured DIN=0xFF, then precondition Q/read,
    # followed by the same two idle cycles at address 2.
    add('write',3,0)
    add('write',2,255)
    add('prime',3,0)
    add('idle',2)
    i_small=add('idle',2,epoch=1,tag='idle_c25_second_trial')
    small=add('write',2,0,advance=1,epoch=1,tag='c26_plus_1ns',pair=i_small)
    add('prime',1,255)
    rd=add('read',2,0,tag='readback_c26_plus_1ns',origin=small,old=255)
    small['readback_cycle']=rd['cycle']
    add('idle',2)
    assert c26['initial_contents']==small['initial_contents']==[0,255,255,0]
    for z in cycles:
        if 'energy_ref' in z:
            ref=cycles[z['energy_ref']]
            assert z['initial_contents']==ref['initial_contents'] and z['row']==ref['row']
    return dict(cycles=cycles,stop_ns=cycles[-1]['end_ns'],conditions=load(OUT/'SS/schedule.json')['conditions'])


FILES=('binding.spice','fabric.spice','model_hashes.json','probes.json','internals.json','voltage_nodes.json',
       'instrumentation.json')


def prepare():
    assert git('branch','--show-current')==BRANCH and sha(PEX)==DIGEST
    assert not WORK.exists(),WORK
    evidence=prefix_evidence()
    proof=load(FOLLOW/'receipt.json')
    for n in FILES:
        assert sha(FOLLOW/n)==proof['files'][n],n
    RUN.mkdir(parents=True)
    for n in FILES:
        shutil.copyfile(FOLLOW/n,RUN/n)
    observers(REF)
    plan=schedule()
    text=render((OUT/'source/integrated/SS/bench.spice').read_text(),load(RUN/'voltage_nodes.json'),plan)
    assert 'V_HOST_WEAK_EN HOST_WEAK_EN 0 PWL(0.00000n 0.0\n+ )' in text
    text=re.sub(r'(?m)^(V_\w+ \w+ 0) PWL\(0\.00000n ([\d.]+)\n\+ \)$',r'\1 \2',text)
    (RUN/'bench.spice').write_text(text)
    cfg=load(OUT/'SS/config.json')
    cfg['deck']['sha256']=sha(RUN/'bench.spice')
    save(RUN/'config.json',cfg)
    save(RUN/'schedule.json',plan)
    save(WORK/'followup_preserved.json',evidence)
    save(RUN/'preflight.json',dict(gate='READY',active_strongarm=8,stop_ns=plan['stop_ns'],
        physical_pex_sha256=DIGEST,image=IMAGE,outputs={f.name:sha(f) for f in RUN.iterdir()},
        runtime={str(p.relative_to(ROOT)):sha(p) for p in
                 (Path(__file__).resolve(),ROOT/'tools/strongarm_nominal/analyze.py',
                  ROOT/'tools/strongarm_nominal/nominal_prepare.py',ROOT/'tools/strongarm_nominal/monitor.py',
                  ROOT/'tools/strongarm_uniform/run_once.py')},
        reference_files={k:h for k,h in load(OUT/'manifest.json')['files'].items()
                         if k.startswith('source/integrated/reference/')},
        source_receipt_sha256=evidence['source_receipt_sha256']))
    print(plan['stop_ns'],'ns',flush=True)


def check(models=False):
    assert git('branch','--show-current')==BRANCH
    p=load(RUN/'preflight.json')
    assert p['physical_pex_sha256']==sha(PEX)==DIGEST and p['image']==IMAGE
    for base,items in ((RUN,p['outputs']),(ROOT,p['runtime']),(OUT,p['reference_files'])):
        for file,h in items.items():
            assert sha(base/file)==h,file
    assert sha(FOLLOW/'receipt.json')==p['source_receipt_sha256']
    if models:
        code='''import hashlib,json,pathlib,sys
m=json.loads(pathlib.Path(sys.argv[1]).read_text())
assert len(m)==319 and pathlib.Path('/opt/ngspice/ngspice-44.2/bin/ngspice').is_file()
assert all(hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h for p,h in m.items())
'''
        arch.docker('run','--rm',*arch.image_args(),'-B','-c',code,
                    str((RUN/'model_hashes.json').relative_to(ROOT)),check=True)
    print(f'OFFLINE_READY | SS | {p["stop_ns"]} ns | dois pontos operacionais',flush=True)


def analyze(sim):
    for f,key in [('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'),('ngspice.log','log_sha256')]:
        assert sha(RUN/f)==sim[key]
    nominal=module('ss_advance_nominal_observer',ROOT/'tools/strongarm_nominal/analyze.py')
    replay=observers(REF)
    from analyze_phase3_integrated_ss import high_phase
    from run_phase3_eco_pex import protocol_checks
    from phase3_rc_characterization import crossing
    trace,t,signals=nominal.observations(RUN)
    plan=load(RUN/'schedule.json')['cycles']
    probes=load(RUN/'instrumentation.json')
    pins=load(RUN/'internals.json')['probes']['columns']
    result=nominal.Results(RUN)
    reads={}
    io={}
    for c in plan:
        if c['kind'] in ('read','prime'):
            io[c['cycle']],reads[c['cycle']]=nominal.read_metrics(trace,c,result)
    protocol=protocol_checks(trace.rows,trace.cols,plan)
    overlap=all(x['status']=='PASS' for x in protocol if x['kind']=='no_strong_host_ebuf_overlap')
    trials={}
    writes={}
    for c in plan:
        if 'readback_cycle' not in c:
            continue
        n=c['cycle']
        rb=plan[c['readback_cycle']]
        phase=high_phase(trace.rows,trace.cols,c)
        retained=[]
        for b in range(8):
            q= pins[str(b)]['voltages']['cells'][str(c['row'])]
            lane=replay.state_range(t,signals,q,c['fall_ns']+.55,rb['fall_ns']+5,(c['expected']>>b)&1)
            retained.append(replay.result_range(lane))
        statuses=[x['status'] for x in protocol if x['cycle']==n and x['kind'] in
                  ('write_data_ready_before_we20','no_steady_host_current')]
        valid=(overlap and len(statuses)==16 and all(x=='PASS' for x in statuses) and
               all(x=='PASS' for x in retained) and io[rb['cycle']] and
               all(phase[k] for k in ('wl_ok','mode_ok','address_ok')))
        writes[n]=dict(valid=valid,retention=retained,readback_cycle=rb['cycle'])
        io[n]=valid
        if not c['advance_ns']:
            continue
        def half(name,direction):
            return crossing(trace.rows,trace.cols[probes[name]['node']],(c['rise_ns']-8)*1e-9,
                            (c['rise_ns']+3)*1e-9,.9,direction)
        lead={}
        for b in range(8):
            d=half(f'latch_d{b}','fall')
            clk=half(f'latch_clk{b}','rise')
            lead[str(b)]=(clk[0]-d[0])*1e12 if len(d)==len(clk)==1 else None
        trials[c['tag']]=dict(cycle=n,public_advance_ns=c['advance_ns'],
                             observed_d50_to_clk50_ps=lead,**writes[n])
    for p in result.items:
        c=plan[p['cycle']]
        if c['kind']=='read' and not writes[c['write_cycle']]['valid']:
            p.update(value=None,status='NOT_CHARACTERIZED',reason='source write/readback unverified')
    for c in plan:
        if c['kind']=='read':
            io[c['cycle']] &= writes[c['write_cycle']]['valid']
    energy=nominal.energy_metrics(trace,plan,io,result)
    import csv
    for name,predicate in [('metrics.csv',lambda x:x['metric']!='tOUTPUT_SLEW'),
                           ('metrics_extensions.csv',lambda x:x['metric']=='tOUTPUT_SLEW')]:
        with (RUN/name).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=nominal.FIELDS,extrasaction='ignore')
            writer.writeheader()
            writer.writerows(x for x in result.items if predicate(x))
    save(RUN/'result.json',dict(scope='SS_OPERATING_POINTS_ONLY',waveform_sha256=sim['waveform_sha256'],
        qualification='NOT_CHARACTERIZED',original_nominal_ss='NOT_CHARACTERIZED',
        measurements=result.items,reads=reads,writes=writes,trials=trials,energy_j=energy,gates=result.gates,
        each_condition='schedule.json indexes the address, state, public offsets and integration windows'))


def run():
    check(True)
    name='sram-480-ss-public-advance-01'
    launch,sim=RUN/'launch.json',RUN/'simulation.json'
    if not launch.exists():
        assert arch.container_state(name) is None and not (RUN/'attempt.json').exists()
        assert subprocess.run(['pgrep','-x','ngspice'],stdout=subprocess.DEVNULL).returncode==1
        assert shutil.disk_usage(RUN).free>=2**30
        cmd=['run','-d','--init','--name',name,*arch.image_args(),'-B',
             'tools/strongarm_nominal/monitor.py',str(RUN.relative_to(ROOT))]
        save(launch,dict(command=['docker',*cmd],preflight_sha256=sha(RUN/'preflight.json')))
        arch.docker(*cmd,check=True)
    else:
        assert load(launch)['preflight_sha256']==sha(RUN/'preflight.json')
    if not sim.exists():
        state=arch.container_state(name)
        if state:
            arch.docker('wait',name,check=True)
        if not sim.exists():
            save(sim,dict(status='INCONCLUSIVE',reason='INTERRUPTED_NO_RUNNER_RECEIPT'))
    status=load(sim)
    if status['status']=='COMPLETED' and not (RUN/'result.json').exists():
        analyze(status)
    receipt=RUN/'receipt.json'
    if not receipt.exists():
        save(receipt,dict(simulation=status,pex=DIGEST,files={
            p.name:sha(p) for p in RUN.iterdir() if p.is_file()}))
    assert all(sha(RUN/n)==h for n,h in load(receipt)['files'].items())
    z=Path.home()/'Downloads/phase3_candidate_480_v7_SS_antecedencia_resultados.zip'
    if not z.exists():
        pack(ROOT,z,[str(WORK.relative_to(ROOT)),str(HERE.relative_to(ROOT)),
                     'tools/strongarm_nominal','tools/strongarm_uniform/run_once.py'])
    else:
        verify(z)
    print(z,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','check','run'))
    args=p.parse_args()
    if args.action=='prepare':
        prepare()
    elif args.action=='check':
        check(True)
    else:
        with (WORK/'.lock').open('a') as f:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            run()

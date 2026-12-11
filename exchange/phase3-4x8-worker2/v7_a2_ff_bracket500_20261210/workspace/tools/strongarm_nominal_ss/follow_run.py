"""Launch or resume the one-corner SS follow-up; analyzes only sealed outputs."""
import argparse
import fcntl
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import shutil
import subprocess
import sys

from follow_prepare import TARGET, RESULT, OLD, ROOT, PEX, DIGEST, IMAGE, BRANCH, REFERENCE, git, load, sha
from phase3_transfer.archive import pack


def load_module(name,path):
    spec=spec_from_file_location(name,path)
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HERE=Path(__file__).resolve().parent
RUNNER=ROOT/'tools/strongarm_nominal'
arch=load_module('ss_archived_integrated_supervisor',ROOT/'tools/strongarm_integrated/campaign.py')
save=arch.atomic_json


def check():
    assert git('branch','--show-current')==BRANCH
    p=load(TARGET/'preflight.json')
    assert p['gate']=='READY' and p['physical_pex_sha256']==sha(PEX)==DIGEST and p['image']==IMAGE
    for directory,items in ((TARGET,p['outputs']),(HERE,p['runtime']),(OLD,p['observer_files'])):
        for file,h in items.items():
            assert sha(directory/file)==h,file
    assert sha(OLD/'SS/receipt.json')==p['source']['receipt']
    code='''import hashlib,json,pathlib,sys
m=json.loads(pathlib.Path(sys.argv[1]).read_text())
assert len(m)==319 and pathlib.Path('/opt/ngspice/ngspice-44.2/bin/ngspice').is_file()
for p,h in m.items():
    assert hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h,p
'''
    arch.docker('run','--rm',*arch.image_args(),'-B','-c',code,
                str((TARGET/'model_hashes.json').relative_to(ROOT)),check=True)
    print('OFFLINE_READY | SS-only | 640 ns | models=319',flush=True)


def analyze():
    from integrated_analyzer import observers
    mod=load_module('nominal_wave_observer',RUNNER/'analyze.py')
    sim=load(TARGET/'simulation.json')
    assert sim['status']=='COMPLETED'
    for name,key in [('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'),('ngspice.log','log_sha256')]:
        assert sha(TARGET/name)==sim[key]
    observers(REFERENCE)
    from phase3_rc_characterization import crossing, valid_suffix_start
    from phase3_rc_probe_report import read_word
    from run_phase3_eco_pex import protocol_checks
    from analyze_phase3_integrated_ss import high_phase
    from measure_phase3_access_disable import measure_word
    plan=load(TARGET/'schedule.json')
    snapshots={}
    trace,_,_=mod.observations(TARGET)
    rows,cols=trace.rows,trace.cols
    vectors=load(TARGET/'instrumentation.json')
    c=plan['cycles'][26]
    span=(c['rise_ns']-2.2,c['fall_ns']+.7)
    for name,witness in vectors.items():
        col=cols[witness['node']]
        t0,t1=(t*1e-9 for t in span)
        snapshots[name]=dict(node=witness['node'],samples_v={str(t):trace.value(t,col) for t in
             (528.5,529.5,530.025,530.3,530.6,531,531.5,533.795,536.147,538,540.55)},
             crossing50_s={k:crossing(rows,col,t0,t1,.9,k) for k in ('rise','fall')})
    result=mod.Results(TARGET)
    probes=[mod.output_metrics(trace,c,result) for c in plan['cycles'][29:]]
    selected=high_phase(rows,cols,c)
    checks=[x for x in protocol_checks(rows,cols,[c]) if x['cycle']==26 and x['kind']=='write_data_ready_before_we20']
    pins=load(TARGET/'internals.json')['probes']['columns']
    stored={}
    for b in range(8):
        q,qb=(cols[pins[str(b)]['voltages']['cells']['2'][k][7:-1]] for k in ('q','qb'))
        stored[b]=dict(q=trace.value(540.55,q),qb=trace.value(540.55,qb))
    read=read_word(rows,[row[0] for row in rows],564)
    save(TARGET/'followup_result.json',dict(
        status='DIAGNOSTIC_ONLY',old_nominal_ss='NOT_CHARACTERIZED',
        waveform_sha256=sim['waveform_sha256'],clock_half_v=.9,write26=selected,din_checks26=checks,
        stored26=stored,readback27=read,readback27_historical=measure_word(rows,cols,plan['cycles'][27]),
        probes=probes,measurements=result.items,
        write_path=snapshots,valid_probe_count=sum(x['status']=='PASS' and x['metric']=='tDATA_ENABLE' for x in result.items)))
    print(load(TARGET/'followup_result.json')['valid_probe_count'],'valid tEN observations',flush=True)


def package():
    dest=Path.home()/'Downloads/phase3_candidate_480_v7_nominal_SS_followup.zip'
    members=[str(HERE.relative_to(ROOT)),str(RESULT.relative_to(ROOT))]
    assert shutil.disk_usage(dest.parent).free > sum(p.stat().st_size for p in RESULT.rglob('*') if p.is_file())+128*2**20
    pack(ROOT,dest,members)
    print(dest,flush=True)


def run():
    check()
    name='sram-480-nominal-ss-followup-01'
    launch,sim=TARGET/'launch.json',TARGET/'simulation.json'
    if not launch.exists():
        assert arch.container_state(name) is None and not (TARGET/'attempt.json').exists()
        assert subprocess.run(['pgrep','-x','ngspice'],stdout=subprocess.DEVNULL).returncode==1
        assert shutil.disk_usage(TARGET).free>=2**30,'Exige 1 GiB livre'
        cmd=['run','-d','--init','--name',name,*arch.image_args(),'-B',
             str((RUNNER/'monitor.py').relative_to(ROOT)),str(TARGET.relative_to(ROOT))]
        save(launch,dict(command=['docker',*cmd],preflight_sha256=sha(TARGET/'preflight.json')))
        arch.docker(*cmd,check=True)
    else:
        assert load(launch)['preflight_sha256']==sha(TARGET/'preflight.json')
    state=arch.container_state(name)
    if not sim.exists() and state is not None:
        arch.docker('wait',name,check=True)
        state=arch.container_state(name)
    if not sim.exists():
        save(sim,dict(status='INCONCLUSIVE',termination='INTERRUPTED_NO_RUNNER_RECEIPT',container_state=state))
    if load(sim)['status']=='COMPLETED' and not (TARGET/'followup_result.json').exists():
        analyze()
    receipt=TARGET/'receipt.json'
    if not receipt.exists():
        save(receipt,dict(simulation=load(sim),physical_pex_sha256=DIGEST,
             files={f.name:sha(f) for f in TARGET.iterdir() if f.is_file()}))
    r=load(receipt)
    assert all(sha(TARGET/f)==h for f,h in r['files'].items())
    package()
    return 0 if r['simulation']['status']=='COMPLETED' else 1


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--check',action='store_true')
    g.add_argument('--run',action='store_true')
    arg=p.parse_args()
    if arg.check:
        check()
    else:
        with (TARGET/'.lock').open('a') as f:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            sys.exit(run())

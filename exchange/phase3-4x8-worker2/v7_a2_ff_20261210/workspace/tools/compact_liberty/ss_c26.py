"""Reanalyse the sealed DATA-only run or stage one joint SS c26 confirmation."""
import argparse
import copy
import fcntl
import json
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory

import diagnostics as sup
from analyze_diag import failed_simulation
from build import PEX, archive, require, sha
from nominal_ss import EXTRA, LOAD, SAVE, DIGEST, REF
from prepare import PWL, pwl_points
from prepare_v4 import checked_archive
sys.path.insert(0,str(sup.ROOT/'tools'))
from phase3_transfer.archive import verify

ROOT=sup.ROOT
DATA_ONLY=ROOT/'build/liberty4x8_ss_c26_data_only'
DEFAULT=ROOT/'build/liberty4x8_ss_c26_joint'
REVIEW=ROOT/'build/liberty4x8_functional_review/ss_c26_data_only_reanalysis.json'
WORKER='tools/strongarm_nominal/focus_c26_worker.py'
STOP=566.5
ADVANCE=1.5
JOINT_ADVANCE=2.
SOURCE='build/phase3/strongarm_nominal_ss_investigation_20261203/followup/SS/'
FILES=('binding.spice','fabric.spice','model_hashes.json','probes.json','internals.json',
       'voltage_nodes.json','instrumentation.json')
RUNTIME=(*EXTRA,WORKER)


def change_deck(original,schedule, *, joint=False):
    plan=copy.deepcopy(schedule)
    plan['cycles']=plan['cycles'][:28]
    c=plan['cycles'][26]
    require(c['row']==2 and c['expected']==0 and c['initial_contents']==[0,255,255,0],'critical history')
    expected={f'HOST{b}':c['host_payload_ns'] for b in range(8)}
    expected['HOST_EN']=c['host_enable_ns']
    advance=JOINT_ADVANCE if joint else ADVANCE
    if joint:
        expected.update(CSb=c['control_start_ns'],WEb=c['control_start_ns'])
        prior=plan['cycles'][25]
        require(prior['operation']=='idle' and prior['row']==c['row']
                and min(expected.values())-advance>=prior['fall_ns']+2,
                'early stimulus interferes with prior active clock phase')
    changed={}
    def pwl(m):
        lead,name,text=m.groups()
        points=pwl_points(text)
        truncated=[(t,v) for t,v in points if t<=STOP]
        if name in expected:
            t0=expected[name]
            window={t0,round(t0+.05,5)}
            require(sum(t in window for t,_ in truncated)==2,'missing DATA ramp: '+name)
            truncated=[(round(t-advance,5),v) if t in window else (t,v) for t,v in truncated]
            changed[name]=t0-advance
        require(truncated and all(a[0]<b[0] for a,b in zip(truncated,truncated[1:])),name)
        values=[f'{t:.5f}n {v:.1f}' for t,v in truncated]
        return lead+' PWL('+'\n+ '.join(' '.join(values[i:i+12]) for i in range(0,len(values),12))+')'
    deck=PWL.sub(pwl,original)
    old_tran=f'tran 10p {schedule["stop_ns"]}n 0 25p'
    require(set(changed)==set(expected) and deck.count(old_tran)==1,'deck scope')
    deck=deck.replace(old_tran,f'tran 10p {STOP}n 0 25p')
    c['host_enable_ns']=changed['HOST_EN']
    c['host_payload_ns']=changed['HOST0']
    if joint:
        c['control_start_ns']=changed['CSb']
    plan.update(stop_ns=STOP,scope=('SS c26 joint +2 ns' if joint else 'SS c26 DATA-only')+
                '; original prior accesses; full FF-to-00 transition',
                data_setup_witness_ns=3. if joint else 2.5)
    return deck,plan


def prepare(root, archive_dir, investigation, dry=False, *, review=REVIEW):
    require(dry or not root.exists(),'Use a fresh output')
    reviewed=LOAD(review)
    require(reviewed['causal_result']['status']=='FUNCTIONAL_FAILED' and
            reviewed['causal_result']['observed_word']['word_hex']=='0xF0'
            and reviewed['analysis_code_sha256']==analysis_hashes(),
            'Reproduce DATA-only evidence with the current worker before preparing the joint point')
    transfer=verify(investigation)
    src,src_hash=archive(investigation.parent,investigation.name)
    hist,hist_hash=archive(archive_dir,'*nominal_consolidado.zip')
    nominal,nominal_hash=archive(archive_dir,'*nominal_acesso_io_potencia.zip')
    with src,hist,nominal,TemporaryDirectory(dir=root.parent) as work:
        staging=Path(work)/'staged'
        case=staging/'SS'
        case.mkdir(parents=True)
        p=f'{SOURCE}preflight.json'
        pre=json.loads(src.read(p))
        require(sha(src.read(p))==transfer[p]['sha256'] and pre['physical_pex_sha256']==PEX,'source identity')
        for n in (*FILES,'schedule.json','bench.spice'):
            raw=src.read(SOURCE+n)
            require(sha(raw)==pre['outputs'][n],n)
            (case/n).write_bytes(raw)
        primary=json.loads(nominal.read('SS/receipt.json'))
        require(primary['files']['binding.spice']==DIGEST(case/'binding.spice') and
                primary['files']['model_hashes.json']==DIGEST(case/'model_hashes.json'),'binding/model identity')
        old=json.loads(hist.read(SOURCE+'followup_result.json'))
        old_r=json.loads(hist.read(SOURCE+'receipt.json'))
        require(old_r['files']['followup_result.json']==sha(hist.read(SOURCE+'followup_result.json')) and
                old_r['files']['bench.spice']==DIGEST(case/'bench.spice') and
                old_r['files']['schedule.json']==DIGEST(case/'schedule.json'),'archived follow-up identity')
        require(old['readback27']['word_hex']=='0xF0' and all(old['write26'][k] for k in
                ('address_ok','mode_ok','wl_ok')),'original c26 signature')
        advance_path='build/phase3/strongarm_nominal_ss_antecedencia_20261203/SS/'
        advance_raw=hist.read(advance_path+'result.json')
        advance=json.loads(advance_raw)
        advance_receipt=hist.read(advance_path+'receipt.json')
        require(json.loads(advance_receipt)['files']['result.json']==sha(advance_raw)
                and all(v['valid'] for v in advance['trials'].values()),'archived advance witnesses')
        original=LOAD(case/'schedule.json')
        deck,plan=change_deck((case/'bench.spice').read_text(),original,joint=True)
        nom_plan=json.loads(nominal.read('SS/schedule.json'))
        require(original['cycles'][:26]==nom_plan['cycles'][:26],'prior access history')
        original_c26=original['cycles'][26]
        require(all(original_c26[k]==nom_plan['cycles'][26][k] for k in
                    ('rise_ns','fall_ns','row','control_start_ns','host_payload_ns','host_enable_ns','host_off_ns')),
                'original c26 timing')
        original_points={m[2]:pwl_points(m[3]) for m in PWL.finditer((case/'bench.spice').read_text())}
        new_points={m[2]:pwl_points(m[3]) for m in PWL.finditer(deck)}
        require(set(original_points)==set(new_points),'source inventory')
        for name,points in original_points.items():
            end=525.1 if name.startswith('HOST') and name[4:].isdigit() else (
                526.5 if name=='HOST_EN' else 525. if name in ('CSb','WEb') else STOP)
            require([p for p in points if p[0]<end]==[p for p in new_points[name] if p[0]<end],
                    f'prefix {name}')
        (case/'bench.spice').write_text(deck)
        SAVE(case/'schedule.json',plan)
        margin=[]
        for b in range(8):
            clk,=old['write_path'][f'latch_clk{b}']['crossing50_s']['rise']
            dat,=old['write_path'][f'latch_d{b}']['crossing50_s']['fall']
            margin.append(dict(bit=b,d50_to_clk50_ps=(clk-dat)*1e12,
                               internal_q_v=old['write_path'][f'latch_q{b}']['samples_v'],
                               stored=old['stored26'][str(b)],din_to_we20=old['din_checks26'][b]))
        archive_conditions=json.loads(hist.read(advance_path+'schedule.json'))['cycles']
        aligned=[]
        for tag,trial in sorted(advance['trials'].items()):
            cycle=archive_conditions[trial['cycle']]
            rise=cycle['rise_ns']
            aligned.append(dict(tag=tag,trial=trial,lead_ns={k:rise-cycle[k] for k in
                ('control_start_ns','host_enable_ns','host_payload_ns')}, initial_contents=cycle['initial_contents']))
        SAVE(case/'source_evidence.json',dict(nominal_archive_sha256=nominal_hash,archive_history_sha256=hist_hash,
            investigation_zip_sha256=src_hash,followup_receipt_sha256=sha(hist.read(SOURCE+'receipt.json')),
            followup_waveform_sha256=old['waveform_sha256'],original_case=original_c26,
            original_readback=old['readback27'],original_lane_evidence=margin,
            alternate_trials=aligned,alternate_receipt_sha256=sha(advance_receipt),
            joint_advance_ns=JOINT_ADVANCE,data_band_setup_goal_ns=3.,
            data_only_reanalysis_sha256=DIGEST(review),
            data_only_waveform_sha256=reviewed['waveform_sha256']))
        hashes={n:h for h,n in (l.split('  ',1) for l in nominal.read('SHA256SUMS').decode().splitlines())}
        refs={}
        for name,h in hashes.items():
            if name.startswith(REF):
                relative=name[len(REF):]
                require(not Path(relative).is_absolute() and '..' not in Path(relative).parts,'reference path')
                raw=nominal.read(name)
                require(sha(raw)==h,name)
                dest=staging/'reference'/relative
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(raw)
                refs[relative]=h
        SAVE(case/'plan.json',dict(kind='ss_c26_joint',horizon_ns=STOP,physical_pex_sha256=PEX,
            references=refs,files={p.name:DIGEST(p) for p in case.iterdir()},
            runtime={p:DIGEST(ROOT/p) for p in RUNTIME}))
        check(staging)
        if not dry:
            staging.rename(root)
    print('READY OFFLINE | SS joint +2 ns | 566.5 ns')


def check(root, *, replay=False):
    case=root/'SS'
    p=LOAD(case/'plan.json')
    expected='ss_c26_data_only' if replay else 'ss_c26_joint'
    require((p['kind'],p['horizon_ns'],p['physical_pex_sha256'])==(expected,STOP,PEX),'plan identity')
    groups=[(case,p['files']),(root/'reference',p['references'])]
    if not replay:
        groups.append((ROOT,p['runtime']))
    for directory,hashes in groups:
        for name,h in hashes.items():
            require(DIGEST(directory/name)==h,name)
    require(len(LOAD(case/'model_hashes.json'))==319,'model count')


def completed_waveform(case):
    sim=LOAD(case/'simulation.json')
    require(sim['status']=='COMPLETED' and not sim['errors'] and sim['returncode']==0
            and sim['simulation_ns']==sim['currents_end_ns']==STOP,'simulator receipt')
    for name,field in [('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'),('ngspice.log','log_sha256')]:
        require(DIGEST(case/name)==sim[field],name)
    return sim


def analysis_hashes():
    return {name:DIGEST(ROOT/name) for name in (WORKER,'tools/strongarm_nominal/analyze.py')}


def worker(case):
    with TemporaryDirectory() as tmp:
        output=Path(tmp)/'result.json'
        result=subprocess.run([sys.executable,'-B',str(ROOT/WORKER),str(case),str(output)],
                              text=True,capture_output=True)
        require(result.returncode==0,result.stderr.strip() or 'c26 observer did not complete')
        return LOAD(output)


def reanalyse(root, sealed, output):
    require(not output.exists() and not output.resolve().is_relative_to(root.resolve()),
            'Use a fresh result outside the sealed campaign directory')
    case=root/'SS'
    check(root,replay=True)
    archive_hash,manifest=checked_archive(sealed)
    receipt=sup.verify_receipt(case)
    receipt_hash=DIGEST(case/'receipt.json')
    require(receipt_hash==manifest['SS/receipt.json'] and receipt['status']=='INVALID_EVIDENCE'
            and receipt['physical_pex_sha256']==PEX,'sealed DATA-only receipt identity')
    require(all(h==manifest['SS/'+n] for n,h in receipt['files'].items()),'sealed receipt inventory')
    require(all(manifest[p]==h for p,h in LOAD(case/'plan.json')['runtime'].items()),
            'historic observer runtime identity')
    sim=completed_waveform(case)
    result=worker(case)
    output.parent.mkdir(parents=True,exist_ok=True)
    SAVE(output,dict(raw_status=receipt['status'],raw_receipt_sha256=receipt_hash,
        wave_horizon_ns=sim['simulation_ns'],waveform_sha256=sim['waveform_sha256'],
        archive_name=sealed.name,archive_sha256=archive_hash,manifest_members=len(manifest),
        receipt_members=len(receipt['files']),analysis_code_sha256=analysis_hashes(),causal_result=result))
    return result


def analyze(case):
    sim=LOAD(case/'simulation.json')
    if sim['status']!='COMPLETED':
        return dict(status='SIMULATION_FAILED' if failed_simulation(sim) else 'INCOMPLETE')
    check(case.parent)
    sim=completed_waveform(case)
    return worker(case)|dict(waveform_sha256=sim['waveform_sha256'])


def main():
    import nominal_ss
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('prepare','check','status','run','retry','reanalyse'))
    p.add_argument('--root',type=Path)
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--inputs',type=Path,default=ROOT/'build/liberty4x8_inputs')
    p.add_argument('--investigation',type=Path,default=Path.home()/'Downloads/phase3_candidate_480_v7_nominal_SS_investigacao.zip')
    p.add_argument('--sealed',type=Path,default=Path.home()/'Downloads/liberty4x8_ss_c26_data_only_1796516009062082545.zip')
    p.add_argument('--review',type=Path,default=REVIEW)
    a=p.parse_args()
    root=(a.root or (DATA_ONLY if a.mode=='reanalyse' else DEFAULT)).resolve()
    root.relative_to(ROOT)
    if a.dry_run and a.mode!='prepare':
        p.error('--dry-run applies only to prepare')
    if a.mode=='reanalyse':
        print(reanalyse(root,a.sealed,a.review)['status'])
    elif a.mode=='prepare':
        prepare(root,a.inputs,a.investigation,dry=a.dry_run,review=a.review)
    elif a.mode=='check':
        check(root)
        print('READY OFFLINE | SS c26')
    elif a.mode=='run':
        return nominal_ss.execute(root,checker=check,analyst=analyze,extra=(WORKER,))
    elif a.mode=='retry':
        check(root)
        with sup.LOCK.open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            sup.retry_case(root,'SS')
    else:
        for path in (root/'status.json',root/'SS/progress.jsonl'):
            if path.is_file() and (lines:=path.read_text().splitlines()):
                print('\n'.join(lines) if path.name=='status.json' else lines[-1])
        if not (root/'status.json').exists():
            print('PREPARED OFFLINE | SS c26')
    return 0


if __name__=='__main__':
    raise SystemExit(main())

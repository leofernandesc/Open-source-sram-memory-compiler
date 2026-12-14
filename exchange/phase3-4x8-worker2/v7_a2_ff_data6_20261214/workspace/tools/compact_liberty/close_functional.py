"""Seal the exercised 50 MHz scope and compact, independently replayable evidence."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import numpy as np

import ss_c26
from build import PEX, dump, require
from diagnostics import digest, load, verify_receipt
from prepare_v4 import checked_archive
from review_ownership import case as assess, evaluate

ROOT=ss_c26.ROOT
DEFAULT=ROOT/'build/liberty4x8_operational_close'
REVIEW=ROOT/'build/liberty4x8_functional_review'


def store_witness(out, key, arrays, observation, write, passed, z, prefix, evidence):
    t,public,te,pins=arrays
    start=observation['conductance_gap_isolated']['first_actual_ns']
    end=observation['strong_check']['end_ns']
    i=max(int(np.searchsorted(t,start))-1,0)
    j=min(int(np.searchsorted(t,end,side='right'))+1,len(t))
    name=key.replace(':','_')
    folder=out/'native'
    folder.mkdir(exist_ok=True)
    np.savez_compressed(folder/(name+'.npz'),time_ns=t[i:j],public=public[:,i:j],
                        te_b=te[:,i:j],pins=pins[...,i:j])
    source=out/'sealed'/Path(prefix).name
    source.mkdir(parents=True,exist_ok=True)
    for n in evidence:
        p=source/n
        if not p.exists():
            p.write_bytes(z.read(f'{prefix}/{n}'))
    dump(folder/(name+'.json'),dict(key=key,source=source.relative_to(out).as_posix(),cycle=write['cycle'],
                                    case_scope='exact native samples; no resampling'))


# A few binary64 rounding steps at the scale of a 10 fC terminal charge.
# This budget covers accumulation order near cancellation and is ~5e13
# times smaller than the 2.5 fC electrical contention witness.
CHARGE_ROUNDOFF_C=32*math.ulp(1e-14)
CHARGE_FIELDS={'transient_dut_charge_c','possible_overlap_charge_c'}


def same_lane(observed,sealed):
    if observed.keys()!=sealed.keys():
        return False
    for key,value in observed.items():
        target=sealed[key]
        if key in CHARGE_FIELDS:
            if not (math.isfinite(value) and math.isfinite(target) and
                    math.isclose(value,target,rel_tol=0.,abs_tol=CHARGE_ROUNDOFF_C)):
                return False
        elif value!=target:
            return False
    return True


def same_assessment(observed,sealed):
    for key,value in observed.items():
        target=sealed.get(key)
        if key=='bits':
            if not isinstance(target,list) or len(value)!=len(target) or not all(
                    same_lane(a,b) for a,b in zip(value,target)):
                return False
        elif key not in sealed or value!=target:
            return False
    return True


def same_ownership(observed,sealed):
    if observed.keys()!=sealed.keys():
        return False
    for key,value in observed.items():
        target=sealed[key]
        if key in ('profiles','historical_cases'):
            if value.keys()!=target.keys() or not all(same_assessment(a,target[name]) for name,a in value.items()):
                return False
        elif value!=target:
            return False
    return True


def replay_witnesses(out):
    expected=load(out/'ownership_ff.json')
    results={}
    for p in sorted((out/'native').glob('*.json')):
        m=load(p)
        source=out/m['source']
        receipt=load(source/'receipt.json')
        require(receipt['physical_pex_sha256']==PEX,'witness PEX')
        for f in source.iterdir():
            if f.name!='receipt.json':
                require(digest(f)==receipt['files'][f.name],f)
        cycle=m['cycle']
        fixture=load(source/'fixture.json')['cycles']
        ref=expected['historical_cases'].get(m['key']) or expected['profiles'][m['key']]
        if ':' in m['key']:
            observation=load(source/'revised_ownership.json')[cycle]
            entries=load(source/'analysis.json')['cycles']
            write=entries[str(cycle)]
            read=entries[str(write['readback_cycle'])]
            passed=write['verdict']==read['verdict']=='PASS' and write['expected']==read['expected']
            wave_link=ref['waveform_sha256']==receipt['files']['waveform.dat']
        else:
            observation=load(source/'raw_ownership_c8.json')
            readback=load(source/'readback_c9.json')
            passed=(readback['verdict']=='PASS' and readback['word']['word_verification']=='VERIFIED'
                    and fixture[cycle]['expected']==fixture[cycle+1]['expected'])
            require(ref['original_port_metrics']==load(source/'port_metrics.json'),'archived charge metrics')
            wave_link=ref['crop_sha256']==receipt['files']['waveform_c8_to_readback.dat']
        require(wave_link and ref['receipt_sha256']==digest(source/'receipt.json'),'witness source link')
        with np.load(p.with_suffix('.npz'),allow_pickle=False) as f:
            result=assess((f['time_ns'],f['public'],f['te_b'],f['pins']),observation,fixture[cycle],passed)
        require(same_assessment(result,ref),m['key'])
        results[m['key']]=result['status']
    require(len(results)==9 and all(status=='PASS' for status in results.values()),results)
    return results


def archived_ss(root, path, expected):
    case=root/'SS'
    checksum,m=checked_archive(path)
    r=verify_receipt(case)
    require(r['physical_pex_sha256']==PEX and r['status']==expected
            and digest(case/'receipt.json')==m['SS/receipt.json'],'SS receipt')
    require(all(m['SS/'+n]==h for n,h in r['files'].items()),'SS receipt/archive match')
    replay=expected=='INVALID_EVIDENCE'
    ss_c26.check(root,replay=replay)
    plan=load(case/'plan.json')
    prefix='reference/'
    require(all(m[prefix+n]==h for n,h in plan['references'].items()),'SS archive reference pins')
    require(all(m['SS/'+n]==h for n,h in plan['files'].items()),'SS archive plan pins')
    require(all(m[n]==h for n,h in plan['runtime'].items()),'SS archived runtime pins')
    sim=ss_c26.completed_waveform(case)
    return dict(asset=path.name,sha256=checksum,bytes=path.stat().st_size,raw_status=expected,
        manifest_members=len(m),receipt_members=len(r['files']),plan_files=len(plan['files']),
        references=len(plan['references']),receipt_sha256=digest(case/'receipt.json'),
        waveform_sha256=sim['waveform_sha256'],stop_ns=sim['simulation_ns'],elapsed_s=sim['elapsed_s'])


def transfer_index(out, sources, cleanup):
    dump(out/'release_assets.json',dict(
        release='sram4x8-phase3-transfer-20261203',state='PREPARED_OFFLINE',
        raw_assets=sources,sidecars='Use each archive with its .zip.sha256 file',
        cleanup_gate='Require remote digest match, verified remote download and isolated member restoration before deletion'))
    with (out/'cleanup_candidates.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=tuple(cleanup[0]))
        w.writeheader()
        w.writerows(cleanup)


def close(out, joint_zip, data_zip, fine, historical):
    require(not out.exists(),'Choose a fresh output')
    joint=archived_ss(ss_c26.DEFAULT,joint_zip,'PASS')
    data=archived_ss(ss_c26.DATA_ONLY,data_zip,'INVALID_EVIDENCE')
    causal=ss_c26.analyze(ss_c26.DEFAULT/'SS')
    require(causal==load(ss_c26.DEFAULT/'SS/analysis.json'),'full joint causal replay differs')
    old=load(REVIEW/'ss_c26_data_only_reanalysis.json')
    require(old['waveform_sha256']==data['waveform_sha256'] and old['raw_receipt_sha256']==data['receipt_sha256']
            and old['causal_result']['status']=='FUNCTIONAL_FAILED' and old['causal_result']['observed_word']['word_hex']=='0xF0',
            'historical DATA-only derived result')
    lanes=causal['lanes']
    prior=sum(s=='PASS' for b in lanes for s in b['pre_write_storage'])
    checks=Counter((c['kind'],c['status']) for c in causal['protocol_checks'])
    require(len(lanes)==8 and prior==32 and all(b['passed'] and b['pad_band_before_and_after']
            and b['retention_status']=='PASS' for b in lanes) and
            checks['write_data_ready_before_we20','PASS']==8 and
            causal['observed_word']['word_hex']=='0x00','write witnesses')
    out.parent.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=out.parent) as temp:
        stage=Path(temp)/'closure'
        stage.mkdir()
        ff=stage/'ff_witnesses'
        ff.mkdir()
        ownership=evaluate(fine,historical,lambda *args:store_witness(ff,*args))
        require(same_ownership(ownership,load(REVIEW/'ownership_ff.json')) and ownership['assessment']=='PASS_DERIVED',
                'FF c8 derived replay differs')
        shutil.copyfile(REVIEW/'ownership_ff.json',ff/'ownership_ff.json')
        ff_status=replay_witnesses(ff)
        for root, label in ((ss_c26.DEFAULT,'ss_joint'),(ss_c26.DATA_ONLY,'ss_data_only')):
            dest=stage/label
            dest.mkdir()
            for name in ('receipt.json','simulation.json','analysis.json','schedule.json','plan.json','source_evidence.json'):
                shutil.copyfile(root/'SS'/name,dest/name)
        shutil.copyfile(REVIEW/'ss_c26_data_only_reanalysis.json',stage/'ss_data_only'/'derived.json')
        dump(stage/'operating_point.json',dict(cand='candidate_480_v7',physical_pex_sha256=PEX,
            status='PASS_TESTED_OPERATING_DOMAIN',period_ns=20,vdd_v=1.8,temperature_c=27,duty=.5,load_ff=10,slew_ps=50,
            ss_joint=joint,ss_data_only=data,ss_original='FAIL_F0',ff_c8_original='INCONCLUSIVE',
            ff_c8_derived='PASS_DERIVED',ff_replayed_cases=ff_status,
            write=dict(control_lead_ns=5,control_launch_ns=525,host_payload_launch_ns=525.1,
                       host_enable_launch_ns=526.5,host_release_launch_ns=544,
                       data_valid_before_clk_ns=3,data_valid_after_clk_ns=1,
                       prior_cells_passed=prior,captures_passed=8,din_passed=8,retentions_passed=8,readback_hex='0x00',
                       min_d50_to_clk50_ns=min(b['local_d50_to_clk50_ps'] for b in lanes)/1e3,
                       min_din_to_we20_ns=min(b['din_before_we20']['we20_ns']-b['din_before_we20']['din_valid_ns'] for b in lanes),
                       measured_min_external_data_lead_ns=min(b['pad_valid_lead_ns'] for b in lanes),
                       prior_idle_verified=all(causal['prior_low_phase']['gates_low'].values())),
            legacy_din_observer='diagnostic_only',liberty_or_setup_hold_limits=False))
        candidates=[]
        for asset,root in ((joint,ss_c26.DEFAULT),(data,ss_c26.DATA_ONLY)):
            for member in ('waveform.dat','currents.dat'):
                p=root/'SS'/member
                candidates.append(dict(path=p.relative_to(ROOT).as_posix(),member='SS/'+member,
                    archive=asset['asset'],bytes=p.stat().st_size,sha256=digest(p),remote_verified='PENDING'))
        transfer_index(stage,[joint,data,
            dict(asset=fine.name,sha256=ownership['archives'][fine.name],bytes=fine.stat().st_size,
                 role='four convergence profiles; publish once'),
            dict(asset=historical.name,sha256=ownership['archives'][historical.name],bytes=historical.stat().st_size,
                 role='historical reference for full replay; avoid re-upload if already represented by legacy lots')], candidates)
        (stage/'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.relative_to(stage)}\n'
            for p in sorted(stage.rglob('*')) if p.is_file()))
        stage.rename(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=DEFAULT)
    p.add_argument('--replay-ff',type=Path)
    for n,pattern in [('joint_zip','liberty4x8_ss_c26_joint_*.zip'),('data_zip','liberty4x8_ss_c26_data_only_*.zip'),
                      ('fine','*ff_c8_convergencia_v2_resultados.zip'),('historical','*v7_revalidacao_resultados_20261203.zip')]:
        hits=list((Path.home()/'Downloads').glob(pattern))
        p.add_argument('--'+n.replace('_','-'),type=Path,default=hits[0] if len(hits)==1 else None)
    a=p.parse_args()
    if a.replay_ff:
        print(replay_witnesses(a.replay_ff))
    else:
        require(all((a.joint_zip,a.data_zip,a.fine,a.historical)),'Specify the four source archives')
        close(a.out,a.joint_zip,a.data_zip,a.fine,a.historical)
        print(load(a.out/'operating_point.json')['status'])

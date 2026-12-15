#!/usr/bin/env python3
"""Prepare independent v7 falling hold cases for a selected DATA bit."""
from pathlib import Path
import shutil
import sys
import phase3_4x8_supervisor as s
import phase3_4x8_v7_a2_ff_m2_data7_refine as source

OUT = s.BASE/'v7_a2_hold_ff_bits_m2_20261214' / 'DATA1'
OFFSETS = (250, 0)
BIT = 1
SCRIPT = Path(__file__).resolve()


def prepare():
    s.require(s.sha(source.V7_BATCH/'manifest.json')==source.V7_MANIFEST_SHA,'Source manifest')
    manifest=s.read(source.V7_BATCH/'manifest.json')
    pre=s.read(source.SOURCE/'preflight.json')
    s.require(pre['physical_pex_sha256']==s.V7_PEX_SHA and all(s.sha(source.SOURCE/n)==h for n,h in pre['outputs'].items()),'Source identity')
    review=s.v7_review_case(source.V7_BATCH,'FF-50ps-5ff')
    s.require(review['status']=='OBSERVED' and review['coverage']=={'PASS':516,'ALREADY_VALID':32},'Source review')
    s.require(len(s.read(source.SOURCE/'model_hashes.json'))==319,'Models')
    sys.path.insert(0,str(s.V7/'tools/strongarm_nominal'))
    from nominal_prepare import waveform_sources
    cases={}
    for offset in OFFSETS:
        plan=source.schedule()
        plan['target_bit']=BIT
        plan['timing_reference']=f'Measured public DATA{BIT} falling 50% crossing relative to public CLK rising 50%.'
        cycle=plan['cycles'][plan['target_cycle']]
        points=waveform_sources(plan)
        fall=cycle['rise_ns']+offset/1000
        s.require(cycle['host_enable_ns']+.5<fall<cycle['host_off_ns']-1,'Perturbation outside strong drive')
        s.require(points[f'HOST{BIT}'][-2:]==[(cycle['host_payload_ns'],0),(cycle['host_payload_ns']+.05,1)],'Unexpected target DATA baseline')
        points[f'HOST{BIT}'].extend(((fall,1),(fall+.05,0)))
        plan.update(programmed_host0_hold_ps=offset,perturbation=f'DATA{BIT} 1-to-0 relative to public CLK rising; target write remains 0xFF',
                    required_witnesses=[f'DATA{BIT} initially high, then single falling transition relative to CLK',f'no earlier DATA{BIT} glitch','host drive remains enabled through perturbation','target row0 0xFF readback','other rows readback','cell retention and ownership'])
        name=f'FF-DATA{BIT}-fall-hold-{offset:+d}ps'
        run=OUT/name/'FF';run.mkdir(parents=True,exist_ok=True)
        deck=source.replace_sources((source.SOURCE/'bench.spice').read_text(),points,plan['stop_ns'])
        for n in source.INPUTS:
            if not (run/n).exists(): shutil.copyfile(source.SOURCE/n,run/n)
            s.require(s.sha(run/n)==s.sha(source.SOURCE/n),'Copied input '+n)
        outputs={'bench.spice':deck,'schedule.json':plan,'config.json':dict(**plan['conditions'],timeout_s=9000,memory_mb=3072)}
        for n,value in outputs.items():
            if (run/n).exists():
                s.require((run/n).read_text()==deck if n=='bench.spice' else s.read(run/n)==value,'Existing '+n+' drift')
            elif n=='bench.spice': (run/n).write_text(value)
            else: s.write(run/n,value)
        pf=dict(gate='READY',active_strongarm=8,physical_pex_sha256=s.V7_PEX_SHA,stop_ns=plan['stop_ns'],outputs={n:s.sha(run/n) for n in (*source.INPUTS,*outputs)})
        if (run/'preflight.json').exists(): s.require(s.read(run/'preflight.json')==pf,'Preflight drift')
        else:s.write(run/'preflight.json',pf)
        cases[name]=dict(preflight_sha256=s.sha(run/'preflight.json'),programmed_hold_ps=offset)
    result=dict(candidate=s.V7_PEX_SHA,image=manifest['image'],source_manifest_sha256=source.V7_MANIFEST_SHA,
                source_receipt_sha256=s.sha(source.SOURCE/'receipt.json'),model_manifest_sha256=s.sha(source.SOURCE/'model_hashes.json'),
                runner_sha256=s.sha(SCRIPT),waveform_source_sha256=s.sha(s.V7/'tools/strongarm_nominal/nominal_prepare.py'),
                owner='M2',threads=1,target_bit=BIT,qualification='DIAGNOSTIC_ONLY',status='PREPARED_PENDING_ADMISSION',cases=cases,signoff_achieved=False)
    if (OUT/'manifest.json').exists():s.require(s.read(OUT/'manifest.json')==result,'Manifest drift')
    else:s.write(OUT/'manifest.json',result)
    print(OUT/'manifest.json',s.sha(OUT/'manifest.json'))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bit',type=int,choices=range(1,8),nargs='+',default=list(range(1,8)))
    args=parser.parse_args()
    for BIT in args.bit:
        OUT=s.BASE/'v7_a2_hold_ff_bits_m2_20261214'/f'DATA{BIT}'
        prepare()

#!/usr/bin/env python3
"""Prepare a distinct v7 DATA0 hold pilot from the admitted SS setup fixture."""
from pathlib import Path
import shutil
import sys
import phase3_4x8_supervisor as s
import phase3_4x8_v7_a2_ss_pilot as source

OUT = s.BASE/'v7_a2_data0_hold_ss_v2_20261212'
OFFSETS = (0,)
SCRIPT = Path(__file__).resolve()


def prepare():
    s.require(s.sha(source.V7_BATCH/'manifest.json')==source.V7_MANIFEST_SHA,'Source manifest')
    manifest=s.read(source.V7_BATCH/'manifest.json')
    pre=s.read(source.SOURCE/'preflight.json')
    s.require(pre['physical_pex_sha256']==s.V7_PEX_SHA and all(s.sha(source.SOURCE/n)==h for n,h in pre['outputs'].items()),'Source identity')
    review=s.v7_review_case(source.V7_BATCH,'SS-50ps-5ff')
    s.require(review['status']=='OBSERVED' and review['coverage']=={'PASS':516,'ALREADY_VALID':32},'Source review')
    s.require(len(s.read(source.SOURCE/'model_hashes.json'))==319,'Models')
    sys.path.insert(0,str(s.V7/'tools/strongarm_nominal'))
    from nominal_prepare import waveform_sources
    cases={}
    for offset in OFFSETS:
        plan=source.schedule()
        cycle=plan['cycles'][plan['target_cycle']]
        points=waveform_sources(plan)
        fall=cycle['rise_ns']+offset/1000
        s.require(cycle['host_enable_ns']+.5<fall<cycle['host_off_ns']-1,'Perturbation outside strong drive')
        s.require(points['HOST0'][-2:]==[(cycle['host_payload_ns'],0),(cycle['host_payload_ns']+.05,1)],'Unexpected DATA0 baseline')
        points['HOST0'].extend(((fall,1),(fall+.05,0)))
        plan.update(programmed_host0_hold_ps=offset,perturbation='DATA0 1-to-0 relative to public CLK rising; target write remains 0xFF',
                    required_witnesses=['DATA0 initially high, then single falling transition relative to CLK','no earlier DATA0 glitch','host drive remains enabled through perturbation','target row0 0xFF readback','other rows readback','cell retention and ownership'])
        name=f'SS-DATA0-fall-hold-{offset:+d}ps'
        run=OUT/name/'SS';run.mkdir(parents=True,exist_ok=True)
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
                owner='M1',qualification='DIAGNOSTIC_ONLY',status='PREPARED_PENDING_ADMISSION',cases=cases,signoff_achieved=False)
    if (OUT/'manifest.json').exists():s.require(s.read(OUT/'manifest.json')==result,'Manifest drift')
    else:s.write(OUT/'manifest.json',result)
    print(OUT/'manifest.json',s.sha(OUT/'manifest.json'))

if __name__=='__main__':prepare()

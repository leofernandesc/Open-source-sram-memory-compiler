"""Prepare one SS diagnostic with the original stimulus prefix and extra observation time."""
import copy
from pathlib import Path
import re
import shutil
import sys
import tempfile

from evidence import ROOT, OLD, RESULT, checked, load, sha

sys.path.insert(0,str(ROOT/'tools/strongarm_nominal'))
sys.path.insert(0,str(ROOT/'tools/strongarm_compact_revalidation'))
from nominal_prepare import BRANCH,DIGEST,IMAGE,PEX,git,render,save,waveform_sources
from compact_prepare import REF, imports
from integrated_analyzer import observers
from build_variant import Circuit,cards

TARGET=RESULT/'followup/SS'
SS=OLD/'SS'
REFERENCE=OLD/'source/integrated/reference'


def physical_vectors():
    cwd=Path.cwd()
    physical,*_=imports(REF)
    try:
        rc=physical(PEX.read_text(),(PEX.parent/'phase3_rc_flat.ext').read_text())
    finally:
        import os
        os.chdir(cwd)
    assert rc.binding==(SS/'binding.spice').read_text()
    circuit=Circuit(cards(rc.binding))
    alias={'write_mux_select':'_44_.Y'}
    for b in range(8):
        for role,pin in [('latch_d','D'),('latch_clk','CLK'),('latch_q','Q')]:
            alias[f'{role}{b}']=f'_{67+b}_.{pin}'
        alias[f'mux_select{b}']=f'_{45+b}_.S'
        for role,pin in [('driver_data','DATA'),('driver_datab','DATA_B'),('driver_we','WE'),
                         ('bl','BL'),('blb','BLB')]:
            alias[f'{role}{b}']=f'macro_core.array_and_peripherals.write_driver_{b}.{pin}'
    result={}
    for key,label in alias.items():
        node=rc.search(label)
        assert node.startswith('pnode') and (node in circuit.edges or
                any(node in args[:4] for args in circuit.mos.values())),(label,node)
        result[key]=dict(label=label,node=node)
    return result


def reduced_plan():
    original=load(SS/'schedule.json')
    plan=copy.deepcopy(original)
    plan['cycles']=plan['cycles'][:27]
    def add(kind, row, expected, ctrl=None):
        c=len(plan['cycles']); rise=10+20*c
        record=dict(cycle=c,kind=kind,row=row,expected=expected,operation='read',rise_ns=rise,
            fall_ns=rise+10,start_ns=rise-3.5,end_ns=rise+16.5,control_start_ns=rise-3,
            calibration=dict(weak_on_ns=rise+15))
        if ctrl:
            record.update(control=ctrl)
        plan['cycles'].append(record)
        return record
    read=add('target_readback',2,0)
    plan['cycles'][26]['readback_cycle']=read['cycle']
    add('prime',3,0)
    for ctrl in ('CSb','OEb','WEb'):
        add('output',3,0,ctrl)
    # End after the last native conduction witness and its probe turn-off.
    plan['stop_ns']=plan['cycles'][-1]['rise_ns']+10
    plan['scope']='SS diagnosis: original c0–26; c27 readback row2; c28 prime row3; c29–31 probe window only'
    old=waveform_sources(copy.deepcopy(original)); new=waveform_sources(copy.deepcopy(plan))
    stop=original['cycles'][26]['end_ns']
    for name, points in old.items():
        assert [x for x in points if x[0]<=stop]==[x for x in new[name] if x[0]<=stop],name
    return plan


def extend_probe(text,plan):
    lines=text.splitlines()
    begin=next(i for i,l in enumerate(lines) if l.startswith('V_HOST_WEAK_EN '))
    end=next(i for i in range(begin+1,len(lines)) if lines[i].strip()=='+ )')
    block='\n'.join(lines[begin:end+1])
    for c in plan['cycles'][29:]:
        old=c['probe_off_ns']
        new=c['rise_ns']+9.70
        for tp0,tp1 in [(old,new),(old+.05,new+.05)]:
            a,b=(f'{x:.5f}n' for x in (tp0,tp1))
            block,n=re.subn(r'(?<!\S)'+re.escape(a)+r'(?=\s)',b,block)
            assert n==1,(a,n)
        c['probe_off_ns']=new
    return '\n'.join([*lines[:begin],block,*lines[end+1:]])+'\n'


def prepare():
    assert git('branch','--show-current')==BRANCH and sha(PEX)==DIGEST
    assert not TARGET.exists()
    p=checked(SS,'binding.spice','bench.spice','schedule.json','simulation.json','observations.json','qualification.json','preflight.json')
    vectors=physical_vectors()
    observers(REFERENCE)
    plan=reduced_plan()
    nodes=sorted(set(load(SS/'voltage_nodes.json'))|{v['node'] for v in vectors.values()})
    work=Path(tempfile.mkdtemp(prefix='.follow_',dir=RESULT))
    try:
        for name in ('binding.spice','fabric.spice','model_hashes.json','probes.json','internals.json','config.json'):
            shutil.copy2(SS/name,work/name)
        bench=render((OLD/'source/integrated/SS/bench.spice').read_text(),nodes,plan)
        (work/'bench.spice').write_text(extend_probe(bench,plan))
        cfg=load(work/'config.json')
        cfg['deck']['sha256']=sha(work/'bench.spice')
        save(work/'config.json',cfg)
        save(work/'schedule.json',plan)
        save(work/'voltage_nodes.json',nodes)
        save(work/'instrumentation.json',vectors)
        save(work/'preflight.json',dict(gate='READY',active_strongarm=8,stop_ns=plan['stop_ns'],
            physical_pex_sha256=DIGEST,image=IMAGE,source=p,
            observer_files={n:h for n,h in load(OLD/'manifest.json')['files'].items() if n.startswith('source/integrated/reference/')},
            runtime={f.name:sha(f) for f in Path(__file__).resolve().parent.glob('*.py')},
            outputs={f.name:sha(f) for f in work.iterdir()}))
        TARGET.parent.mkdir(exist_ok=True)
        work.rename(TARGET)
    finally:
        if work.exists():
            shutil.rmtree(work)
    print(TARGET)


if __name__=='__main__':
    prepare()

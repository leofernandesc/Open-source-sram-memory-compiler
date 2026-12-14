"""Seal three nominal joint benches from selected verified release members."""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(ROOT/'tools/strongarm_integrated'))
from phase3.contract import validate
from prepare_integrated import BRANCH, IMAGE, git, load, save, sha

HIST = Path('build/phase3/strongarm_compact_revalidation_20261203')
OUT = ROOT/'build/phase3/strongarm_nominal_access_power_20261203'
CORNERS = ('TT','SS','FF')
PEX = ROOT/'build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/extracted_rc.spice'
DIGEST = 'ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9'
BASE = '23b67a09fbc76ef16381b160d9121824dc4566ce'
MODEL = '/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice'
TIMEOUT, MEMORY_MB, FILE_MB = 7200,3072,512
CONDITIONS = dict(vdd_v=1.8,temp_c=27,period_ns=20,duty_cycle=.5,slew_ps=50,load_ff=10)
FILES = ('bench.spice','binding.spice','fabric.spice','fixture.json','model_hashes.json',
         'probes.json','internals.json','analysis.json','simulation.json','qualification.json')


def schedule():
    cycles = []
    def add(kind,row,**fields):
        i = len(cycles)
        rise = 10+20*i
        rec = dict(cycle=i,kind=kind,row=row,rise_ns=rise,fall_ns=rise+10,
                   start_ns=rise-3.5,end_ns=rise+16.5,control_start_ns=rise-3,**fields)
        if kind == 'write':
            rec.update(operation='write',host_enable_ns=rise-1.5,host_off_ns=rise+14,
                       host_payload_ns=rise-2.9)
        elif kind in ('read','prime','output'):
            rec.update(operation='read',calibration=dict(weak_on_ns=rise+15))
        else:
            rec['operation']='idle'
        cycles.append(rec)
        return i
    add('idle',0)
    for phase in (0,1):
        words = [255 if (row+phase)%2==0 else 0 for row in range(4)]
        current_writes = []
        for row,word in enumerate(words):
            ref = None
            if phase:
                add('idle',row)
                ref = add('idle',row)
            current_writes.append(add('write',row,expected=word,energy_ref=ref,pattern=phase))
        add('idle',3)
        refs = [add('idle',row) for row in range(4)]
        add('prime',3,expected=words[3],pattern=phase)
        for row,word in enumerate(words):
            j = add('read',row,expected=word,previous_word=words[(row-1)%4],
                    write_cycle=current_writes[row],energy_ref=refs[row],pattern=phase)
            cycles[current_writes[row]]['readback_cycle']=j
        for ctrl in ('CSb','OEb','WEb'):
            add('output',3,expected=words[3],control=ctrl,pattern=phase)
    tail = add('idle',3)
    contents=[None]*4
    for c in cycles:
        c['initial_contents']=contents.copy()
        if c['kind']=='write':
            contents[c['row']]=c['expected']
    return dict(cycles=cycles,stop_ns=cycles[tail]['end_ns'],conditions=CONDITIONS,
        timing_window='clock 50%; DATA 20/80% sustained to observer end; 50% CLK↓→DATA50',
        impedance_window='opposing 1 kΩ, TE_B and current 50 µA, ≥3 native samples and ≥50 ps',
        energy_window='[rise−3.5 ns,next rise−3.5 ns]; same clock, load, address and initial stored memory')


def waveform_sources(plan):
    names = ('CLK','CSb','OEb','WEb','ADDR0','ADDR1','HOST_EN','HOST_WEAK_EN',
             *(f'HOST{i}' for i in range(8)),*(f'WPAY{i}' for i in range(8)))
    defaults = dict.fromkeys(names,0)
    defaults.update(CSb=1,OEb=1,WEb=1)
    points = {name:[(0,defaults[name])] for name in names}
    def edge(name,t,value):
        last,old=points[name][-1]
        if old==value:
            return
        assert last<t,(name,last,t)
        ramp_ns = plan.get('clock_slew_ps', 50) / 1000 if name == 'CLK' else .05
        points[name].extend(((t,old),(t+ramp_ns,value)))
    for c in plan['cycles']:
        rise,t,kind = c['rise_ns'],c['control_start_ns'],c['kind']
        edge('CLK',rise,1)
        if c['fall_ns']+.05<plan['stop_ns']:
            edge('CLK',c['fall_ns'],0)
        write, read = c['operation']=='write',c['operation']=='read'
        for name,value in zip(('CSb','OEb','WEb','ADDR0','ADDR1'),
                              (int(not (read or write)),int(not read),int(not write),c['row']&1,c['row']>>1)):
            edge(name,t,value)
        if write:
            for i in range(8):
                edge(f'HOST{i}',c['host_payload_ns'],(c['expected']>>i)&1)
            edge('HOST_EN',c['host_enable_ns'],1)
            edge('HOST_EN',c['host_off_ns'],0)
        if kind=='output':
            for i in range(8):
                edge(f'WPAY{i}',rise+0.3,1-((c['expected']>>i)&1))
            edge('HOST_WEAK_EN',rise+.6,1)
            ctrl=c['control']
            edge(ctrl,rise+2.5,int(ctrl!='WEb'))
            edge(ctrl,rise+5.5,int(ctrl=='WEb'))
            edge('HOST_WEAK_EN',rise+8.5,0)
            c.update(probe_on_ns=rise+.6,disable_ns=rise+2.5,enable_ns=rise+5.5,probe_off_ns=rise+8.5)
    return points


def vectors(probes, nodes):
    from phase3_rc_read_path import LOCAL_CLOCKS, OUTPUT_ENABLES, WORDLINES
    from run_phase3_integrated_ss import ADDR, MODE
    public_witnesses={*LOCAL_CLOCKS,*OUTPUT_ENABLES,*WORDLINES,*ADDR,*MODE,
                      'macro_core.write_drive.X','_75_.Q',
                      *(f'_{87+b}_.A' for b in range(1,8)),*(f'_{75+b}_.D' for b in range(8)),
                      *(f'_{43-b}_.A1' for b in range(8)),*(f'_{67+b}_.Q' for b in range(8))}
    selected = {probes[label] for label in public_witnesses}
    for col in nodes['probes']['columns'].values():
        for pair in col['voltages']['cells'].values():
            selected.update(re.fullmatch(r'v\(xdut\.(.+)\)',v)[1] for v in pair.values())
    assert selected<=set(nodes['voltage_nodes'])
    return sorted(selected)


def render(original, internal, plan):
    from phase3_rc_characterization import PUBLIC
    from run_phase3_integrated_ss import EXTRA
    sources=waveform_sources(plan)
    replacements={}
    mapping={'WPAY':lambda n:f'WEAK{n[-1]}'}
    for n,pts in sources.items():
        pin=mapping['WPAY'](n) if n.startswith('WPAY') else n
        vals=[f'{t:.5f}n {1.8*v:.1f}' for t,v in pts]
        replacements[f'v_{n}'.lower()]=[f'V_{n} {pin} 0 PWL('+ ' '.join(vals[:12]),
            *['+ '+' '.join(vals[i:i+12]) for i in range(12,len(vals),12)],'+ )']
    save_vectors=[*PUBLIC,*EXTRA,*(f'v(xdut.{n})' for n in internal)]
    assert len(set(v.lower() for v in save_vectors))==len(save_vectors)
    text=[]
    replaced=set()
    replacing_source = False
    saved = False
    for line in original.splitlines():
        first=line.split()[0].lower() if line.split() else ''
        if replacing_source and first.startswith('+'):
            continue
        replacing_source = first in replacements
        if first in replacements:
            text+=replacements[first]
            replaced.add(first)
        elif first=='.save':
            if not saved:
                text += ['.save '+' '.join(save_vectors[i:i+60]) for i in range(0,len(save_vectors),60)]
                saved = True
        elif line=='set wr_vecnames':
            text += [line,'set numdgt=15']
        elif line.strip().startswith('set numdgt'):
            continue
        elif first=='tran':
            text.append(f'tran 10p {plan["stop_ns"]}n 0 25p')
        elif line.startswith('wrdata waveform.dat '):
            text.append('wrdata waveform.dat '+' '.join(save_vectors))
        elif line.startswith('wrdata currents.dat '):
            text.append('wrdata currents.dat v(vdd) i(vdd_src)')
        else:
            text.append(line)
    assert replaced==set(replacements)
    return '\n'.join(text)+'\n'


def retrieve(archive, expected, output):
    assert sha(archive)==expected.removeprefix('sha256:')
    with zipfile.ZipFile(archive) as z:
        index=json.loads(z.read('TRANSFER-MANIFEST.json'))['files']
        names=[f'{HIST}/manifest.json',f'{HIST}/campaign.json']
        names+= [n for n in index if n.startswith(f'{HIST}/integrated/reference/')]
        names+= [f'{HIST}/integrated/{c}/{n}' for c in CORNERS for n in (*FILES,'receipt.json')]
        for name in names:
            target=output/Path(name).relative_to(HIST)
            target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(name) as src,target.open('xb') as dest:
                shutil.copyfileobj(src,dest)
            assert sha(target)==index[name]['sha256'],name
    historical=load(output/'manifest.json')
    assert historical['identity']['pex']==sha(PEX)==DIGEST
    for p,h in historical['files'].items():
        if p.startswith('integrated/reference/'):
            assert sha(output/p)==h,p
    for c in CORNERS:
        src=output/'integrated'/c
        receipt=load(src/'receipt.json')
        assert receipt['physical_pex_sha256']==DIGEST
        for n in FILES:
            assert sha(src/n)==receipt['files'][n],(c,n)


def historical_access(source):
    result={}
    for corner in CORNERS:
        run=source/'integrated'/corner
        sim=load(run/'simulation.json')
        hist=load(run/'analysis.json')
        assert hist['waveform_sha256']==sim['waveform_sha256']
        points=[]
        for rec in hist['cycles'].values():
            word=rec.get('word_measurement')
            if (not word or rec['verdict']!='PASS' or word['word_verification']!='VERIFIED'
                    or word['tACCESS_s'] is None):
                continue
            points.append(dict(cycle=word['cycle'],address=word['row'],tACCESS_s=word['tACCESS_s'],
                lanes=[dict(bit=b['bit'],transition=b['transition'],tCLK_TO_DATA_s=b['tCLK_TO_DATA_s'])
                       for b in word['bits'] if b['status']=='PROVISIONAL' and b['tCLK_TO_DATA_s'] is not None]))
        result[corner]=dict(waveform_sha256=sim['waveform_sha256'],analysis_sha256=sha(run/'analysis.json'),
                            receipt_sha256=sha(run/'receipt.json'),points=points)
    return dict(status='ARCHIVED_DIAGNOSTIC_ONLY',purpose='qualified read windows seed nominal benchmarks; no power or tri-state table reuse',
                corners=result)


def prepare(archive, digest):
    assert git('branch','--show-current')==BRANCH
    assert git('merge-base','--is-ancestor',BASE,'HEAD')==''
    assert not OUT.exists(),OUT
    work=Path(tempfile.mkdtemp(prefix='.nominal_prepare_',dir=OUT.parent))
    try:
        retrieve(archive,digest,work/'source')
        save(work/'historical_access.json',historical_access(work/'source'))
        from integrated_analyzer import observers
        observers(work/'source/integrated/reference')
        for corner in CORNERS:
            src=work/'source/integrated'/corner
            run=work/corner
            run.mkdir()
            for f in ('binding.spice','fabric.spice','model_hashes.json','probes.json','internals.json'):
                shutil.copyfile(src/f,run/f)
            models=load(run/'model_hashes.json')
            assert len(models)==319
            model_hash, = [h for n,h in models.items() if n.endswith('/sky130A/libs.tech/ngspice/sky130.lib.spice')]
            plan=schedule()
            labels=load(run/'probes.json')
            nodes=load(run/'internals.json')
            internal=vectors(labels,nodes)
            source=(src/'bench.spice').read_text()
            assert source.splitlines()[1]==f'.lib "{MODEL}" {corner.lower()}'
            assert '.temp 27' in source and all(f'C_PHASE3_LOAD{b} DATA{b} 0 10f' in source for b in range(8))
            (run/'bench.spice').write_text(render(source,internal,plan))
            save(run/'schedule.json',plan)
            save(run/'voltage_nodes.json',internal)
            # Static plan validation guards complete address, bit and transition coverage.
            reads=[c for c in plan['cycles'] if c['kind']=='read']
            assert len(reads)==8 and all(c['previous_word']^c['expected']==255 for c in reads)
            assert {(c['row'],c['expected']) for c in reads}=={(r,w) for r in range(4) for w in (0,255)}
            cfg=validate(dict(schema_version=1,configuration='4x8',scope='sram',
                baseline='candidate_480_v7',pdk='SKY130A',corner=corner.lower(),
                **CONDITIONS,extraction='distributed RC',stimuli='schedule.json',
                deck=dict(path='bench.spice',sha256=sha(run/'bench.spice')),
                netlist=dict(path='binding.spice',sha256=sha(run/'binding.spice')),
                model=dict(path=MODEL,sha256=model_hash),measurements=[],timeout_s=TIMEOUT,memory_mb=MEMORY_MB))
            save(run/'config.json',cfg)
            save(run/'preflight.json',dict(gate='READY',stop_ns=plan['stop_ns'],active_strongarm=8,
                physical_pex_sha256=DIGEST,outputs={p.name:sha(p) for p in run.iterdir()}))
        scripts=[*HERE.glob('*.py'),*HERE.glob('README.md'),ROOT/'tools/strongarm_uniform/run_once.py',
            ROOT/'tools/strongarm_uniform/build_variant.py',ROOT/'tools/strongarm_integrated/campaign.py',
            ROOT/'tools/strongarm_integrated/integrated_analyzer.py',ROOT/'tools/strongarm_integrated/prepare_integrated.py',
            ROOT/'tools/phase3/contract.py']
        save(work/'manifest.json',dict(status='OFFLINE_READY',branch=BRANCH,base=BASE,head=git('rev-parse','HEAD'),
            image=IMAGE,pex_sha256=DIGEST,release='sram4x8-phase3-transfer-20261203/02-compacta.zip',
            archive_sha256=digest.removeprefix('sha256:'),conditions=CONDITIONS,
            limits=dict(timeout_s=TIMEOUT,memory_mb=MEMORY_MB,file_mb=FILE_MB,threads=1),
            files={str(p.relative_to(work)):sha(p) for p in work.rglob('*') if p.is_file()},
            runtime={str(p.relative_to(ROOT)):sha(p) for p in scripts}))
        work.rename(OUT)
    finally:
        if work.exists():
            shutil.rmtree(work)
    print(OUT.relative_to(ROOT))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=lambda v:Path(v).resolve())
    p.add_argument('sha256')
    a=p.parse_args()
    prepare(a.archive,a.sha256)

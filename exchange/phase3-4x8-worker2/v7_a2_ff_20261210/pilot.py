#!/usr/bin/env python3
"""Prepare isolated DATA0 setup pilot decks on the sealed candidate_480_v7."""
import re
import shutil
import sys
from pathlib import Path

from phase3_4x8_supervisor import BASE, V7, V7_OMP_BATCH, V7_MANIFEST_SHA, V7_PEX_SHA, V7_REVIEW, read, require, sha, write

V7_BATCH = V7_OMP_BATCH
V7_MANIFEST_SHA = '81202e812beb0fae0080d676d400a307808828bffa3311472357d3000f001d56'
SOURCE = V7_BATCH / 'FF-50ps-5ff/FF'
OUT = BASE / 'v7_a2_data0_setup_ff_m2_20261210'
INPUTS = ('binding.spice', 'fabric.spice', 'model_hashes.json', 'probes.json', 'internals.json', 'voltage_nodes.json')
OFFSETS = (-4000, -1000, 0, 1000)


def schedule():
    operations = [('idle',0,None), ('write',0,0), ('write',1,255), ('write',2,255), ('write',3,0), ('prime',1,255), ('read',0,0), ('write',0,255), ('prime',3,0), ('read',0,255), ('read',3,0), ('read',2,255), ('read',3,0), ('read',1,255), ('idle',1,None)]
    contents = [None]*4
    writes = {}
    previous_read = None
    cycles = []
    for i,(kind,row,word) in enumerate(operations):
        rise = 10+20*i
        c = dict(cycle=i, kind=kind, row=row, rise_ns=rise, fall_ns=rise+10, start_ns=rise-5.5, end_ns=rise+14.5, control_start_ns=rise-5 if kind=='write' else rise-3, operation='read' if kind in ('read','prime') else kind, initial_contents=contents.copy())
        if word is not None:
            c['expected']=word
        if kind=='write':
            c.update(host_enable_ns=rise-3.5,host_off_ns=rise+14,host_payload_ns=rise-4.9,energy_ref=None)
            contents[row]=word
            writes[row]=i
        if kind in ('read','prime'):
            require(contents[row]==word, 'Read before initialization')
            c.update(calibration=dict(weak_on_ns=rise+15))
            if kind=='read':
                require(previous_read is not None and previous_read ^ word == 255, 'Read transition not complementary')
                c.update(previous_word=previous_read,write_cycle=writes[row],energy_ref=None)
                cycles[writes[row]].setdefault('readback_cycle',i)
            previous_read=word
        cycles.append(c)
    require(all('readback_cycle' in c for c in cycles if c['kind']=='write'), 'Missing write readback')
    return dict(cycles=cycles, stop_ns=cycles[-1]['rise_ns']+15.5, conditions=dict(vdd_v=1.8,temp_c=27,period_ns=20,duty_cycle=.5,slew_ps=50,load_ff=10),clock_slew_ps=50, target_cycle=7, target_bit=0, expected_target_word=255, previous_target_word=0, timing_reference='Measured public DATA0 50% crossing relative to public CLK rising 50%; source offset is only programmed stimulus.')


def replace_sources(text, points, stop):
    cards={}
    for name, samples in points.items():
        require(all(a[0]<b[0] for a,b in zip(samples,samples[1:])), f'Nonmonotonic PWL {name}')
        require(samples[-1][0]<stop, f'PWL exceeds stop {name}')
        pin=f'WEAK{name[-1]}' if name.startswith('WPAY') else name
        pairs=[f'{t:.5f}n {1.8*v:.1f}' for t,v in samples]
        cards[f'v_{name}'.lower()]=[f'V_{name} {pin} 0 PWL('+ ' '.join(pairs[:12]),*['+ '+' '.join(pairs[i:i+12]) for i in range(12,len(pairs),12)],'+ )']
    lines=[]
    seen=set()
    replacing=False
    for line in text.splitlines():
        token=line.split()[0].lower() if line.split() else ''
        if replacing and token=='+':
            continue
        replacing=token in cards
        if replacing:
            require(token not in seen, f'Duplicate source {token}')
            seen.add(token)
            lines.extend(cards[token])
        else:
            lines.append(line)
    require(seen==set(cards), 'Missing source cards')
    result='\n'.join(lines)+'\n'
    result,count=re.subn(r'^tran 10p 884\.5n 0 25p$',f'tran 10p {stop}n 0 25p',result,flags=re.M)
    require(count==1,'Source transient changed')
    for bit in range(8):
        old=f'C_PHASE3_LOAD{bit} DATA{bit} 0 5f'
        require(result.splitlines().count(old)==1,'Source load changed')
        result=result.replace(old,f'C_PHASE3_LOAD{bit} DATA{bit} 0 10f')
    require(result.splitlines().count('set num_threads=8')==1, 'Thread card drift')
    return result.replace('set num_threads=8\n','set num_threads=1\n')


def prepare():
    require(sha(V7_BATCH/'manifest.json')==V7_MANIFEST_SHA,'Source manifest mismatch')
    manifest=read(V7_BATCH/'manifest.json')
    require(sha(SOURCE/'preflight.json')==manifest['cases']['FF-50ps-5ff']['preflight_sha256'],'Preflight mismatch')
    pre=read(SOURCE/'preflight.json')
    require(pre['physical_pex_sha256']==V7_PEX_SHA and all(sha(SOURCE/n)==h for n,h in pre['outputs'].items()),'Source input mismatch')
    review=read(V7_REVIEW/'FF-50ps-5ff-omp8-grid.json')
    require(review['status']=='OBSERVED' and review['coverage']=={'PASS':516,'ALREADY_VALID':32} and review['source_sha256']['receipt']==sha(SOURCE/'receipt.json'),'Source review mismatch')
    models=read(SOURCE/'model_hashes.json')
    require(len(models)==319,'Model count changed')
    sys.path.insert(0,str(V7/'tools/strongarm_nominal'))
    from nominal_prepare import waveform_sources
    result=dict(threads=1,candidate=V7_PEX_SHA,image=manifest['image'],source_manifest_sha256=V7_MANIFEST_SHA,source_receipt_sha256=sha(SOURCE/'receipt.json'),source_review_sha256=sha(V7_REVIEW/'FF-50ps-5ff-omp8-grid.json'),model_count=319,model_manifest_sha256=sha(SOURCE/'model_hashes.json'),runner_sha256=sha(Path(__file__)),waveform_source_sha256=sha(V7/'tools/strongarm_nominal/nominal_prepare.py'),status='PREPARED_PENDING_ADMISSION',execution_eligible=False,gate='Dedicated observer replay, 319-model container check and exclusive queue admission required',cases={})
    for offset in OFFSETS:
        plan=schedule()
        points=waveform_sources(plan)
        cycle=plan['cycles'][plan['target_cycle']]
        old=cycle['host_payload_ns']
        target=[i for i,(t,v) in enumerate(points['HOST0']) if abs(t-old)<1e-9 and v==0]
        require(len(target)==1,'Target HOST0 rising edge missing')
        j=target[0]
        require(points['HOST0'][j+1][1]==1 and abs(points['HOST0'][j+1][0]-old-.05)<1e-9,'Target ramp mismatch')
        new=cycle['rise_ns']+offset/1000
        points['HOST0'][j:j+2]=[(new,0),(new+.05,1)]
        plan['programmed_host0_offset_ps']=offset
        plan['required_witnesses']=['public DATA0/CLK 50% crossings and 20/80% slew','previous row0=0 readback','target row0=255 readback','other three rows unchanged','selected WL and mode/address','DIN versus WE20 and retention','host and SRAM ownership','read capture and recovery']
        name=f'FF-DATA0-rise-setup-{offset:+d}ps'
        folder=OUT/name/'FF'
        folder.mkdir(parents=True,exist_ok=True)
        deck=replace_sources((SOURCE/'bench.spice').read_text(),points,plan['stop_ns'])
        for n in INPUTS:
            if not (folder/n).exists():
                shutil.copyfile(SOURCE/n,folder/n)
            require(sha(folder/n)==sha(SOURCE/n),f'Copied input mismatch {n}')
        if (folder/'bench.spice').exists():
            require((folder/'bench.spice').read_text()==deck,'Existing deck differs')
        else:
            (folder/'bench.spice').write_text(deck)
        for n,data in [('schedule.json',plan),('config.json',dict(**plan['conditions'],timeout_s=9000,memory_mb=3072))]:
            if (folder/n).exists():
                require(read(folder/n)==data,f'Existing {n} differs')
            else:
                write(folder/n,data)
        outputs={n:sha(folder/n) for n in (*INPUTS,'bench.spice','schedule.json','config.json')}
        case=dict(gate='READY',active_strongarm=8,status='PREPARED_PENDING_ADMISSION',execution_eligible=False,physical_pex_sha256=V7_PEX_SHA,stop_ns=plan['stop_ns'],outputs=outputs)
        if (folder/'preflight.json').exists():
            require(read(folder/'preflight.json')==case,'Existing preflight differs')
        else:
            write(folder/'preflight.json',case)
        result['cases'][name]=dict(preflight_sha256=sha(folder/'preflight.json'),programmed_offset_ps=offset)
    path=OUT/'manifest.json'
    if path.exists():
        require(read(path)==result,'Existing manifest differs')
    else:
        write(path,result)
    print(path,sha(path),len(result['cases']),'cases',plan['stop_ns'],'ns each')


if __name__=='__main__':
    prepare()

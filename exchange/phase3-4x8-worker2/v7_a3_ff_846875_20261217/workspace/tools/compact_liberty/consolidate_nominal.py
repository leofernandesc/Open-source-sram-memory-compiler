"""Build a condition-tagged, offline 4x8 database from immutable receipts."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import zipfile
from tempfile import TemporaryDirectory

import numpy as np

from build import PEX, archive, dump, require, sha, snm
from diagnostics import ROOT, digest, load
from nominal_ss import metric_key
from prepare_v4 import checked_archive

INPUTS = ROOT/'build/liberty4x8_inputs'
ELECTRICAL = ROOT/'build/liberty4x8_v4_electrical_close'
FINAL = ROOT/'build/liberty4x8_nominal_closed'
NOMINAL = '*nominal_acesso_io_potencia.zip'
HISTORY = '*nominal_consolidado.zip'
SOURCE_KEYS = {
    'nominal_TT':'original', 'nominal_SS':'original', 'nominal_FF':'original',
    'ss_ten_followup':'extended_probe', 'ss_public_advance':'advanced_operating_point',
}
SHARED = dict(configuration='4x8',vdd_v=1.8,temp_c=27,period_ns=20,
              duty_cycle=.5,slew_ps=50,load_ff=10)


def one(z, suffix):
    name, = [n for n in z.namelist() if n.endswith(suffix)]
    return z.read(name)


def source_archives(inputs, downloads):
    specs = {
        'ss':'liberty4x8_nominal_ss_complement_*.zip',
        'v4':'liberty4x8_diagnostics_v4_*.zip',
        'v3':'liberty4x8_diagnostics_v3_[0-9]*.zip',
        'prepared':'sram4x8_fechamento_eletrico_complemento_SS.zip',
        'ff':'*ownership_FF_c8_b6_auditoria.zip',
    }
    paths = {key:single(downloads,pattern) for key,pattern in specs.items()}
    paths.update(nominal=single(inputs,NOMINAL),history=single(inputs,HISTORY),
                 snm=single(inputs,'07b-referencia-e-snm.zip'))
    return paths


def single(folder, pattern):
    path, = folder.glob(pattern)
    return path


def read_history(paths):
    history,h=archive(paths['history'].parent, paths['history'].name)
    nominal,n=archive(paths['nominal'].parent,paths['nominal'].name)
    with history,nominal:
        data=json.loads(one(history,'/consolidado.json'))
        require(data['pex_sha256']==PEX,'historical PEX')
        sources={}
        for record in data['source_conditions']:
            directory=record['path']
            receipt_bytes=history.read(directory+'/receipt.json')
            receipt=json.loads(receipt_bytes)
            require(sha(receipt_bytes)==record['receipt_sha256'] and receipt.get('physical_pex_sha256',receipt.get('pex'))==PEX
                    and receipt['files']['waveform.dat']==record['waveform_sha256'],'historical receipt')
            schedule_bytes=history.read(directory+'/schedule.json')
            require(json.loads(schedule_bytes)==record['schedule'] and
                    sha(schedule_bytes)==receipt['files']['schedule.json'],'historical schedule')
            if record['id'].startswith('nominal_'):
                prefix=record['corner']
                require(nominal.read(prefix+'/receipt.json')==receipt_bytes and
                        sha(nominal.read(prefix+'/qualification.json'))==record['report_sha256'],
                        'nominal original source')
            else:
                name='followup_result.json' if record['id']=='ss_ten_followup' else 'result.json'
                require(sha(history.read(f'{directory}/{name}'))==record['report_sha256'],
                        'complementary history source')
            sources[record['id']]=record|dict(schedule_sha256=sha(schedule_bytes),raw_status=receipt.get('status'))
        return data['measurements'],sources,{'history':h,'nominal':n}


def replay_ss(z, analysis, schedule):
    worker=ROOT/'tools/strongarm_nominal/focus_worker.py'
    with TemporaryDirectory() as work:
        folder=Path(work)/'liberty4x8_nominal_ss_complement'
        files={'waveform.dat','currents.dat','schedule.json','probes.json','internals.json','voltage_nodes.json'}
        for member in z.namelist():
            if member.startswith('reference/') or member in {f'SS/{n}' for n in files}:
                require('..' not in Path(member).parts,'archive path')
                z.extract(member,folder)
        result=folder/'replay.json'
        subprocess.run([sys.executable,'-B',str(worker),'analyze',str(folder/'SS'),str(result)],
                       check=True)
        observed=load(result)
        original=analysis['measurements']
        keys={metric_key(r,r['cycle']) for r in original}
        projected=[r|dict(nominal_cycle=schedule['cycles'][r['cycle']]['nominal_cycle'],
                          condition='nominal public edges; compact conditioned history')
                   for r in observed['measurements'] if metric_key(r,r['cycle']) in keys]
        require(projected==original and all(g['pass_'] for g in observed['gates']),'SS replay mismatch')
        require(observed['evidence']==json.loads(z.read('SS/observations.json')),'SS diagnostic replay mismatch')
        rows=np.loadtxt(folder/'SS/currents.dat',skiprows=1)
        t,v,i=rows.T
        energy={}
        for c,value in observed['evidence']['energy_j'].items():
            spec=schedule['cycles'][int(c)]
            start,end=[spec[k]*1e-9 for k in ('start_ns','end_ns')]
            x=np.r_[start,t[(t>start)&(t<end)],end]
            y=-np.interp(x,t,v)*np.interp(x,t,i)
            actual=float(np.dot(np.diff(x),(y[1:]+y[:-1])*.5))
            require(math.isclose(actual,value,rel_tol=1e-7,abs_tol=1e-20),f'energy cycle {c}')
            energy[int(c)]=actual
        n=0
        for r in original:
            if not r['metric'].startswith(('P_','E_')):
                continue
            c=r['cycle']
            e=energy[c]
            if r['basis']=='incremental':
                e-=energy[schedule['cycles'][c]['energy_ref']]
            if r['metric'].startswith('P_'):
                e/=20e-9
            require(math.isclose(e,r['value'],rel_tol=1e-7,abs_tol=1e-20),r['measure'])
            n+=1
        require(len(energy)==12 and n==29,'energy coverage')
        return dict(timing_slew=34,supply_integrals=12,energy_power_rows=n)


def read_ss(path, replay):
    h,m=checked_archive(path)
    z,_=archive(path.parent,path.name)
    with z:
        receipt_bytes=z.read('SS/receipt.json')
        receipt=json.loads(receipt_bytes)
        require(receipt['status']=='PASS' and receipt['physical_pex_sha256']==PEX,'SS receipt scope')
        require(all(m['SS/'+n]==v for n,v in receipt['files'].items()),'SS receipt file hashes')
        sim=json.loads(z.read('SS/simulation.json'))
        a=json.loads(z.read('SS/analysis.json'))
        schedule=json.loads(z.read('SS/schedule.json'))
        require(sim['status']=='COMPLETED' and not sim['errors'] and
                sim['simulation_ns']==sim['currents_end_ns']==schedule['stop_ns']==546.5 and
                sim['waveform_sha256']==receipt['files']['waveform.dat']==a['waveform_sha256'],
                'SS simulation')
        require(a['status']=='PASS' and not a['failed_checks'] and len(a['measurements'])==63
                and all(x['status']=='PASS' for x in a['measurements']),'SS coverage')
        checks=json.loads(z.read('SS/observations.json'))['write_checks']
        margins={}
        for row in checks:
            if row['kind']=='write_data_ready_before_we20':
                require(row['status']=='PASS','DIN/WE')
                margins.setdefault(row['cycle'],[]).append(row['we20_ns']-row['din_valid_ns'])
        legacy=Counter(row['status'] for row in checks if row['kind']=='din_q_legacy_plus_1ns')
        result=dict(path=path.name,archive_sha256=h,receipt_sha256=sha(receipt_bytes),manifest_entries=len(m),
                    receipt_entries=len(receipt['files']),schedule=schedule,
                    schedule_sha256=receipt['files']['schedule.json'],raw_status=receipt['status'],
                    waveform_sha256=sim['waveform_sha256'],elapsed_s=sim['elapsed_s'],
                    din_to_we20_ns={k:dict(min=min(v),max=max(v),bits=len(v)) for k,v in margins.items()},
                    legacy_diagnostic=dict(legacy))
        if replay:
            result['offline_reproduction']=replay_ss(z,a,schedule)
        return a['measurements'],result


def electrical_points(root, paths):
    from phase3_transfer.archive import verify
    with zipfile.ZipFile(paths['prepared']) as z:
        index=json.loads(z.read('TRANSFER-MANIFEST.json'))['files']
    archive_obj,h=archive(paths['prepared'].parent,paths['prepared'].name)
    archive_obj.close()
    verify(paths['prepared'])
    for p in root.iterdir():
        suffix='build/liberty4x8_v4_electrical_close/'+p.name
        require(digest(p)==index[suffix]['sha256'], p)
    provenance=load(root/'provenance.json')
    require(provenance['pex_sha256']==PEX and provenance['status']=='PASS','electrical PEX')
    v4_hash,v4=checked_archive(paths['v4'])
    v3_hash,v3=checked_archive(paths['v3'])
    require(v4_hash==provenance['source_archive_sha256'] and v3_hash==provenance['recovery_v3']['zip_sha256'],
            'electrical raw archive hashes')
    require(all(v4[f'{c}/receipt.json']==row['receipt_sha256'] and
                v4[f'{c}/waveform.dat']==row['waveform_sha256'] for c,row in provenance['corners'].items())
            and v3['TT/receipt.json']==provenance['recovery_v3']['receipt_sha256'],'electrical receipt links')
    with (root/'measurements.csv').open() as f:
        rows=list(csv.DictReader(f))
    require(len(rows)==87 and len({(x['corner'],x['metric_or_pin'],x['edge']) for x in rows})==87,'electrical counts')
    result=[]
    for r in rows:
        c=r['corner']
        is_static=r['metric_or_pin']=='P_STATIC'
        recovered=r['source'].startswith('v3')
        context=provenance['recovery_v3'] if recovered else provenance['corners'][c]
        require(r['waveform_sha256']==context['waveform_sha256'],'electrical waveform link')
        value=float(r['value'])
        require(math.isfinite(value) and value>0 and r['unit']==('W' if is_static else 'F'),'electrical unit/value')
        result.append(SHARED|dict(corner=c.lower(),value=value,unit=r['unit'],status='PASS',
            metric='P_STATIC' if is_static else 'C_PIN_EFFECTIVE',pin=None if is_static else r['metric_or_pin'],
            transition=r['edge'] or 'na',condition='static_255_265' if is_static else
            'pin_charge_v3_disabled' if recovered else 'pin_charge_v4_disabled',
            source=r['source'],source_verdict=context['raw_status'],receipt_sha256=context['receipt_sha256'],
            waveform_sha256=r['waveform_sha256'],window_ns=[255,265] if is_static else None))
    return result,provenance,h


def snm_evidence(path,out):
    z,h=archive(path.parent,path.name)
    with z:
        index=json.loads(z.read('TRANSFER-MANIFEST.json'))['files']
        for mode in ('hold','read'):
            for file in ('samples.csv','attempts.csv','summary.json','vtc_audit.json'):
                name=f'build/phase3/snm_campaign_results_20261120/{mode}/{file}'
                require(sha(z.read(name))==index[name]['sha256'],name)
        data=snm(z,out)
    result=dict(nominal=dict(archive_sha256=h,modes=data),auxiliary={})
    for filename in ('postfreeze_snm_tt.csv','bitcell_hold_snm_mismatch_sf_1p62_minus40.csv',
                     'bitcell_read_snm_mismatch_sf_1p62_125.csv'):
        path=ROOT/'sims'/filename
        with path.open() as f:
            rows=list(csv.DictReader(f))
        mismatch='mismatch' in filename
        if mismatch:
            require({int(r['seed']) for r in rows}==set(range(1001,1201)) and len(rows)==200,'SNM seeds')
        domains=[]
        for mode in sorted({r['mode'] for r in rows}):
            group=[r for r in rows if r['mode']==mode]
            a=group[0]
            require(all((r['wpu_um'],r['wpd_um'],r['wacc_um'])==('0.42','1.26','0.6') for r in group),
                    'bitcell geometry')
            domains.append(dict(mode=mode,corner=a['corner'],vdd_v=float(a['vdd_v']),
                    temp_c=float(a['temp_c']) if a.get('temp_c') else None,
                    samples=len(group),min_v=min(float(r['snm_v']) for r in group)))
        result['auxiliary'][filename]=dict(sha256=digest(path),scope='isolated schematic bitcell',domains=domains)
    return result


def normalize(history, sources, ss, ss_source, electrical):
    rows=[]
    original_gaps={}
    for row in history:
        k=row['source']
        source=sources[k]
        condition=SOURCE_KEYS[k]
        if condition=='advanced_operating_point':
            condition+=f":+{row['public_advance_ns']}ns" if row['public_advance_ns'] else ':reconstructed_history'
        result=row|dict(condition=condition,waveform_sha256=source['waveform_sha256'],
                        schedule_sha256=source['schedule_sha256'])
        rows.append(result)
        if k=='nominal_SS' and row['value'] is None:
            original_gaps[metric_key(row,row['cycle'])]=row['measure']
    matched=set()
    for row in ss:
        key=metric_key(row,row['nominal_cycle'])
        require(key in original_gaps and key not in matched,'SS gap mapping')
        matched.add(key)
        cycle=ss_source['schedule']['cycles'][row['cycle']]
        pair=cycle.get('energy_ref')
        rows.append(SHARED|row|dict(source='ss_nominal_complement',condition='conditioned_history_nominal_edges',
                    source_verdict=ss_source['raw_status'],receipt_sha256=ss_source['receipt_sha256'],
                    waveform_sha256=ss_source['waveform_sha256'],schedule_sha256=ss_source['schedule_sha256'],
                    related_original_measure=original_gaps[key],initial_contents=cycle['initial_contents'],
                    window_ns=[cycle['start_ns'],cycle['end_ns']],paired_idle_cycle=pair,
                    public_advance_ns=0))
    for row in rows:
        if row['source']=='ss_ten_followup':
            key=metric_key(row,row['cycle']-14)
            require(key in original_gaps and key not in matched,'extended tEN gap mapping')
            matched.add(key)
            row['related_original_measure']=original_gaps[key]
    require(len(matched)==len(original_gaps)==87,'original SS gap coverage')
    return rows+electrical


def coverage(rows):
    counts=Counter()
    for r in rows:
        state='historical_null' if r['value'] is None else (
            'alternative' if r['condition'].startswith('advanced_operating_point') else 'bounded_nominal')
        if r['value'] is not None:
            require(r['status']=='PASS' and math.isfinite(r['value']),'measurement validity')
        counts[state,r['corner'],r['metric']]+=1
    totals=Counter()
    for (state,_,_),n in counts.items():
        totals[state]+=n
    require(totals=={'bounded_nominal':963,'alternative':115,'historical_null':92}, totals)
    return [dict(scope=k[0],corner=k[1],metric=k[2],rows=v) for k,v in sorted(counts.items())],dict(totals)


def write_csv(path, rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=keys)
        writer.writeheader()
        for row in rows:
            writer.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(list,dict))
                             else v for k,v in row.items()})


def main():
    sys.path.insert(0,str(ROOT/'tools'))
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs',type=Path,default=INPUTS)
    parser.add_argument('--archives',type=Path,default=Path.home()/'Downloads')
    parser.add_argument('--electrical',type=Path,default=ELECTRICAL)
    parser.add_argument('--out',type=Path,default=FINAL)
    parser.add_argument('--replay-ss',action='store_true')
    a=parser.parse_args()
    require(not a.out.exists(),f'Output already exists: {a.out}')
    paths=source_archives(a.inputs,a.archives)
    history,sources,raw=read_history(paths)
    ss,ss_source=read_ss(paths['ss'],a.replay_ss)
    electrical,el_source,prepared_hash=electrical_points(a.electrical,paths)
    ff_hash,_=checked_archive(paths['ff'])
    rows=normalize(history,sources,ss,ss_source,electrical)
    count,totals=coverage(rows)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=a.out.parent) as work:
        stage=Path(work)/'database'
        stage.mkdir()
        d=snm_evidence(paths['snm'],stage)
        dump(stage/'database.json',dict(schema_version=1,configuration='4x8',physical_pex_sha256=PEX,
             scope='bounded_nominal_measurements',liberty_review_required=True,
             historical_sources=sources,ss_complement=ss_source,electrical_source=el_source,
             archive_hashes=raw|dict(electrical_derivation=prepared_hash,ff_ownership=ff_hash),
             ownership_ff='INCONCLUSIVE',counts=totals,measurements=rows))
        dump(stage/'snm.json',d)
        write_csv(stage/'measurements.csv',rows)
        write_csv(stage/'coverage.csv',count)
        (stage/'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.name}\n' for p in sorted(stage.iterdir())))
        stage.rename(a.out)
    print(totals,ss_source.get('offline_reproduction',{}))


if __name__=='__main__':
    main()

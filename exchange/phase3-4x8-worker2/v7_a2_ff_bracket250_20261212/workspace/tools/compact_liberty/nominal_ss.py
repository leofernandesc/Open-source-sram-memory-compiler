"""Prepare and supervise one focused SS complement at original public timings."""
import argparse
import csv
import fcntl
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import diagnostics as supervisor
from analyze_diag import failed_simulation
from build import PEX, archive, require, sha
from prepare_v4 import checked_archive

ROOT = supervisor.ROOT
DEFAULT = ROOT/'build/liberty4x8_nominal_ss_complement'
NOMINAL = ROOT/'tools/strongarm_nominal'
WORKER = 'tools/strongarm_nominal/focus_worker.py'
EXTRA = (WORKER,'tools/strongarm_nominal/analyze.py','tools/strongarm_nominal/nominal_prepare.py',
         'tools/strongarm_integrated/integrated_analyzer.py','tools/strongarm_integrated/prepare_integrated.py')
REF = 'source/integrated/reference/'
LOAD = supervisor.load
SAVE = supervisor.save
DIGEST = supervisor.digest


def plan_cycles(original):
    cycles, origins = [], {}
    state = [None]*4

    def add(kind,row,word=None,*,ref=None,at=None):
        old = {c['cycle']:c for c in original}
        template = old[at or {'idle':5,'write':1,'prime':10,'read':11}[kind]]
        i=len(cycles)
        rise=10+20*i
        c = dict(cycle=i,kind=kind,operation='read' if kind=='prime' else kind,
                 row=row,rise_ns=rise,fall_ns=rise+10,control_start_ns=rise-3,
                 start_ns=rise-3.5,end_ns=rise+16.5,initial_contents=state.copy())
        if word is not None:
            c['expected']=word
        if at is not None:
            c['nominal_cycle']=at
        if ref is not None:
            require(cycles[ref]['row']==row and cycles[ref]['initial_contents']==state,'paired state')
            c['energy_ref']=ref
        if kind in ('prime','read'):
            c['calibration']=dict(weak_on_ns=rise+template['calibration']['weak_on_ns']-template['rise_ns'])
            c['write_cycle']=origins[row]
            if kind=='read':
                previous=cycles[i-1]['expected']
                require(previous^word==255,'previous output polarity')
                c['previous_word']=previous
            cycles[origins[row]].setdefault('readback_cycle',i)
        if kind=='write':
            c.update(host_enable_ns=rise-1.5, host_payload_ns=rise-2.9, host_off_ns=rise+14)
            state[row], origins[row]=word,i
        cycles.append(c)
        return i

    add('idle',0)
    for row in range(4):
        add('write',row,255 if row%2==0 else 0)
    for row in range(4):
        add('prime',row,state[row])
    add('write',0,0)
    add('idle',2)
    ref=add('idle',2,at=25)
    add('write',2,0,ref=ref,at=26)
    add('idle',1)
    add('write',1,255)
    add('idle',3)
    ref=add('idle',3,at=28)
    add('write',3,255,ref=ref,at=29)
    refs=[add('idle',row,at=31+row) for row in range(4)]
    add('prime',3,255)
    for row in range(4):
        add('read',row,state[row],ref=refs[row],at=36+row)
    require(all('readback_cycle' in c for c in cycles if c['kind']=='write'),'write readback coverage')
    return cycles


def metric_key(row, cycle):
    return (int(cycle),row['metric'],str(row.get('bit') if row.get('bit') not in (None,'') else ''),
            row.get('basis') or '')


def worker(action,case,output,**kwargs):
    subprocess.run([sys.executable,'-B',str(ROOT/WORKER),action,str(case),str(output)],
                   check=True,**kwargs)


def prepare(out, archives, ff_zip, *, dry=False):
    require(dry or not out.exists(),f'Output already exists: {out}')
    z, source_hash=archive(archives,'*nominal_acesso_io_potencia.zip')
    consolidated, consolidated_hash=archive(archives,'*nominal_consolidado.zip')
    ff_hash,_=checked_archive(ff_zip)
    with z,consolidated:
        members=consolidated.namelist()
        def member(suffix):
            name,=(n for n in members if n.endswith(suffix))
            return consolidated.read(name)
        def rows(suffix):
            return list(csv.DictReader(io.StringIO(member(suffix).decode())))
        missing=[r for r in rows('/lacunas.csv') if r['source']=='nominal_SS']
        ten=[r for r in rows('/medicoes.csv') if r['source']=='ss_ten_followup' and r['status']=='PASS']
        require(len(ten)==24 and all(r['metric']=='tDATA_ENABLE' and
                r['applicability']=='SONDA_JANELA_ESTENDIDA' for r in ten),'extended probe coverage')
        require(len(missing)==87 and sum(r['metric']=='tDATA_ENABLE' for r in missing)==24
                and not any(r['metric']=='tDATA_DISABLE' for r in missing),'historical scope')
        target=[r for r in missing if r['metric']!='tDATA_ENABLE']
        follow=json.loads(member('/followup_result.json'))
        margins=[]
        for bit in range(8):
            d,=follow['write_path'][f'latch_d{bit}']['crossing50_s']['fall']
            clk,=follow['write_path'][f'latch_clk{bit}']['crossing50_s']['rise']
            margins.append((clk-d)*1e12)
        require(follow['readback27']['word_hex']=='0xF0' and max(margins[4:])<56,'SS margin evidence')
        receipt=json.loads(z.read('SS/receipt.json'))
        require(receipt['physical_pex_sha256']==PEX,'PEX identity')
        filenames=('bench.spice','binding.spice','fabric.spice','model_hashes.json','probes.json',
                   'internals.json','voltage_nodes.json','schedule.json','observations.json')
        files={name:z.read('SS/'+name) for name in filenames}
        require(all(sha(raw)==receipt['files'][name] for name,raw in files.items()),'nominal receipt')
        evidence=json.loads(files.pop('observations.json'))
        witnesses={}
        for c in (4,20,23,26):
            checks=[p for p in evidence['write_checks'] if p['cycle']==c and p['kind']=='write_data_ready_before_we20']
            require(len(checks)==8,'DIN witness coverage')
            values=[p['we20_ns']-p['din_valid_ns'] for p in checks if p['status']=='PASS']
            witnesses[str(c)]=dict(valid=len(values),min_din_before_we_ns=min(values))
        require(all(witnesses[str(c)]['valid']==8 for c in (4,20,23))
                and witnesses['26']['valid']==4,'archived path checks')
        plan=json.loads(files.pop('schedule.json'))
        plan['cycles']=plan_cycles(plan['cycles'])
        plan['stop_ns']=plan['cycles'][-1]['end_ns']
        require(plan['stop_ns']==546.5,'compact horizon')
        for r in target:
            require(any(c.get('nominal_cycle')==int(r['cycle']) for c in plan['cycles']),'gap not planned')
        manifest=dict(nominal_archive_sha256=source_hash, consolidated_archive_sha256=consolidated_hash,
                      ff_ownership_archive_sha256=ff_hash, ff_ownership='INCONCLUSIVE',
                      nominal_receipt_sha256=sha(z.read('SS/receipt.json')),
                      ss_original_latch_setup_ps=margins, ss_original_din_checks=witnesses,
                      missing_63=target, extended_ten_24=ten,
                      changed_history='same previously captured DATA held for nominal target writes; no extra lead',
                      original_ss_read_windows_ns=886.5)
        hashes={line.split('  ',1)[1]:line.split('  ',1)[0]
                for line in z.read('SHA256SUMS').decode().splitlines()}
        if not dry:
            out.parent.mkdir(parents=True,exist_ok=True)
        with TemporaryDirectory(dir=out.parent if not dry else None) as work:
            staged=Path(work)/'prepared'
            case=staged/'SS'
            case.mkdir(parents=True)
            for name,raw in files.items():
                (case/name).write_bytes(raw)
            SAVE(case/'schedule.json',plan)
            SAVE(case/'source_evidence.json',manifest)
            refs={}
            for name,checksum in hashes.items():
                if name.startswith(REF):
                    relative=name[len(REF):]
                    require(not Path(relative).is_absolute() and '..' not in Path(relative).parts,name)
                    raw=z.read(name)
                    require(sha(raw)==checksum,name)
                    path=staged/'reference'/relative
                    path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_bytes(raw)
                    refs[relative]=checksum
            require(refs,'frozen observer files')
            # Use a fresh Python process because archived Python modules share short names.
            original=files['bench.spice'].decode()
            template=z.read('source/integrated/SS/bench.spice').decode()
            worker('render',case,case/'bench.spice',input=template,text=True)
            deck=(case/'bench.spice').read_text()
            deck=re.sub(r'(?m)^(V_\w+ \w+ 0) PWL\(0\.00000n ([\d.]+)\n\+ \)$',r'\1 \2',deck)
            patterns=('.lib ','.options ','.temp ','set ','VDD_SRC','VSS_SRC','wrdata ')
            require([l for l in deck.splitlines() if l.startswith(patterns)]==
                    [l for l in original.splitlines() if l.startswith(patterns)],'nominal controls/exports drift')
            require(deck.count('\ntran ')==1 and 'tran 10p 546.5n 0 25p' in deck,'continuous transient')
            (case/'bench.spice').write_text(deck)
            SAVE(case/'plan.json',dict(kind='nominal_ss_complement',physical_pex_sha256=PEX,
                      horizon_ns=plan['stop_ns'],files={p.name:DIGEST(p) for p in case.iterdir()},
                      references=refs, runtime={p:DIGEST(ROOT/p) for p in EXTRA}))
            check(staged)
            if not dry:
                staged.rename(out)
    print('SS | 546.5 ns | 63 missing rows targeted | 24 extended tEN reused')


def check(root):
    case=root/'SS'
    p=LOAD(case/'plan.json')
    require(p['kind']=='nominal_ss_complement' and p['physical_pex_sha256']==PEX
            and p['horizon_ns']==546.5,'plan identity')
    for directory,hashes in ((case,p['files']),(root/'reference',p['references']),(ROOT,p['runtime'])):
        for name, checksum in hashes.items():
            require(DIGEST(directory/name)==checksum,name)
    require(len(LOAD(case/'model_hashes.json'))==319,'model count')
    return p


def analyze(case):
    sim=LOAD(case/'simulation.json')
    if sim['status']!='COMPLETED':
        return dict(status='SIMULATION_FAILED' if failed_simulation(sim) else 'INCOMPLETE')
    for name,key in [('waveform','waveform_sha256'),('currents','currents_sha256'),('log','log_sha256')]:
        file='ngspice.log' if name=='log' else name+'.dat'
        require(DIGEST(case/file)==sim[key],file)
    require(not sim['errors'] and sim['returncode']==0,'simulation errors')
    check(case.parent)
    with TemporaryDirectory() as work:
        output=Path(work)/'observed.json'
        with (case/'analysis_worker.log').open('a') as log:
            try:
                worker('analyze',case,output,stdout=log,stderr=subprocess.STDOUT)
            except subprocess.CalledProcessError as exc:
                raise ValueError('Archived observer failed; see analysis_worker.log') from exc
        observed=LOAD(output)
    plan=LOAD(case/'schedule.json')['cycles']
    expected={metric_key(row,row['cycle']) for row in LOAD(case/'source_evidence.json')['missing_63']}
    measurements=[]
    for row in observed['measurements']:
        orig=plan[row['cycle']].get('nominal_cycle')
        if orig is not None and metric_key(row,orig) in expected:
            measurements.append(row|dict(nominal_cycle=orig,condition='nominal public edges; compact conditioned history'))
    require(len(measurements)==63 and {metric_key(row,row['nominal_cycle']) for row in measurements}==expected,
            'incomplete nominal inventory')
    bad=[g['check'] for g in observed['gates'] if not g['pass_']]
    functional=any('captured public read' in g or 'write/retention' in g or 'overlap' in g for g in bad)
    if functional:
        for row in measurements:
            row.update(value=None,status='NOT_CHARACTERIZED',reason='compact fixture functional gate failed')
    SAVE(case/'observations.json',observed['evidence'])
    with (case/'measurements.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=tuple(measurements[0]))
        writer.writeheader()
        writer.writerows(measurements)
    return dict(status='FUNCTIONAL_FAILED' if functional else 'CHARACTERIZATION_GAPS' if bad or
                any(r['value'] is None for r in measurements) else 'PASS', failed_checks=bad,
                waveform_sha256=sim['waveform_sha256'], measurements=measurements)


def execute(root, *, checker=None, analyst=None, extra=()):
    (checker or check)(root)
    with supervisor.LOCK.open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            supervisor.check_models(root,'SS')
            SAVE(root/'status.json',dict(corner='SS',status='RUNNING'))
            status=supervisor.run_case(root/'SS',analyst=analyst or analyze)
            SAVE(root/'status.json',dict(corner='SS',status=status))
            return 0 if status=='PASS' else 2 if status=='CHARACTERIZATION_GAPS' else 1
        except Exception as exc:
            SAVE(root/'status.json',dict(corner='SS',status='STOP',error=str(exc)))
            raise
        finally:
            supervisor.archive_run(root,(*EXTRA,*extra))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','check','run','status','retry'))
    p.add_argument('--root',type=Path,default=DEFAULT)
    p.add_argument('--archives',type=Path,default=ROOT/'build/liberty4x8_inputs')
    p.add_argument('--ff-zip',type=Path,default=Path.home()/'Downloads/phase3_candidate_480_v7_ownership_FF_c8_b6_auditoria.zip')
    p.add_argument('--dry-run',action='store_true')
    args=p.parse_args()
    root=args.root.resolve()
    root.relative_to(ROOT)
    if args.dry_run and args.action!='prepare':
        p.error('--dry-run applies only to prepare')
    if args.action=='prepare':
        prepare(root,args.archives,args.ff_zip,dry=args.dry_run)
    elif args.action=='check':
        print('READY OFFLINE | SS |',check(root)['horizon_ns'],'ns')
    elif args.action=='run':
        return execute(root)
    elif args.action=='retry':
        check(root)
        with supervisor.LOCK.open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            supervisor.retry_case(root,'SS')
    else:
        for path in (root/'status.json',root/'SS/progress.jsonl'):
            if path.is_file():
                lines=path.read_text().splitlines()
                if lines:
                    print('\n'.join(lines) if path.name=='status.json' else lines[-1])
        if not (root/'status.json').exists():
            print('PREPARED OFFLINE | SS')
    return 0


if __name__=='__main__':
    raise SystemExit(main())

"""Frozen 8x8 post-layout regression, SS → FF → TT."""
import argparse
import fcntl
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import threading
import time

import frozen_corners as infra
from regression_checks import analyze, schedule
from corner_checks import Trace

ROOT, BUILD, HERE=infra.ROOT,infra.BUILD,infra.HERE
PILOT, FIX=infra.PILOT,infra.fixture
load,save,sha=infra.load,infra.save,infra.sha
SOURCE=BUILD/'sram8x8_clock_eco_coordinated'
PRIOR=BUILD/'sram8x8_clock_eco_coordinated_regression'
OUT=BUILD/'sram8x8_clock_eco_coordinated_regression_continuous'
ORDER=('SS','FF','TT')
STOP=690
TIMEOUT=14400
MIB=2**20
OUTPUT=700
ZIP_RESERVE=700


def probes(physical):
    node=lambda p:p['spice_vector']
    v={n:f'v({s})' for n,s in [('clk','CLK'),('host','HOST_EN'),('weak','WEAK_EN'),
                               ('cs','CSb'),('oe','OEb'),('web','WEb'),('vdd','VDD')]}
    for k,n in [('readq','READ_Q'),('pclk','PCLK'),('we','WE')]:
        v[k]=node(physical['control'][n]['driver'])
    for k,p in physical['clock_eco_taps'].items():
        if k.startswith('prech_gate'):
            v['pre'+k.removeprefix('prech_gate')]=node(p)
    for bit,col in enumerate(physical['columns']):
        v[f'data{bit}']=f'v(DATA{bit})'
        v[f'i_host{bit}']=f'i(V_HOST{bit})'
        for k,n in [('te','data_oe'),('bl','bl_gate'),('blb','blb_gate'),
                    ('sclk','sclk_tail_gate'),('d','output_capture_d'),('capture','output_capture_clk')]:
            v[f'{k}{bit}']=node(col[n])
    for row,cells in enumerate(physical['cells']):
        v[f'wl{row}']=node(physical['wl_driver_outputs'][row])
        for bit,c in enumerate(cells):
            for k,n in [('q','q'),('qb','qb'),('wl_l','wl_left_gate'),('wl_r','wl_right_gate')]:
                v[f'{k}{row}_{bit}']=node(c[n])
    if len(physical['cells'])!=8 or not all(any(n.startswith(f'pre{b}_') for n in v) for b in range(8)):
        raise ValueError('Sondas físicas incompletas.')
    return v


def stimulus(plan):
    names=['CLK','CSb','OEb','WEb','HOST_EN','WEAK_EN',*[f'ADDR{i}' for i in range(3)],*[f'HOST{i}' for i in range(8)]]
    points={n:[(0,0)] for n in names}
    def set_at(n,t,val):
        prev=points[n][-1][1]
        if prev!=val:
            assert t>points[n][-1][0]
            points[n].extend([(t,prev),(t+.05,val)])
    for c in ('CSb','OEb','WEb'):
        set_at(c,.95,1)
    for i,c in enumerate(plan):
        r,op=c['rise_ns'],c['operation']
        prev=plan[i-1]['operation'] if i else None
        set_at('CLK',r,1)
        set_at('CLK',r+10,0)
        set_at('CSb',r-3,int(op=='idle'))
        set_at('OEb',r-3,int(op!='read'))
        set_at('WEb',r-3,int(op!='write'))
        set_at('HOST_EN',r-4 if prev=='write' and op!='write' else r-2,int(op=='write'))
        set_at('WEAK_EN',r-1.5,int(op=='idle'))
        if op=='idle':
            set_at('WEAK_EN',r+15.5,0)
        for b in range(3):
            set_at(f'ADDR{b}',r-3,(c['address']>>b)&1)
        if op!='read':
            for b in range(8):
                set_at(f'HOST{b}',r-2.5,(c['expected']>>b)&1)
    return {f'V_{n}':f'V_{n} {n} 0 PWL('+ ' '.join(f'{t:g}n {1.8*y:g}' for t,y in points[n])+')'
            for n in names}


def deck(template,corner,cfg):
    pre=template.split('.save ',1)[0]
    pre,n=re.subn(r'(?m)^(\.lib "[^"]+") tt$',rf'\g<1> {corner.lower()}',pre)
    if n!=1:
        raise ValueError('Seção original TT ausente.')
    sources=stimulus(cfg['cycles'])
    lines=pre.splitlines()
    replaced={l.split()[0] for l in lines if l and l.split()[0] in sources}
    if replaced!=set(sources):
        raise ValueError('Fontes do template incompatíveis.')
    pre='\n'.join(sources.get(l.split()[0],l) if l.strip() else l for l in lines)+'\n'
    all_vectors=list(dict.fromkeys(cfg['vectors'].values()))
    control=['.control','echo TRACE_DECK_LOADED','set noaskquit','set wr_singlescale','set wr_vecnames','set num_threads=1',
             'echo TRACE_TRAN_AND_OP_REQUESTED',f'tran 10p {STOP}n 0 25p','echo TRACE_TRAN_RETURNED',
             'wrdata waveform.dat '+' '.join(all_vectors),'echo PILOT_TRANSIENT_RETURNED','quit','.endc','.end']
    return pre+'\n'.join('.save '+' '.join(all_vectors[i:i+18]) for i in range(0,len(all_vectors),18))+'\n'+'\n'.join(control)+'\n'


def validate_deck(text):
    lines=text.split('.control\n',1)[1].split('.endc',1)[0].splitlines()
    commands=[l.strip() for l in lines if l.strip() and not l.lstrip().startswith('*')]
    tran=[l for l in commands if l.split()[0].lower()=='tran']
    exports=[l for l in commands if l.split()[0].lower()=='wrdata']
    if (tran!=[f'tran 10p {STOP}n 0 25p'] or any(l.split()[0].lower() in ('stop','resume','run') for l in commands)
            or len(exports)!=1 or exports[0].split()[1]!='waveform.dat'
            or commands.index(tran[0])>=commands.index(exports[0])):
        raise ValueError('Esperado um único tran contínuo seguido da exportação final.')


def prepare():
    pex=load(SOURCE/'pex/manifest.json')
    p2=load(SOURCE/'physical/results.json')
    phys=load(SOURCE/'pex/physical_probes.json')
    if (pex['status']!='PASS_DISTRIBUTED_RC_DC_LVS_AND_PROBES' or p2['status']!='PASS_PHYSICAL_PILOT'
            or pex['geometry_receipt_sha256']!=sha(SOURCE/'physical/results.json')
            or not pex['dc_lvs_unique'] or pex['final_mismatches'] or len(pex['ports'])!=17
            or pex['counts']['X']!=2277 or phys['pex_sha256']!=pex['extracted_sha256']):
        raise ValueError('Recibos físicos divergentes.')
    PILOT.verify(SOURCE,{'physical/sram_8x8_wrapper.gds':pex['gds_sha256'],
                         'pex/extracted_rc.spice':pex['extracted_sha256']})
    PILOT.verify(SOURCE/'pex',{n:pex['artifacts'][n] for n in ('binding.spice','physical_probes.json')})
    tracked=['physical/sram_8x8_wrapper.gds','physical/results.json','pex/manifest.json','pex/extracted_rc.spice',
             'pex/binding.spice','pex/physical_probes.json']
    for c in ORDER:
        case=SOURCE/'corners'/c
        if infra.state(case)!='PASS_CAUSAL_90NS':
            raise ValueError(f'Piloto {c} sem aprovação.')
        tracked.extend(f'corners/{c}/{n}' for n in ('manifest.json','receipt.json','verdict.json'))
    tt=SOURCE/'corners/TT'
    original=load(tt/'manifest.json')
    if sha(tt/'core.spice')!=phys['binding_sha256'] or sha(tt/'ngspice')!=FIX.EXPECTED:
        raise ValueError('Binding ou executável divergente.')
    cfg=dict(vectors=probes(phys['probes']),cycles=schedule(),stop_ns=STOP)
    core=(tt/'core.spice').read_text()
    nodes={token for l in core.splitlines() if l.startswith(('X','R','C'))
                  for token in l.split()[1:(5 if l.startswith('X') else 3)]}
    if any(v[7:-1] not in nodes for v in cfg['vectors'].values() if v.startswith('v(xdut.')):
        raise ValueError('Sonda sem nó no binding.')
    previous=load(PRIOR/'SS/receipt.json')
    PILOT.verify(PRIOR/'SS',previous['files'])
    if previous['status']!='INCOMPLETE' or load(PRIOR/'SS/result.json')['horizon_ns']>=STOP:
        raise ValueError('Tentativa interrompida não confere.')
    OUT.mkdir()
    for c in ORDER:
        p=OUT/c
        p.mkdir()
        for n in ('core.spice','entry.sh','ngspice','sky130_models.json'):
            if c==ORDER[0]:
                shutil.copy2(tt/n,p/n)
            else:
                (p/n).hardlink_to(OUT/ORDER[0]/n)
        text=deck((tt/'bench.spice').read_text(),c,cfg)
        validate_deck(text)
        old=PRIOR/c
        PILOT.verify(old,load(old/'manifest.json')['files'])
        if (text.split('.control\n')[0]!=(old/'bench.spice').read_text().split('.control\n')[0]
                or load(old/'observations.json')!=cfg
                or any(sha(old/n)!=sha(p/n) for n in ('core.spice','ngspice','entry.sh','sky130_models.json'))):
            raise ValueError(f'{c}: estímulos, sondas ou entradas da tentativa original divergentes.')
        (p/'bench.spice').write_text(text)
        save(p/'observations.json',cfg)
        save(p/'manifest.json',original | dict(corner=c,timeout_s=TIMEOUT,
             actual_resources=original['actual_resources']|{'output_mib':OUTPUT},
             files={f.name:sha(f) for f in p.iterdir()}))
    scripts=[HERE/n for n in ('full_regression.py','regression_checks.py','test_full_regression.py','corner_checks.py','frozen_corners.py')]
    scripts.extend(ROOT/p for p in load(infra.OUT/'freeze.json')['scripts'] if ROOT/p not in scripts)
    save(OUT/'freeze.json',dict(frozen={n:sha(SOURCE/n) for n in tracked},
         prior_ss={n:sha(PRIOR/'SS'/n) for n in ('receipt.json','result.json','ngspice.log','bench.spice')},
         counts=pex['counts'],gds_sha256=pex['gds_sha256'],binding_sha256=phys['binding_sha256'],
         simulator_sha256=FIX.EXPECTED,manifests={c:sha(OUT/c/'manifest.json') for c in ORDER},
         scripts={str(p.relative_to(ROOT)):sha(p) for p in scripts}))


def state(case):
    launch=case/'launch.json'
    receipt=case/'receipt.json'
    if not launch.exists():
        if any((case/name).exists() for name in ('receipt.json','ngspice.log','verdict.json')):
            raise ValueError('Saída sem lançamento registrado.')
        return 'PENDING'
    if load(launch)['manifest_sha256']!=sha(case/'manifest.json'):
        raise ValueError('Lançamento sem vínculo com manifesto.')
    if not receipt.exists():
        return 'INTERRUPTED'
    raw=load(receipt)
    PILOT.verify(case,raw['files'])
    if raw['status']!='TRANSIENT_COMPLETED':
        return raw['status']
    if not horizon_complete(load(case/'result.json').get('horizon_ns')):
        raise ValueError('Recibo de conclusão sem horizonte completo.')
    if not (case/'verdict.json').exists():
        return 'OFFLINE'
    v=load(case/'verdict.json')
    if (v['receipt_sha256']!=sha(receipt) or v['status'] not in ('PASS_REGRESSION','FAIL_REGRESSION')):
        raise ValueError('Veredito divergente.')
    return v['status']


def resources(pending):
    if pending:
        limits=load(OUT/ORDER[0]/'manifest.json')['actual_resources']
        FIX.resource_check(OUT,limits,pending)
        available=PILOT.available(OUT)['disk_mib']
        required=limits['disk_margin_mib']+pending*OUTPUT+ZIP_RESERVE
        print(f'Disco com reserva de ZIP: {available} MiB / {required} MiB',flush=True)
        if available<required:
            raise ValueError('Espaço insuficiente para saídas e ZIP.')


def check():
    if subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()!='feature/sram8x8-strongarm-leonardo':
        raise ValueError('Branch incompatível.')
    m=load(OUT/'freeze.json')
    PILOT.verify(ROOT,m['scripts'])
    PILOT.verify(SOURCE,m['frozen'])
    PILOT.verify(PRIOR/'SS',m['prior_ss'])
    states={}
    for c in ORDER:
        p=OUT/c
        PILOT.verify(p,{'manifest.json':m['manifests'][c]})
        PILOT.verify(p,load(p/'manifest.json')['files'])
        if sha(p/'ngspice')!=m['simulator_sha256'] or sha(p/'core.spice')!=m['binding_sha256']:
            raise ValueError('Executável ou binding divergente.')
        validate_deck((p/'bench.spice').read_text())
        states[c]=state(p)
    pending=[c for c in ORDER if states[c]=='PENDING']
    if pending and all(s in ('PENDING','OFFLINE','PASS_REGRESSION') for s in states.values()):
        PILOT.preflight(OUT/pending[0])
        resources(len(pending))
    print(states,flush=True)
    return states


def horizon_complete(last):
    return last is not None and abs(last-STOP)<=.000001


def result_status(code,guard,last,observed):
    markers=observed.get('markers',{})
    good=(code==0 and not guard and horizon_complete(last)
          and markers.get('tran_returned') and markers.get('export_returned')
          and not observed.get('convergence_messages',{}).get('error'))
    return 'TRANSIENT_COMPLETED' if good else 'TIMEOUT' if code==124 else 'INCOMPLETE'


def execute(case):
    m=load(case/'manifest.json')
    limits=m['actual_resources']
    container='sram8-continuous-regression-'+case.name.lower()
    save(case/'launch.json',dict(manifest_sha256=sha(case/'manifest.json'),timeout_s=TIMEOUT,container=container))
    command=['timeout','--foreground','-k','10s',str(TIMEOUT),'docker','run','--rm','--pull=never',
        '--tty','--name',container,'--cpus','1','--env','OMP_NUM_THREADS=1',
        '--memory',f'{limits["memory_mib"]}m','--memory-swap',f'{limits["memory_mib"]+limits["swap_mib"]}m',
        '--ulimit',f'fsize={OUTPUT*MIB}','--log-driver','local','--log-opt','max-size=5m',
        '--log-opt','max-file=2',*PILOT.docker_args(case),'--entrypoint','/bin/sh',PILOT.IMAGE,'entry.sh']
    start=time.monotonic()
    done=threading.Event()
    worker=threading.Thread(target=FIX.telemetry,args=(case,container,done,start))
    guard=None
    with (case/'ngspice.log').open('x') as log:
        worker.start()
        try:
            with subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT) as proc:
                while True:
                    try:
                        code=proc.wait(timeout=5)
                        break
                    except subprocess.TimeoutExpired:
                        free=PILOT.available(case)
                        usage=sum(p.stat().st_size for p in case.iterdir() if p.is_file())//MIB
                        if free['disk_mib']<=limits['disk_margin_mib'] or usage>=OUTPUT:
                            guard='DISK_GUARD'
                        elif free['ram_mib']<256 or (free['ram_mib']<limits['host_margin_mib']//2 and free['swap_mib']<limits['swap_margin_mib']):
                            guard='HOST_MEMORY_GUARD'
                        if guard:
                            subprocess.run(['docker','stop','-t','3',container],check=True,timeout=20,stdout=subprocess.DEVNULL)
        finally:
            done.set()
            worker.join(timeout=15)
            active=subprocess.check_output(['docker','ps','-q','--filter',f'name=^{container}$'],timeout=10)
            if active.strip():
                subprocess.run(['docker','stop','-t','3',container],check=True,timeout=20)
    observed=FIX.stage(case/'ngspice.log')
    last=None
    if (case/'waveform.dat').exists():
        try:
            wave=Trace(case/'waveform.dat')
            expected={v.lower() for v in load(case/'observations.json')['vectors'].values()}
            if set(wave.nodes)!=expected:
                raise ValueError('Colunas da exportação final divergentes.')
            last=float(wave.t[-1])
        except ValueError:
            pass
    status=result_status(code,guard,last,observed)
    save(case/'result.json',dict(status=status,returncode=code,resource_stop=guard,horizon_ns=last,
                               wall_s=time.monotonic()-start,**observed))
    save(case/'receipt.json',dict(status=status,files={p.name:sha(p) for p in case.iterdir() if p.is_file()}))


def package(prep=False):
    from archive import pack,verify
    m=load(OUT/'freeze.json')
    dest=Path.home()/'Downloads'
    count=1
    while (dest/f'{OUT.name}_{count:02}.zip').exists():
        count+=1
    z=dest/(f'{OUT.name}_preparo.zip' if prep else f'{OUT.name}_{count:02}.zip')
    if z.exists():
        verify(z)
        return
    files=[p for p in OUT.rglob('*') if p.is_file() and p.name not in ('campaign.log','ngspice','core.spice')]
    files += [SOURCE/'pex/binding.spice',SOURCE/'pex/manifest.json',SOURCE/'pex/physical_probes.json',
              SOURCE/'physical/results.json',HERE/'README_full_regression.md']
    files += [SOURCE/'corners'/c/'verdict.json' for c in ORDER]
    files += [PRIOR/'SS'/n for n in m['prior_ss']]
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        path=Path(tmp)/z.name
        pack(ROOT,path,[str(p.relative_to(ROOT)) for p in files]+list(m['scripts']))
        path.rename(z)
        path.with_suffix('.zip.sha256').rename(z.with_suffix('.zip.sha256'))
    print(z,flush=True)


def run():
    with (BUILD/'.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        current='PREFLIGHT'
        try:
            states=check()
            for current in ORDER:
                case=OUT/current
                s=states[current]
                if s=='PENDING':
                    resources(sum(state(OUT/c)=='PENDING' for c in ORDER))
                    save(OUT/'status.json',dict(corner=current,status='RUNNING'))
                    execute(case)
                    s=state(case)
                if s=='OFFLINE':
                    verdict=analyze(case,load(case/'observations.json'))
                    save(case/'verdict.json',verdict | {'receipt_sha256':sha(case/'receipt.json')})
                    s=state(case)
                if s!='PASS_REGRESSION':
                    save(OUT/'status.json',dict(corner=current,status=s,progression='STOP'))
                    return 1
            save(OUT/'status.json',dict(status='PASS_REGRESSION',corners=ORDER))
            return 0
        except Exception as e:
            save(OUT/'status.json',dict(corner=current,status='STOP',error=str(e)))
            raise
        finally:
            package()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','check','run','status','prep-zip'))
    a=parser.parse_args().action
    if a=='prepare':
        prepare()
    elif a=='check':
        check()
    elif a=='run':
        return run()
    elif a=='prep-zip':
        package(True)
    else:
        p=OUT/'status.json'
        print(p.read_text() if p.exists() else 'Aguardando início.')
        for c in ORDER:
            log=OUT/c/'telemetry.jsonl'
            if log.exists():
                print(c,log.read_text().splitlines()[-1:])
    return 0


if __name__=='__main__':
    raise SystemExit(main())

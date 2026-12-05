"""TT startup diagnostics for the floating try3 conductor, without modifying the PEX."""
import argparse
from collections import Counter
import fcntl
import hashlib
import math
import os
from pathlib import Path
import re
import subprocess
import time

from campaign import BUILD, OUT as FUNCTIONAL, ROOT, HERE, pilot, identity, resource_check, save, sha
from archive import pack, verify

OUT = BUILD / 'sram8x8_try3_startup_tt'
VARIANTS = {'original':None, 'ref_1g':1e9, 'ref_10g':1e10}
NODE = 'pnode10232'
LIMIT = 480
STOP_NS = 3


def topology(binding):
    def find(p):
        parent.setdefault(p,p)
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    header, *cards, _ = binding.splitlines()
    parent = {}
    anchors = set(header.split()[2:]) | {'0'}
    for line in cards:
        card = line.split()
        if card[0].startswith('X'):
            anchors.update(card[1:5])
        else:
            a,b = card[1:3]
            ra,rb = find(a),find(b)
            if card[0].startswith('R'):
                parent[ra]=rb
    rooted = {find(a) for a in anchors}
    unattached = {node for node in parent if find(node) not in rooted}
    if unattached != {NODE}:
        raise ValueError(f'Componente flutuante divergente: {unattached}')
    caps = [line.split() for line in cards if line.startswith('C') and NODE in line.split()[1:3]]
    ff = [float(c[3][:-1]) if c[3].endswith('f') else float(c[3])*1e15 for c in caps]
    if len(caps)!=22 or sum(x>0 for x in ff)!=18 or not math.isclose(math.fsum(ff),46.68029,abs_tol=1e-8):
        raise ValueError('Capacitâncias do nó divergentes.')
    return dict(node=NODE,capacitors=[{'card':' '.join(c),'ff':v} for c,v in zip(caps,ff)],
                total_ff=math.fsum(ff),other_nodes=sorted({n for c in caps for n in c[1:3]}-{NODE}))


def prepare(path):
    phys=identity()
    f=pilot.load(FUNCTIONAL/'manifest.json')
    pilot.verify(FUNCTIONAL,f['files'])
    prior=pilot.load(FUNCTIONAL/'TT/receipt.json')
    pilot.verify(FUNCTIONAL/'TT',prior['files'])
    binding=(FUNCTIONAL/'loaded.spice').read_text()
    evidence=topology(binding)
    p=phys['probes']
    # Coupled endpoints, local supplies and representative wake-up controls.
    nodes=[NODE,*evidence['other_nodes'],
           *(p['control'][role]['driver']['binding_node']
             for role in ('READ_SELECT','READ_Q','PCLK','SCLK')),
           *(p['columns'][b][rail]['binding_node'] for b in (0,7) for rail in ('VDD','VSS'))]
    vec=list(dict.fromkeys(['v(vdd)','v(vss)','v(clk)','i(v_vdd)',
                            *(f'v(xdut.{n})' for n in nodes if n not in ('VDD','VSS'))]))
    template=(FUNCTIONAL/'TT.spice').read_text()
    sources=template.split('.save ',1)[0]
    controls=template[template.index('.control\n'):]
    if controls.count('tran 10p 170n 0 25p')!=1:
        raise ValueError('Comando transiente original divergente.')
    controls=controls.replace('tran 10p 170n 0 25p','tran 10p 3n 0 25p')
    controls=re.sub(r'(?m)^wrdata waveform\.dat .*$', 'wrdata waveform.dat '+' '.join(vec),controls)
    deck=sources+'.save '+' '.join(vec)+'\n'+controls
    path.mkdir(exist_ok=False,parents=True)
    for name,r in VARIANTS.items():
        d=path/name
        d.mkdir()
        suffix='' if r is None else f'R_STARTUP_REFERENCE {NODE} VSS {r:.0f}\n'
        revised=binding.replace('.ends sram_8x8_wrapper',suffix+'.ends sram_8x8_wrapper',1)
        assert revised.replace(suffix,'',1)==binding if suffix else revised==binding
        (d/'loaded.spice').write_text(revised)
        (d/'bench.spice').write_text(deck)
    (path/'sky130_models.json').write_bytes((FUNCTIONAL/'sky130_models.json').read_bytes())
    save(path/'topology.json',evidence)
    source_files={str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'campaign.py',
                   Path(pilot.__file__))}
    save(path/'manifest.json',dict(runner_sha256=sha(Path(pilot.__file__)),image=pilot.IMAGE,
         resource_defaults=pilot.DEFAULT_RESOURCES,input_binding_sha256=sha(FUNCTIONAL/'loaded.spice'),
         pex_sha256=f['pex_sha256'],original_tt_receipt_sha256=sha(FUNCTIONAL/'TT/receipt.json'),
         sources=source_files,timeout_s=LIMIT,settle_stop_ns=STOP_NS,vectors=vec,
         files={str(p.relative_to(path)):sha(p) for p in path.rglob('*') if p.is_file()}))


def check(path,limits):
    m=pilot.load(path/'manifest.json')
    pilot.verify(ROOT,m['sources'])
    if m['input_binding_sha256']!=identity()['binding_sha256']:
        raise ValueError('Identidade do binding original mudou.')
    pilot.preflight(path)
    resource_check(path,limits,sum(not (path/x/'launch.json').exists() for x in VARIANTS))


def observation(log):
    flags=Counter()
    points=[]
    for line in log.read_text(errors='replace').splitlines():
        m=re.search(r'Reference value\s*:\s*([.\deE+-]+)',line)
        if m:
            points.append(float(m[1])*1e9)
        for key,expr in [('singular','singular matrix'),('at_floating_node','singular matrix.*'+NODE),
                         ('gmin_failed','gmin stepping failed'),('source_failed','source stepping failed'),
                         ('timestep_error','timestep too small'),('error',r'^error:')]:
            if re.search(expr,line,re.I):
                flags[key]+=1
    return {'last_logged_ns':points[-1] if points else None,'progress_samples':len(points),
            'convergence_messages':dict(flags)}


def waveform(path,d):
    import numpy as np
    with (d/'waveform.dat').open() as stream:
        head=stream.readline().lower().split()
        data=np.loadtxt(stream,ndmin=2)
    m=pilot.load(path/'manifest.json')
    if (head!=['time',*m['vectors']] or data.shape[1]!=len(head)
            or len(data)<2 or not np.isfinite(data).all() or np.any(np.diff(data[:,0])<=0)):
        raise ValueError('Formato inesperado da onda startup.')
    return head,data


def one(path,name,limits):
    d=path/name
    signed=d/'receipt.json'
    if signed.exists():
        pilot.verify(d,pilot.load(signed)['files'])
        return
    if (d/'launch.json').exists():
        raise RuntimeError(f'Tentativa sem recibo em {d}; preserve e inspecione o log.')
    resource_check(path,limits,1)
    tag=hashlib.sha256(os.fsencode(path)).hexdigest()[:10]
    container=f'sram8-startup-{name.replace("_","-")}-{tag}'
    save(d/'launch.json',{'container':container,'wall_limit_s':LIMIT,'profile':limits,
                          'deck_sha256':sha(d/'bench.spice'),'binding_sha256':sha(d/'loaded.spice')})
    command=['timeout','--foreground','-k','10s',str(LIMIT),'docker','run','--pull=never','--rm',
             '--name',container,'--cpu-period','100000','--cpu-quota','100000',
             '--memory',f'{limits["memory_mib"]}m','--memory-swap',f'{limits["memory_mib"]+limits["swap_mib"]}m',
             '--ulimit',f'fsize={limits["output_mib"]*pilot.MIB}','--log-driver','local',
             '--log-opt','max-size=5m','--log-opt','max-file=2','--env','OMP_NUM_THREADS=1',
             *pilot.docker_args(path,f'/pilot/{name}'),'--entrypoint',pilot.NGSPICE,pilot.IMAGE,'-b','bench.spice']
    print(f'{name}: RUNNING, limite {LIMIT}s',flush=True)
    started=time.monotonic()
    with (d/'ngspice.log').open('x') as log:
        try:
            code,reason=pilot.monitor(command,log,path,d,container,limits)
        finally:
            # The outer timeout may stop the Docker client. Confirm that
            # the named container is gone before proceeding to another test.
            active=subprocess.check_output(['docker','ps','-q','--filter',f'name=^{container}$'],text=True).strip()
            if active:
                subprocess.run(['docker','stop','-t','3',container],check=True,timeout=20)
    elapsed=time.monotonic()-started
    r=observation(d/'ngspice.log')
    last=r['last_logged_ns']
    status='TIMEOUT' if code in (124,137) and elapsed>=LIMIT else 'FAILED_SIMULATION'
    if code==0 and (d/'waveform.dat').is_file():
        try:
            headers,data=waveform(path,d)
            last=float(data[-1,0])*1e9
            status='COMPLETED' if last>=STOP_NS-1e-5 else 'INCOMPLETE_WAVEFORM'
        except ValueError as exc:
            r['waveform_error']=str(exc)
    r.update(variant=name,status=status,returncode=code,resource_stop=reason,wall_s=elapsed,last_ns=last,
             progress_ns_per_minute=None if last is None else last*60/elapsed)
    if status=='COMPLETED' and VARIANTS[name]:
        ni=headers.index(f'v(xdut.{NODE})'); vs=headers.index('v(vss)')
        r['reference_peak_a']=float(abs(data[:,ni]-data[:,vs]).max()/VARIANTS[name])
    save(d/'result.json',r)
    save(signed,dict(r,files={p.name:sha(p) for p in d.iterdir() if p.is_file() and p!=signed}))
    print(f'{name}: {status} | {last} ns | {elapsed:.1f}s',flush=True)


def collect(path):
    import numpy as np
    records={n:pilot.load(path/n/'receipt.json') for n in VARIANTS if (path/n/'receipt.json').is_file()}
    complete=[n for n,d in records.items() if d['status']=='COMPLETED']
    deltas={}
    for i,a in enumerate(complete):
        for b in complete[i+1:]:
            keys,x=waveform(path,path/a)
            _,y=waveform(path,path/b)
            start,end=max(x[0,0],y[0,0]),min(x[-1,0],y[-1,0])
            grid=np.unique(np.r_[x[(x[:,0]>=start)&(x[:,0]<=end),0],y[(y[:,0]>=start)&(y[:,0]<=end),0]])
            deltas[f'{a}__{b}']={'common_ns':[float(start*1e9),float(end*1e9)],
                'max_abs_difference':{key:float(np.max(np.abs(np.interp(grid,x[:,0],x[:,j])
                            - np.interp(grid,y[:,0],y[:,j])))) for j,key in enumerate(keys[1:],1)}}
    save(path/'comparison.json',{'attempts':records,'waveform_deltas_v_or_a':deltas,
         'scope':'startup only; floating-node reference is diagnostic; no promotion to accepted PEX'})


def package(path,z):
    collect(path)
    if z.exists():
        verify(z)
        return
    items=[path,Path(__file__),HERE/'campaign.py',HERE/'README_startup.md',Path(pilot.__file__),
           HERE.parent/'generate.py',HERE.parent/'review_read_q.py',HERE.parent/'decoder.py',
           ROOT/'tools/phase3_transfer/archive.py',FUNCTIONAL/'TT/receipt.json',FUNCTIONAL/'TT/ngspice.log']
    pack(ROOT,z,[str(p.relative_to(ROOT)) for p in items])
    print(f'ZIP verificado: {z}',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','check','run','status','zip'))
    p.add_argument('--path',type=Path,default=OUT)
    p.add_argument('--resources',type=Path)
    p.add_argument('--zip',type=Path,default=Path.home()/'Downloads/sram8x8_try3_startup_tt.zip')
    a=p.parse_args()
    path=a.path.resolve()
    limits=pilot.policy(a.resources)
    if a.action=='prepare':
        prepare(path)
    elif a.action=='check':
        check(path,limits)
    elif a.action=='status':
        for n in VARIANTS:
            d=path/n
            if (d/'receipt.json').exists():
                r=pilot.load(d/'receipt.json')
                print(f'{n}: {r["status"]} | {r["last_ns"]} ns | {r["wall_s"]:.0f}s')
            elif (d/'ngspice.log').exists():
                r=observation(d/'ngspice.log')
                print(f'{n}: sem recibo | {r["last_logged_ns"]} / {STOP_NS} ns')
            else:
                print(f'{n}: aguardando')
    else:
        with (BUILD/'.eco_simulator.lock').open('a') as eda,(path/'.run.lock').open('a') as local:
            for lock in (eda,local):
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if a.action=='run':
                check(path,limits)
                try:
                    for name in VARIANTS:
                        one(path,name,limits)
                finally:
                    if any((path/n/'launch.json').exists() for n in VARIANTS):
                        package(path,a.zip)
            else:
                package(path,a.zip)


if __name__=='__main__':
    main()

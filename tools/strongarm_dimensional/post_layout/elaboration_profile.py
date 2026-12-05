"""Profile one TT parse/elaboration with GDB samples. The deck contains no analysis command."""
import argparse
from collections import Counter
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import threading
import time

from startup_trace import (OUT as TRACE, HERE, BUILD, ROOT, pilot, resource_check,
                           save, sha, stage, proc_snapshot)
from archive import pack, verify

OUT = BUILD/'sram8x8_try3_elaboration_profile_tt'
BASELINE = BUILD/'strongarm_nominal_access_power_20261203/TT'
MAX_SECONDS = 480
INTERVAL = 10


def structure(file):
    records = file.read_text().splitlines()
    mos = [line.split() for line in records if re.match(r'^X\S+\s',line)]
    params=[token.split('=',1)[1] for x in mos for token in x[6:] if '=' in token]
    numeric=lambda token:bool(re.fullmatch(r'[+\-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+\-]?\d+)?',token))
    return {'sha256':sha(file),'bytes':file.stat().st_size,
            'passives':{k:sum(bool(re.match(r'^'+k+r'\S+\s',l)) for l in records) for k in ('R','C')},
            'mos_instances':len(mos),'mos_models':dict(Counter(x[5] for x in mos)),
            'instance_parameter_literals':len(params),'non_plain_numeric_literals':sum(not numeric(p) for p in params),
            'subcircuits': [l for l in records if l.startswith('.subckt ')]}


def prepare():
    historic=pilot.load(TRACE/'manifest.json')
    pilot.verify(TRACE,historic['files'])
    pilot.verify(TRACE,pilot.load(TRACE/'receipt.json')['files'])
    baseline=pilot.load(BASELINE/'receipt.json')
    pilot.verify(BASELINE,{'binding.spice':baseline['files']['binding.spice']})
    if baseline['simulator_status']!='COMPLETED':
        raise ValueError('Baseline sem simulação concluída.')
    source=(TRACE/'bench.spice').read_text()
    deck=source.split('.control\n',1)[0]+'.control\necho TRACE_DECK_LOADED\nquit\n.endc\n.end\n'
    if re.search(r'(?im)^\s*\.?(?:tran|op|dc|ac|run)\b',deck):
        raise ValueError('Deck de perfil deve encerrar antes de qualquer análise.')
    OUT.mkdir()
    (OUT/'bench.spice').write_text(deck)
    for name in ('loaded.spice','sky130_models.json'):
        shutil.copyfile(TRACE/name,OUT/name)
    (OUT/'entry.py').write_text(f"""import ctypes
import os
import sys

# Yama scope 1 allows the same-UID host debugger on this opted-in process.
libc = ctypes.CDLL(None, use_errno=True)
if libc.prctl(0x59616d61, ctypes.c_ulong(-1), 0, 0, 0) != 0:
    raise OSError(ctypes.get_errno(), "PR_SET_PTRACER")
print("TRACE_PROCESS_ENTRY", flush=True)
os.execv("/usr/bin/stdbuf", ["stdbuf", "-o0", "-e0", {pilot.NGSPICE!r}, "-b", "bench.spice"])
""")
    old=pilot.load(TRACE/'result.json')
    save(OUT/'offline.json',{'baseline':structure(BASELINE/'binding.spice'),
         'try3_1g':structure(OUT/'loaded.spice'),
         'baseline_receipt_sha256':sha(BASELINE/'receipt.json'),
         'prior_trace_receipt_sha256':sha(TRACE/'receipt.json'),
         'prior_trace_result':old,
         'scope':'elaboration only; no OP or transient; names of hot internal routines require matching symbols'})
    save(OUT/'manifest.json',{'image':pilot.IMAGE,'runner_sha256':sha(Path(pilot.__file__)),
         'resource_defaults':pilot.DEFAULT_RESOURCES,'pex_sha256':historic['pex_sha256'],
         'source_trace_manifest_sha256':sha(TRACE/'manifest.json'),
         'files':{p.name:sha(p) for p in OUT.iterdir() if p.is_file()},
         'scripts':{str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'startup_trace.py',
                   HERE/'startup_diagnostic.py',HERE/'campaign.py',Path(pilot.__file__))}})


def check():
    m=pilot.load(OUT/'manifest.json')
    pilot.verify(ROOT,m['scripts'])
    if m['source_trace_manifest_sha256']!=sha(TRACE/'manifest.json'):
        raise ValueError('A identidade do piloto anterior mudou.')
    pilot.preflight(OUT)
    if not shutil.which('gdb'):
        raise RuntimeError('GDB do host não encontrado.')
    resource_check(OUT,pilot.policy(None),int(not (OUT/'launch.json').exists()))


def normalized(raw,maps):
    ranges=[]
    for l in maps.splitlines():
        row=l.split(maxsplit=5)
        if len(row)==6 and 'x' in row[1]:
            begin,end=(int(v,16) for v in row[0].split('-'))
            ranges.append((begin,end,int(row[2],16),row[5]))
    frames=[]
    for depth,addr,name in re.findall(r'(?m)^#(\d+)\s+(0x[0-9a-f]+)\s+in\s+([^\n]+)',raw):
        ip=int(addr,16)
        for start,end,offset,module in ranges:
            if start<=ip<end:
                frames.append({'depth':int(depth),'elf_file_offset':hex(ip-start+offset),
                               'module':module,'display':name})
                break
    return frames


def profile(out,container,stop,start):
    previous={}
    folder=out/'stacks'
    folder.mkdir()
    with (out/'telemetry.jsonl').open('x',buffering=1) as log:
        index=0
        while not stop.is_set():
            proc=proc_snapshot(container,previous)
            row={'elapsed_s':time.monotonic()-start,'host':pilot.available(out),'process':proc,
                 **stage(out/'ngspice.log')}
            pid=proc.get('pid')
            if pid:
                target=Path('/proc')/str(pid)
                try:
                    if target.joinpath('exe').resolve().name=='ngspice':
                        if not (out/'binary.json').exists():
                            save(out/'binary.json',{'sha256':sha(target/'exe'),
                                  'exe':os.readlink(target/'exe'),'build_id':'ef83b98bad199aaf7edafa06966297c6c3acd994',
                                  'observed_path':pilot.NGSPICE})
                        maps=(target/'maps').read_text()
                        cmd=['gdb','-nx','-nh','-batch','-iex','set auto-load off',
                             '-ex',f'set sysroot {target}/root','-ex',f'attach {pid}',
                             '-ex','bt 24','-ex','x/12i $pc','-ex','detach']
                        result=subprocess.run(cmd,capture_output=True,text=True,errors='replace',
                                  timeout=8,env=os.environ | {'DEBUGINFOD_URLS':''})
                        key=f'{index:03d}'
                        (folder/f'{key}.txt').write_text(result.stdout+result.stderr)
                        (folder/f'{key}.maps').write_text(maps)
                        row.update(stack=key,gdb_status=result.returncode,frames=normalized(result.stdout,maps))
                        index+=1
                except (OSError,subprocess.TimeoutExpired) as e:
                    row['sample_error']=str(e)
            log.write(json.dumps(row)+'\n')
            stop.wait(INTERVAL if pid else 1)


def execute():
    path=OUT
    if (path/'receipt.json').is_file():
        pilot.verify(path,pilot.load(path/'receipt.json')['files'])
        return
    if (path/'launch.json').exists():
        raise RuntimeError('Tentativa anterior sem recibo; mantenha o diretório.')
    limits=pilot.policy(None)
    container='sram8-elab-'+hashlib.sha256(os.fsencode(path)).hexdigest()[:10]
    save(path/'launch.json',dict(container=container,timeout_s=MAX_SECONDS,profile=limits,
                                manifest_sha256=sha(path/'manifest.json')))
    args=['timeout','--foreground','-k','10s',str(MAX_SECONDS),'docker','run','--pull=never','--rm',
          '--tty','--name',container,'--cpus','1','--env','OMP_NUM_THREADS=1',
          '--memory',f'{limits["memory_mib"]}m','--memory-swap',f'{limits["memory_mib"]+limits["swap_mib"]}m',
          '--ulimit',f'fsize={limits["output_mib"]*pilot.MIB}',*pilot.docker_args(path),
          '--entrypoint','python3',pilot.IMAGE,'-B','entry.py']
    started=time.monotonic()
    stop=threading.Event()
    sampler=threading.Thread(target=profile,args=(path,container,stop,started))
    with (path/'ngspice.log').open('x') as log:
        sampler.start()
        try:
            code,guard=pilot.monitor(args,log,path,path,container,limits)
        finally:
            stop.set()
            sampler.join()
            active=subprocess.check_output(['docker','ps','-q','--filter',f'name=^{container}$'],text=True).strip()
            if active:
                subprocess.run(['docker','stop','-t','3',container],check=True,timeout=20)
    elapsed=time.monotonic()-started
    state=stage(path/'ngspice.log')
    rows=[json.loads(l) for l in (path/'telemetry.jsonl').read_text().splitlines()]
    leaves=Counter()
    for row in rows:
        for f in row.get('frames',[]):
            if f['module'].endswith('/ngspice'):
                leaves[f['elf_file_offset']]+=1
                break
    result={'status':'ELABORATED' if code==0 and state['markers']['deck_loaded'] else
                     'TIMEOUT' if code in (124,137) and elapsed>=MAX_SECONDS else 'FAILED',
            'wall_s':elapsed,'returncode':code,'resource_stop':guard,'diagnosis_stage':state,
            'sample_count':sum('stack' in r for r in rows),'hot_ngspice_file_offsets':leaves.most_common(20)}
    save(path/'result.json',result)
    save(path/'receipt.json',dict(result,files={str(p.relative_to(path)):sha(p) for p in path.rglob('*')
         if p.is_file() and p.name not in ('receipt.json','campaign.log','.run.lock')}))
    print(json.dumps(result,indent=2),flush=True)


def package():
    z=Path.home()/'Downloads/sram8x8_try3_elaboration_profile_tt.zip'
    if z.exists():
        verify(z)
        return
    sources=pilot.load(OUT/'manifest.json')['scripts']
    members=[str(OUT.relative_to(ROOT)),*sources,
             str((HERE/'README_elaboration.md').relative_to(ROOT))]
    pack(ROOT,z,members)
    print(f'ZIP verificado: {z}',flush=True)


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('action',choices=('prepare','check','status','run'))
    command=a.parse_args().action
    if command=='prepare':
        prepare()
    elif command=='check':
        check()
    elif command=='status':
        rows=OUT/'telemetry.jsonl'
        lines=rows.read_text().splitlines() if rows.is_file() else []
        print(json.dumps(json.loads(lines[-1]) if lines else stage(OUT/'ngspice.log'),indent=2))
    else:
        with (BUILD/'.eco_simulator.lock').open('a') as eda,(OUT/'.run.lock').open('a') as local:
            for handle in (eda,local):
                fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
            check()
            try:
                execute()
            finally:
                if (OUT/'launch.json').exists():
                    package()


if __name__=='__main__':
    main()

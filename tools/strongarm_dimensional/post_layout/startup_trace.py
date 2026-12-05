"""One instrumented TT startup transient; preserves prior attempts and receipts."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import time

from startup_diagnostic import (BUILD, HERE, ROOT, OUT as PRIOR, FUNCTIONAL, LIMIT, NODE,
                                STOP_NS, observation, pilot, resource_check, save, sha, waveform)
from archive import pack, verify

OUT = BUILD/'sram8x8_try3_startup_1g_trace'
VARIANT = 'ref_1g'


def prepare(path):
    old = pilot.load(PRIOR/'manifest.json')
    pilot.verify(PRIOR,old['files'])
    d = PRIOR/VARIANT
    bound = (d/'loaded.spice').read_text()
    reference = f'R_STARTUP_REFERENCE {NODE} VSS 1000000000\n'
    if bound.count(reference)!=1 or sha(FUNCTIONAL/'loaded.spice')!=old['input_binding_sha256']:
        raise ValueError('Identidade da variante 1 GΩ divergente.')
    if hashlib.sha256(bound.replace(reference,'',1).encode()).hexdigest()!=old['input_binding_sha256']:
        raise ValueError('A variante contém outras alterações de circuito.')
    deck = (d/'bench.spice').read_text().replace('.control\n','.control\necho TRACE_DECK_LOADED\n',1)
    tran = 'tran 10p 3n 0 25p'
    if deck.count(tran)!=1:
        raise ValueError('Transiente de referência inesperado.')
    deck = deck.replace(tran,'echo TRACE_TRAN_AND_OP_REQUESTED\n'+tran+'\necho TRACE_TRAN_RETURNED')
    path.mkdir(parents=True)
    (path/'bench.spice').write_text(deck)
    (path/'loaded.spice').write_text(bound)
    (path/'sky130_models.json').write_bytes((PRIOR/'sky130_models.json').read_bytes())
    (path/'entry.sh').write_text(
        '#!/bin/sh\nset -eu\nprintf "TRACE_PROCESS_ENTRY pid=%s\\n" "$$"\n'
        'exec /usr/bin/stdbuf -o0 -e0 ' + pilot.NGSPICE + ' -b bench.spice\n')
    save(path/'manifest.json',dict(runner_sha256=sha(Path(pilot.__file__)),image=pilot.IMAGE,
        resource_defaults=pilot.DEFAULT_RESOURCES,pex_sha256=old['pex_sha256'],
        timeout_s=LIMIT,vectors=old['vectors'],prior_manifest_sha256=sha(PRIOR/'manifest.json'),
        sources={str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'startup_diagnostic.py',
                 HERE/'campaign.py',Path(pilot.__file__))},
        files={p.name:sha(p) for p in path.iterdir()}))


def check(path,limits):
    m=pilot.load(path/'manifest.json')
    pilot.verify(ROOT,m['sources'])
    if m['prior_manifest_sha256']!=sha(PRIOR/'manifest.json'):
        raise ValueError('Manifesto original mudou.')
    pilot.preflight(path)
    subprocess.run(['docker','run','--rm','--pull=never','--network','none','--entrypoint','/bin/sh',
                    pilot.IMAGE,'-c','test -x /usr/bin/stdbuf && test -x "$1"','check',pilot.NGSPICE],check=True)
    resource_check(path,limits,int(not (path/'launch.json').exists()))


def stage(log):
    if not log.is_file():
        return {}
    raw=log.read_text(errors='replace')
    r=observation(log)
    stages = {
        'process_entry': 'TRACE_PROCESS_ENTRY' in raw,
        'deck_loaded': 'TRACE_DECK_LOADED' in raw,
        'tran_requested': 'TRACE_TRAN_AND_OP_REQUESTED' in raw,
        'native_op_started': bool(re.search(r'Transient op started|Starting (?:dynamic |true )?gmin stepping|Starting source stepping',raw,re.I)),
        'native_op_complete': 'Transient op finished successfully' in raw or 'Initial Transient Solution' in raw,
        'tran_returned': 'TRACE_TRAN_RETURNED' in raw,
        'export_returned': 'PILOT_TRANSIENT_RETURNED' in raw,
    }
    return {'markers':stages,**r,'log_bytes':log.stat().st_size}


def proc_snapshot(container,previous):
    args=['docker','inspect','--format','{{.State.Pid}}',container]
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=3)
        pid=int(p.stdout.strip()) if p.returncode==0 else 0
        if not pid:
            return {}
        proc=Path('/proc')/str(pid)
        stat=(proc/'stat').read_text().rsplit(')',1)[1].split()
        status=(proc/'status').read_text()
        fields={key.lower()+'_kib':int(value) for key,value in
                re.findall(r'(?m)^(VmRSS|VmHWM|VmSwap):\s+(\d+) kB',status)}
        ticks=int(stat[11])+int(stat[12])
        now=time.monotonic()
        cpu=None
        if previous.get('pid')==pid:
            cpu=100*(ticks-previous['ticks'])/os.sysconf('SC_CLK_TCK')/(now-previous['at'])
        previous.update(pid=pid,ticks=ticks,at=now)
        result={'pid':pid,'state':stat[0],'cpu_percent':cpu,
                'cpu_seconds':ticks/os.sysconf('SC_CLK_TCK'),**fields}
        try:
            result['io_bytes']={k:int(v) for k,v in re.findall(
                r'(?m)^([rw]char|read_bytes|write_bytes): (\d+)',(proc/'io').read_text())}
        except OSError:
            pass
        return result
    except (OSError,ValueError,subprocess.TimeoutExpired):
        return {}


def telemetry(path,container,done,started):
    prior={}
    log=path/'ngspice.log'
    with (path/'telemetry.jsonl').open('x',buffering=1) as out:
        while True:
            observed={'elapsed_s':time.monotonic()-started,**pilot.available(path),
                      'process':proc_snapshot(container,prior),**stage(log)}
            out.write(json.dumps(observed)+'\n')
            if done.wait(5):
                break


def execute(path,limits):
    receipt=path/'receipt.json'
    if receipt.exists():
        pilot.verify(path,pilot.load(receipt)['files'])
        return
    if (path/'launch.json').exists():
        raise RuntimeError('Tentativa já iniciada; consulte status e preserve seus arquivos.')
    container='sram8-startup-trace-'+hashlib.sha256(os.fsencode(path)).hexdigest()[:10]
    save(path/'launch.json',dict(container=container,timeout_s=LIMIT,profile=limits,
                                manifest_sha256=sha(path/'manifest.json')))
    args=['timeout','--foreground','-k','10s',str(LIMIT),'docker','run','--pull=never','--rm',
          '--tty','--name',container,'--cpus','1','--env','OMP_NUM_THREADS=1',
          '--memory',f'{limits["memory_mib"]}m','--memory-swap',f'{limits["memory_mib"]+limits["swap_mib"]}m',
          '--ulimit',f'fsize={limits["output_mib"]*pilot.MIB}','--log-driver','local',
          '--log-opt','max-size=5m','--log-opt','max-file=2',*pilot.docker_args(path),
          '--entrypoint','/bin/sh',pilot.IMAGE,'entry.sh']
    begin=time.monotonic()
    done=threading.Event()
    sampler=threading.Thread(target=telemetry,args=(path,container,done,begin))
    with (path/'ngspice.log').open('x') as log:
        sampler.start()
        try:
            code,guard=pilot.monitor(args,log,path,path,container,limits)
        finally:
            done.set()
            sampler.join()
            active=subprocess.check_output(['docker','ps','-q','--filter',f'name=^{container}$'],text=True).strip()
            if active:
                subprocess.run(['docker','stop','-t','3',container],check=True,timeout=20)
    elapsed=time.monotonic()-begin
    report=stage(path/'ngspice.log')
    outcome='TIMEOUT' if code in (124,137) and elapsed>=LIMIT else 'FAILED_SIMULATION'
    last=report.get('last_logged_ns')
    if code==0 and (path/'waveform.dat').is_file():
        try:
            keys,data=waveform(path,path)
            last=float(data[-1,0])*1e9
            outcome='COMPLETED' if last>=STOP_NS-1e-5 else 'INCOMPLETE_WAVEFORM'
            report['reference_peak_a']=float(abs(data[:,keys.index(f'v(xdut.{NODE})')]
                                                  -data[:,keys.index('v(vss)')]).max()/1e9)
        except ValueError as error:
            report['waveform_error']=str(error)
    samples=[json.loads(l) for l in (path/'telemetry.jsonl').read_text().splitlines()]
    first={}
    for sample in samples:
        for key,value in sample.get('markers',{}).items():
            if value:
                first.setdefault(key,sample['elapsed_s'])
    report.update(status=outcome,returncode=code,resource_stop=guard,wall_s=elapsed,last_ns=last,
                  first_seen_wall_s=first,progress_ns_per_minute=None if last is None else last*60/elapsed)
    save(path/'result.json',report)
    save(receipt,dict(report,files={p.name:sha(p) for p in path.iterdir()
                                   if p.is_file() and p.name not in ('receipt.json','campaign.log')}))
    print(f'{outcome} | {last} ns | {elapsed:.1f} s',flush=True)


def package(path,z):
    if z.exists():
        verify(z)
        return
    items=(path,Path(__file__),HERE/'startup_diagnostic.py',HERE/'campaign.py',Path(pilot.__file__),
           HERE.parent/'review_read_q.py',HERE.parent/'generate.py',HERE.parent/'decoder.py',
           HERE/'README_startup_trace.md',ROOT/'tools/phase3_transfer/archive.py')
    pack(ROOT,z,[str(p.relative_to(ROOT)) for p in items])
    print(f'ZIP verificado: {z}',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','check','run','status'))
    a=parser.parse_args()
    if a.action=='prepare':
        prepare(OUT)
    elif a.action=='status':
        if (OUT/'result.json').is_file():
            result=pilot.load(OUT/'result.json')
        else:
            result=stage(OUT/'ngspice.log')
        print(json.dumps(result,indent=2))
        events=OUT/'telemetry.jsonl'
        if events.is_file() and events.stat().st_size:
            lines=events.read_text().splitlines()
            try:
                print(json.dumps(json.loads(lines[-1]),indent=2))
            except json.JSONDecodeError:
                pass
    elif a.action=='check':
        check(OUT,pilot.policy(None))
    else:
        with (BUILD/'.eco_simulator.lock').open('a') as eda, (OUT/'.run.lock').open('a') as lock:
            for handle in (eda,lock):
                fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
            limits=pilot.policy(None)
            check(OUT,limits)
            try:
                execute(OUT,limits)
            finally:
                if (OUT/'launch.json').exists():
                    package(OUT,Path.home()/'Downloads/sram8x8_try3_startup_1g_trace.zip')


if __name__=='__main__':
    main()

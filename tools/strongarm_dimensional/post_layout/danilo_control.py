"""One original Danilo TT fixture, on the local try3 comparison runtime."""
import argparse
from collections import Counter
import fcntl
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import threading
import time

from startup_trace import BUILD, HERE, ROOT, pilot, resource_check, save, sha, stage, telemetry
from alternate_ngspice import OUT as TRY3, EXPECTED
from archive import pack, verify

OUT = BUILD/'sram8x8_danilo_tt_control'
REV = '83d19301d5aa05a3c44139ec7310c03dfa75968b'
SOURCE = 'build/phase6_public_capture_eco_20261203/8x8/TT_control_probe_r7'
LIMIT = 1200


def git_file(name):
    return subprocess.check_output(['git','show',f'{REV}:{SOURCE}/{name}'],cwd=ROOT)


def structure(path):
    parent = {}
    def find(node):
        parent.setdefault(node,node)
        while parent[node]!=node:
            parent[node]=parent[parent[node]]
            node=parent[node]
        return node

    models = Counter()
    parameters = Counter()
    parameter_values = {}
    groups = []
    ports = []
    resistances = []
    terminals = []
    capacitors = []
    for line in path.read_text().splitlines():
        words=line.split()
        if not words or line.startswith('*'):
            continue
        if words[0]=='.subckt':
            ports=words[2:]
        if words[0][0] not in 'XRC' or line.startswith('.'):
            continue
        role=words[0][0]
        if not groups or groups[-1][0]!=role:
            groups.append([role,0])
        groups[-1][1]+=1
        if role=='X':
            terminals.extend(words[1:5])
            models[words[5]]+=1
            for parameter in words[6:]:
                if '=' in parameter:
                    key,value=parameter.lower().split('=',1)
                    parameters[key]+=1
                    parameter_values.setdefault(key,[]).append(float(value))
        else:
            a,b=words[1:3]
            first,second=find(a),find(b)
            if role=='R':
                parent[first]=second
                resistances.append(float(words[3]))
            else:
                capacitors.append((a,b,words[3]))
    anchors={find(n) for n in terminals+ports+['0']}
    count=Counter(find(n) for n in parent)
    floating={n:s for n,s in count.items() if n not in anchors}
    floating_caps={}
    for node in floating:
        values=sorted(float(value.removesuffix('f')) for a,b,value in capacitors
                      if node in (find(a),find(b)))
        floating_caps[node]={'count':len(values),'nonzero':sum(v!=0 for v in values),
                             'total_ff':math.fsum(values),'values_ff':values}
    return {'bytes':path.stat().st_size,'sha256':sha(path),'pin_order':ports,
            'mos_models':dict(models),'parameter_counts':dict(parameters),
            'numeric_param_min_max':{k:[min(v),max(v)] for k,v in parameter_values.items()},
            'ordered_card_blocks':groups,'node_count':len(parent)-('0' in parent),
            'internal_label_patterns':dict(Counter(re.sub(r'\d+$','<n>',n) for n in parent
                 if re.search(r'\d$',n) and n not in ports)),
            'cap_count':len(capacitors),'exact_zero_caps':sum(v=='0' for _,_,v in capacitors),
            'resistor_count':len(resistances),'resistor_ohm_min_max':[min(resistances),max(resistances)],
            'resistors_le_1_ohm':sum(r<=1 for r in resistances),
            'substrate_terminals':{rail:sum(find(t)==find(rail) for t in terminals) for rail in ('VDD','VSS')},
            'rails_joined':find('VDD')==find('VSS'),'unanchored_dc_components':floating,
            'unanchored_dc_capacitances':floating_caps}


def prepare():
    OUT.mkdir()
    history=OUT/'reference'
    history.mkdir()
    info=json.loads(git_file('manifest.json'))
    rname='receipt.json'
    (history/rname).write_bytes(git_file(rname))
    (history/'manifest.json').write_bytes(git_file('manifest.json'))
    for n,digest in info['inputs'].items():
        dest=history/n
        dest.write_bytes(git_file(n))
        if sha(dest)!=digest:
            raise ValueError(f'Danilo: hash divergente em {n}.')
    receipt=pilot.load(history/rname)
    pilot.verify(TRY3,pilot.load(TRY3/'manifest.json')['files'])
    pilot.verify(TRY3,pilot.load(TRY3/'receipt.json')['files'])
    if (receipt['manifest_sha256']!=sha(history/'manifest.json') or receipt['simulator_sha256']!=EXPECTED
            or sha(TRY3/'ngspice')!=EXPECTED or pilot.load(history/'model_hashes.json')!=pilot.load(TRY3/'sky130_models.json')):
        raise ValueError('Identidade histórica divergente.')
    shutil.copy(TRY3/'ngspice',OUT/'ngspice')
    shutil.copyfile(history/'core.spice',OUT/'core.spice')
    shutil.copyfile(history/'model_hashes.json',OUT/'sky130_models.json')
    source=(history/'bench.spice').read_bytes()
    deck=(source.replace(b'.control\n',b'.control\necho TRACE_DECK_LOADED\n',1)
          .replace(b'tran 10p 90n 0 25p\n',b'echo TRACE_TRAN_AND_OP_REQUESTED\ntran 10p 90n 0 25p\n'
                   b'echo TRACE_TRAN_INITIAL_RETURNED\n',1)
          .replace(b'\nresume\nwrdata waveform.dat',b'\nresume\necho TRACE_TRAN_RETURNED\nwrdata waveform.dat',1)
          .replace(b'\nquit\n',b'\necho PILOT_TRANSIENT_RETURNED\nquit\n',1))
    if deck==source or re.sub(rb'(?m)^echo (?:TRACE_\w+|PILOT_TRANSIENT_RETURNED)\n',b'',deck)!=source:
        raise ValueError('Modificação além dos marcadores.')
    (OUT/'bench.spice').write_bytes(deck)
    shutil.copyfile(TRY3/'entry.sh',OUT/'entry.sh')
    limits=pilot.load(TRY3/'launch.json')['profile']
    save(OUT/'offline.json',{'danilo':structure(OUT/'core.spice'),
         'try3_1g':structure(TRY3/'loaded.spice'),'try3_official':structure(BUILD/'sram8x8_pex_try3/binding.spice'),
         'context':'Distinct fixtures, both original conditions maintained; direct comparison before first PWL changes only.',
         'prior_try3_result':pilot.load(TRY3/'result.json')})
    save(OUT/'manifest.json',dict(runner_sha256=sha(Path(pilot.__file__)),image=pilot.IMAGE,
         resource_defaults=pilot.DEFAULT_RESOURCES,actual_resources=limits,simulator_sha256=EXPECTED,
         timeout_s=LIMIT,git_commit=REV,prior_try3_manifest_sha256=sha(TRY3/'manifest.json'),
         files={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file()},
         scripts={str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'startup_trace.py',
                HERE/'startup_diagnostic.py',HERE/'campaign.py',HERE/'alternate_ngspice.py',Path(pilot.__file__))}))


def preflight():
    m=pilot.load(OUT/'manifest.json')
    pilot.verify(ROOT,m['scripts'])
    pilot.preflight(OUT)
    if sha(OUT/'ngspice')!=EXPECTED:
        raise ValueError('SHA-256 divergente do simulador.')
    subprocess.run(['docker','run','--rm','--pull=never',*pilot.docker_args(OUT),
         '--entrypoint','/lib64/ld-linux-x86-64.so.2',pilot.IMAGE,'--list','/pilot/ngspice'],
         check=True,stdout=subprocess.DEVNULL)
    limits=m['actual_resources']
    resource_check(OUT,limits,int(not (OUT/'launch.json').exists()))
    return limits


def run(limits):
    p=OUT
    if (p/'receipt.json').exists():
        pilot.verify(p,pilot.load(p/'receipt.json')['files'])
        return
    if (p/'launch.json').exists():
        raise RuntimeError('Tentativa iniciada anteriormente. Sem repetição automática.')
    container='sram8-danilo-tt-control'
    save(p/'launch.json',dict(container=container,wall_limit_s=LIMIT,profile=limits,
                               manifest_sha256=sha(p/'manifest.json')))
    command=['timeout','--foreground','-k','10s',str(LIMIT),'docker','run','--pull=never','--rm',
         '--tty','--name',container,'--cpus','1','--env','OMP_NUM_THREADS=1',
         '--memory',f'{limits["memory_mib"]}m','--memory-swap',f'{limits["memory_mib"]+limits["swap_mib"]}m',
         '--ulimit',f'fsize={limits["output_mib"]*pilot.MIB}','--log-driver','local','--log-opt','max-size=5m',
         '--log-opt','max-file=2',*pilot.docker_args(p),'--entrypoint','/bin/sh',pilot.IMAGE,'entry.sh']
    begun=time.monotonic()
    done=threading.Event()
    monitor_error=None
    code,guard=None,None
    sampling=threading.Thread(target=telemetry,args=(p,container,done,begun))
    with (p/'ngspice.log').open('x') as log:
        sampling.start()
        try:
            code,guard=pilot.monitor(command,log,p,p,container,limits)
        except (OSError, RuntimeError) as exc:
            monitor_error=str(exc)
        finally:
            done.set()
            sampling.join()
            active=subprocess.check_output(['docker','ps','-q','--filter',f'name=^{container}$'],text=True).strip()
            if active:
                subprocess.run(['docker','stop','-t','3',container],timeout=20,check=True)
    wall=time.monotonic()-begun
    markers=stage(p/'ngspice.log')
    first={}
    for row in (p/'telemetry.jsonl').read_text().splitlines():
        data=json.loads(row)
        for key,value in data.get('markers',{}).items():
            if value:
                first.setdefault(key,data['elapsed_s'])
    durations={}
    for name,start,end in (('elaboration','process_entry','deck_loaded'),
                           ('tran_request_to_op_complete','tran_requested','native_op_complete'),
                           ('op_complete_to_tran_return','native_op_complete','tran_returned')):
        if start in first and end in first:
            durations[name]=first[end]-first[start]
    waves={}
    for file in sorted(p.glob('*.dat')):
        with file.open() as f:
            header=f.readline().split()
            last=None
            rows=0
            for line in f:
                if line.split():
                    last=float(line.split(maxsplit=1)[0])*1e9
                    rows+=1
        waves[file.name]={'last_ns':last,'samples':rows,'columns':len(header)}
    final=waves.get('waveform.dat',{}).get('last_ns')
    complete=(code==0 and final is not None and final>=89.999 and markers['markers']['tran_returned']
              and markers['markers']['export_returned'] and not markers['convergence_messages'].get('error'))
    result=dict(markers,status='CONTROL_COMPLETED' if complete else 'TIMEOUT'
                if code==124 or (code==137 and wall>=LIMIT) else 'INCOMPLETE',
                wall_s=wall,first_seen_wall_s=first,sampled_stage_durations_s=durations,
                returncode=code,resource_stop=guard,monitor_error=monitor_error,outputs=waves)
    save(p/'result.json',result)
    save(p/'receipt.json',dict(result,files={str(f.relative_to(p)):sha(f) for f in p.rglob('*')
         if f.is_file() and f.name not in ('campaign.log','.run.lock','receipt.json')}))
    print(json.dumps(result,indent=2),flush=True)


def package(prep=False):
    z=Path.home()/'Downloads'/('sram8x8_danilo_tt_controle_preparo.zip' if prep else 'sram8x8_danilo_tt_controle.zip')
    if z.exists():
        verify(z)
        return
    m=pilot.load(OUT/'manifest.json')
    pack(ROOT,z,[str(p.relative_to(ROOT)) for p in (OUT, HERE/'README_danilo_control.md',
         HERE.parent/'generate.py',HERE.parent/'decoder.py',HERE.parent/'review_read_q.py',
         ROOT/'tools/phase3_transfer/archive.py',TRY3/'receipt.json',TRY3/'loaded.spice',
         TRY3/'manifest.json',TRY3/'result.json',TRY3/'launch.json',
         BUILD/'sram8x8_pex_try3/binding.spice')]+list(m['scripts']))
    print(f'ZIP verificado: {z}',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','check','run','status','prep-zip'))
    a=parser.parse_args().action
    if a=='prepare':
        prepare()
    elif a=='check':
        preflight()
    elif a=='status':
        result=OUT/'result.json'
        print(json.dumps(pilot.load(result) if result.exists() else stage(OUT/'ngspice.log'),indent=2))
        t=OUT/'telemetry.jsonl'
        if t.exists() and t.stat().st_size:
            print(t.read_text().splitlines()[-1])
    elif a=='prep-zip':
        package(True)
    else:
        with (BUILD/'.eco_simulator.lock').open('a') as eda,(OUT/'.run.lock').open('a') as local:
            for handle in (eda,local):
                fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
            limits=preflight()
            try:
                run(limits)
            finally:
                if (OUT/'launch.json').exists():
                    package()


if __name__=='__main__':
    main()

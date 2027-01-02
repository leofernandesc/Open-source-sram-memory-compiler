#!/usr/bin/env python3
"""M2 automatic queue supervisor. Preserve the sealed pilot gate."""
import argparse
import datetime
import fcntl
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile

import phase3_worker2 as worker
import phase3_worker2_addr_revision_queue as addr_revision
import phase3_worker2_v7_queue as v7
import phase3_worker2_v7_a1_reproduction_queue as a1_reproduction
import phase3_worker2_v7_a2_ff_queue as a2_ff
import phase3_worker2_v7_a2_ff_bracket500_queue as a2_ff_mid
import phase3_worker2_v7_a2_ff_bracket250_queue as a2_ff_mid250
import phase3_worker2_v7_a2_ff_bracket125_queue as a2_ff_mid125
import phase3_worker2_v7_a2_ff_bracket187_queue as a2_ff_mid187
import phase3_worker2_v7_a2_ff_bracket156_queue as a2_ff_mid156
import phase3_worker2_v7_a2_ff_data1_queue as a2_ff_data1
import phase3_worker2_v7_a2_ff_data1_bracket156_queue as a2_ff_data1_mid156
import phase3_worker2_v7_a2_ff_data2_queue as a2_ff_data2
import phase3_worker2_v7_a2_ff_data3_queue as a2_ff_data3
import phase3_worker2_v7_a2_ff_data4_queue as a2_ff_data4
import phase3_worker2_v7_a2_ff_data5_queue as a2_ff_data5
import phase3_worker2_v7_a2_ff_data6_queue as a2_ff_data6
import phase3_worker2_v7_a2_ff_data7_queue as a2_ff_data7
import phase3_worker2_v7_a2_ff_data4_refine_queue as a2_ff_data4_refine
import phase3_worker2_v7_a2_ff_data5_refine_queue as a2_ff_data5_refine
import phase3_worker2_v7_a2_ff_data6_refine_queue as a2_ff_data6_refine
import phase3_worker2_v7_a2_ff_data7_refine_queue as a2_ff_data7_refine
import phase3_worker2_v7_a2_ff_hold_data0_queue as a2_ff_hold_data0
import phase3_worker2_v7_a2_ff_hold_data0_refine_queue as a2_ff_hold_data0_refine
import phase3_worker2_v7_a2_ff_hold_bits_queue as a2_ff_hold_bits
import phase3_worker2_v7_a2_ff_hold_bits_refine_queue as a2_ff_hold_bits_refine
import phase3_worker2_v7_a3_ff_width_queue as a3_ff_width
import phase3_worker2_v7_a3_ff_width_refine_queue as a3_ff_width_refine
import phase3_worker2_v7_a3_ff_low_period_queue as a3_ff_low_period
import phase3_worker2_v7_a3_ff_boundary_queue as a3_ff_boundary
import phase3_worker2_v7_a3_ff_boundary_refine_queue as a3_ff_boundary_refine
import phase3_worker2_v7_a3_ff_846875_queue as a3_ff_846875
import phase3_worker2_v7_a3_ff_7ns_queue as a3_ff_7ns
import phase3_worker2_v7_a3_ff_6_5ns_queue as a3_ff_6_5ns
import phase3_worker2_v7_a3_ff_6ns_queue as a3_ff_6ns
import phase3_worker2_v7_a3_ff_5_5ns_queue as a3_ff_5_5ns
import phase3_worker2_v7_a3_ff_5ns_queue as a3_ff_5ns
import phase3_worker2_v7_a3_ff_4_5ns_queue as a3_ff_4_5ns
import phase3_worker2_v7_a3_ff_4ns_queue as a3_ff_4ns
import phase3_worker2_v7_a3_ff_3_5ns_queue as a3_ff_3_5ns
import phase3_worker2_v7_a2_ff_opposite_queue as opposite
import phase3_worker2_v7_a2_ff_opposite_bits_queue as opposite_bits
import phase3_worker2_v7_omp as omp
import phase3_worker2_v7_a3_ff_low65_queue as a3_ff_low65
import phase3_worker2_v7_a3_ff_low6125_queue as a3_ff_low6125
import phase3_worker2_v7_a3_ff_low6075_queue as a3_ff_low6075
import phase3_worker2_v7_a2_addr_ff_queue as a2_addr_ff
import phase3_worker2_v7_a2_addr_ff_refine_queue as a2_addr_ff_refine
import phase3_worker2_v7_a2_addr_ff_refine125_queue as a2_addr_ff_refine125
import phase3_worker2_v7_a2_addr_ff_refine312_queue as a2_addr_ff_refine312
import phase3_worker2_v7_a2_addr_ff_refine218_queue as a2_addr_ff_refine218
import phase3_worker2_v7_a2_addr_ff_refine265_queue as a2_addr_ff_refine265
import phase3_worker2_v7_a2_addr1_ff_setup_fall_queue as addr1_ff
import phase3_worker2_v7_a2_addr1_ff_refine_m125_queue as addr1_m125
import phase3_worker2_v7_a2_addr1_ff_refine_p312_queue as addr1_p312

ROOT=worker.ROOT
BASE=ROOT/'build/phase3'
STATE=BASE/'supervisor_4x8'
STATUS_BRANCH='integration/phase3-4x8-worker2-status'
BRANCH=worker.BRANCH
QUEUES=(('phase3_worker2_queue.py','diagnostics',('addr-existing','csb-setup2000','addr-omp1','addr-omp4','addr-omp8')),('phase3_worker2_pilot_recovery_queue.py','pilot_recovery_20261206',('addr-negative-precharge','csb-setup1500')),('phase3_worker2_pilot_revision_queue.py','pilot_revision_20261206',('addr1-positive-precharge','addr1-negative-precharge','csb-setup1250')),('phase3_worker2_write_control_revision_queue.py','write_control_revision_20261206',('write-csb-positive-precharge','write-csb-negative-precharge')),('phase3_worker2_write_control_bracket_queue.py','write_control_bracket_20261207',('write-csb-setup1250','write-csb-setup1500','write-csb-setup2000')))
ENV=dict(os.environ,GIT_TERMINAL_PROMPT='0',GCM_INTERACTIVE='never',GCM_GUI_PROMPT='0')


def now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-4))).isoformat(timespec='seconds')


def run(*args,capture=False,timeout=None):
    return subprocess.run(args,cwd=ROOT,env=ENV,text=True,check=True,stdout=subprocess.PIPE if capture else None,timeout=timeout).stdout


def run_data3():
    # Keep the subprocess traceback in the local journal and report only a
    # bounded, known diagnostic in the status branch.
    with tempfile.TemporaryFile(mode='w+t') as errors:
        result = subprocess.run([sys.executable, 'tools/phase3_worker2_v7_a2_ff_data3_queue.py', 'run'],
                                cwd=ROOT, env=ENV, text=True, stderr=errors)
        errors.seek(0)
        stderr = errors.read()
        if stderr:
            print(stderr, file=sys.stderr, end='')
        if result.returncode:
            known = ('Allocation identity', 'Bundle input ', 'Manifest identity',
                     'Prior pilot identity', 'Prior pilot verdict', 'Local input ',
                     'Wrong worker host', 'Wrong worker branch', 'Dirty worker checkout',
                     'EDA process active', 'Prior case needs review', 'Safe anchor needs review',
                     'Interrupted attempt requires review', 'Disk reserve', 'RAM reserve',
                     'Preserve existing observation', 'Observer identity', 'Observation identity',
                     'Wave identity', 'Observation verdict', 'Published case already exists')
            reason = 'See worker2 journal for traceback'
            for line in reversed(stderr.splitlines()):
                if line.startswith('RuntimeError: ') and line[14:].startswith(known):
                    reason = line[:300]
                    break
                if line.startswith(('FileNotFoundError:', 'PermissionError:', 'BlockingIOError:', 'OSError:', 'subprocess.CalledProcessError:')):
                    # Do not publish command arguments or arbitrary paths.
                    reason = line.split(':', 1)[0]
                    break
            raise RuntimeError(f'DATA3 queue exit {result.returncode}: {reason}')


def write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',dir=path.parent,delete=False) as stream:
        json.dump(data,stream,indent=2,ensure_ascii=False)
        stream.write('\n')
        name=stream.name
    os.replace(name,path)


def busy():
    for name in ('.eco_simulator.lock','.worker2.lock'):
        with (BASE/name).open('a') as lock:
            try:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:
                return True
    return any(p.strip() in ('ngspice','magic','netgen') for p in run('ps','-eo','comm',capture=True).splitlines())


def snapshot(state, detail=None):
    manifest=worker.read_json(worker.MANIFEST)
    counts={'PASS':0,'FAIL':0,'INCONCLUSIVE':0,'PENDING':0}
    gate=[]
    for case in manifest['cases']:
        receipt=worker.case_result(case)/'receipt.json'
        verdict=worker.read_json(receipt)['status'] if receipt.exists() else 'PENDING'
        counts[verdict]+=1
        if case['pilot'] and (verdict in ('INCONCLUSIVE','PENDING') or case['path'].endswith('+1000ps') and verdict!='PASS'):
            gate.append({'case':case['path'],'status':verdict})
    try:
        data_pending = len(worker.data_gate(manifest))
        data_gate_error = None
    except (OSError, ValueError, KeyError, RuntimeError, TypeError, IndexError) as error:
        data_pending = 0
        data_gate_error = str(error)
    try:
        addr_status = addr_revision.status()
        addr_gate_error = None
    except (OSError, ValueError, KeyError, RuntimeError, TypeError, IndexError) as error:
        addr_status = {'revised_pending_eligible': 0}
        addr_gate_error = str(error)
    diagnostics={job:(worker.read_json(worker.EXCHANGE/family/job/'receipt.json')['status'] if (worker.EXCHANGE/family/job/'receipt.json').exists() else 'PENDING') for _,family,jobs in QUEUES for job in jobs}
    return {'v7_a2_ff_opposite':opposite.status() if opposite.BUNDLE.exists() else {},'v7_a2_ff_opposite_bits':opposite_bits.status() if opposite_bits.BUNDLE.exists() else {},'updated_at':now(),'host':socket.gethostname(),'state':state,'detail':detail,'official_counts':counts,'pilot_gate_blockers':gate,'data_pending_eligible':data_pending,'data_gate_error':data_gate_error,'addr_revision':addr_status,'addr_gate_error':addr_gate_error,'diagnostics':diagnostics,'v7_tt':v7.status() if v7.BUNDLE.exists() else {},'v7_a1_reproduction':a1_reproduction.status() if a1_reproduction.BUNDLE.exists() else {},'v7_a2_ff':a2_ff.status() if a2_ff.BUNDLE.exists() else {},'v7_a2_ff_bracket500':a2_ff_mid.status() if a2_ff_mid.BUNDLE.exists() else {},'v7_a2_ff_bracket250':a2_ff_mid250.status() if a2_ff_mid250.BUNDLE.exists() else {},'v7_a2_ff_bracket125':a2_ff_mid125.status() if a2_ff_mid125.BUNDLE.exists() else {},'v7_a2_ff_bracket187':a2_ff_mid187.status() if a2_ff_mid187.BUNDLE.exists() else {},'v7_a2_ff_bracket156':a2_ff_mid156.status() if a2_ff_mid156.BUNDLE.exists() else {},'v7_a2_ff_data1':a2_ff_data1.status() if a2_ff_data1.BUNDLE.exists() else {},'v7_a2_ff_data1_bracket156':a2_ff_data1_mid156.status() if a2_ff_data1_mid156.BUNDLE.exists() else {},'v7_a2_ff_data2':a2_ff_data2.status() if a2_ff_data2.BUNDLE.exists() else {},'v7_a2_ff_data3':a2_ff_data3.status() if a2_ff_data3.BUNDLE.exists() else {},'v7_a2_ff_data4':a2_ff_data4.status() if a2_ff_data4.BUNDLE.exists() else {},'v7_a2_ff_data5':a2_ff_data5.status() if a2_ff_data5.BUNDLE.exists() else {},'v7_a2_ff_data6':a2_ff_data6.status() if a2_ff_data6.BUNDLE.exists() else {},'v7_a2_ff_data7':a2_ff_data7.status() if a2_ff_data7.BUNDLE.exists() else {},'v7_a2_ff_data4_refine':a2_ff_data4_refine.status() if a2_ff_data4_refine.BUNDLE.exists() else {},'v7_a2_ff_data5_refine':a2_ff_data5_refine.status() if a2_ff_data5_refine.BUNDLE.exists() else {},'v7_a2_ff_data6_refine':a2_ff_data6_refine.status() if a2_ff_data6_refine.BUNDLE.exists() else {},'v7_a2_ff_data7_refine':a2_ff_data7_refine.status() if a2_ff_data7_refine.BUNDLE.exists() else {},'v7_a2_ff_hold_data0':a2_ff_hold_data0.status() if a2_ff_hold_data0.BUNDLE.exists() else {},'v7_a2_ff_hold_data0_refine':a2_ff_hold_data0_refine.status() if a2_ff_hold_data0_refine.BUNDLE.exists() else {},'v7_a2_ff_hold_bits':a2_ff_hold_bits.status() if a2_ff_hold_bits.BUNDLE.exists() else {},'v7_a2_ff_hold_bits_refine':a2_ff_hold_bits_refine.status() if a2_ff_hold_bits_refine.BUNDLE.exists() else {},'v7_a3_ff_width':a3_ff_width.status() if a3_ff_width.BUNDLE.exists() else {},'v7_a3_ff_width_refine':a3_ff_width_refine.status() if a3_ff_width_refine.BUNDLE.exists() else {},'v7_a3_ff_low_period':a3_ff_low_period.status() if a3_ff_low_period.BUNDLE.exists() else {},'v7_a3_ff_boundary':a3_ff_boundary.status() if a3_ff_boundary.BUNDLE.exists() else {},'v7_a3_ff_boundary_refine':a3_ff_boundary_refine.status() if a3_ff_boundary_refine.BUNDLE.exists() else {},'v7_a3_ff_846875':a3_ff_846875.status() if a3_ff_846875.BUNDLE.exists() else {},'v7_a3_ff_7ns':a3_ff_7ns.status() if a3_ff_7ns.BUNDLE.exists() else {},'v7_a3_ff_6_5ns':a3_ff_6_5ns.status() if a3_ff_6_5ns.BUNDLE.exists() else {},'v7_a3_ff_6ns':a3_ff_6ns.status() if a3_ff_6ns.BUNDLE.exists() else {},'v7_a3_ff_5_5ns':a3_ff_5_5ns.status() if a3_ff_5_5ns.BUNDLE.exists() else {},'v7_a3_ff_5ns':a3_ff_5ns.status() if a3_ff_5ns.BUNDLE.exists() else {},'v7_a3_ff_4_5ns':a3_ff_4_5ns.status() if a3_ff_4_5ns.BUNDLE.exists() else {},'v7_a3_ff_4ns':a3_ff_4ns.status() if a3_ff_4ns.BUNDLE.exists() else {},'v7_a3_ff_3_5ns':a3_ff_3_5ns.status() if a3_ff_3_5ns.BUNDLE.exists() else {},'v7_a3_ff_low65':a3_ff_low65.status() if a3_ff_low65.BUNDLE.exists() else {},'v7_a3_ff_low6125':a3_ff_low6125.status() if a3_ff_low6125.BUNDLE.exists() else {},'v7_a3_ff_low6075':a3_ff_low6075.status() if a3_ff_low6075.BUNDLE.exists() else {},'v7_a2_addr_ff_refine':a2_addr_ff_refine.status() if a2_addr_ff_refine.BUNDLE.exists() else {},'v7_a2_addr_ff_refine125':a2_addr_ff_refine125.status() if a2_addr_ff_refine125.BUNDLE.exists() else {},'electrical_qualification':'NOT_CHARACTERIZED','signoff_achieved':False}


def publish(state,detail=None):
    write(STATE/'status.json',snapshot(state,detail))


def monitor():
    # Publish a separate status ref so a running evidence queue can keep
    # committing to its own branch without a concurrent index or HEAD change.
    previous=worker.read_json(STATE/'status.json') if (STATE/'status.json').exists() else {'state':'NOT_STARTED','detail':None}
    data=snapshot(previous['state'],previous.get('detail'))
    data['state_updated_at']=previous.get('updated_at')
    if a2_addr_ff.BUNDLE.exists():
        data['v7_a2_addr_ff'] = a2_addr_ff.status()
    if a2_addr_ff_refine.BUNDLE.exists():
        data['v7_a2_addr_ff_refine'] = a2_addr_ff_refine.status()
    if a2_addr_ff_refine125.BUNDLE.exists():
        data['v7_a2_addr_ff_refine125'] = a2_addr_ff_refine125.status()
    if a2_addr_ff_refine312.BUNDLE.exists():
        data['v7_a2_addr_ff_refine312'] = a2_addr_ff_refine312.status()
    if a2_addr_ff_refine218.BUNDLE.exists():
        data['v7_a2_addr_ff_refine218'] = a2_addr_ff_refine218.status()
    if a2_addr_ff_refine265.BUNDLE.exists():
        data['v7_a2_addr_ff_refine265'] = a2_addr_ff_refine265.status()
    if addr1_ff.BUNDLE.exists():
        data['v7_a2_addr1_ff_setup_fall'] = addr1_ff.status()
    if addr1_m125.BUNDLE.exists():
        data['v7_a2_addr1_ff_m125'] = addr1_m125.status()
    if addr1_p312.BUNDLE.exists():
        data['v7_a2_addr1_ff_p312'] = addr1_p312.status()
    data['checkout_sha']=run('git','rev-parse','HEAD',capture=True).strip()
    data['eda_busy']=busy()
    data['processes']=subprocess.run(['ps','-C','ngspice,magic,netgen','-o','pid,etime,pcpu,rss,comm'],text=True,capture_output=True).stdout
    data['memory_available_kib']=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))
    data['cpu_threads']=os.cpu_count()
    if omp.ROOT.exists():
        data['omp_reports'] = [worker.read_json(p) for p in sorted(omp.ROOT.glob('*/benchmark.json'))]
        archives = omp.ROOT / omp.ARCHIVE_DIR
        data['omp_interrupted'] = ([worker.read_json(p) for p in sorted(archives.glob('*.json'))]
                                   if archives.exists() else [])
    write(STATE/'heartbeat.json',data)
    def git_input(args, payload):
        return subprocess.run(['git',*args],input=payload,cwd=ROOT,env=ENV,text=True,check=True,stdout=subprocess.PIPE,timeout=120).stdout.strip()
    ref='refs/heads/'+STATUS_BRANCH
    tracking='refs/remotes/origin/'+STATUS_BRANCH
    remote=run('git','ls-remote','--heads','origin',ref,capture=True,timeout=120).strip()
    parents=[]
    if remote:
        run('git','fetch','--no-tags','--no-write-fetch-head','origin',ref+':'+tracking,timeout=120)
        parents=['-p',run('git','rev-parse',tracking,capture=True).strip()]
    blob=git_input(['hash-object','-w','--stdin'],json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    tree=git_input(['mktree'],f'100644 blob {blob}\tstatus.json\n')
    commit=run('git','commit-tree',tree,*parents,'-m','status(phase3): worker2 heartbeat',capture=True).strip()
    run('git','push','origin',commit+':'+ref,timeout=120)
    print('Published status',data['updated_at'],commit,flush=True)


def tick():
    with (STATE/'scheduler.lock').open('a') as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            return
        if busy():
            write(STATE/'status.json',snapshot('WAITING_EDA_LOCK'))
            return
        try:
            worker.require(not run('git','status','--porcelain',capture=True).strip(),'Dirty worker2 checkout; preserve changes')
            run('git','pull','--ff-only','origin',BRANCH,timeout=120)
            run('git','push','origin',f'HEAD:refs/heads/{BRANCH}',timeout=120)
            if v7.BUNDLE.exists():
                if any(state == 'PENDING' for state in v7.status().values()):
                    publish('RUNNING_V7_TT', 'Seven allocated v7 TT cases; one sealed case per tick')
                    run(sys.executable, 'tools/phase3_worker2_v7_queue.py', 'run')
                    publish('V7_TT_CASE_COMPLETE')
                elif a2_addr_ff_refine.BUNDLE.exists() and any(state == 'PENDING' for state in a2_addr_ff_refine.status().values()):
                    publish('RUNNING_V7_A2_ADDR_FF_REFINE', 'FF ADDR0 read setup fall -250ps; one sealed case per tick')
                    error_path = BASE/'phase3-worker2-a2-addr-ff-error.json'
                    previous = error_path.stat().st_mtime_ns if error_path.exists() else None
                    try:
                        run(sys.executable, 'tools/phase3_worker2_v7_a2_addr_ff_refine_queue.py', 'run')
                    except subprocess.CalledProcessError as error:
                        if error_path.exists() and error_path.stat().st_mtime_ns != previous:
                            raise RuntimeError(worker.read_json(error_path)['error'][:500]) from error
                        raise
                    publish('V7_A2_ADDR_FF_REFINE_STEP_COMPLETE')
                elif (a2_addr_ff_refine125.BUNDLE.exists()
                      and any(state == 'PENDING' for state in a2_addr_ff_refine125.status().values())):
                    publish('RUNNING_V7_A2_ADDR_FF_REFINE125',
                            'FF ADDR0 read setup fall +125ps; one sealed M2 case per tick')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_addr_ff_refine125_queue.py', 'run')
                    publish('V7_A2_ADDR_FF_REFINE125_STEP_COMPLETE')
                elif (a2_addr_ff_refine312.BUNDLE.exists()
                      and any(state == 'PENDING' for state in a2_addr_ff_refine312.status().values())):
                    publish('RUNNING_V7_A2_ADDR_FF_REFINE312',
                            'FF ADDR0 read setup fall +312ps; one sealed M2 case per tick')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_addr_ff_refine312_queue.py', 'run')
                    publish('V7_A2_ADDR_FF_REFINE312_STEP_COMPLETE')
                elif (a2_addr_ff_refine218.BUNDLE.exists()
                      and any(state == 'PENDING' for state in a2_addr_ff_refine218.status().values())):
                    publish('RUNNING_V7_A2_ADDR_FF_REFINE218',
                            'FF ADDR0 read setup fall +218ps; one sealed M2 case per tick')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_addr_ff_refine218_queue.py', 'run')
                    publish('V7_A2_ADDR_FF_REFINE218_STEP_COMPLETE')
                elif (a2_addr_ff_refine265.BUNDLE.exists()
                      and any(state == 'PENDING' for state in a2_addr_ff_refine265.status().values())):
                    publish('RUNNING_V7_A2_ADDR_FF_REFINE265',
                            'FF ADDR0 read setup fall +265ps; one sealed M2 case per tick')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_addr_ff_refine265_queue.py', 'run')
                    publish('V7_A2_ADDR_FF_REFINE265_STEP_COMPLETE')
                elif addr1_ff.BUNDLE.exists() and addr1_ff.ready():
                    publish('RUNNING_V7_A2_ADDR1_FF', 'FF ADDR1 read setup fall, OMP1')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_addr1_ff_setup_fall_queue.py', 'run')
                    publish('V7_A2_ADDR1_FF_STEP_COMPLETE')
                elif addr1_m125.BUNDLE.exists() and addr1_m125.ready():
                    publish('RUNNING_V7_A2_ADDR1_FF_M125', 'FF ADDR1 setup fall -125 ps, OMP1')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_addr1_ff_refine_m125_queue.py', 'run')
                    publish('V7_A2_ADDR1_FF_M125_COMPLETE')
                elif addr1_p312.BUNDLE.exists() and addr1_p312.ready():
                    publish('RUNNING_V7_A2_ADDR1_FF_P312', 'FF ADDR1 setup fall +312 ps, OMP1')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_addr1_ff_refine_p312_queue.py', 'run')
                    publish('V7_A2_ADDR1_FF_P312_COMPLETE')
                elif a2_addr_ff.BUNDLE.exists() and any(state == 'PENDING' for state in a2_addr_ff.status().values()):
                    publish('RUNNING_V7_A2_ADDR_FF', 'FF ADDR0 read setup fall, OMP1')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_addr_ff_queue.py', 'run')
                    publish('V7_A2_ADDR_FF_CASE_COMPLETE')
                elif a1_reproduction.BUNDLE.exists() and any(state == 'PENDING' for state in a1_reproduction.status().values()):
                    publish('RUNNING_V7_A1_REPRODUCTION', 'Original TT-25ps-5ff pinned deck; missing external receipt')
                    run(sys.executable, 'tools/phase3_worker2_v7_a1_reproduction_queue.py', 'run')
                    publish('V7_TT_COMPLETE', 'Original seven TT cases and A1 reproduction published')
                elif a2_ff.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff.status().values()):
                    publish('RUNNING_V7_A2_FF', 'DATA0 rise setup FF pilot; one sealed case per tick')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_queue.py', 'run')
                    publish('V7_A2_FF_CASE_COMPLETE')
                elif a2_ff_mid.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_mid.status().values()):
                    publish('RUNNING_V7_A2_FF_BRACKET500', 'DATA0 rise setup FF midpoint +500 ps')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_bracket500_queue.py', 'run')
                    publish('V7_A2_FF_BRACKET500_COMPLETE')
                elif a2_ff_mid250.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_mid250.status().values()):
                    publish('RUNNING_V7_A2_FF_BRACKET250', 'DATA0 rise setup FF midpoint +250 ps')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_bracket250_queue.py', 'run')
                    publish('V7_A2_FF_BRACKET250_COMPLETE')
                elif a2_ff_mid125.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_mid125.status().values()):
                    publish('RUNNING_V7_A2_FF_BRACKET125', 'DATA0 rise setup FF midpoint +125 ps')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_bracket125_queue.py', 'run')
                    publish('V7_A2_FF_BRACKET125_COMPLETE')
                elif a2_ff_mid187.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_mid187.status().values()):
                    publish('RUNNING_V7_A2_FF_BRACKET187', 'DATA0 rise setup FF midpoint +187 ps')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_bracket187_queue.py', 'run')
                    publish('V7_A2_FF_BRACKET187_COMPLETE')
                elif a2_ff_mid156.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_mid156.status().values()):
                    publish('RUNNING_V7_A2_FF_BRACKET156', 'DATA0 rise setup FF midpoint +156 ps')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_bracket156_queue.py', 'run')
                    publish('V7_A2_FF_BRACKET156_COMPLETE')
                elif a2_ff_data1.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data1.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA1', 'Independent DATA1 rise setup FF')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data1_queue.py', 'run')
                    publish('V7_A2_FF_DATA1_STEP_COMPLETE')
                elif a2_ff_data1_mid156.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data1_mid156.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA1_BRACKET156', 'DATA1 rise setup FF +156 ps')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data1_bracket156_queue.py', 'run')
                    publish('V7_A2_FF_DATA1_BRACKET156_COMPLETE')
                elif a2_ff_data2.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data2.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA2', 'Independent DATA2 rise setup FF')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data2_queue.py', 'run')
                    publish('V7_A2_FF_DATA2_STEP_COMPLETE')
                elif a2_ff_data3.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data3.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA3', 'Independent DATA3 rise setup FF')
                    run_data3()
                    publish('V7_A2_FF_DATA3_STEP_COMPLETE')
                elif a2_ff_data4.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data4.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA4', 'Independent DATA4 rise setup FF')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data4_queue.py', 'run')
                    publish('V7_A2_FF_DATA4_STEP_COMPLETE')
                elif a2_ff_data5.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data5.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA5', 'Independent DATA5 rise setup FF')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data5_queue.py', 'run')
                    publish('V7_A2_FF_DATA5_STEP_COMPLETE')
                elif a2_ff_data6.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data6.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA6', 'Independent DATA6 rise setup FF')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data6_queue.py', 'run')
                    publish('V7_A2_FF_DATA6_STEP_COMPLETE')
                elif a2_ff_data7.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data7.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA7', 'Independent DATA7 rise setup FF')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data7_queue.py', 'run')
                    publish('V7_A2_FF_DATA7_STEP_COMPLETE')
                elif a2_ff_data4_refine.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data4_refine.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA4_REFINE', 'Independent DATA4 rise setup FF refinement')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data4_refine_queue.py', 'run')
                    publish('V7_A2_FF_DATA4_REFINE_STEP_COMPLETE')
                elif a2_ff_data5_refine.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data5_refine.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA5_REFINE', 'Independent DATA5 rise setup FF refinement')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data5_refine_queue.py', 'run')
                    publish('V7_A2_FF_DATA5_REFINE_STEP_COMPLETE')
                elif a2_ff_data6_refine.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data6_refine.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA6_REFINE', 'Independent DATA6 rise setup FF refinement')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data6_refine_queue.py', 'run')
                    publish('V7_A2_FF_DATA6_REFINE_STEP_COMPLETE')
                elif a2_ff_data7_refine.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_data7_refine.status().values()):
                    publish('RUNNING_V7_A2_FF_DATA7_REFINE', 'Independent DATA7 rise setup FF refinement')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_data7_refine_queue.py', 'run')
                    publish('V7_A2_FF_DATA7_REFINE_STEP_COMPLETE')
                elif a2_ff_hold_data0.BUNDLE.exists() and any(state == 'PENDING' for state in a2_ff_hold_data0.status().values()):
                    publish('RUNNING_V7_A2_FF_HOLD_DATA0', 'Independent DATA0 falling hold FF pilot')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_hold_data0_queue.py', 'run')
                    publish('V7_A2_FF_HOLD_DATA0_STEP_COMPLETE')
                elif a2_ff_hold_data0_refine.BUNDLE.exists() and 'BLOCKED_REVIEW' in a2_ff_hold_data0_refine.status().values():
                    publish('BLOCKED_HOLD_REVIEW', 'FF DATA0 hold refinement requires evidence review')
                elif a2_ff_hold_data0_refine.BUNDLE.exists() and 'PENDING' in a2_ff_hold_data0_refine.status().values():
                    publish('RUNNING_V7_A2_FF_HOLD_DATA0_REFINE', 'Adaptive DATA0 falling hold FF')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_hold_data0_refine_queue.py', 'run')
                    publish('V7_A2_FF_HOLD_DATA0_REFINE_STEP_COMPLETE')
                elif a2_ff_hold_bits.BUNDLE.exists() and 'PENDING' in a2_ff_hold_bits.status().values():
                    publish('RUNNING_V7_A2_FF_HOLD_BITS', 'FF DATA1-7 falling hold anchors')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_hold_bits_queue.py', 'run')
                    publish('V7_A2_FF_HOLD_BITS_STEP_COMPLETE')
                elif a2_ff_hold_bits.BUNDLE.exists() and 'BLOCKED_REVIEW' in a2_ff_hold_bits.status().values():
                    publish('BLOCKED_HOLD_REVIEW', 'FF hold anchor requires review; other anchors complete')
                elif a2_ff_hold_bits_refine.BUNDLE.exists() and 'PENDING' in a2_ff_hold_bits_refine.status().values():
                    publish('RUNNING_V7_A2_FF_HOLD_BITS_REFINE', 'Adaptive FF DATA1-7 falling hold')
                    run(sys.executable, 'tools/phase3_worker2_v7_a2_ff_hold_bits_refine_queue.py', 'run')
                    publish('V7_A2_FF_HOLD_BITS_REFINE_STEP_COMPLETE')
                elif a2_ff_hold_bits_refine.BUNDLE.exists() and any(x in ('BLOCKED_REVIEW','AWAITING_AUDITED_ANCHORS') for x in a2_ff_hold_bits_refine.status().values()):
                    publish('BLOCKED_HOLD_REVIEW', 'FF hold refinement requires evidence review')
                elif opposite.BUNDLE.exists() and 'PENDING' in opposite.status().values():
                    pending = next(n for n,v in opposite.status().items() if v=='PENDING')
                    publish('RUNNING_V7_A2_FF_OPPOSITE',pending)
                    run(sys.executable,'tools/phase3_worker2_v7_a2_ff_opposite_queue.py','run')
                    publish('V7_A2_FF_OPPOSITE_STEP_COMPLETE',pending)
                elif opposite.BUNDLE.exists() and opposite.status().get('_decision')=='REVIEW_REQUIRED':
                    publish('BLOCKED_V7_A2_FF_OPPOSITE_REVIEW','Check FF DATA0 anchors and crossings')
                elif opposite_bits.BUNDLE.exists() and 'REVIEW_REQUIRED' in opposite_bits.status().values():
                    publish('BLOCKED_V7_A2_FF_OPPOSITE_BITS_REVIEW','Check FF DATA1-7 anchors and crossings')
                elif opposite_bits.BUNDLE.exists() and 'PENDING' in opposite_bits.status().values():
                    pending = next(n for n,v in opposite_bits.status().items() if v=='PENDING')
                    publish('RUNNING_V7_A2_FF_OPPOSITE_BITS',pending)
                    run(sys.executable,'tools/phase3_worker2_v7_a2_ff_opposite_bits_queue.py','run')
                    publish('V7_A2_FF_OPPOSITE_BITS_STEP_COMPLETE',pending)
                elif (opposite_bits.BUNDLE.exists() and omp.ready(opposite_bits.status())
                      and omp.progress()[0] is not None):
                    publish('RUNNING_V7_OMP', 'OMP%d' % omp.progress()[0])
                    run(sys.executable, '-B', 'tools/phase3_worker2_v7_omp.py')
                    publish('V7_OMP_STEP_COMPLETE', omp.progress()[1])
                elif a3_ff_width.BUNDLE.exists():
                    widths = a3_ff_width.status().values()
                    script = 'tools/phase3_worker2_v7_a3_ff_width_queue.py'
                    error_path = BASE/'phase3-worker2-a3-width-error.json'
                    if set(widths) == {'PASS'} and a3_ff_width_refine.BUNDLE.exists():
                        widths = a3_ff_width_refine.status().values()
                        script = 'tools/phase3_worker2_v7_a3_ff_width_refine_queue.py'
                        error_path = a3_ff_width_refine.ERROR
                        if set(widths) == {'PASS'} and a3_ff_low_period.BUNDLE.exists():
                            widths = a3_ff_low_period.status().values()
                            script = 'tools/phase3_worker2_v7_a3_ff_low_period_queue.py'
                            error_path = a3_ff_low_period.ERROR
                            if set(widths) == {'PASS'} and a3_ff_boundary.BUNDLE.exists():
                                widths = a3_ff_boundary.status().values()
                                script = 'tools/phase3_worker2_v7_a3_ff_boundary_queue.py'
                                error_path = a3_ff_boundary.ERROR
                                if set(widths) == {'PASS'} and a3_ff_boundary_refine.BUNDLE.exists():
                                    widths = a3_ff_boundary_refine.status().values()
                                    script = 'tools/phase3_worker2_v7_a3_ff_boundary_refine_queue.py'
                                    error_path = a3_ff_boundary_refine.ERROR
                                    if set(widths) == {'PASS'} and a3_ff_846875.BUNDLE.exists():
                                        widths = a3_ff_846875.status().values()
                                        script = 'tools/phase3_worker2_v7_a3_ff_846875_queue.py'
                                        error_path = a3_ff_846875.ERROR
                                        if set(widths) == {'PASS'} and a3_ff_7ns.BUNDLE.exists():
                                            widths = a3_ff_7ns.status().values()
                                            script = 'tools/phase3_worker2_v7_a3_ff_7ns_queue.py'
                                            error_path = a3_ff_7ns.ERROR
                                            if set(widths) == {'PASS'} and a3_ff_6_5ns.BUNDLE.exists():
                                                widths = a3_ff_6_5ns.status().values()
                                                script = 'tools/phase3_worker2_v7_a3_ff_6_5ns_queue.py'
                                                error_path = a3_ff_6_5ns.ERROR
                                                if set(widths) == {'PASS'} and a3_ff_6ns.BUNDLE.exists():
                                                    widths = a3_ff_6ns.status().values()
                                                    script = 'tools/phase3_worker2_v7_a3_ff_6ns_queue.py'
                                                    error_path = a3_ff_6ns.ERROR
                                                    if set(widths) == {'PASS'} and a3_ff_5_5ns.BUNDLE.exists():
                                                        widths = a3_ff_5_5ns.status().values()
                                                        script = 'tools/phase3_worker2_v7_a3_ff_5_5ns_queue.py'
                                                        error_path = a3_ff_5_5ns.ERROR
                                                        if set(widths) == {'PASS'} and a3_ff_5ns.BUNDLE.exists():
                                                            widths = a3_ff_5ns.status().values()
                                                            script = 'tools/phase3_worker2_v7_a3_ff_5ns_queue.py'
                                                            error_path = a3_ff_5ns.ERROR
                                                            if set(widths) == {'PASS'} and a3_ff_4_5ns.BUNDLE.exists():
                                                                widths = a3_ff_4_5ns.status().values()
                                                                script = 'tools/phase3_worker2_v7_a3_ff_4_5ns_queue.py'
                                                                error_path = a3_ff_4_5ns.ERROR
                                                                if set(widths) == {'PASS'} and a3_ff_4ns.BUNDLE.exists():
                                                                    widths = a3_ff_4ns.status().values()
                                                                    script = 'tools/phase3_worker2_v7_a3_ff_4ns_queue.py'
                                                                    error_path = a3_ff_4ns.ERROR
                                                                    if set(widths) == {'PASS'} and a3_ff_3_5ns.BUNDLE.exists():
                                                                        widths = a3_ff_3_5ns.status().values()
                                                                        script = 'tools/phase3_worker2_v7_a3_ff_3_5ns_queue.py'
                                                                        error_path = a3_ff_3_5ns.ERROR
                    # Only the reviewed tHIGH receipt permits an independent tLOW probe.
                    if (script == 'tools/phase3_worker2_v7_a3_ff_3_5ns_queue.py'
                            and a3_ff_low65.BUNDLE.exists()
                            and a3_ff_3_5ns.status() == {'FF-high3.5ns-low8ns': 'INCONCLUSIVE'}
                            and a3_ff_3_5ns.queue.sha(a3_ff_3_5ns.RESULTS / 'FF-high3.5ns-low8ns/receipt.json')
                            == 'ef90266b8bd3b48aa200b949a6b3c970f39c123da5874fda2c293d8728f15d49'
                            and a3_ff_boundary_refine.status().get('FF-high10ns-low7ns') == 'PASS'):
                        widths = a3_ff_low65.status().values()
                        script = 'tools/phase3_worker2_v7_a3_ff_low65_queue.py'
                        error_path = a3_ff_low65.ERROR
                        if set(widths) == {'PASS'} and a3_ff_low6125.BUNDLE.exists():
                            widths = a3_ff_low6125.status().values()
                            script = 'tools/phase3_worker2_v7_a3_ff_low6125_queue.py'
                            error_path = a3_ff_low6125.ERROR
                            if set(widths) == {'PASS'} and a3_ff_low6075.BUNDLE.exists():
                                widths = a3_ff_low6075.status().values()
                                script = 'tools/phase3_worker2_v7_a3_ff_low6075_queue.py'
                                error_path = a3_ff_low6075.ERROR
                    if 'INCONCLUSIVE' in widths:
                        publish('BLOCKED_V7_A3_FF_REVIEW', 'Clock-width observation requires review')
                    elif 'PENDING' in widths:
                        publish('RUNNING_V7_A3_FF_WIDTH', 'One allocated FF clock-width case per tick')
                        if error_path.exists():
                            error_path.unlink()
                        try:
                            run(sys.executable, script, 'run')
                        except subprocess.CalledProcessError as error:
                            if error_path.exists():
                                raise RuntimeError(worker.read_json(error_path)['error'][:500]) from error
                            raise
                        publish('V7_A3_FF_WIDTH_STEP_COMPLETE')
                    else:
                        publish('V7_A3_FF_WIDTH_COMPLETE', 'Awaiting audited next allocation')
                elif a2_ff.BUNDLE.exists():
                    publish('V7_A2_FF_COMPLETE', 'Awaiting audited next allocation')
                else:
                    publish('V7_TT_COMPLETE', 'Awaiting next v7 allocation; v6 evidence preserved')
                return
            for script,family,jobs in QUEUES:
                for job in jobs:
                    if (worker.EXCHANGE/family/job/'receipt.json').exists():
                        continue
                    publish('RUNNING_DIAGNOSTIC',job)
                    run(sys.executable,'tools/'+script,'run','--jobs',job)
                    publish('DIAGNOSTIC_COMPLETE',job)
                    return
            previous=worker.read_json(STATE/'status.json') if (STATE/'status.json').exists() else {}
            data=snapshot('IDLE')
            addr_ready=data['addr_revision']['revised_pending_eligible'] > 0
            data_ready=data['data_pending_eligible'] > 0
            if addr_ready and (not data_ready or previous.get('state') in ('DATA_CASE_COMPLETE','RUNNING_DATA_QUEUE')):
                publish('RUNNING_ADDR_REVISION','Versioned revised ADDR gate; one case')
                run(sys.executable,'tools/phase3_worker2_addr_revision_queue.py','run')
                publish('ADDR_CASE_COMPLETE')
            elif data['official_counts']['PENDING'] and not data['pilot_gate_blockers']:
                publish('RUNNING_OFFICIAL_QUEUE')
                run(sys.executable,'tools/phase3_worker2.py','run')
                publish('OFFICIAL_QUEUE_COMPLETE')
            elif data['data_pending_eligible']:
                publish('RUNNING_DATA_QUEUE','Versioned DATA-only gate; one sealed case')
                run(sys.executable,'tools/phase3_worker2.py','run-data')
                publish('DATA_CASE_COMPLETE')
            elif data['pilot_gate_blockers']:
                publish('BLOCKED_PILOT_GATE','Awaiting reviewed versioned pilot revision; sealed receipts preserved')
            else:
                publish('COMPLETE')
        except Exception as error:
            write(STATE/'status.json',snapshot('BLOCKED_OPERATIONAL',str(error)))
            print(str(error),file=sys.stderr)
            raise


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('tick','status','check','monitor'))
    args=parser.parse_args()
    if args.action=='check':
        print(json.dumps(snapshot('CHECK_ONLY'),indent=2))
    else:
        worker.require(socket.gethostname()=='DESKTOP-P4UHIV5','Wrong M2 host')
        worker.require(run('git','branch','--show-current',capture=True).strip()==BRANCH,'Wrong M2 branch')
        STATE.mkdir(parents=True,exist_ok=True)
        if args.action=='tick':
            tick()
        elif args.action=='monitor':
            monitor()
        else:
            print(json.dumps(worker.read_json(STATE/'status.json') if (STATE/'status.json').exists() else snapshot('NOT_STARTED'),indent=2))

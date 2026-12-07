#!/usr/bin/env python3
"""Persistent M1 scheduler. Existing runners own the exclusive EDA lock."""
import argparse
import datetime
import fcntl
import hashlib
import html
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'build/phase3'
STATE = BASE / 'supervisor_4x8'
EDA = ROOT / 'tools/sram-eda'
COLLECT = ROOT.parent / 'sram4x8-worker2-collect-dede983d'
BRANCH = 'integration/phase3-4x8-worker2'
STATUS_BRANCH = BRANCH + '-status'
GIT = ['git', '-c', 'credential.helper=', '-c', 'credential.helper=!git.exe credential-manager']
ENV = dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='never', GCM_GUI_PROMPT='0')
GPU = BASE / 'gpu_experiment_20261206/ngspice44-gpu'
DOCS = ['docs/phase3_4x8_plano_distribuido.md', 'docs/phase3_plano_fechamento_20261124.md', 'docs/memoria_continuidade_sram_20261129.md', 'docs/plano_finalizacao_proposta_20261129.md', 'memory/memory-ip/run_state.md', 'memory/pd/run_state.md']
KINDS = ('public', 'internal', 'ownership')


def now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-4))).isoformat(timespec='seconds')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text())


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def atomic(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as stream:
        stream.write(value)
        name = stream.name
    if path.exists():
        os.chmod(name, path.stat().st_mode & 0o777)
    os.replace(name, path)


def write(path, value):
    atomic(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def command(args, cwd=ROOT, capture=False, timeout=None):
    return subprocess.run([str(a) for a in args], cwd=cwd, env=ENV, check=True,
                          text=True, stdout=subprocess.PIPE if capture else None, timeout=timeout).stdout


def busy():
    with (BASE / '.eco_simulator.lock').open('a') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    processes = command(['ps', '-eo', 'comm'], capture=True).splitlines()
    return any(p.strip() in ('ngspice', 'magic', 'netgen') for p in processes)


def cases():
    for corner in ('TT', 'SS', 'FF'):
        for voltage, temp in [('1.62',125), ('1.62',27), ('1.62',-40), ('1.8',125), ('1.8',-40)]:
            name = f'{voltage}v_{temp:+d}c_50ps_10ff'
            yield ('pvt', corner, name, ['--vdd-v', voltage, '--temp-c', str(temp)])
    for family, option, values, suffix in [('load', '--load-ff', (5,20), 'ff'), ('clock_slew', '--slew-ps', (25,100), 'ps')]:
        for corner in ('TT', 'SS', 'FF'):
            for value in values:
                yield (family, corner, f'{value}{suffix}', [option, str(value)])


def paths(case):
    family, corner, name, _ = case
    return (BASE / f'p5_{family}_sweep_20261205' / corner / name,
            BASE / f'p5_{family}_audit_20261206' / corner / name)


def verify_sim(run):
    r = read(run / 'simulation.json')
    require(r['status'] == 'COMPLETED' and r['returncode'] == 0 and r['preflight_outputs_verified'], f'Invalid simulation receipt: {run}')
    require(r['model_check']['sha256_matches'] == 319, 'Model closure mismatch')
    for file, key in [('preflight.json','preflight_sha256'), ('ngspice.log','log_sha256'), ('waveform.dat','waveform_sha256'), ('currents.dat','currents_sha256')]:
        require(sha(run / file) == r[key], f'Hash mismatch: {run / file}')
    return r


def audit(case):
    run, out = paths(case)
    r = verify_sim(run)
    family = case[0]
    receipt = out / 'audit-receipt.json'
    if family == 'pvt':
        out.mkdir(parents=True, exist_ok=True)
        for kind in KINDS:
            report = out / f'{kind}.json'
            if not report.exists():
                command([EDA, 'python3', f'tools/phase3_p5_pvt_{kind}_audit.py', '/work/' + str(run.relative_to(ROOT)), '/work/' + str(report.relative_to(ROOT))])
            a = read(report)
            require(a['receipt_sha256'] == sha(run / 'simulation.json') and a['waveform_sha256'] == r['waveform_sha256'] and a['preflight_sha256'] == r['preflight_sha256'], f'Audit provenance mismatch: {report}')
        result = {'qualification':'PROVISIONAL', 'simulation_sha256':sha(run / 'simulation.json'), 'audits':{k:sha(out / f'{k}.json') for k in KINDS}}
        public = read(out / 'public.json')
        summary = {'public_reads_pass':sum(x['status']=='PASS_PUBLIC_SAMPLE' for x in public['reads']), 'internal':read(out / 'internal.json')['status'], 'ownership':read(out / 'ownership.json')['status']}
    else:
        metrics = out / 'metrics.json'
        if not metrics.exists():
            require(not out.exists(), f'Partial audit needs review: {out}')
            script = 'load_sweep' if family == 'load' else 'clock_slew'
            command([EDA,'python3',f'tools/phase3_p5_{script}_audit.py','/work/'+str(run.relative_to(ROOT)),'/work/'+str(out.relative_to(ROOT))])
        m = read(metrics)
        require(m['preflight_sha256']==r['preflight_sha256'], f'Audit provenance mismatch: {out}')
        require(m['analysis_sha256']==sha(out/'observed/analysis.json') and m['classification_sha256']==sha(out/'observed/topology_classification.json'), 'Observer receipt mismatch')
        require(read(out/'observed/analysis.json')['waveform_sha256']==r['waveform_sha256'], 'Observer waveform mismatch')
        result = {'qualification':'PROVISIONAL','simulation_sha256':sha(run/'simulation.json'),'metrics_sha256':sha(metrics)}
        summary = {'integrated_verdict':m['integrated_verdict']}
    if receipt.exists():
        require(read(receipt) == result, f'Existing audit receipt mismatch: {receipt}')
    else:
        write(receipt, result)
    return summary


def checkpoint(message):
    stamp = now()
    block = f'\n## Checkpoint — {stamp} — supervisor SRAM 4×8\n\n- {message}\n- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.\n'
    for name in DOCS:
        path = ROOT / name
        data = path.read_text()
        marker = data.find('\n## Checkpoint')
        require(marker >= 0, f'Checkpoint heading missing: {name}')
        header = data[:marker]
        if name == DOCS[0]:
            header = re.sub(r'\*\*Última rodada:\*\* [^ ]+', f'**Última rodada:** {stamp}', header, count=1)
        elif name.startswith('memory/'):
            header = re.sub(r'^latest_checkpoint:.*$', f'latest_checkpoint: {stamp} — supervisor SRAM 4×8.', header, flags=re.M)
        else:
            header = re.sub(r'Checkpoint \d{4}-\d\d-\d\dT[^.]+\.', f'Checkpoint {stamp}.', header, count=1)
        atomic(path, header + block + data[marker:])


def fetch_m2():
    command([*GIT,'fetch','--no-tags','--no-write-fetch-head','origin',f'refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}'],cwd=COLLECT,timeout=120)
    target=command(['git','rev-parse',f'refs/remotes/origin/{BRANCH}'],cwd=COLLECT,capture=True).strip()
    data={'sha':target,'checked_at':now(),'live':None}
    ref = 'refs/heads/' + STATUS_BRANCH
    tracking = 'refs/remotes/origin/' + STATUS_BRANCH
    if command([*GIT,'ls-remote','--heads','origin',ref],cwd=COLLECT,capture=True,timeout=120).strip():
        command([*GIT,'fetch','--no-tags','--no-write-fetch-head','origin',ref+':'+tracking],cwd=COLLECT,timeout=120)
        data['live'] = json.loads(command(['git','show',tracking+':status.json'],cwd=COLLECT,capture=True))
        require(data['live']['host']=='DESKTOP-P4UHIV5','Unexpected heartbeat host')
    write(STATE/'m2-remote.json',data)


def collect():
    require(not command(['git','status','--porcelain'], cwd=COLLECT,capture=True).strip(), 'Collector checkout dirty')
    target = read(STATE/'m2-remote.json')['sha']
    exchange='exchange/phase3-4x8-worker2'
    fingerprint={name:command(['git','rev-parse',f'{target}:{exchange}/{name}'],cwd=COLLECT,capture=True).strip() for name in ('results','diagnostics','pilot_recovery_20261206','pilot_revision_20261206')}
    previous = STATE / 'm2-collected.json'
    if previous.exists() and read(previous).get('evidence_trees')==fingerprint:
        return
    command(['git','switch','--detach',target],cwd=COLLECT)
    for script in ('phase3_worker2.py','phase3_worker2_queue.py','phase3_worker2_pilot_recovery_queue.py','phase3_worker2_pilot_revision_queue.py'):
        command([sys.executable, 'tools/'+script,'collect','--target',ROOT],cwd=COLLECT)
    counts={'PASS':0,'FAIL':0,'INCONCLUSIVE':0,'PENDING':384}
    for receipt in (COLLECT/exchange/'results').rglob('receipt.json'):
        verdict=read(receipt)['status']
        counts[verdict]+=1
        counts['PENDING']-=1
    write(previous, {'sha':target,'audited_at':now(),'evidence_trees':fingerprint,'official_counts':counts})
    checkpoint(f'M2 coletada e reauditorada no SHA {target}; campanha oficial continua sujeita ao gate de pilotos.')


def cpu_step():
    for case in cases():
        run, out = paths(case)
        if (out/'audit-receipt.json').exists():
            continue
        if (run/'simulation.json').exists():
            result = audit(case)
            checkpoint(f'M1 CPU auditado {run.relative_to(ROOT)}; recibo SHA256 {sha(out/"audit-receipt.json")}; {json.dumps(result,ensure_ascii=False)}.')
            return True
        require((run/'preflight.json').exists(), f'Preflight missing: {run}')
        require(not any((run/n).exists() for n in ('attempt.json','ngspice.log','waveform.dat','currents.dat')), f'Interrupted attempt requires audit: {run}')
        family, corner, _, options = case
        command([EDA,'python3',f'tools/phase3_p5_{family}_sweep.py','run',corner,*options])
        result = audit(case)
        checkpoint(f'M1 CPU auditado {run.relative_to(ROOT)}; recibo SHA256 {sha(out/"audit-receipt.json")}; {json.dumps(result,ensure_ascii=False)}.')
        return True
    return False


def gpu_step():
    runner = ROOT/'tools/phase3_4x8_gpu_full.py'
    if not runner.is_file():
        return False
    for mode in ('gpu','cpu'):
        out = GPU / f'sram4x8-ss-full-recovery-{mode}-20261206'
        if (out/'comparison-receipt.json').exists():
            continue
        if (out/'attempt.json').exists():
            continue  # Preserve interrupted or rejected attempts; allow the other comparator.
        command([sys.executable, runner, mode])
        checkpoint(f'Comparação GPU diagnóstica {mode}: {out.relative_to(ROOT)}; recibo SHA256 {sha(out/"comparison-receipt.json")}; peso oficial GPU zero.')
        return True
    return False


def status():
    rows = []
    for case in cases():
        run, out = paths(case)
        state = 'AUDITED' if (out/'audit-receipt.json').exists() else 'COMPLETED_UNAUDITED' if (run/'simulation.json').exists() else 'ATTEMPT' if (run/'attempt.json').exists() else 'PREPARED'
        row = {'case':str(run.relative_to(ROOT)), 'state':state}
        if state=='ATTEMPT' and (run/'ngspice.log').exists():
            with (run/'ngspice.log').open('rb') as stream:
                stream.seek(max(0,stream.seek(0,2)-65536))
                matches = re.findall(rb'Reference value\s*:\s*([0-9.eE+-]+)',stream.read())
            if matches:
                row['progress_ns'] = float(matches[-1])*1e9
        rows.append(row)
    m2 = read(STATE/'m2-collected.json') if (STATE/'m2-collected.json').exists() else {'sha':None, 'audited_at':None}
    remote = read(STATE/'m2-remote.json') if (STATE/'m2-remote.json').exists() else {}
    m2['remote_sha'] = remote.get('sha')
    m2['remote_checked_at'] = remote.get('checked_at')
    m2['live'] = remote.get('live')
    if m2['live']:
        stamp=datetime.datetime.fromisoformat(m2['live']['updated_at'])
        m2['heartbeat_age_minutes']=round((datetime.datetime.now(datetime.timezone.utc)-stamp).total_seconds()/60,1)
    m2['official_gate']='BLOCKED_PENDING_REVIEWED_PILOT_REVISION'
    m2['sealed_receipts']=m2.get('official_counts')
    if m2['live']:
        m2['heartbeat_stale']=m2['heartbeat_age_minutes'] > 12
    gpu = {}
    for mode in ('gpu','cpu'):
        out = GPU/f'sram4x8-ss-full-recovery-{mode}-20261206'
        if (out/'comparison-receipt.json').exists():
            receipt=read(out/'comparison-receipt.json')
            gpu[mode]={k:receipt.get(k) for k in ('status','wall_s','comparison_status','controlled_electrical_equivalence','cpu_over_gpu')}
        elif (out/'attempt.json').exists():
            gpu[mode]={'state':'ATTEMPT','exitcode':(out/'exitcode.txt').read_text().strip() if (out/'exitcode.txt').exists() else None}
        else:
            gpu[mode]='PREPARED' if (out/'diagnostic_preflight.json').exists() else 'PENDING_PREPARATION'
    memory = {line.split(':')[0]: int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemAvailable:', 'SwapFree:', 'SwapTotal:'))}
    processes=subprocess.run(['ps','-C','ngspice,magic,netgen','-o','pid,etime,pcpu,rss,comm'],text=True,capture_output=True).stdout
    report = {'resources_kib':memory,'cpu_threads':os.cpu_count(),'processes':processes,'updated_at':now(),'host':socket.gethostname(),'eda_busy':busy(),'cpu':rows,'gpu':gpu,'gpu_official_weight':0,'m2':m2,'qualification':'NOT_CHARACTERIZED','signoff_achieved':False,'last_scheduler_result':read(STATE/'last-tick.json') if (STATE/'last-tick.json').exists() else None,'errors':{k:read(STATE/f'{k}-error.json') for k in ('cpu','gpu','collector','fetch') if (STATE/f'{k}-error.json').exists()}}
    write(STATE/'status.json',report)
    lines = [f'# SRAM 4×8 — {report["updated_at"]}', f'CPU M1: {sum(r["state"]=="AUDITED" for r in rows)}/{len(rows)} auditados; EDA ocupado={report["eda_busy"]}', *[f'- {r["case"]}: {r["state"]} {r.get("progress_ns", "")} ns' for r in rows if r['state'] in ('ATTEMPT','COMPLETED_UNAUDITED')], f'GPU RTX 3060: {gpu}; peso oficial 0', f'M2: remoto {m2["remote_sha"]}; evidência auditada {m2["sha"]}; {m2["sealed_receipts"]}; heartbeat={m2["live"] if m2["live"] else "indisponível"}; idade={m2.get("heartbeat_age_minutes","?")} min', f'Último tick: {report["last_scheduler_result"]}', f'Bloqueios/erros: {report["errors"]}', 'NOT_CHARACTERIZED | signoff_achieved=false']
    atomic(STATE/'status.md','\n'.join(lines)+'\n')
    lines.append(f'Recursos M1: {memory}; threads={os.cpu_count()}')
    lines.append(processes)
    dashboard='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta http-equiv="refresh" content="30"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SRAM 4×8 — Workers</title><style>body{font:16px system-ui;margin:2rem;max-width:1100px;background:#f6f7fa;color:#182536}pre{white-space:pre-wrap;overflow-wrap:anywhere;padding:1.5rem;background:white;border:1px solid #d7dee8;border-radius:12px;line-height:1.65}</style><h1>SRAM 4×8 — Workers</h1><p>Atualização automática a cada 30 segundos.</p><pre>'+html.escape('\n'.join(lines))+'</pre></html>'
    atomic(STATE/'status.html',dashboard)
    print('\n'.join(lines))


def tick():
    with (STATE/'scheduler.lock').open('a') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        if busy():
            write(STATE/'last-tick.json',{'at':now(),'state':'WAITING_EDA_LOCK'})
            return
        try:
            collect()
            (STATE/'collector-error.json').unlink(missing_ok=True)
        except Exception as e:
            write(STATE/'collector-error.json',{'at':now(),'error':str(e)})
            print(f'M2 collection: {e}',file=sys.stderr)
        # Alternate diagnostic GPU and CPU rounds; preserve one EDA per host.
        turn = STATE/'next-worker.json'
        preferred = read(turn)['worker'] if turn.exists() else 'cpu'
        for worker in (preferred, 'gpu' if preferred=='cpu' else 'cpu'):
            try:
                write(STATE/'last-tick.json',{'at':now(),'state':'RUNNING','worker':worker})
                if (cpu_step if worker=='cpu' else gpu_step)():
                    (STATE/f'{worker}-error.json').unlink(missing_ok=True)
                    write(turn,{'worker':'gpu' if worker=='cpu' else 'cpu'})
                    write(STATE/'last-tick.json',{'at':now(),'state':'ROUND_COMPLETE','worker':worker})
                    return
            except Exception as e:
                write(STATE/f'{worker}-error.json',{'at':now(),'error':str(e)})
                print(f'{worker}: {e}',file=sys.stderr)
                if busy():
                    break
        write(STATE/'last-tick.json',{'at':now(),'state':'NO_ELIGIBLE_JOB_OR_REVIEW_REQUIRED'})


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('tick','status','fetch'))
    args=parser.parse_args()
    require(socket.gethostname()=='DESKTOP-FQDJ09B','Wrong M1 host')
    require(command(['git','branch','--show-current'],capture=True).strip()=='integration/phase3-danilo-ss','Wrong M1 branch')
    STATE.mkdir(parents=True,exist_ok=True)
    if args.action=='fetch':
        try:
            fetch_m2()
            (STATE/'fetch-error.json').unlink(missing_ok=True)
        except Exception as e:
            write(STATE/'fetch-error.json',{'at':now(),'error':str(e)})
            raise
    elif args.action=='tick':
        tick()
    else:
        status()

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
COLLECTED_BRANCH = BRANCH + '-collected'
GIT = ['git', '-c', 'credential.helper=', '-c', 'credential.helper=!git.exe credential-manager']
ENV = dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='never', GCM_GUI_PROMPT='0')
GPU = BASE / 'gpu_experiment_20261206/ngspice44-gpu'
DOCS = ['docs/phase3_4x8_plano_distribuido.md', 'docs/phase3_plano_fechamento_20261124.md', 'docs/memoria_continuidade_sram_20261129.md', 'docs/plano_finalizacao_proposta_20261129.md', 'memory/memory-ip/run_state.md', 'memory/pd/run_state.md']
KINDS = ('public', 'internal', 'ownership')
V7 = BASE / 'leonardo_v7_execution_20261208'
V7_BATCH = V7 / 'build/phase3/compact_sweep_v7_20261208'
V7_MANIFEST_SHA = '482be7850936b30d6be5386a5f9970b6ef763c7f2d557883a3ae95cf26e92911'
V7_PEX_SHA = 'ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9'
V7_EXTERNAL_PILOT = 'TT-25ps-5ff'
V7_SS_BATCH = V7 / 'build/phase3/compact_sweep_v7_ss_nominal_recovery_20261208'
V7_SS_MANIFEST_SHA = '1cebc0a1d78934a007099138cef0906c18cb9c02ed0d4e9b46f6a3b9c16f13c3'
V7_PROBE_BATCH = V7 / 'build/phase3/compact_sweep_v7_ss_probe_revision_20261208'
V7_PROBE_MANIFEST_SHA = 'c061782c13bccee4caa41aa0e5ffd3875cb0362d83ca14fde236f8922292e493'
V7_GRID_BATCH = V7 / 'build/phase3/compact_sweep_v7_ss_probe_grid_20261208'
V7_GRID_MANIFEST_SHA = '6cf009281de0cc9c3bd01f42647e1b9ab0735949e936c6b65147aa00ace473b0'
V7_OMP_BENCH = V7 / 'build/phase3/compact_sweep_v7_omp8_benchmark_retry_20261209'
V7_OMP_BENCH_SHA = '5847841925b977b8cc994f87637037bcfab9664cfbb629ff05ace8c2490439e0'
V7_OMP_BATCH = V7 / 'build/phase3/compact_sweep_v7_omp8_grid_retry_20261209'
V7_OMP_TOOL = ROOT / 'tools/phase3_4x8_v7_openmp_retry.py'
V7_REVIEW = BASE / 'leonardo_review_20261208/compact_reaudit_20261208'
V7_M2_CASES = frozenset(f'TT-{s}ps-{f}ff' for s, f in ((25, 10), (25, 20), (50, 5), (50, 20), (100, 5), (100, 10), (100, 20)))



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
            # Offline observer requires the frozen evidence archive beside the host checkout.
            command([sys.executable, ROOT/f'tools/phase3_p5_{script}_audit.py', run, out])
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
    with (STATE / "checkpoint.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        checkpoint_locked(message)


def checkpoint_locked(message):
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
    with (STATE / "collector.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        collect_locked()
        publish_m2_collection()


def publish_m2_collection():
    data = read(STATE / "m2-collected.json")
    ref = "refs/heads/" + COLLECTED_BRANCH
    tracking = "refs/remotes/origin/" + COLLECTED_BRANCH
    remote = command([*GIT, "ls-remote", "--heads", "origin", ref], cwd=COLLECT, capture=True, timeout=120).strip()
    parents = []
    if remote:
        command([*GIT, "fetch", "--no-tags", "--no-write-fetch-head", "origin", ref + ":" + tracking], cwd=COLLECT, timeout=120)
        prior = json.loads(command(["git", "show", tracking + ":collection.json"], cwd=COLLECT, capture=True))
        if prior == data:
            return
        parents = ["-p", command(["git", "rev-parse", tracking], cwd=COLLECT, capture=True).strip()]
    def git_input(args, payload):
        return subprocess.run(["git", *args], input=payload, cwd=COLLECT, env=ENV, text=True, check=True, stdout=subprocess.PIPE, timeout=120).stdout.strip()
    blob = git_input(["hash-object", "-w", "--stdin"], json.dumps(data, indent=2) + "\n")
    tree = git_input(["mktree"], f"100644 blob {blob}\tcollection.json\n")
    commit = command(["git", "commit-tree", tree, *parents, "-m", "status(phase3): M1 audited worker2 evidence"], cwd=COLLECT, capture=True).strip()
    command([*GIT, "push", "origin", commit + ":" + ref], cwd=COLLECT, timeout=120)


def collect_locked():
    require(not command(['git','status','--porcelain'], cwd=COLLECT,capture=True).strip(), 'Collector checkout dirty')
    target = read(STATE/'m2-remote.json')['sha']
    exchange='exchange/phase3-4x8-worker2'
    families = ('results', 'diagnostics', 'pilot_recovery_20261206', 'pilot_revision_20261206')
    optional = {'write_control_revision_20261206': 'phase3_worker2_write_control_revision_queue.py',
                'write_control_bracket_20261207': 'phase3_worker2_write_control_bracket_queue.py',
                'addr_fixture_revision_v1': 'phase3_worker2_addr_revision_queue.py',
                'v7_tt_results_20261208': 'phase3_worker2_v7_queue.py',
                'v7_a1_reproduction_results_20261209': 'phase3_worker2_v7_a1_reproduction_queue.py',
                'v7_a2_ff_results_20261210': 'phase3_worker2_v7_a2_ff_queue.py',
                'v7_a2_ff_bracket500_results_20261210': 'phase3_worker2_v7_a2_ff_bracket500_queue.py',
                'v7_a2_ff_bracket250_results_20261212': 'phase3_worker2_v7_a2_ff_bracket250_queue.py',
                'v7_a2_ff_bracket125_results_20261212': 'phase3_worker2_v7_a2_ff_bracket125_queue.py',
                'v7_a2_ff_bracket187_results_20261212': 'phase3_worker2_v7_a2_ff_bracket187_queue.py',
                'v7_a2_ff_bracket156_results_20261212': 'phase3_worker2_v7_a2_ff_bracket156_queue.py',
                'v7_a2_ff_data1_results_20261213': 'phase3_worker2_v7_a2_ff_data1_queue.py',
                'v7_a2_ff_data1_bracket156_results_20261213': 'phase3_worker2_v7_a2_ff_data1_bracket156_queue.py',
                'v7_a2_ff_data2_results_20261213': 'phase3_worker2_v7_a2_ff_data2_queue.py',
                'v7_a2_ff_data3_results_20261213': 'phase3_worker2_v7_a2_ff_data3_queue.py',
                'v7_a2_ff_data4_results_20261214': 'phase3_worker2_v7_a2_ff_data4_queue.py',
                'v7_a2_ff_data5_results_20261214': 'phase3_worker2_v7_a2_ff_data5_queue.py',
                'v7_a2_ff_data6_results_20261214': 'phase3_worker2_v7_a2_ff_data6_queue.py',
                'v7_a2_ff_data7_results_20261214': 'phase3_worker2_v7_a2_ff_data7_queue.py',
                'v7_a2_ff_data4_refine_results_20261214': 'phase3_worker2_v7_a2_ff_data4_refine_queue.py',
                'v7_a2_ff_data5_refine_results_20261214': 'phase3_worker2_v7_a2_ff_data5_refine_queue.py',
                'v7_a2_ff_data6_refine_results_20261214': 'phase3_worker2_v7_a2_ff_data6_refine_queue.py',
                'v7_a2_ff_data7_refine_results_20261214': 'phase3_worker2_v7_a2_ff_data7_refine_queue.py',
                'v7_a2_ff_hold_data0_results_20261214': 'phase3_worker2_v7_a2_ff_hold_data0_queue.py',
                'v7_a2_ff_hold_data0_refine_results_20261214': 'phase3_worker2_v7_a2_ff_hold_data0_refine_queue.py',
                'v7_a2_ff_hold_bits_results_20261214': 'phase3_worker2_v7_a2_ff_hold_bits_queue.py'}
    for family in optional:
        if command(['git','ls-tree',target,f'{exchange}/{family}'],cwd=COLLECT,capture=True).strip():
            families += (family,)
    fingerprint={name:command(['git','rev-parse',f'{target}:{exchange}/{name}'],cwd=COLLECT,capture=True).strip() for name in families}
    previous = STATE / 'm2-collected.json'
    if previous.exists():
        data = read(previous)
        if data.get('sha') == target and data.get('evidence_trees') == fingerprint:
            return
    command(['git','switch','--detach',target],cwd=COLLECT)
    # Reuse a successful audit for byte-identical evidence and its collector.
    # A changed or missing receipt tree is independently replayed before recording the new SHA.
    prior = read(previous) if previous.exists() else {}
    old_trees = prior.get('evidence_trees', {})
    old_sha = prior.get('sha')
    def unchanged(family, script):
        if not old_sha or old_trees.get(family) != fingerprint.get(family):
            return False
        try:
            before = command(['git','rev-parse',f'{old_sha}:tools/{script}'], cwd=COLLECT, capture=True).strip()
            after = command(['git','rev-parse',f'{target}:tools/{script}'], cwd=COLLECT, capture=True).strip()
            return before == after
        except subprocess.CalledProcessError:
            return False
    base_collectors = dict(zip(('results','diagnostics','pilot_recovery_20261206','pilot_revision_20261206'),
                           ('phase3_worker2.py','phase3_worker2_queue.py','phase3_worker2_pilot_recovery_queue.py','phase3_worker2_pilot_revision_queue.py')))
    # The historical collectors may depend on one another, so rerun the group on any change.
    scripts = tuple(base_collectors.values()) if not all(unchanged(f, c) for f,c in base_collectors.items()) else ()
    scripts += tuple(script for family, script in optional.items() if family in fingerprint and not unchanged(family, script))
    for script in scripts:
        command([sys.executable, 'tools/'+script,'collect','--target',ROOT],cwd=COLLECT)
    counts={'PASS':0,'FAIL':0,'INCONCLUSIVE':0,'PENDING':384}
    for receipt in (COLLECT/exchange/'results').rglob('receipt.json'):
        verdict=read(receipt)['status']
        counts[verdict]+=1
        counts['PENDING']-=1
    write(previous, {'sha':target,'audited_at':now(),'evidence_trees':fingerprint,'official_counts':counts})
    checkpoint(f'M2 coletada e reauditorada no SHA {target}; campanha oficial continua sujeita ao gate de pilotos.')


def v7_manifest(batch=V7_BATCH):
    path = batch / 'manifest.json'
    if batch == V7_OMP_BATCH:
        activation = read(batch / 'activation.json')
        qualification = V7_OMP_BENCH / 'qualification.json'
        require(read(qualification)['status'] == 'QUALIFIED_OMP8' and activation['qualification_sha256'] == sha(qualification), 'OMP8 qualification identity')
        expected = activation['manifest_sha256']
    else:
        expected = {V7_BATCH: V7_MANIFEST_SHA, V7_SS_BATCH: V7_SS_MANIFEST_SHA,
                    V7_PROBE_BATCH: V7_PROBE_MANIFEST_SHA, V7_GRID_BATCH: V7_GRID_MANIFEST_SHA,
                    V7_OMP_BENCH: V7_OMP_BENCH_SHA}[batch]
    require(sha(path) == expected, 'V7 manifest drift')
    manifest = read(path)
    require(manifest['physical_pex_sha256'] == V7_PEX_SHA, 'V7 PEX drift')
    if batch == V7_OMP_BATCH:
        remaining = set()
        for source in (V7_GRID_BATCH, V7_BATCH):
            for case, entry in v7_manifest(source)['cases'].items():
                if source == V7_BATCH and entry['corner'] != 'FF':
                    continue
                if (source / case / 'audit.zip').is_file():
                    require(v7_review_case(source, case) is not None, f'Prior OMP1 evidence: {case}')
                    continue
                remaining.add(case)
        require(set(manifest['cases']) == remaining, 'OMP8 remaining matrix identity')
    else:
        require(len(manifest['cases']) == ({V7_BATCH: 24, V7_GRID_BATCH: 8}.get(batch, 1)), 'V7 matrix size')
    if batch in (V7_OMP_BENCH, V7_OMP_BATCH):
        require(manifest['openmp']['threads'] == 8 and manifest['openmp']['monitor_sha256'] == sha(V7_OMP_TOOL), 'OMP8 monitor identity')
    if batch == V7_OMP_BATCH:
        require(manifest['openmp']['benchmark_qualification_sha256'] == activation['qualification_sha256'], 'OMP8 grid qualification identity')
    return manifest


def v7_status(batch=V7_BATCH):
    manifest = v7_manifest(batch)
    rows = {}
    for case, entry in manifest['cases'].items():
        run = batch / case / entry['corner']
        if (run.parent / 'audit.zip').is_file():
            rows[case] = read(run / 'receipt.json')['status']
        elif (run / 'simulation.json').is_file():
            rows[case] = 'COMPLETED_UNAUDITED'
        elif (run / 'attempt.json').is_file():
            rows[case] = 'ATTEMPT'
        elif case == V7_EXTERNAL_PILOT:
            rows[case] = 'RESERVED_M2_REPRODUCTION' if (STATE/'m2-v7-a1-reproduction.json').exists() else 'EXTERNAL_RECEIPT_PENDING'
        elif batch == V7_BATCH and case in V7_M2_CASES:
            rows[case] = 'RESERVED_M2_HANDOFF'
        elif batch == V7_BATCH and entry['corner'] == 'SS':
            rows[case] = 'HELD_PROBE_REVIEW'
        else:
            rows[case] = 'PREPARED'
    report = {'manifest_sha256': sha(batch / 'manifest.json'), 'pex_sha256': V7_PEX_SHA,
              'image': manifest['image'], 'cases': rows, 'owner': 'M1', 'liberty_eligible': False}
    if batch == V7_BATCH:
        remote = read(STATE / 'm2-remote.json') if (STATE / 'm2-remote.json').exists() else {}
        live = remote.get('live') or {}
        allocated = live.get('v7_tt') or {}
        report.update(owner='M1_SS_FF / M2_TT', m2_handoff=live.get('state') if allocated else 'TT_RESERVED_PENDING_ACTIVATION', m2_tt_reported=allocated)
    return report


def v7_review_case(batch_root, case):
    entry = v7_manifest(batch_root)['cases'][case]
    run = batch_root / case / entry['corner']
    if not (run / 'receipt.json').is_file() or read(run / 'simulation.json')['status'] != 'COMPLETED':
        return
    suffix = {V7_PROBE_BATCH: '-probe-revision', V7_GRID_BATCH: '-probe-revision',
              V7_OMP_BENCH: '-omp8-benchmark', V7_OMP_BATCH: '-omp8-grid'}.get(batch_root, '')
    out = V7_REVIEW / f'{case}{suffix}.json'
    if not out.exists():
        command([sys.executable, V7 / 'tools/phase3/review_compact_sweep.py',
                 '--batch', batch_root, '--case', case, '--out', out])
    report = read(out)
    receipt = read(run / 'receipt.json')
    expected = {'manifest': sha(batch_root / 'manifest.json'),
                'receipt': sha(run / 'receipt.json'),
                'analysis': sha(run / 'analysis.json'),
                'waveform': sha(run / 'waveform.dat')}
    require(report['source_sha256'] == expected, 'V7 review provenance mismatch')
    require(all(receipt['files'][name] == expected[key] for name, key in
                (('analysis.json', 'analysis'), ('waveform.dat', 'waveform'))), 'V7 sealed evidence mismatch')
    return report


def v7_cpu_step(batch_root):
    manifest = v7_manifest(batch_root)
    batch = '/work/' + batch_root.relative_to(V7).as_posix()
    docker = ['docker', 'run', '--rm', '--pull', 'never', '--network', 'none',
              '--mount', f'type=bind,source={V7},target=/work', '-w', '/work',
              '--user', f'{os.getuid()}:{os.getgid()}', '--entrypoint', 'python3']
    image = manifest['image']
    offline = [*docker, image, '-B', 'tools/phase3/compact_sweep.py']
    ordered = sorted(manifest['cases'], key=lambda case: (
        {'SS': 0, 'TT': 1, 'FF': 2}[manifest['cases'][case]['corner']],
        manifest['cases'][case]['slew_ps'], manifest['cases'][case]['load_ff']))
    for case in ordered:
        if case == V7_EXTERNAL_PILOT:
            continue  # External pilot or separately allocated M2 reproduction.
        entry = manifest['cases'][case]
        run = batch_root / case / entry['corner']
        if (run.parent / 'audit.zip').is_file():
            v7_review_case(batch_root, case)
            continue
        if batch_root == V7_BATCH and (case in V7_M2_CASES or entry['corner'] == 'SS') and not (run / 'simulation.json').is_file():
            continue  # TT reserved for M2; old SS awaits the reviewed probe revision.
        command(['docker', 'image', 'inspect', image], capture=True)
        with (BASE / '.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            command([*offline, 'check', batch, '--case', case])
            if not (run / 'simulation.json').is_file():
                if any((run / name).exists() for name in ('attempt.json', 'ngspice.log', 'waveform.dat', 'currents.dat')):
                    continue  # Preserve interrupted evidence for explicit recovery.
                import shutil
                require(shutil.disk_usage(V7).free >= 24 * 2**30, 'V7 disk reserve')
                available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))
                require(available >= 4 * 2**20, 'V7 requires 4 GiB available RAM')
                threads = manifest.get('openmp', {}).get('threads', 1)
                monitor = ['tools/strongarm_nominal/monitor.py']
                mounts = []
                if threads == 8:
                    mounts = ['--mount', f'type=bind,source={V7_OMP_TOOL},target=/opt/phase3_omp.py,readonly']
                    monitor = ['/opt/phase3_omp.py', 'monitor']
                command([*docker[:-2], *mounts, '--init', '--cpus', str(threads), '--memory', '3g', '--memory-swap', '3584m',
                         '--entrypoint', 'python3', image, '-B', *monitor,
                         f'{batch}/{case}/{entry["corner"]}'])
            require((run / 'simulation.json').is_file(), f'V7 simulator receipt missing: {case}')
            command([*offline, 'analyze', batch, '--case', case])
            result = read(run / 'receipt.json')
            simulation = read(run / 'simulation.json')
            require(result['candidate'] == V7_PEX_SHA, 'V7 receipt identity')
            review = v7_review_case(batch_root, case)
            checkpoint(f'M1 v7 {case}: {result["status"]}, exit {simulation["returncode"]}, tempo {simulation["elapsed_s"]:.2f} s; recibo SHA256 {sha(run / "receipt.json")}, ZIP SHA256 {sha(run.parent / "audit.zip")}; reauditoria {review["coverage"] if review else "indisponível"}.')
            return True
    return False


def v7_probe_grid_eligible():
    run = V7_PROBE_BATCH / 'SS-50ps-10ff' / 'SS'
    if not (run.parent / 'audit.zip').is_file():
        return False
    review = v7_review_case(V7_PROBE_BATCH, 'SS-50ps-10ff')
    if not review:
        return False
    checks = review['functional_checks']
    low_enable = [r for r in review['measurements'] if r['metric'] == 'tDATA_ENABLE' and r.get('cycle') in (15, 16, 17)]
    return (review['status'] == 'OBSERVED' and len(checks) == 49
            and all(c['pass_'] for c in checks) and len(low_enable) == 24
            and all(r['status'] == 'PASS' and r['value'] is not None for r in low_enable)
            and sum(review['coverage'].values()) == 548
            and set(review['coverage']) <= {'PASS', 'ALREADY_VALID'})


def v7_openmp_qualified():
    qualification = V7_OMP_BENCH / 'qualification.json'
    run = V7_OMP_BENCH / 'SS-50ps-10ff/SS'
    if not qualification.exists():
        if not (run.parent / 'audit.zip').is_file() or read(run / 'simulation.json')['status'] != 'COMPLETED':
            write(qualification, {'status':'KEEP_OMP1', 'reason':'Benchmark interrupted or incomplete; preserve attempt',
                                  'simulation_sha256':sha(run / 'simulation.json') if (run / 'simulation.json').is_file() else None})
        else:
            command([sys.executable, V7_OMP_TOOL, 'qualify'])
        checkpoint(f'V7 OpenMP benchmark: {read(qualification)}; recibo SHA256 {sha(qualification)}.')
    if read(qualification)['status'] != 'QUALIFIED_OMP8':
        return False
    if not (V7_OMP_BATCH / 'manifest.json').is_file():
        command([sys.executable, V7_OMP_TOOL, 'qualify'])
    activation = V7_OMP_BATCH / 'activation.json'
    expected = {'manifest_sha256':sha(V7_OMP_BATCH / 'manifest.json'), 'qualification_sha256':sha(qualification)}
    if activation.exists():
        require(read(activation) == expected, 'OMP8 grid activation drift')
    else:
        write(activation, expected)
        checkpoint(f'Grade SS/FF OMP8 versionada e liberada após equivalência integral e ganho: manifesto {expected["manifest_sha256"]}.')
    return True


def cpu_step():
    require((V7_BATCH / 'manifest.json').is_file(), 'V7 active campaign manifest missing; execution blocked')
    for case, entry in v7_manifest(V7_BATCH)['cases'].items():
        if (V7_BATCH / case / 'audit.zip').is_file():
            v7_review_case(V7_BATCH, case)
    if v7_cpu_step(V7_PROBE_BATCH):
        return True
    if v7_probe_grid_eligible():
        rejection = V7_OMP_BENCH / 'activation-error.json'
        use_omp8 = False
        if not rejection.exists():
            try:
                if not (V7_OMP_BENCH / 'qualification.json').exists():
                    if v7_cpu_step(V7_OMP_BENCH):
                        return True
                use_omp8 = v7_openmp_qualified()
            except Exception as error:
                if busy() or (V7_OMP_BATCH / 'activation.json').exists():
                    raise
                write(rejection, {'at':now(), 'status':'KEEP_OMP1', 'reason':str(error)})
                checkpoint(f'Benchmark OMP8 indisponível: {error}; manter grade CPU1, preservar tentativa.')
        if use_omp8:
            if v7_cpu_step(V7_OMP_BATCH):
                return True
            require(all(v == 'OBSERVED' for v in v7_status(V7_OMP_BATCH)['cases'].values()), 'A1 OMP8 grid requires review')
            from phase3_4x8_v7_a2_bracket import DECISION, step as bracket_step
            if DECISION.exists():
                if bracket_step():
                    return True
                from phase3_4x8_v7_a2_ss_queue import step as ss_step
                if ss_step():
                    return True
                from phase3_4x8_v7_snm import step as snm_step
                if snm_step():
                    return True
                from phase3_4x8_v7_a2_ss_bracket import step as ss_bracket_step
                if ss_bracket_step():
                    return True
                from phase3_4x8_v7_snm_retry import step as snm_retry_step
                if snm_retry_step():
                    return True
                from phase3_4x8_v7_static_power import step as static_power_step
                if static_power_step():
                    return True
                from phase3_4x8_v7_snm_fine import step as snm_fine_step
                if snm_fine_step():
                    return True
                from phase3_4x8_v7_hold_queue_v2 import ADMISSION as hold_admission, step as hold_step
                if hold_admission.exists() and hold_step():
                    checkpoint('M1 hold SS DATA0 v2: nova observação produzida; conferir recibo e fronteira antes do próximo offset.')
                    return True
                from phase3_4x8_v7_hold_bracket import step as hold_bracket_step
                if hold_bracket_step():
                    return True
                from phase3_4x8_v7_a3_queue import ADMISSION as a3_admission, step as a3_step
                from phase3_4x8_v7_a3_low_width import REVIEW as a3_review, step as a3_low_step
                if a3_review.exists():
                    if a3_low_step():
                        return True
                elif a3_admission.exists() and a3_step():
                    return True
                from phase3_4x8_v7_a3_high9_queue import ADMISSION as high9_admission, step as high9_step
                if high9_admission.exists() and high9_step():
                    return True
                from phase3_4x8_v7_a3_high85_queue import ADMISSION as high85_admission, step as high85_step
                if high85_admission.exists() and high85_step():
                    return True
                from phase3_4x8_v7_a3_high825_queue import ADMISSION as high825_admission, step as high825_step
                from phase3_4x8_v7_a3_high8375_queue import ADMISSION as high8375_admission, step as high8375_step
                from phase3_4x8_v7_a3_combined85low8_queue import ADMISSION as combined85low8_admission, step as combined85low8_step
                if combined85low8_admission.exists():
                    if combined85low8_step():
                        return True
                    from phase3_4x8_v7_a3_cross_corner import ADMISSION as cross_admission, step as cross_step
                    if cross_admission.exists() and cross_step():
                        return True
                elif high8375_admission.exists():
                    if high8375_step():
                        return True
                elif high825_admission.exists() and high825_step():
                    return True
                from phase3_4x8_v7_a2_ss_data1_queue import ADMISSION as data1_admission, step as data1_step
                if data1_admission.exists():
                    if data1_step():
                        return True
                    from phase3_4x8_v7_a2_ss_data1_bracket import step as data1_bracket_step
                    if data1_bracket_step():
                        return True
                from phase3_4x8_v7_a2_ss_data2_queue import ADMISSION as data2_admission, step as data2_step
                if data2_admission.exists():
                    if data2_step():
                        return True
                    from phase3_4x8_v7_a2_ss_data2_bracket import step as data2_bracket_step
                    if data2_bracket_step():
                        return True
                from importlib import import_module
                for bit in range(3, 8):
                    queue = import_module(f'phase3_4x8_v7_a2_ss_data{bit}_queue')
                    if queue.ADMISSION.exists():
                        if queue.step():
                            return True
                        bracket = import_module(f'phase3_4x8_v7_a2_ss_data{bit}_bracket')
                        if bracket.step():
                            return True
                from phase3_4x8_v7_hold_bits import PLAN as hold_bits_plan, step as hold_bits_step
                if hold_bits_plan.exists() and hold_bits_step():
                    return True
                return False
            from phase3_4x8_v7_a2_queue import step
            return step()
        if v7_cpu_step(V7_GRID_BATCH):
            return True
    return v7_cpu_step(V7_BATCH)


def historical_v6_cpu_step():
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
    for corner in ('FF', 'TT', 'SS'):
        run = BASE / 'p5_b_nominal_sense_current_probe_20261205' / corner
        report = run / 'sense-current-audit.json'
        if report.exists():
            verify_sim(run)
            data = read(report)
            require(data['status'] == 'DIAGNOSTIC_ONLY' and data['point']['observed']['receipt_sha256'] == sha(run/'simulation.json'), f'Sense diagnostic provenance mismatch: {run}')
            continue
        if not (run/'simulation.json').exists():
            require((run/'preflight.json').exists(), f'Missing sense diagnostic preflight: {run}')
            require(not any((run/n).exists() for n in ('attempt.json','ngspice.log','waveform.dat','currents.dat')), f'Interrupted sense diagnostic: {run}')
            command([EDA,'python3','tools/phase3_p5_nominal_sense_current_probe.py','run',corner])
        receipt = verify_sim(run)
        command([EDA, 'python3', 'tools/phase3_p5_nominal_sense_current_audit.py',
                 corner, '/work/' + str(report.relative_to(ROOT))])
        data = read(report)
        require(data['status'] == 'DIAGNOSTIC_ONLY' and data['point']['observed']['receipt_sha256'] == sha(run/'simulation.json'), f'Sense diagnostic provenance mismatch: {run}')
        checkpoint(f'M1-06 sense current {corner}: diagnóstico auditado, simulação SHA256 {sha(run/"simulation.json")}, auditoria SHA256 {sha(report)}, exit {receipt["returncode"]}; {len(data["point"]["lanes"])} lanes. Preservar qualificação provisória.')
        return True
    for case in ('mode', 'din', 'pass_control'):
        run = BASE / 'p5_capture_input_diagnostic_20261208_v2' / case
        report = run / 'capture-audit.json'
        if report.exists():
            verify_sim(run)
            data = read(report)
            require(data['status'] == 'DIAGNOSTIC_ONLY' and data['receipt_sha256'] == sha(run/'simulation.json'), f'Capture diagnostic provenance mismatch: {run}')
            continue
        require((run/'preflight.json').is_file(), f'Missing capture diagnostic preflight: {run}')
        if not (run/'simulation.json').exists():
            require(not any((run/n).exists() for n in ('attempt.json','ngspice.log','waveform.dat','currents.dat')), f'Interrupted capture diagnostic: {run}')
            command([EDA, 'python3', 'tools/phase3_p5_capture_input_diagnostic.py', 'run', case])
        receipt = verify_sim(run)
        command([EDA, 'python3', 'tools/phase3_p5_capture_input_audit.py', case])
        data = read(report)
        require(data['status'] == 'DIAGNOSTIC_ONLY' and data['receipt_sha256'] == sha(run/'simulation.json'), f'Capture diagnostic provenance mismatch: {run}')
        checkpoint(f'M1-06 captura {case}: simulação SHA256 {sha(run/"simulation.json")}, auditoria SHA256 {sha(report)}, exit {receipt["returncode"]}; {len(data["cycles"])} ciclos, referência idêntica={data["reference_comparison"]["exact_common_waveforms"]}.')
        return True
    return False


def gpu_step():
    # Preserve CPU characterization priority until the OpenMP benchmark is resolved.
    if not any((V7_OMP_BENCH / name).is_file() for name in ('qualification.json', 'activation-error.json')):
        return False
    runner = ROOT / 'tools/phase3_4x8_v7_gpu_startup.py'
    out = GPU / 'v7-ss-startup-pair-20261209'
    receipt = out / 'comparison-receipt.json'
    if receipt.exists() or any((out / mode / 'attempt.json').exists() for mode in ('cpu', 'gpu')):
        return False
    require(runner.is_file(), 'V7 GPU diagnostic runner missing')
    preflight = out / 'diagnostic_preflight.json'
    environment = read(out / 'environment-check.json')
    require(sha(preflight) == '37f72632d7d2d2a5f5bd2143974dde4209a36d2fd5e9617964be3d6378d03b2f', 'V7 GPU preflight identity')
    require(environment['status'] == 'PASS' and environment['models_verified'] == 319 and environment['preflight_sha256'] == sha(preflight), 'V7 GPU environment identity')
    command([sys.executable, runner, 'run'])
    result = read(receipt)
    require(result['candidate'] == V7_PEX_SHA and result['gpu_official_weight'] == 0 and result['qualification'] == 'DIAGNOSTIC_ONLY', 'V7 GPU diagnostic receipt identity')
    checkpoint(f'GPU v7 startup CPU/cuDSS: {result["status"]}; recibo SHA256 {sha(receipt)}; peso oficial zero.')
    return True


def historical_v6_gpu_step():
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
    ir0 = GPU/'sram4x8-ss-startup-recovery-ir0-20261207'
    ir0_runner = ROOT/'tools/phase3_4x8_gpu_ir0.py'
    if ir0_runner.is_file() and (ir0/'diagnostic_preflight.json').is_file() and not (ir0/'attempt.json').exists():
        command([sys.executable, ir0_runner])
        receipt = ir0/'comparison-receipt.json'
        result = read(receipt)
        checkpoint(f'GPU IR0 startup diagnóstico: {result["status"]}; CPU {result["cpu_wall_s"]} s, GPU IR0 {result["wall_s"]} s, GPU IR2 {result["gpu_ir2_wall_s"]} s; recibo SHA256 {sha(receipt)}; peso oficial GPU zero.')
        return True
    adaptive = GPU/'sram4x8-ss-startup-adaptive-20261207'
    adaptive_runner = ROOT/'tools/phase3_4x8_gpu_adaptive.py'
    if adaptive_runner.is_file() and (adaptive/'diagnostic_preflight.json').is_file() and not (adaptive/'attempt.json').exists():
        command([sys.executable, adaptive_runner])
        receipt = adaptive/'comparison-receipt.json'
        result = read(receipt)
        checkpoint(f'GPU refinamento adaptativo startup diagnóstico: {result["status"]}; tempo {result["wall_s"]} s; recibo SHA256 {sha(receipt)}; peso oficial GPU zero.')
        return True
    optimized = GPU/'sram4x8-ss-startup-optimized-20261207'
    optimized_runner = ROOT/'tools/phase3_4x8_gpu_optimized.py'
    if optimized_runner.is_file() and (optimized/'diagnostic_preflight.json').is_file() and not (optimized/'attempt.json').exists():
        command([sys.executable, optimized_runner])
        receipt = optimized/'comparison-receipt.json'
        result = read(receipt)
        checkpoint(f'GPU otimização startup diagnóstico: {result["status"]}; tempo {result.get("wall_s")} s; CPU/GPU {result.get("cpu_over_gpu")}; adaptativo/otimizado {result.get("adaptive_over_optimized")}; replay SHA256 {result.get("replay_timing_receipt_sha256")}; recibo SHA256 {sha(receipt)}; peso oficial GPU zero.')
        return True
    ordering = GPU/'sram4x8-matrix-ordering-20261208'
    ordering_runner = ROOT/'tools/phase3_4x8_gpu_ordering.py'
    if ordering_runner.is_file() and (ordering/'diagnostic_preflight.json').is_file() and not (ordering/'attempt.json').exists():
        command([sys.executable, ordering_runner])
        receipt = ordering/'comparison-receipt.json'
        result = read(receipt)
        checkpoint(f'GPU replay de ordenação: {result["status"]}; recibo SHA256 {sha(receipt)}; peso oficial GPU zero.')
        return True
    pivot = GPU/'sram4x8-matrix-pivot-20261208'
    pivot_runner = ROOT/'tools/phase3_4x8_gpu_pivot.py'
    if pivot_runner.is_file() and (pivot/'diagnostic_preflight.json').is_file() and not (pivot/'attempt.json').exists():
        command([sys.executable, pivot_runner])
        receipt = pivot/'comparison-receipt.json'
        result = read(receipt)
        checkpoint(f'GPU replay de pivotamento: {result["status"]}; recibo SHA256 {sha(receipt)}; peso oficial GPU zero.')
        return True
    pivot_startup = GPU/'sram4x8-ss-startup-pivot001-20261208'
    pivot_startup_runner = ROOT/'tools/phase3_4x8_gpu_pivot_startup.py'
    if (pivot_startup_runner.is_file() and (pivot_startup/'diagnostic_preflight.json').is_file()
            and not (pivot_startup/'comparison-receipt.json').exists()
            and (not (pivot_startup/'attempt.json').exists() or (pivot_startup/'docker-exitcode.txt').is_file())):
        command([sys.executable, pivot_startup_runner])
        receipt = pivot_startup/'comparison-receipt.json'
        result = read(receipt)
        checkpoint(f'GPU startup pivot 0.01: {result["status"]}; tempo {result.get("wall_s")} s; CPU/GPU {result.get("cpu_over_gpu")}; recibo SHA256 {sha(receipt)}; peso oficial GPU zero.')
        return True
    pivot_full = GPU/'sram4x8-ss-full-pivot001-20261208'
    pivot_full_runner = ROOT/'tools/phase3_4x8_gpu_pivot_full.py'
    if (pivot_full_runner.is_file() and (pivot_full/'diagnostic_preflight.json').is_file()
            and not (pivot_full/'comparison-receipt.json').exists()
            and (not (pivot_full/'attempt.json').exists() or (pivot_full/'docker-exitcode.txt').is_file())):
        command([sys.executable, pivot_full_runner])
        receipt = pivot_full/'comparison-receipt.json'
        result = read(receipt)
        checkpoint(f'GPU CSb SS 166,95 ns pivot 0.01: {result["status"]}; tempo {result.get("wall_s")} s; CPU/GPU {result.get("cpu_over_gpu")}; recibo SHA256 {sha(receipt)}; peso oficial GPU zero.')
        return True
    pivot_refine = GPU/'sram4x8-matrix-pivot-refine-20261208'
    pivot_refine_runner = ROOT/'tools/phase3_4x8_gpu_pivot_refine.py'
    if (pivot_refine_runner.is_file() and (pivot_refine/'diagnostic_preflight.json').is_file()
            and not (pivot_refine/'attempt.json').exists()):
        command([sys.executable, pivot_refine_runner])
        receipt = pivot_refine/'comparison-receipt.json'
        result = read(receipt)
        checkpoint(f'GPU refinamento de pivotamento: {result["status"]}; candidatos mais rápidos com residual válido {result.get("faster_residual_passing_modes")}; recibo SHA256 {sha(receipt)}; peso oficial GPU zero.')
        return True
    return False


def log_progress_ns(run):
    log = run / 'ngspice.log'
    if log.is_file():
        with log.open('rb') as stream:
            stream.seek(max(0, stream.seek(0, 2) - 65536))
            matches = re.findall(rb'Reference value\s*:\s*([0-9.eE+-]+)', stream.read())
        if matches:
            return float(matches[-1]) * 1e9
    return None


def status():
    rows = []
    for case in cases():
        run, out = paths(case)
        state = 'AUDITED' if (out/'audit-receipt.json').exists() else 'COMPLETED_UNAUDITED' if (run/'simulation.json').exists() else 'ATTEMPT' if (run/'attempt.json').exists() else 'PREPARED'
        row = {'case':str(run.relative_to(ROOT)), 'state':state}
        if state == 'COMPLETED_UNAUDITED':
            receipt = read(run/'simulation.json')
            if receipt['status'] != 'COMPLETED':
                row.update(state='INTERRUPTED_OR_INCONCLUSIVE', progress_ns=receipt.get('last_progress_ns'))
        if state == 'ATTEMPT':
            progress = log_progress_ns(run)
            if progress is not None:
                row['progress_ns'] = progress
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
    for key, name in (('ir0', 'sram4x8-ss-startup-recovery-ir0-20261207'),
                      ('adaptive', 'sram4x8-ss-startup-adaptive-20261207'),
                      ('optimized', 'sram4x8-ss-startup-optimized-20261207'),
                      ('ordering', 'sram4x8-matrix-ordering-20261208'),
                      ('pivot', 'sram4x8-matrix-pivot-20261208'),
                      ('pivot_startup', 'sram4x8-ss-startup-pivot001-20261208'),
                      ('pivot_full', 'sram4x8-ss-full-pivot001-20261208'),
                      ('pivot_refine', 'sram4x8-matrix-pivot-refine-20261208')):
        out = GPU/name
        receipt = out/'comparison-receipt.json'
        exitcode = out/'exitcode.txt'
        if receipt.is_file():
            data = read(receipt)
            gpu[key] = {k:data[k] for k in ('status','wall_s','exitcode','cpu_over_gpu','adaptive_calls_by_ir','adaptive_over_optimized','replay_timing_receipt_sha256') if k in data}
        elif (out/'attempt.json').is_file():
            gpu[key] = {'state': 'ATTEMPT', 'exitcode': exitcode.read_text().strip() if exitcode.is_file() else None}
        elif (out/'diagnostic_preflight.json').is_file():
            gpu[key] = 'PREPARED'
    sense = {}
    sense_progress = {}
    for corner in ('FF', 'TT', 'SS'):
        run = BASE/'p5_b_nominal_sense_current_probe_20261205'/corner
        sense[corner] = 'AUDITED_DIAGNOSTIC' if (run/'sense-current-audit.json').is_file() else 'COMPLETED_UNAUDITED' if (run/'simulation.json').is_file() else 'ATTEMPT' if (run/'attempt.json').is_file() else 'PREPARED'
        if sense[corner] == 'ATTEMPT':
            progress = log_progress_ns(run)
            if progress is not None:
                sense_progress[corner] = {'progress_ns': progress, 'target_ns': 370.0}
    memory = {line.split(':')[0]: int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemAvailable:', 'SwapFree:', 'SwapTotal:'))}
    processes=subprocess.run(['ps','-C','ngspice,magic,netgen','-o','pid,etime,pcpu,rss,comm'],text=True,capture_output=True).stdout
    report = {'resources_kib':memory,'cpu_threads':os.cpu_count(),'processes':processes,'updated_at':now(),'host':socket.gethostname(),'eda_busy':busy(),'cpu':rows,'sense_current_diagnostics':sense,'gpu':gpu,'gpu_official_weight':0,'m2':m2,'qualification':'NOT_CHARACTERIZED','signoff_achieved':False,'last_scheduler_result':read(STATE/'last-tick.json') if (STATE/'last-tick.json').exists() else None,'errors':{k:read(STATE/f'{k}-error.json') for k in ('cpu','gpu','collector','fetch') if (STATE/f'{k}-error.json').exists()}}
    if (V7_BATCH / 'manifest.json').is_file():
        report['v7'] = v7_status()
        report['v7_ss_nominal_recovery'] = v7_status(V7_SS_BATCH)
        report['v7_ss_probe_revision'] = v7_status(V7_PROBE_BATCH)
        report['v7_ss_probe_grid'] = v7_status(V7_GRID_BATCH)
        report['v7_ss_probe_grid']['execution_eligible'] = v7_probe_grid_eligible()
        report['v7_m2_reserved_cases'] = sorted(V7_M2_CASES)
        report['v7_omp8_benchmark'] = v7_status(V7_OMP_BENCH)
        report['v7_omp8_benchmark']['execution_eligible'] = report['v7_ss_probe_grid']['execution_eligible']
        if (V7_OMP_BENCH / 'qualification.json').is_file():
            report['v7_omp8_benchmark']['qualification'] = read(V7_OMP_BENCH / 'qualification.json')
        if (V7_OMP_BENCH / 'activation-error.json').is_file():
            report['v7_omp8_benchmark']['activation_error'] = read(V7_OMP_BENCH / 'activation-error.json')
        if (V7_OMP_BATCH / 'activation.json').is_file():
            report['v7_omp8_grid'] = v7_status(V7_OMP_BATCH)
        from phase3_4x8_v7_a2_queue import status as a2_status
        report['v7_a2'] = a2_status()
        from phase3_4x8_v7_a2_bracket import status as bracket_status
        report['v7_a2_bracket'] = bracket_status()
        from phase3_4x8_v7_a2_ss_queue import status as ss_status
        report['v7_a2_ss'] = ss_status()
        from phase3_4x8_v7_a2_ss_bracket import status as ss_bracket_status
        report['v7_a2_ss_bracket'] = ss_bracket_status()
        from phase3_4x8_v7_a2_ss_data2_queue import ADMISSION as data2_admission, status as data2_status, OUT as data2_out
        if data2_admission.exists():
            from phase3_4x8_v7_a2_ss_data2_bracket import status as data2_bracket_status
            report['v7_a2_ss_data2'] = data2_status()
            report['v7_a2_ss_data2']['progress_ns'] = {name: log_progress_ns(data2_out/name/'SS') for name, state in report['v7_a2_ss_data2']['cases'].items() if state == 'ATTEMPT'}
            report['v7_a2_ss_data2_bracket'] = data2_bracket_status()
        from importlib import import_module
        for bit in range(3, 8):
            queue = import_module(f'phase3_4x8_v7_a2_ss_data{bit}_queue')
            if queue.ADMISSION.exists():
                key = f'v7_a2_ss_data{bit}'
                report[key] = queue.status()
                report[key]['progress_ns'] = {name: log_progress_ns(queue.OUT/name/'SS') for name, state in report[key]['cases'].items() if state == 'ATTEMPT'}
                report[key+'_bracket'] = import_module(f'phase3_4x8_v7_a2_ss_data{bit}_bracket').status()
        from phase3_4x8_v7_hold_bits import PLAN as hold_bits_plan, OUT as hold_bits_out
        if hold_bits_plan.exists():
            report['v7_a2_ss_hold_bits'] = {
                f'DATA{bit}': read(hold_bits_out/f'DATA{bit}'/'status.json')
                if (hold_bits_out/f'DATA{bit}'/'status.json').exists()
                else {'status':'PREPARED_PENDING_ADMISSION'} for bit in range(1,8)}
        from phase3_4x8_v7_snm import status as snm_status
        report['v7_snm'] = snm_status()
        from phase3_4x8_v7_snm_retry import status as snm_retry_status
        report['v7_snm_retry'] = snm_retry_status()
        from phase3_4x8_v7_static_power import status as static_power_status
        report['v7_a5_static_power'] = static_power_status()
        from phase3_4x8_v7_snm_fine import status as snm_fine_status
        report['v7_snm_fine'] = snm_fine_status()
        snm_replay = BASE / 'v7_snm_endpoint_replay_20261210' / 'receipt.json'
        if snm_replay.is_file():
            replay = read(snm_replay)
            report['v7_snm_endpoint_replay'] = {key: replay[key] for key in ('status', 'case_count', 'original_measured', 'offline_recovered', 'qualification', 'limitation')}
            report['v7_snm_endpoint_replay']['receipt_sha256'] = sha(snm_replay)
    v7_gpu = GPU / 'v7-ss-startup-pair-20261209'
    if (v7_gpu / 'comparison-receipt.json').is_file():
        gpu['v7_startup'] = read(v7_gpu / 'comparison-receipt.json')
    elif any((v7_gpu / mode / 'attempt.json').is_file() for mode in ('cpu', 'gpu')):
        gpu['v7_startup'] = {'status': 'ATTEMPT'}
    else:
        gpu['v7_startup'] = {'status': 'PREPARED_WAITING_OMP_BENCHMARK'}
    m2_retired = bool(m2.get('live') and str(m2['live'].get('state', '')).startswith(('RUNNING_V7', 'V7_TT_COMPLETE', 'V7_A2_FF')))
    if m2_retired:
        m2['v6_cancelled_unexecuted'] = (m2.get('sealed_receipts') or {}).get('PENDING')
        m2['official_gate'] = 'V6_RETIRED_V7_ACTIVE'
    report['campaign_policy'] = {'active': 'v7', 'v6_m1': 'RETIRED', 'v6_m2': 'RETIRED' if m2_retired else 'DRAIN_PENDING_CONFIRMATION', 'gpu_v6': 'RETIRED', 'gpu_v7': gpu['v7_startup']['status'], 'gpu_official_weight': 0}
    report['m1_pause'] = read(STATE/'m1-pause.json') if (STATE/'m1-pause.json').exists() else None
    report['sense_current_progress'] = sense_progress
    capture = {}
    for case in ('mode', 'din', 'pass_control'):
        run = BASE/'p5_capture_input_diagnostic_20261208_v2'/case
        state = 'AUDITED_DIAGNOSTIC' if (run/'capture-audit.json').is_file() else 'COMPLETED_UNAUDITED' if (run/'simulation.json').is_file() else 'ATTEMPT' if (run/'attempt.json').is_file() else 'PREPARED' if (run/'preflight.json').is_file() else 'PENDING_PREPARATION'
        capture[case] = {'state':state}
        if state == 'ATTEMPT':
            capture[case]['progress_ns'] = log_progress_ns(run)
    report['capture_input_diagnostics'] = capture
    write(STATE/'status.json',report)
    lines = [f'# SRAM 4×8 — {report["updated_at"]}', f'CPU M1 v6 (histórico): {sum(r["state"]=="AUDITED" for r in rows)}/{len(rows)} auditados; EDA ocupado={report["eda_busy"]}', *[f'- {r["case"]}: {r["state"]} {r.get("progress_ns", "")} ns' for r in rows if r['state'] in ('ATTEMPT','COMPLETED_UNAUDITED','INTERRUPTED_OR_INCONCLUSIVE')], f'M1-06 sense current: {sense}', f'GPU RTX 3060: {gpu}; peso oficial 0', f'M2: remoto {m2["remote_sha"]}; evidência auditada {m2["sha"]}; {m2["sealed_receipts"]}; heartbeat={m2["live"] if m2["live"] else "indisponível"}; idade={m2.get("heartbeat_age_minutes","?")} min', f'Último tick: {report["last_scheduler_result"]}', f'Bloqueios/erros: {report["errors"]}', 'NOT_CHARACTERIZED | signoff_achieved=false']
    lines.insert(1, f'Campanha ativa v7; política: {report["campaign_policy"]}')
    if report['m1_pause']:
        lines.insert(1, 'M1 PAUSADA POR SOLICITAÇÃO DO USUÁRIO; retomada somente mediante autorização explícita. Heartbeat M2 é a última coleta armazenada.')
    for corner, progress in sense_progress.items():
        lines.insert(3, f'M1-06 {corner}: {progress["progress_ns"]:.3f}/{progress["target_ns"]:.0f} ns')
    lines.insert(3, f'M1-06 capture inputs: {capture}')
    if 'v7' in report:
        lines.insert(2, f'V7: {report["v7"]}')
        lines.insert(3, f'V7 SS nominal: {report["v7_ss_nominal_recovery"]}')
        lines.insert(4, f'V7 SS grade revisada: {report["v7_ss_probe_grid"]}')
        lines.insert(4, f'V7 SS piloto revisado: {report["v7_ss_probe_revision"]}')
        lines.insert(5, f'V7 TT reservado M2: {report["v7_m2_reserved_cases"]}')
        lines.insert(6, f'V7 benchmark OpenMP8: {report["v7_omp8_benchmark"]}')
        if 'v7_omp8_grid' in report:
            lines.insert(7, f'V7 grade OpenMP8: {report["v7_omp8_grid"]}')
    if 'v7_a2' in report:
        lines.insert(8, f'V7 A2 piloto: {report["v7_a2"]}')
        lines.insert(9, f'V7 A2 bracket: {report["v7_a2_bracket"]}')
        lines.insert(10, f'V7 A2 SS: {report["v7_a2_ss"]}')
        lines.insert(11, f'V7 A2 SS bracket: {report["v7_a2_ss_bracket"]}')
        if 'v7_a2_ss_data2' in report:
            lines.append(f'V7 A2 SS DATA2: {report["v7_a2_ss_data2"]}')
            lines.append(f'V7 A2 SS DATA2 bracket: {report["v7_a2_ss_data2_bracket"]}')
        for bit in range(3, 8):
            key = f'v7_a2_ss_data{bit}'
            if key in report:
                lines.append(f'V7 A2 SS DATA{bit}: {report[key]}')
                lines.append(f'V7 A2 SS DATA{bit} bracket: {report[key+"_bracket"]}')
        lines.insert(12, f'V7 SNM: {report["v7_snm"]}')
        lines.insert(13, f'V7 SNM retry: {report["v7_snm_retry"]}')
        lines.insert(14, f'V7 A5 static power: {report["v7_a5_static_power"]}')
        if 'v7_snm_endpoint_replay' in report:
            lines.insert(15, f'V7 SNM endpoint replay: {report["v7_snm_endpoint_replay"]}')
        lines.insert(16, f'V7 SNM fine: {report["v7_snm_fine"]}')
    atomic(STATE/'status.md','\n'.join(lines)+'\n')
    lines.append(f'Recursos M1: {memory}; threads={os.cpu_count()}')
    lines.append(processes)
    dashboard='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta http-equiv="refresh" content="30"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SRAM 4×8 — Workers</title><style>body{font:16px system-ui;margin:2rem;max-width:1100px;background:#f6f7fa;color:#182536}pre{white-space:pre-wrap;overflow-wrap:anywhere;padding:1.5rem;background:white;border:1px solid #d7dee8;border-radius:12px;line-height:1.65}</style><h1>SRAM 4×8 — Workers</h1><p>Atualização automática a cada 30 segundos.</p><pre>'+html.escape('\n'.join(lines))+'</pre></html>'
    if report['m1_pause']:
        dashboard = dashboard.replace('<meta http-equiv="refresh" content="30">', '').replace('Atualização automática a cada 30 segundos.', 'Snapshot da pausa; atualização automática desativada.')
    atomic(STATE/'status.html',dashboard)
    print('\n'.join(lines))


def tick():
    with (STATE/'scheduler.lock').open('a') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        if (STATE/'m1-pause.json').exists():
            write(STATE/'last-tick.json',{'at':now(),'state':'PAUSED_BY_USER'})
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
        # V7 is the sole scheduled campaign. Historical V6 runners remain for provenance.
        turn = STATE/'next-worker.json'
        for worker in ('gpu', 'cpu'):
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
    parser.add_argument('action',choices=('tick','status','fetch','collect'))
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
    elif args.action=='collect':
        try:
            collect()
            (STATE/'collector-error.json').unlink(missing_ok=True)
        except Exception as e:
            write(STATE/'collector-error.json',{'at':now(),'error':str(e)})
            raise
    elif args.action=='tick':
        tick()
    else:
        status()

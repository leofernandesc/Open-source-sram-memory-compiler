#!/usr/bin/env python3
"""Resume physical decoder validation with immutable attempts and electrical replay."""
import argparse
import fcntl
import json
import math
import re
import os
from pathlib import Path
import subprocess
import sys

from phase3_rc_extraction import ROOT, sha256
from phase6_decoder_check import audit
from phase6_decoder_timing_diagnostics import inspect
from phase6_decoder_clock_gate_physical import candidate
from run_phase3_snm import model_config

MAGIC = ROOT / 'build/phase3/precision_703_portcache_20261201/install/bin/magic'
P3 = ROOT / 'build/phase6_decoder_clock_gate_physical_20261202/devices/p3'
STAGES = ('native', 'stream', 'pex', 'SS', 'TT', 'FF')
EXPECTED = dict(native='PASS_NATIVE_DECODER', stream='PASS_STREAM_DECODER',
                pex='PASS_DECODER_RC_STRUCTURE', SS='PASS_EXPLORATORY',
                TT='PASS_EXPLORATORY', FF='PASS_EXPLORATORY')


def read(path):
    return json.loads(path.read_text())


def save(path, data):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_artifacts(folder, hashes):
    require(bool(hashes), 'Missing artifact hashes')
    for name, digest in hashes.items():
        path = folder / name
        require(path.resolve().is_relative_to(folder.resolve()) and path.is_file()
                and sha256(path) == digest, f'Artifact mismatch: {path}')


def verify(stage, folder, depth, factor, parents):
    if stage in ('native', 'stream', 'pex'):
        path = folder / ('manifest.json' if stage == 'pex' else 'results.json')
        result = read(path)
        require(result['status'] == EXPECTED[stage], result.get('error', result['status']))
        verify_artifacts(folder, result['artifacts'])
        if stage == 'native':
            top, ports, _, _, circuit, reference, count = candidate(depth, factor)
            require(result['depth'] == depth and result.get('output_pullup_factor', 1) == factor
                    and result['ports'] == ports and result['expanded_mos'] == count
                    and result['drc_groups'] == 0 and result['lvs'] == 'UNIQUE_MATCH_W_L_TERMINALS'
                    and (folder/'candidate.spice').read_text() == circuit
                    and (folder/'reference.spice').read_text() == reference,
                    'Native candidate identity or physical gate mismatch')
        elif stage == 'stream':
            native = parents['native']
            require(result['rows'] == depth and result['drc_groups'] == 0
                    and result['lvs'] == 'UNIQUE_MATCH_W_L_TERMINALS'
                    and result['expanded_mos'] == read(native/'results.json')['expanded_mos']
                    and result['source_receipt_sha256'] == sha256(native/'results.json')
                    and result['gds_sha256'] == sha256(native/f'decoder_{depth}.gds'),
                    'Stream parent or physical gate mismatch')
        else:
            native, stream = parents['native'], parents['stream']
            require(result['rows'] == depth and result['capacitance_mismatches'] == 0
                    and result['source_receipt_sha256'] == sha256(native/'results.json')
                    and result['stream_receipt_sha256'] == sha256(stream/'results.json')
                    and result['gds_sha256'] == sha256(native/f'decoder_{depth}.gds'),
                    'PEX parent or capacitance gate mismatch')
        return result['status'], sha256(path)
    info = read(folder/'manifest.json')
    result = read(folder/'audit.json')
    diagnostics = inspect(folder)
    require(info['depth'] == depth and info['corner'] == stage
            and info['pex_manifest_sha256'] == sha256(parents['pex']/'manifest.json')
            and info['gds_sha256'] == read(parents['pex']/'manifest.json')['gds_sha256']
            and info['model_config'] == model_config({'cases': [{'corner':stage.lower()}]}),
            'Timing parent or model identity mismatch')
    try:
        replay = audit(folder)
    except ValueError as exc:
        require(result['status'] == 'FAIL' and result.get('error') == str(exc),
                'Unexpected replay failure')
    else:
        require(all(result.get(key) == value for key, value in replay.items()),
                'Timing audit differs on replay')
    require(result['status'] != 'PASS_EXPLORATORY' or
            not any(diagnostics[key] for key in ('missing_rises', 'missing_falls',
                     'bad_evaluation_rows', 'bad_precharge_rows')), 'Independent electrical gate failed')
    return result['status'], sha256(folder/'audit.json')


def command(stage, folder, depth, factor, parents, timeout=1800):
    prefix = [sys.executable, str(ROOT/'tools'/{
        'native':'phase6_decoder_clock_gate_physical.py',
        'stream':'phase6_decoder_clock_gate_stream.py',
        'pex':'phase6_decoder_pex.py',
    }.get(stage, 'phase6_decoder_rc_timing.py'))]
    if stage == 'native':
        return prefix + [str(depth), str(folder), str(P3), '--output-pullup-factor', str(factor)]
    if stage == 'stream':
        return prefix + [str(parents['native']), str(folder)]
    if stage == 'pex':
        return prefix + [str(parents['native']), str(parents['stream']), str(folder), '--magic', str(MAGIC)]
    return prefix + [str(parents['pex']), stage, str(folder), '--timeout', str(timeout)]


def retry_reason(stage, folder, attempts, parents):
    if stage not in ('SS', 'TT', 'FF') or len(attempts) != 1:
        return None
    try:
        attempt = attempts[0]
        result = read(folder/'audit.json')
        info = read(folder/'manifest.json')
        pex = parents['pex']/'manifest.json'
        require(attempt['exitcode'] == 1 and result['status'] == 'FAIL', 'Unsettled or non-failing attempt')
        require(attempt['runner_sha256'] == info['runner_sha256']
                and sha256(folder.parent.parent/attempt['log']) == attempt['log_sha256']
                and result['input_manifest_sha256'] == sha256(folder/'manifest.json')
                and info['pex_manifest_sha256'] == sha256(pex)
                and info['gds_sha256'] == read(pex)['gds_sha256']
                and info['corner'] == result['corner'] == stage
                and info['depth'] == result['depth'] == read(pex)['rows']
                and info['model_config'] == model_config({'cases': [{'corner':stage.lower()}]}),
                'Failed attempt provenance mismatch')
        verify_artifacts(folder, info['inputs'])
        log = folder/'ngspice.log'
        require(sha256(log) == result['ngspice.log_sha256'], 'Simulator log changed')
        wave = folder/'waveform.dat'
        if wave.exists():
            require(sha256(wave) == result['waveform.dat_sha256'], 'Waveform changed')
        if 'timed out after' in result['error']:
            return 'SIMULATOR_TIMEOUT'
        if result['error'] != 'Nonmonotonic or incomplete waveform' or not wave.is_file():
            return None
        # Retry only a completed low-precision export with equal adjacent timestamps.
        # A decreasing, truncated, nonfinite or otherwise corrupted waveform needs review.
        bench = (folder/'bench.spice').read_text()
        require('set numdgt=' not in bench, 'Already using explicit export precision')
        log_text = log.read_text(errors='replace')
        count = re.findall(r'No\. of Data Rows\s*:\s*(\d+)', log_text)
        require('ngspice-44.2 done' in log_text and len(count) == 1
                and not re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)',log_text,re.I|re.M),
                'Incomplete simulator run')
        depth = info['depth']
        with wave.open() as stream:
            require(stream.readline().split() == ['time','v(PCLK)',*[f'v(DEC{i})' for i in range(depth)]],
                    'Wrong waveform header')
            rows = [[float(v) for v in line.split()] for line in stream]
        require(len(rows) == int(count[0]) and len(rows) >= depth*10
                and all(len(row) == depth+2 and all(map(math.isfinite,row)) for row in rows), 'Invalid waveform')
        times = [row[0] for row in rows]
        require(times[-1] >= (8*depth+.8)*1e-9 and all(b >= a for a,b in zip(times,times[1:]))
                and any(b == a for a,b in zip(times,times[1:])), 'No isolated timestamp precision collision')
        return 'WAVEFORM_EXPORT_PRECISION'
    except (OSError, ValueError, KeyError, TypeError):
        return None


def execute(root, depths, factor, adopt_native, plan_only):
    root.mkdir(parents=True, exist_ok=True)
    status_path = root/'queue.json'
    retry_needed = False
    with (root/'.queue.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = read(status_path) if status_path.exists() else dict(
            factor=factor, depths=depths, qualification='NOT_CHARACTERIZED',
            signoff_achieved=False, stages={})
        require(state['factor'] == factor and state['depths'] == depths, 'Queue identity differs')
        for depth in depths:
            parents = {}
            base = root/f'{depth}x8'
            base.mkdir(exist_ok=True)
            for stage in STAGES:
                key = f'{depth}/{stage}'
                dependencies = {'native': (), 'stream': ('native',),
                                'pex': ('native','stream')}.get(stage, ('pex',))
                if any(dep not in parents for dep in dependencies):
                    previous = state['stages'].get(key, {})
                    state['stages'][key] = {**previous, 'state': 'BLOCKED_DEPENDENCY'}
                    save(status_path,state)
                    continue
                entry = state['stages'].get(key, {})
                attempts = entry.get('attempts', [])
                folder = base/stage if not attempts else root/attempts[-1]['folder']
                if not attempts and folder.exists():
                    require(stage == 'native' and depth in adopt_native,
                            f'Existing attempt requires explicit observed exit: {folder}')
                    attempts.append(dict(folder=str(folder.relative_to(root)), exitcode=0,
                                         provenance='observed_native_command_exit'))
                if attempts and 'exitcode' in attempts[-1]:
                    last = attempts[-1]
                    try:
                        if 'log_sha256' in last:
                            require(sha256(root/last['log']) == last['log_sha256'], 'Execution log changed')
                        verdict, digest = verify(stage,folder,depth,factor,parents)
                        require(last['exitcode'] == (0 if verdict == EXPECTED[stage] else 1),
                                'Exit and audit disagree')
                        require(last.get('audit_sha256', digest) == digest, 'Recorded audit changed')
                        last.update(audit_sha256=digest, verdict=verdict)
                        entry = dict(state='PASS' if verdict == EXPECTED[stage] else 'ELECTRICAL_FAIL',
                                     attempts=attempts)
                    except (OSError, ValueError, KeyError) as exc:
                        entry = dict(state='REVIEW_REQUIRED', attempts=attempts, error=str(exc))
                    state['stages'][key] = entry
                    save(status_path,state)
                    if entry['state'] == 'PASS':
                        parents[stage] = folder
                        continue
                    reason = retry_reason(stage, folder, attempts, parents)
                    if not reason:
                        continue
                if attempts and 'exitcode' not in attempts[-1]:
                    # A process may still exist after an interrupted supervisor.
                    # Keep the original attempt and require a settled exit before recovery.
                    state['stages'][key] = dict(state='UNSETTLED_ATTEMPT', attempts=attempts)
                    save(status_path,state)
                    continue
                if plan_only:
                    state['stages'][key] = {**state['stages'].get(key, {}), 'state': 'PENDING_RETRY' if attempts else 'PENDING'}
                    save(status_path,state)
                    continue
                if attempts:
                    folder = base/f'{stage}_retry{len(attempts)}'
                log = base/f'{folder.name}.stdout.log'
                require(not folder.exists() and not log.exists(), f'Attempt path already exists: {folder}')
                cmd = command(stage,folder,depth,factor,parents,3600 if attempts else 1800)
                attempt = dict(folder=str(folder.relative_to(root)), command=cmd,
                               runner_sha256=sha256(Path(cmd[1])),
                               log=str(log.relative_to(root)))
                if attempts:
                    attempt['retry_reason'] = reason
                attempts.append(attempt)
                state['stages'][key] = dict(state='RUNNING',attempts=attempts)
                save(status_path,state)
                env = dict(os.environ, OMP_NUM_THREADS='1')
                if stage == 'pex':
                    env['CAD_ROOT'] = str(MAGIC.parent.parent/'lib')
                with log.open('xb') as stream:
                    result = subprocess.run(cmd, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
                attempt.update(exitcode=result.returncode, log_sha256=sha256(log))
                save(status_path,state)
                try:
                    verdict, digest = verify(stage,folder,depth,factor,parents)
                    require(result.returncode == (0 if verdict == EXPECTED[stage] else 1),
                            'Exit and audit disagree')
                    attempt.update(audit_sha256=digest, verdict=verdict)
                    entry = dict(state='PASS' if verdict == EXPECTED[stage] else 'ELECTRICAL_FAIL',
                                 attempts=attempts)
                except (OSError, ValueError, KeyError) as exc:
                    entry = dict(state='REVIEW_REQUIRED', attempts=attempts, error=str(exc))
                state['stages'][key] = entry
                save(status_path,state)
                print(key, entry['state'], entry.get('error',''), flush=True)
                if entry['state'] == 'PASS':
                    parents[stage] = folder
                elif retry_reason(stage, folder, attempts, parents):
                    retry_needed = True
        state['status'] = 'PASS_ISOLATED_DECODERS' if all(
            state['stages'].get(f'{d}/{s}', {}).get('state') == 'PASS'
            for d in depths for s in STAGES) else 'PENDING_OR_REVIEW'
        save(status_path,state)
    if retry_needed and not plan_only:
        return execute(root, depths, factor, adopt_native, False)
    return int(state['status'] != 'PASS_ISOLATED_DECODERS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--depths', type=int, nargs='+', choices=(8,16,32), default=[32,8,16])
    parser.add_argument('--factor', type=int, choices=(1,2), default=2)
    parser.add_argument('--adopt-native-exit-zero', type=int, nargs='*', default=[])
    parser.add_argument('--plan-only', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_relative_to(ROOT/'build') or len(set(args.depths)) != len(args.depths):
        parser.error('Unique depths and build directory required')
    raise SystemExit(execute(root,args.depths,args.factor,args.adopt_native_exit_zero,args.plan_only))

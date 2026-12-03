#!/usr/bin/env python3
"""Run a sealed public capture RC diagnostic after its extraction settles."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from phase3_rc_extraction import ROOT, logical_cards, sha256
from collections import Counter
from phase6_public_fixture import audit_samples, validate
from phase3_public_cycle_metrics import analyze


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text())


def save(path, data):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    temp.replace(path)


def check_hashes(folder, hashes):
    require(bool(hashes), 'Missing artifact hashes')
    for name, digest in hashes.items():
        path = folder/name
        require(path.resolve().is_relative_to(folder.resolve()) and path.is_file()
                and sha256(path) == digest, f'Artifact mismatch: {path}')


def check_pex(source, stream):
    physical = read(stream/'results.json')
    pex = read(source/'manifest.json')
    check_hashes(stream, physical['artifacts'])
    check_hashes(source, pex['artifacts'])
    require(physical['status'] == 'PASS_PUBLIC_STREAM_DRC_LVS' and physical['capture_eco']
            and physical['stream_drc_groups'] == 0 and physical['lvs_unique']
            and physical['expected_mos'] == physical['expanded_mos'], 'Physical gate failed')
    require(pex['status'] == 'PASS_PUBLIC_RC_STRUCTURE' and pex['capacitance_mismatches'] == 0
            and pex['source_receipt_sha256'] == sha256(stream/'results.json')
            and pex['gds_sha256'] == physical['public_gds_sha256']
            and pex['rows'] == physical['rows']
            and pex['raw_extraction']['mos'] == physical['expanded_mos']
            and not pex['power_connectivity']['rails_short_through_resistors'], 'PEX gate failed')
    terminals = Counter(node for card in logical_cards((stream/'reference.spice').read_text())
                        if card.startswith('M') for node in card.split()[1:5])
    require(all(terminals[rail] > 0 and pex['power_connectivity'][rail]['mos_terminals_reachable']
                == terminals[rail] for rail in ('VDD', 'VSS')), 'PEX supply connectivity mismatch')
    require('PHASE3_EXTRACTION_COMPLETE=1' in (source/'magic.log').read_text(),
            'Missing extraction completion marker')
    return pex


def verify_attempt(folder, source, corner, row):
    info, plan = validate(folder)
    require(info['physical_identity']['pex_receipt_sha256'] == sha256(source/'manifest.json')
            and info['corner'] == corner and info['coverage'] == plan['coverage'] == 'DIAGNOSTIC'
            and plan['rows'] == [row] and not info.get('diagnostic_reduction')
            and not info.get('diagnostic_sensitivity'), 'Unexpected fixture identity')
    receipt = read(folder/'receipt.json')
    require(receipt['manifest_sha256'] == sha256(folder/'manifest.json')
            and receipt['log_sha256'] == sha256(folder/'ngspice.log')
            and receipt['simulator_sha256'] == sha256(Path(shutil.which('ngspice')))
            and receipt['runner_sha256'] == sha256(Path(__file__).with_name('phase6_public_fixture.py')),
            'Attempt provenance mismatch')
    for name, digest in read(folder/'model_hashes.json').items():
        require(sha256(Path(name)) == digest, f'Model mismatch: {name}')
    for name, digest in receipt['checkpoint_sha256'].items():
        require(sha256(folder/name) == digest, f'Checkpoint mismatch: {name}')
    if receipt['waveform_sha256'] is not None:
        require(sha256(folder/'waveform.dat') == receipt['waveform_sha256'], 'Waveform hash mismatch')
    summary = dict(simulator_exit=receipt['returncode'], receipt_sha256=sha256(folder/'receipt.json'))
    if receipt['returncode'] != 0:
        return dict(**summary, state='TIMEOUT' if receipt['returncode'] == 124 else 'SIMULATOR_FAILED')
    log = (folder/'ngspice.log').read_text(errors='replace')
    require(receipt['waveform_sha256'] is not None and 'ngspice-44.2 done' in log
            and not re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)', log, re.I | re.M),
            'Incomplete simulator output')
    proof = read(folder/'audit.json')
    with (folder/'waveform.dat').open() as wave:
        overlap, cycles = audit_samples(wave, info, plan)
    passed = not overlap and all(c['pass'] for c in cycles)
    reads = [cycle for cycle in cycles if cycle['operation'] == 'read']
    bits_passed = sum(sum(cycle['bits_ok']) for cycle in reads)
    bits_total = len(reads)*8
    require(proof['status'] == ('PASS_PUBLIC_RC' if passed else 'FAIL_PUBLIC_RC')
            and proof['physical_identity'] == info['physical_identity']
            and proof['receipt_sha256'] == summary['receipt_sha256']
            and proof['cycles'] == cycles and proof['overlap_samples'] == overlap
            and proof['read_bits_passed'] == bits_passed and proof['read_bits_total'] == bits_total
            and proof['cycles_passed'] == sum(c['pass'] for c in cycles)
            and proof['cycles_total'] == len(cycles),
            'Electrical replay differs from audit')
    return dict(**summary, state=proof['status'], audit_sha256=sha256(folder/'audit.json'),
                cycles_passed=sum(c['pass'] for c in cycles), cycles_total=len(cycles),
                read_bits_passed=bits_passed, read_bits_total=bits_total)


def main(source, stream, output, corner, row, timeout):
    require(output.is_relative_to(ROOT/'build') and timeout > 0, 'Invalid output or timeout')
    output.mkdir(parents=True, exist_ok=False)
    status = output/'status.json'
    state = dict(status='WAITING_FOR_PEX', source=str(source), stream=str(stream), corner=corner,
                 row=row, qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                 runner_sha256=sha256(Path(__file__)), attempts=[])
    save(status, state)
    try:
        # The extraction writes its final manifest before releasing this lock.
        with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            pex = check_pex(source, stream)
        require(0 <= row < pex['rows'], 'Row out of range')
        state.update(status='PEX_VERIFIED', pex_sha256=sha256(source/'manifest.json'))
        save(status, state)
        fixture = Path(__file__).with_name('phase6_public_rc_fixture.py')
        for index in range(2):
            folder = output/f'attempt_{index+1}'
            attempt = dict(folder=str(folder), state='PREPARING')
            state['attempts'].append(attempt)
            save(status, state)
            prepare = [sys.executable, str(fixture), 'prepare', str(source), str(folder), corner,
                       '--rows', str(row), '--diagnostic', '--checkpoints', '--measure-public']
            prep = subprocess.run(prepare, check=False)
            attempt.update(prepare_exit=prep.returncode)
            require(prep.returncode == 0, 'Fixture preparation failed')
            attempt.update(state='RUNNING_OR_WAITING_FOR_EDA', fixture_sha256=sha256(folder/'manifest.json'))
            state['status'] = 'DIAGNOSTIC_RUNNING_OR_WAITING_FOR_EDA'
            save(status, state)
            run = subprocess.run([sys.executable, str(fixture), 'run', str(folder), '--timeout',
                                  str(timeout*(index+1)), '--wait-for-lock'], check=False)
            attempt['wrapper_exit'] = run.returncode
            attempt.update(verify_attempt(folder, source, corner, row))
            require((run.returncode == 0) == (attempt['state'] == 'PASS_PUBLIC_RC'), 'Wrapper exit disagrees with audit')
            save(status, state)
            if attempt['state'] != 'TIMEOUT' or index == 1:
                break
        state['status'] = attempt['state']
        if state['status'] == 'PASS_PUBLIC_RC':
            metrics = output/'metrics.json'
            save(metrics, analyze(folder))
            state['metrics_sha256'] = sha256(metrics)
    except Exception as exc:
        state.update(status='REVIEW_REQUIRED', error=f'{type(exc).__name__}: {exc}')
    save(status, state)
    print(json.dumps(state, indent=2), flush=True)
    return int(state['status'] != 'PASS_PUBLIC_RC')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'stream', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('corner', choices=('TT', 'SS', 'FF'))
    parser.add_argument('row', type=int)
    parser.add_argument('--timeout', type=int, default=14400)
    args = parser.parse_args()
    raise SystemExit(main(args.source.resolve(), args.stream.resolve(), args.output.resolve(),
                          args.corner, args.row, args.timeout))

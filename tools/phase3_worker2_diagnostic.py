#!/usr/bin/env python3
"""Versioned diagnostic execution inside the sealed EDA container."""
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

import phase3_p5_write_addr_precharge_v2 as addr
import phase3_p5_control_constraints as control

ROOT = addr.base.ROOT
BASE = Path('build/phase3')
ADDR = BASE / 'p5_write_addr_pilot_20261205/TT/ADDR0_rise_setup_+1000ps'
MANUAL = BASE / 'p5_write_addr_precharge_v2_20261205/TT/ADDR0_rise_setup_+1000ps'
CSB = BASE / 'p5_control_constraints_20261205/TT/read/CSb_fall_setup_+1000ps'
OUT = BASE / 'worker2_diagnostics_20261206'
sha = addr.base.sha
require = addr.require
write = addr.base.data.write_json
JOBS = ('addr-existing', 'addr-omp1', 'addr-omp4', 'addr-omp8', 'csb-setup2000')


def path(job):
    return (ROOT / (MANUAL if job == 'addr-existing' else OUT / job)).resolve()


def thread_count(job):
    return int(job[-1]) if job.startswith('addr-omp') else 1


@contextmanager
def extended_csb():
    # Permit precisely one additional setup anchor. All other arcs retain
    # the sealed stimulus and measurement implementation.
    original = control.stimulus

    def stimulus(operation, pin, direction, mode, offset):
        if (operation, pin, direction, mode, offset) == ('read', 'CSb', 'fall', 'setup', 2000):
            before, after, active, edge = original(operation, pin, direction, mode, 1000)
            edge -= 1.0
            require(edge - .025 > 247.05, 'Extended edge overlaps fixture guard')
            return before, after, active, edge
        return original(operation, pin, direction, mode, offset)

    control.stimulus = stimulus
    try:
        yield
    finally:
        control.stimulus = original


def provenance(job):
    source = ROOT / (CSB if job.startswith('csb') else ADDR)
    return dict(job=job, qualification='DIAGNOSTIC_ONLY',
                source_preflight_sha256=sha(source / 'preflight.json'),
                generator_sha256=sha(Path(__file__)), threads=thread_count(job))


def expected_addr(job):
    original = ROOT / ADDR
    pre = addr.validate_original(original)
    deck = addr.change_deck((original / 'bench.spice').read_text())
    require(deck.count('set num_threads=1') == 1, 'Unexpected thread directive')
    deck = deck.replace('set num_threads=1', f'set num_threads={thread_count(job)}')
    return pre, deck


def prepare(job):
    output = path(job)
    if job == 'addr-existing':
        addr.prepare(ROOT / ADDR, output)
    elif job.startswith('addr-omp'):
        pre, deck = expected_addr(job)
        output.mkdir(parents=True, exist_ok=False)
        for name in pre['input_hashes']:
            if name != 'bench.spice':
                shutil.copyfile(ROOT / ADDR / name, output / name)
        (output / 'bench.spice').write_text(deck)
        pre['input_hashes'] = {name: sha(output / name) for name in pre['input_hashes']}
        pre['diagnostic'] = provenance(job)
        write(output / 'preflight.json', pre)
    else:
        with extended_csb():
            control.prepare('TT', 'read', 'CSb', 'fall', 'setup', 2000, output)
        pre = json.loads((output / 'preflight.json').read_text())
        pre['diagnostic'] = provenance(job)
        write(output / 'preflight.diagnostic.json', pre)
        (output / 'preflight.diagnostic.json').replace(output / 'preflight.json')
    validate(job)


def validate(job):
    output = path(job)
    if job == 'addr-existing':
        return addr.validate(ROOT / ADDR, output)
    if job.startswith('addr-omp'):
        original, deck = expected_addr(job)
        pre = addr.base.validate(output)
        require((output / 'bench.spice').read_text() == deck, 'Unexpected diagnostic deck')
        require({k: v for k, v in pre.items() if k not in ('diagnostic', 'input_hashes')} ==
                {k: v for k, v in original.items() if k != 'input_hashes'}, 'Pilot conditions changed')
        require({k: v for k, v in pre['input_hashes'].items() if k != 'bench.spice'} ==
                {k: v for k, v in original['input_hashes'].items() if k != 'bench.spice'}, 'Input changed')
    else:
        with extended_csb():
            pre = control.validate(output)
            sealed = control.validate(ROOT / CSB)
            require((pre['corner'], pre['operation'], pre['control'], pre['direction'], pre['mode'], pre['offset_ps']) ==
                    ('TT', 'read', 'CSb', 'fall', 'setup', 2000), 'Wrong CSb case')
            require({k:v for k,v in pre.items() if k not in ('diagnostic','input_hashes','offset_ps')} ==
                    {k:v for k,v in sealed.items() if k not in ('input_hashes','offset_ps')}, 'CSb conditions changed')
            require({k:v for k,v in pre['input_hashes'].items() if k != 'bench.spice'} ==
                    {k:v for k,v in sealed['input_hashes'].items() if k != 'bench.spice'}, 'CSb input changed')
            deck = control.make_deck((control.SOURCE / 'TT/bench.spice').read_text(),
                                     json.loads((output / 'probes.json').read_text()),
                                     'read','CSb','fall','setup',2000)
            require((output / 'bench.spice').read_text() == deck, 'CSb deck changed')
    require(pre['diagnostic'] == provenance(job), 'Diagnostic provenance changed')
    return pre


def audit(job):
    output = path(job)
    validate(job)
    if job == 'addr-existing':
        result = addr.audit(ROOT / ADDR, output)
    elif job.startswith('addr-omp'):
        raw = addr.base.audit(output)
        witness = addr.witness(output / 'waveform.dat', json.loads((output / 'probes.json').read_text()), raw)
        status = raw['status']
        if status == 'PASS' and not witness['verified']:
            status = 'INCONCLUSIVE'
        result = dict(status=status + '_DIAGNOSTIC', original_criteria_audit=raw, witness=witness)
    else:
        with extended_csb():
            raw = control.audit(output)
        result = dict(status=raw['status'] + '_DIAGNOSTIC', original_criteria_audit=raw)
    result.update(qualification='DIAGNOSTIC_ONLY', electrical_qualification='NOT_CHARACTERIZED',
                  signoff_achieved=False)
    if job != 'addr-existing':
        result['provenance'] = provenance(job)
    return result


def run(job, timeout):
    output = path(job)
    validate(job)
    if job == 'addr-existing':
        addr.base.run(output, timeout)
    else:
        command = [addr.base.NGSPICE, '-n', '-b', 'bench.spice']
        threads = thread_count(job)
        with (ROOT / BASE / '.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            require(not any((output / n).exists() for n in
                            ('attempt.json','ngspice.log','exitcode.txt','waveform.dat','audit.json','execution.json')), 'Existing attempt')
            write(output / 'attempt.json', dict(command=command, timeout_s=timeout,
                preflight_sha256=sha(output / 'preflight.json'), simulator_sha256=sha(Path(addr.base.NGSPICE)),
                started_unix_s=time.time(), omp_threads=threads))
            start = time.monotonic()
            with (output / 'ngspice.log').open('xb') as log:
                try:
                    code = subprocess.run(command, cwd=output, stdin=subprocess.DEVNULL,
                        stdout=log, stderr=subprocess.STDOUT, timeout=timeout,
                        env={**os.environ, 'OMP_NUM_THREADS':str(threads), 'OPENBLAS_NUM_THREADS':'1'}).returncode
                except subprocess.TimeoutExpired:
                    code = 124
            (output / 'exitcode.txt').write_text(f'{code}\n')
            write(output / 'execution.json', dict(elapsed_s=time.monotonic()-start, threads=threads, exitcode=code))
            require(code == 0, f'Simulator exit code {code}')
    result = audit(job)
    for name, value in [('audit.json', result['original_criteria_audit']), ('diagnostic_audit.json', result)]:
        if (output / name).exists():
            require(json.loads((output / name).read_text()) == value, f'Existing audit differs: {name}')
        else:
            write(output / name, value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare','validate','run','audit'))
    parser.add_argument('job', choices=JOBS)
    parser.add_argument('--timeout-s', type=int, default=14400)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.job)
    elif args.action == 'validate':
        validate(args.job)
    elif args.action == 'run':
        run(args.job, args.timeout_s)
    else:
        print(json.dumps(audit(args.job)))


if __name__ == '__main__':
    main()

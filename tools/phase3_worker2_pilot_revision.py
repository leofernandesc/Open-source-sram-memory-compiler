#!/usr/bin/env python3
"""Versioned ADDR1 fixture and CSb boundary diagnostics for the worker2 pilot gate."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import subprocess
import time

import phase3_p5_write_addr_precharge_v2 as addr
import phase3_p5_control_constraints as control

ROOT = addr.base.ROOT
BASE = ROOT / 'build/phase3'
OUT = BASE / 'worker2_pilot_revision_20261206'
ADDR_CASES = {'addr1-positive-precharge': 1000, 'addr1-negative-precharge': -1000}

def addr_source(job):
    return BASE / f'p5_write_addr_pilot_20261205/TT/ADDR1_rise_setup_{ADDR_CASES[job]:+d}ps'
CSB = BASE / 'p5_control_constraints_20261205/TT/read/CSb_fall_setup_+1000ps'
JOBS = (*ADDR_CASES, 'csb-setup1250')
sha, require = addr.base.sha, addr.require


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


@contextmanager
def revised_addr(job):
    original = addr.CASE
    addr.CASE = ('TT', 1, 'rise', 'setup', ADDR_CASES[job])
    try:
        yield
    finally:
        addr.CASE = original


@contextmanager
def intermediate_csb():
    original = control.stimulus

    def stimulus(operation, pin, direction, mode, offset):
        if (operation, pin, direction, mode, offset) == ('read', 'CSb', 'fall', 'setup', 1250):
            before, after, active, edge = original(operation, pin, direction, mode, 1000)
            edge -= .25
            require(edge - .025 > 247.05, 'Edge overlaps fixture guard')
            return before, after, active, edge
        return original(operation, pin, direction, mode, offset)

    control.stimulus = stimulus
    try:
        yield
    finally:
        control.stimulus = original


def provenance(job):
    source = addr_source(job) if job in ADDR_CASES else CSB
    return dict(job=job, qualification='DIAGNOSTIC_ONLY', threads=1,
                source_preflight_sha256=sha(source/'preflight.json'),
                source_bench_sha256=sha(source/'bench.spice'),
                adapter_sha256=sha(Path(__file__)),
                precharge_generator_sha256=sha(Path(addr.__file__)))


def prepare(job):
    output = OUT/job
    if job in ADDR_CASES:
        with revised_addr(job):
            addr.prepare(addr_source(job), output)
    else:
        with intermediate_csb():
            control.prepare('TT', 'read', 'CSb', 'fall', 'setup', 1250, output)
        pre = json.loads((output/'preflight.json').read_text())
        pre['diagnostic'] = provenance(job)
        write(output/'preflight.json', pre)
    # Canonical serialization makes independent collection reproducible.
    pre = json.loads((output/'preflight.json').read_text())
    write(output/'preflight.json', pre)
    validate(job)


def validate(job):
    output = OUT/job
    if job in ADDR_CASES:
        with revised_addr(job):
            pre = addr.validate(addr_source(job), output)
    else:
        with intermediate_csb():
            pre = control.validate(output)
            source = control.validate(CSB)
            require(tuple(pre[k] for k in ('corner','operation','control','direction','mode','offset_ps')) ==
                    ('TT','read','CSb','fall','setup',1250), 'Wrong CSb case')
            require(pre['diagnostic'] == provenance(job), 'Diagnostic provenance changed')
            require({k:v for k,v in pre.items() if k not in ('diagnostic','input_hashes','offset_ps')} ==
                    {k:v for k,v in source.items() if k not in ('input_hashes','offset_ps')}, 'Conditions changed')
            require({k:v for k,v in pre['input_hashes'].items() if k != 'bench.spice'} ==
                    {k:v for k,v in source['input_hashes'].items() if k != 'bench.spice'}, 'Non-deck input changed')
            expected = control.make_deck((control.SOURCE/'TT/bench.spice').read_text(),
                                        json.loads((output/'probes.json').read_text()),
                                        'read','CSb','fall','setup',1250)
            require((output/'bench.spice').read_text() == expected, 'CSb deck changed')
    require((output/'bench.spice').read_text().count('set num_threads=1') == 1, 'Unexpected thread directive')
    return pre


def audit(job):
    output = OUT/job
    validate(job)
    if job in ADDR_CASES:
        with revised_addr(job):
            raw = addr.base.audit(output)
            witness = addr.witness(output/'waveform.dat', json.loads((output/'probes.json').read_text()), raw)
        valid = bool(raw['fixture_valid'] and witness['verified'])
        result = dict(witness=witness)
    else:
        with intermediate_csb():
            raw = control.audit(output)
        valid = bool(raw['fixture_valid'])
        result = {}
    status = raw['status'] if valid else 'INCONCLUSIVE'
    return dict(**result, status=status+'_DIAGNOSTIC', original_criteria_audit=raw,
                provenance=provenance(job), qualification='DIAGNOSTIC_ONLY',
                electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False)


def run(job, timeout):
    output = OUT/job
    validate(job)
    command = [addr.base.NGSPICE, '-n', '-b', 'bench.spice']
    with (BASE/'.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not any((output/name).exists() for name in ('attempt.json','ngspice.log','exitcode.txt',
                'waveform.dat','audit.json','diagnostic_audit.json','execution.json')), 'Existing attempt')
        write(output/'attempt.json', dict(command=command, timeout_s=timeout,
              preflight_sha256=sha(output/'preflight.json'), simulator_sha256=sha(Path(addr.base.NGSPICE)),
              started_unix_s=time.time(), omp_threads=1))
        start = time.monotonic()
        with (output/'ngspice.log').open('xb') as log:
            try:
                code = subprocess.run(command, cwd=output, stdin=subprocess.DEVNULL,
                    stdout=log, stderr=subprocess.STDOUT, timeout=timeout,
                    env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}).returncode
            except subprocess.TimeoutExpired:
                code = 124
        (output/'exitcode.txt').write_text(f'{code}\n')
        write(output/'execution.json', dict(elapsed_s=time.monotonic()-start,threads=1,exitcode=code))
        require(code == 0, f'Simulator exit code {code}')
    result = audit(job)
    write(output/'audit.json',result['original_criteria_audit'])
    write(output/'diagnostic_audit.json',result)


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
        run(args.job,args.timeout_s)
    else:
        print(json.dumps(audit(args.job)))


if __name__ == '__main__':
    main()

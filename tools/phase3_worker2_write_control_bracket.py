#!/usr/bin/env python3
"""Bracket write CSb setup with complementary precharge, preserving sealed pilots."""
from __future__ import annotations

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
BASE = ROOT / 'build/phase3'
OUT = BASE / 'worker2_write_control_bracket_20261207'
OFFSETS = {f'write-csb-setup{offset}': offset for offset in (1250, 1500, 2000)}
JOBS = tuple(OFFSETS)
sha, require = addr.base.sha, addr.require


def source(job):
    require(job in JOBS, 'Unknown bracket job')
    return BASE / 'p5_control_constraints_20261205/TT/write/CSb_fall_setup_+1000ps'


def validate_source(job):
    original = source(job)
    pre = control.validate(original)
    case = ('TT', 'write', 'CSb', 'fall', 'setup', 1000)
    require(tuple(pre[k] for k in ('corner','operation','control','direction','mode','offset_ps')) == case,
            'Wrong sealed control case')
    expected = control.make_deck((control.SOURCE/'TT/bench.spice').read_text(),
                                 json.loads((original/'probes.json').read_text()), *case[1:])
    require((original/'bench.spice').read_text() == expected, 'Sealed deck differs from generator')
    return pre



@contextmanager
def bracket_stimulus():
    original = control.stimulus

    def stimulus(operation, pin, direction, mode, offset):
        if (operation, pin, direction, mode) == ('write', 'CSb', 'fall', 'setup') and offset in OFFSETS.values():
            before, after, active, edge = original(operation, pin, direction, mode, 1000)
            edge -= (offset - 1000) / 1000
            require(edge - .025 > 247.05, 'Edge overlaps fixture guard')
            return before, after, active, edge
        return original(operation, pin, direction, mode, offset)

    control.stimulus = stimulus
    try:
        yield
    finally:
        control.stimulus = original


def expected_deck(job):
    original = source(job)
    baseline = (original/'bench.spice').read_text()
    pins = json.loads((original/'probes.json').read_text())
    with bracket_stimulus():
        shifted = control.make_deck((control.SOURCE/'TT/bench.spice').read_text(),
                                    pins, 'write', 'CSb', 'fall', 'setup', OFFSETS[job])
    deck = addr.change_deck(shifted)
    old, new = baseline.splitlines(), deck.splitlines()
    require(len(old) == len(new), 'Unexpected deck line count')
    changes = {a.split()[0] for a,b in zip(old,new) if a != b}
    require(changes == {'V_CSb', *(f'V_WPAY{i}' for i in range(8))}, 'Unexpected stimulus changes')
    return deck


def provenance(job):
    original = source(job)
    return dict(job=job, offset_ps=OFFSETS[job], qualification='DIAGNOSTIC_ONLY', threads=1,
                source_preflight_sha256=sha(original/'preflight.json'),
                source_bench_sha256=sha(original/'bench.spice'),
                adapter_sha256=sha(Path(__file__)),
                precharge_generator_sha256=sha(Path(addr.__file__)),
                precharge_word=addr.PRECHARGE_WORD,
                window_ns=[addr.START, addr.SETTLED_REQUEST, addr.WEAK_OPEN, addr.RESTORE_START, addr.RESTORE_END])


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def prepare(job):
    original, output = source(job), OUT/job
    pre = validate_source(job)
    output.mkdir(parents=True, exist_ok=False)
    for name in pre['input_hashes']:
        if name != 'bench.spice':
            shutil.copyfile(original/name, output/name)
    (output/'bench.spice').write_text(expected_deck(job))
    pre['offset_ps'] = OFFSETS[job]
    pre['input_hashes'] = {name: sha(output/name) for name in pre['input_hashes']}
    pre['diagnostic'] = provenance(job)
    write(output/'preflight.json', pre)
    validate(job)


def validate(job):
    original, output = source(job), OUT/job
    sealed = validate_source(job)
    with bracket_stimulus():
        pre = control.validate(output)
    require(pre['offset_ps'] == OFFSETS[job], 'Wrong bracket offset')
    require(pre['diagnostic'] == provenance(job), 'Diagnostic provenance changed')
    require({k:v for k,v in pre.items() if k not in ('diagnostic','input_hashes','offset_ps')} ==
            {k:v for k,v in sealed.items() if k not in ('input_hashes','offset_ps')}, 'Conditions changed')
    require({k:v for k,v in pre['input_hashes'].items() if k != 'bench.spice'} ==
            {k:v for k,v in sealed['input_hashes'].items() if k != 'bench.spice'}, 'Non-deck input changed')
    deck = (output/'bench.spice').read_text()
    require(deck == expected_deck(job), 'Diagnostic deck changed')
    require(deck.count('set num_threads=1') == 1, 'Unexpected thread directive')
    pins = json.loads((output/'probes.json').read_text())
    require(set(addr.base.data.vectors(pins)) <= set(control.vectors(pins)), 'Missing witness probes')
    return pre


def audit(job):
    output = OUT/job
    validate(job)
    with bracket_stimulus():
        raw = control.audit(output)
    witness_input = {**raw, 'host_closure': raw['ownership']['host_closure']}
    witness = addr.witness(output/'waveform.dat', json.loads((output/'probes.json').read_text()), witness_input)
    valid = bool(raw['fixture_valid'] and raw['ownership_valid'] and witness['verified'])
    status = 'FAIL' if raw['ownership']['overlap'] else raw['status'] if valid else 'INCONCLUSIVE'
    return dict(witness=witness, status=status+'_DIAGNOSTIC', original_criteria_audit=raw,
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

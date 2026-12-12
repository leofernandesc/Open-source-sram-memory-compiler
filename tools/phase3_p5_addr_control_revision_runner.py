#!/usr/bin/env python3
"""Materialize and independently audit pilots of the separate write-fixture revision."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

import phase3_p5_addr_control_revision as revision
import phase3_p5_write_addr_precharge_v2 as precharge
import phase3_p5_control_constraints as control

ROOT = revision.ROOT
PACKAGE = revision.DEFAULT_OUTPUT
MANIFEST_SHA = 'b8b99e73859d6598dcba6647d47c68c30d8dba75ec174d72eeee601ee2dd5c8e'
PREFLIGHT_SHA = '2a5096956c7cadc1be64f3df0918fbaacfacefcadc93f0b3eccbd894d26cda43'
PILOTS = {
    'addr0-positive': ('addr', 'TT/ADDR0_rise_setup_+1000ps'),
    'addr0-negative': ('addr', 'TT/ADDR0_rise_setup_-1000ps'),
    'addr1-positive': ('addr', 'TT/ADDR1_rise_setup_+1000ps'),
    'addr1-negative': ('addr', 'TT/ADDR1_rise_setup_-1000ps'),
    'write-csb-positive': ('control', 'TT/write/CSb_fall_setup_+1000ps'),
    'write-csb-negative': ('control', 'TT/write/CSb_fall_setup_-1000ps'),
}
require, digest, encode = revision.require, revision.digest, revision.encode


def checked(path, expected):
    data = path.read_bytes()
    require(digest(data) == expected, f'Hash mismatch: {path}')
    return data


def selected(job):
    manifest = json.loads(checked(PACKAGE/'manifest.json', MANIFEST_SHA))
    receipt = json.loads(checked(PACKAGE/'representative-preflight-receipt.json', PREFLIGHT_SHA))
    require(receipt['manifest_sha256'] == MANIFEST_SHA and
            receipt['state'] == 'PASS_REPRESENTATIVE_PREFLIGHT' and
            len(receipt['cases']) == 6, 'Representative preflight mismatch')
    require(manifest['electrical_validation'] == 'PENDING' and
            manifest['execution_authorized'] is False, 'Unexpected candidate state')
    for name, sha in manifest['source_runner_files'].items():
        checked(ROOT/name, sha)
    family, suffix = PILOTS[job]
    matches = [c for c in manifest['cases'] if c['source_case']['campaign'] == family
               and c['source_case']['path'].endswith('/'+suffix)]
    require(len(matches) == 1, f'Pilot mapping mismatch: {job}')
    return manifest, matches[0]


def inputs(job):
    _, case = selected(job)
    source = ROOT/case['source_case']['path']
    checked(source/'preflight.json', case['source_preflight_sha256'])
    result = {name: checked(source/name, sha) for name, sha in case['unchanged_inputs'].items()}
    for name, key in [('bench.spice', 'revised_bench_sha256'), ('preflight.json', 'revised_preflight_sha256')]:
        sha = case[key]
        result[name] = checked(PACKAGE/'inputs'/sha, sha)
    return case, result


def output(job):
    return PACKAGE/'pilots'/job


def prepare(job):
    case, files = inputs(job)
    destination = output(job)
    require(not destination.exists(), f'Existing pilot: {destination}')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp)/'pilot'
        stage.mkdir()
        for name, data in files.items():
            (stage/name).write_bytes(data)
        stage.rename(destination)
    print(f'PREPARED_PILOT {job} {case["revised_preflight_sha256"]}')


def validate(job):
    case, files = inputs(job)
    destination = output(job)
    for name, data in files.items():
        require((destination/name).read_bytes() == data, f'Pilot input mismatch: {name}')
    runner = precharge.base if case['source_case']['campaign'] == 'addr' else control
    pre = runner.validate(destination)
    require(pre['revision']['source_case'] == case['source_case'], 'Pilot provenance mismatch')
    return runner


def classify(raw, witness):
    isolated = raw['ownership']['isolated'] and not raw['ownership']['overlap']
    valid = bool(raw['fixture_valid'] and isolated and raw.get('ownership_valid', True)
                 and witness['verified'] and witness['charge_witnesses'] == 8)
    return raw['status'] if valid and raw['status'] in ('PASS', 'FAIL') else 'INCONCLUSIVE'


def audit_at(job, destination, runner):
    raw = runner.audit(destination)
    pins = json.loads((destination/'probes.json').read_text())
    witness_input = {**raw, 'host_closure': raw.get('host_closure', raw['ownership'].get('host_closure'))}
    witness = precharge.witness(destination/'waveform.dat', pins, witness_input)
    return dict(job=job, state=classify(raw, witness), qualification='PILOT_ONLY',
                revision_manifest_sha256=MANIFEST_SHA, runner_sha256=digest(Path(__file__).read_bytes()),
                original_criteria_audit=raw, witness=witness,
                electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False)


def audit(job):
    return audit_at(job, output(job), validate(job))


def replay(job, source):
    """Reaudit a historical attempt only when every simulator input is identical."""
    case, files = inputs(job)
    source = source.resolve()
    require(source.is_relative_to(ROOT/'build/phase3') and source != output(job),
            'Historical attempt must be separate')
    for name, data in files.items():
        if name != 'preflight.json':
            require((source/name).read_bytes() == data, f'Historical input mismatch: {name}')
    old = json.loads((source/'preflight.json').read_text())
    revised = json.loads(files['preflight.json'])
    require({k:v for k,v in old.items() if k != 'diagnostic'} ==
            {k:v for k,v in revised.items() if k != 'revision'}, 'Historical conditions differ')
    runner = precharge.base if case['source_case']['campaign'] == 'addr' else control
    result = audit_at(job, source, runner)
    result.update(evidence_kind='REAUDITED_HISTORICAL_DIAGNOSTIC',
                  historical_path=str(source.relative_to(ROOT)),
                  historical_artifacts={name:digest((source/name).read_bytes()) for name in
                    ('preflight.json','bench.spice','attempt.json','exitcode.txt','ngspice.log',
                     'waveform.dat','audit.json','diagnostic_audit.json')},
                  candidate_preflight_sha256=case['revised_preflight_sha256'])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare','validate','audit','replay'))
    parser.add_argument('job', choices=PILOTS)
    parser.add_argument('--historical-source', type=Path)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.job)
    elif args.action == 'validate':
        validate(args.job)
        print(f'PASS_PILOT_PREFLIGHT {args.job}')
    elif args.action == 'replay':
        require(args.historical_source is not None, 'Historical source required')
        print(encode(replay(args.job, args.historical_source)).decode(), end='')
    else:
        print(encode(audit(args.job)).decode(), end='')


if __name__ == '__main__':
    main()

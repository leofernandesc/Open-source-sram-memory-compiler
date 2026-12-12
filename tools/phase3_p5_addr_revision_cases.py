#!/usr/bin/env python3
"""Revised ADDR campaign gate, independent of the original sealed case ledger."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

import phase3_p5_addr_control_revision as revision
import phase3_p5_addr_control_revision_runner as pilots

ROOT = revision.ROOT
PACKAGE = revision.DEFAULT_OUTPUT
GATE_SHA = '0e244186e8c05a71427250b7038f21c4427ab77d26cdc27daf951fd94093a3d3'
require, digest, encode = revision.require, revision.digest, revision.encode
ANCHORS = {
    'addr0-positive': ('diagnostics/addr-existing/receipt.json', 'PASS'),
    'addr0-negative': ('pilot_recovery_20261206/addr-negative-precharge/receipt.json', 'FAIL'),
    'addr1-positive': ('pilot_revision_20261206/addr1-positive-precharge/receipt.json', 'PASS'),
    'addr1-negative': ('pilot_revision_20261206/addr1-negative-precharge/receipt.json', 'FAIL'),
}


def gate(exchange, package=PACKAGE):
    """Validate the fixed revision and independently reaudited anchor provenance."""
    record = json.loads(pilots.checked(package/'addr_gate_revision_v1.json', GATE_SHA))
    require(record['decision'] == 'ALLOW_REVISED_ADDR_ONLY' and record['qualification'] == 'PROVISIONAL'
            and record['version'] == 1 and record['stop_on_inconclusive'] is True
            and record['blocked_campaigns'] == ['control'] and record['signoff_achieved'] is False
            and record['source_manifest_sha256'] == revision.SOURCE_MANIFEST_SHA
            and record['revision_manifest_sha256'] == pilots.MANIFEST_SHA
            and record['representative_preflight_sha256'] == pilots.PREFLIGHT_SHA,
            'Unexpected ADDR gate')
    pilots.checked(Path(pilots.__file__), record['pilot_runner_sha256'])
    manifest_bytes, blobs = revision.candidate(exchange)
    require(manifest_bytes == pilots.checked(package/'manifest.json', pilots.MANIFEST_SHA), 'Manifest regeneration differs')
    pre = json.loads(pilots.checked(package/'representative-preflight-receipt.json', pilots.PREFLIGHT_SHA))
    require(pre['state'] == 'PASS_REPRESENTATIVE_PREFLIGHT' and pre['manifest_sha256'] == pilots.MANIFEST_SHA
            and len(pre['cases']) == 6, 'Representative preflight differs')
    manifest = json.loads(manifest_bytes)
    cases = [case for case in manifest['cases'] if case['source_case']['campaign'] == 'addr']
    require(len(cases) == 48 and len(record['anchors']) == 4, 'ADDR coverage differs')
    by_sha = {case['revised_preflight_sha256']: case for case in cases}
    require(len(by_sha) == 48, 'Duplicate preflight identity')
    covered = set()
    for anchor in record['anchors']:
        job = anchor['job']
        receipt_path, expected = ANCHORS[job]
        require(anchor['receipt_path'] == receipt_path and anchor['expected_status'] == expected, 'Anchor mapping differs')
        receipt = json.loads(pilots.checked(exchange/receipt_path, anchor['receipt_sha256']))
        replay = json.loads(pilots.checked(package/'replay'/f'{job}.json', anchor['replay_sha256']))
        case_sha = anchor['candidate_preflight_sha256']
        case = by_sha[case_sha]
        family, suffix = pilots.PILOTS[job]
        require(family == 'addr' and case['source_case']['path'].endswith('/'+suffix)
                and case_sha not in covered, 'Anchor case identity differs')
        require(replay['job'] == job and replay['state'] == expected
                and replay['qualification'] == 'PILOT_ONLY'
                and replay['revision_manifest_sha256'] == pilots.MANIFEST_SHA
                and replay['runner_sha256'] == record['pilot_runner_sha256']
                and replay['candidate_preflight_sha256'] == case_sha
                and replay['evidence_kind'] == 'REAUDITED_HISTORICAL_DIAGNOSTIC'
                and receipt['status'] == expected+'_DIAGNOSTIC'
                and receipt['manifest_sha256'] == revision.SOURCE_MANIFEST_SHA
                and receipt['path'] == replay['historical_path']
                and all(receipt['artifacts'].get(n) == h for n,h in replay['historical_artifacts'].items())
                and replay['historical_artifacts']['bench.spice'] == case['revised_bench_sha256']
                and pilots.classify(replay['original_criteria_audit'], replay['witness']) == expected,
                f'Anchor evidence differs: {job}')
        covered.add(case_sha)
    require(len(covered) == 4, 'Duplicate anchors')
    pending = sorted((c for c in cases if c['revised_preflight_sha256'] not in covered),
                     key=lambda c: (('TT','SS','FF').index(Path(c['source_case']['path']).parts[3]), c['source_case']['path']))
    return pending, blobs


def output(case, root=ROOT):
    return (root/PACKAGE.relative_to(ROOT))/'cases'/Path(case['source_case']['path']).relative_to('build/phase3')


def inputs(case, blobs, root=ROOT):
    source = root/case['source_case']['path']
    pilots.checked(source/'preflight.json', case['source_preflight_sha256'])
    files = {name: pilots.checked(source/name, sha) for name,sha in case['unchanged_inputs'].items()}
    for name,key in [('bench.spice','revised_bench_sha256'), ('preflight.json','revised_preflight_sha256')]:
        files[name] = blobs[case[key]]
    return files


def prepare(case, blobs, root=ROOT):
    dest = output(case, root)
    files = inputs(case, blobs, root)
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
            stage = Path(temp)/'case'
            stage.mkdir()
            for name,data in files.items():
                (stage/name).write_bytes(data)
            stage.rename(dest)
    for name,data in files.items():
        require((dest/name).read_bytes() == data, f'Revised input differs: {name}')
    return dest


def validate(case, blobs):
    dest = prepare(case, blobs)
    pre = pilots.precharge.base.validate(dest)
    require(pre['revision']['source_case'] == case['source_case'], 'Revision source differs')
    return dest


def audit(case, blobs):
    dest = validate(case, blobs)
    raw = pilots.precharge.base.audit(dest)
    pins = json.loads((dest/'probes.json').read_text())
    witness = pilots.precharge.witness(dest/'waveform.dat', pins, raw)
    return dict(case=case, status=pilots.classify(raw, witness), qualification='PROVISIONAL',
                original_criteria_audit=raw, witness=witness, gate_sha256=GATE_SHA,
                revision_manifest_sha256=pilots.MANIFEST_SHA,
                runner_sha256=digest(Path(__file__).read_bytes()),
                electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False)


def materialized(case_path):
    manifest = json.loads(pilots.checked(PACKAGE/'manifest.json', pilots.MANIFEST_SHA))
    record = json.loads(pilots.checked(PACKAGE/'addr_gate_revision_v1.json', GATE_SHA))
    covered = {a['candidate_preflight_sha256'] for a in record['anchors']}
    matches = [c for c in manifest['cases'] if c['source_case']['campaign'] == 'addr'
               and c['source_case']['path'] == case_path
               and c['revised_preflight_sha256'] not in covered]
    require(len(matches) == 1, 'Unknown or already covered revised case')
    case = matches[0]
    blobs = {case[key]: pilots.checked(PACKAGE/'inputs'/case[key], case[key])
             for key in ('revised_preflight_sha256','revised_bench_sha256')}
    return case, blobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check','prepare','validate','audit','audit-prepared'))
    parser.add_argument('exchange', type=Path, nargs='?')
    parser.add_argument('--case')
    args = parser.parse_args()
    if args.action == 'audit-prepared':
        case, blobs = materialized(args.case)
        print(encode(audit(case, blobs)).decode(), end='')
        return
    require(args.exchange is not None, 'Exchange required')
    pending, blobs = gate(args.exchange.resolve())
    if args.action == 'check':
        print(f'PASS_ADDR_GATE: 4 historical anchors, {len(pending)} revised cases eligible; controls blocked')
        return
    matches = [c for c in pending if c['source_case']['path'] == args.case] if args.case else pending[:1]
    require(len(matches) == 1, 'Unknown or already covered case')
    case = matches[0]
    if args.action == 'audit':
        print(encode(audit(case, blobs)).decode(), end='')
    else:
        dest = (validate if args.action == 'validate' else prepare)(case, blobs)
        print(args.action.upper(), dest)


if __name__ == '__main__':
    main()

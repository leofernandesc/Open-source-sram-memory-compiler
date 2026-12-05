#!/usr/bin/env python3
"""Recover completed v2 ADDR observations with the boundary-safe v3 observer.

The v2 campaign and its simulator artifacts are read-only. Results are written
outside that campaign, preserving its original classifications and provenance.
Run inside tools/sram-eda.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import phase3_p5_addr_matrix as original
import phase3_p5_addr_matrix_queue_v2 as queue
import phase3_p5_addr_matrix_v3 as corrected

RUNNER_SHA = '049642c39c8e4b610c18929492cdaf880685ab42c58f705ccefa98264dc752a9'
QUEUE_SHA = '82a944213987a3b05387d8d3bcb95d9b7a733a9c74d66796984c947432d20087'


def recover(root: Path) -> dict:
    root = root.resolve(strict=True)
    campaign_path = root / 'campaign.json'
    snapshot = campaign_path.read_bytes()
    campaign = json.loads(snapshot)
    original.require(original.sha(Path(original.__file__)) == campaign['runner_sha256'] == RUNNER_SHA,
                     'Unexpected source runner')
    original.require(original.sha(Path(queue.__file__)) == campaign['queue_sha256'] == QUEUE_SHA,
                     'Unexpected source queue')
    original.require(campaign['electrical_qualification'] == 'NOT_CHARACTERIZED'
                     and campaign['signoff_achieved'] is False, 'Unexpected qualification')
    results = {}
    for key, entry in campaign['arcs'].items():
        corner, pin, direction, mode = key.split('/')
        for offset, point in entry['points'].items():
            case = point['attempts'][-1]
            label = f'{key}/{offset}'
            if case.get('state') not in ('REVIEW_REQUIRED', 'AUDITED'):
                results[label] = {'state': case.get('state', 'PREPARED')}
                continue
            folder = (root / case['path']).resolve(strict=True)
            original.require(folder.is_relative_to(root), 'Case outside campaign')
            try:
                pre = original.validate(folder)
                original.require(original.sha(folder / 'preflight.json') == case['preflight_sha256']
                                 and (pre['corner'], pre['pin'], pre['direction'], pre['mode'], pre['offset_ps'])
                                 == (corner, int(pin), direction, mode, int(offset)), 'Case identity mismatch')
                original.require((folder / 'exitcode.txt').read_text().strip() == '0', 'Exit failure')
                if 'log_sha256' in case:
                    original.require(original.sha(folder / 'ngspice.log') == case['log_sha256'], 'Log changed')
                result = corrected.audit_result(folder, validator=original.validate)
                results[label] = {'state': 'REAUDITED', 'source_state': case['state'],
                                  'source_error': case.get('error'), 'path': case['path'],
                                  'attempt_sha256': original.sha(folder / 'attempt.json'), 'result': result}
            except (ValueError, AssertionError, OSError, KeyError) as exc:
                results[label] = {'state': 'REVIEW_REQUIRED', 'path': case['path'],
                                  'error': f'{type(exc).__name__}: {exc}'}
    return {'source_campaign': str(root), 'source_campaign_sha256': __import__('hashlib').sha256(snapshot).hexdigest(),
            'source_runner_sha256': RUNNER_SHA, 'source_queue_sha256': QUEUE_SHA,
            'observer_sha256': original.sha(Path(corrected.__file__)),
            'recovery_sha256': original.sha(Path(__file__)), 'qualification': 'PROVISIONAL',
            'electrical_qualification': 'NOT_CHARACTERIZED', 'signoff_achieved': False, 'cases': results}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root, output = args.campaign.resolve(), args.output.resolve()
    if output.is_relative_to(root) or output.exists():
        parser.error('Output must be new and outside the source campaign')
    result = recover(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    original.write_json(output, result)
    print(json.dumps({key: val for key, val in result['cases'].items() if val['state'] in ('REAUDITED', 'REVIEW_REQUIRED')}, indent=2))


if __name__ == '__main__':
    main()

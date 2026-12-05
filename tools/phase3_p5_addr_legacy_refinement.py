#!/usr/bin/env python3
"""Refine the six legacy ADDR0 arcs with the unchanged legacy stimulus and observer."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import phase3_p5_addr_constraint as runner
from phase3_p5_coverage_snapshot import bracket, legacy_addr_inventory


def case_path(root, corner, mode, offset):
    return root / corner / mode / f'{offset:+g}ps'


def inspect_case(folder, corner, mode, offset):
    pre = runner.validate(folder)
    runner.require((pre['corner'], pre['mode'], pre['offset_ps']) == (corner, mode, offset),
                   'Refinement identity mismatch')
    source = runner.SOURCE / corner
    runner.require(pre['source_preflight_sha256'] == runner.sha(source/'preflight.json'),
                   'Nominal source changed')
    pins = json.loads((folder/'probes.json').read_text())
    expected_deck = runner.make_deck((source/'bench.spice').read_text(), pins, mode, offset)
    runner.require((folder/'bench.spice').read_text() == expected_deck, 'Legacy stimulus changed')
    evidence = {'path': str(folder), 'preflight_sha256': runner.sha(folder/'preflight.json')}
    if not (folder/'exitcode.txt').exists():
        return {**evidence, 'state': 'AWAITING_OBSERVATION'}
    attempt = json.loads((folder/'attempt.json').read_text())
    runner.require(attempt['preflight_sha256'] == evidence['preflight_sha256'] and
                   attempt['simulator_sha256'] == runner.sha(Path(runner.NGSPICE)) and
                   attempt['command'] == [runner.NGSPICE, '-n', '-b', 'bench.spice'], 'Attempt provenance mismatch')
    runner.require((folder/'exitcode.txt').read_text().strip() == '0', 'Simulator failed')
    log = (folder/'ngspice.log').read_text(errors='replace')
    runner.require('ngspice-44.2 done' in log and not re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)', log, re.I|re.M),
                   'Incomplete simulator log')
    result = runner.measure(folder/'waveform.dat', pins, mode, offset)
    result.update(corner=corner, qualification='PROVISIONAL', electrical_qualification='NOT_CHARACTERIZED',
                  preflight_sha256=evidence['preflight_sha256'], waveform_sha256=runner.sha(folder/'waveform.dat'),
                  log_sha256=runner.sha(folder/'ngspice.log'))
    if (folder/'audit.json').exists():
        runner.require(json.loads((folder/'audit.json').read_text()) == result, 'Stored audit differs')
    runner.require(result['status'] in ('PASS', 'FAIL'), 'Unresolved electrical observation')
    return {**evidence, 'state': 'REAUDITED', 'result': result,
            'attempt_sha256': runner.sha(folder/'attempt.json'), 'exitcode_sha256': runner.sha(folder/'exitcode.txt')}


def plan(root, resolution, prepare):
    runner.require(root.is_relative_to(runner.ROOT/'build/phase3'), 'Refinement directory must be under phase3')
    legacy_root = runner.ROOT/'build/phase3/p5_addr_constraint_20261129'
    runner.require(not root.is_relative_to(legacy_root) and not legacy_root.is_relative_to(root), 'Separate legacy evidence required')
    inventory = legacy_addr_inventory()
    arcs = {}
    for key, original in inventory['states'].items():
        corner, _, _, mode = key.split('/')
        points = dict(original['points'])
        pending, evidence = [], {}
        for folder in sorted((root/corner/mode).glob('*ps')):
            pre = json.loads((folder/'preflight.json').read_text())
            offset = pre['offset_ps']
            runner.require(folder == case_path(root, corner, mode, offset) and offset not in points, 'Duplicate or unexpected refinement path')
            observation = inspect_case(folder, corner, mode, offset)
            evidence[str(offset)] = observation
            if observation['state'] == 'REAUDITED':
                points[offset] = observation['result']['status']
            else:
                pending.append(offset)
        entry = bracket(points, resolution)
        if pending:
            entry = {**entry, 'state': 'AWAITING_OBSERVATIONS'}
        elif entry['state'] == 'REFINEMENT_REQUIRED':
            low, high = entry['bracket_ps']
            offset = (low + high) / 2
            entry['next_offset_ps'] = offset
            if prepare:
                folder = case_path(root, corner, mode, offset)
                runner.prepare(corner, mode, offset, folder)
                entry['prepared'] = inspect_case(folder, corner, mode, offset)
        arcs[key] = {**entry, 'points': points, 'pending_offsets_ps': pending, 'evidence': evidence}
    return {'source_reaudit_sha256': inventory['report_sha256'], 'legacy_observations': inventory['observations'],
            'runner_sha256': runner.sha(Path(runner.__file__)), 'planner_sha256': runner.sha(Path(__file__)),
            'resolution_ps': resolution, 'arcs': arcs, 'qualification': 'PROVISIONAL',
            'electrical_qualification': 'NOT_CHARACTERIZED', 'signoff_achieved': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('report', type=Path)
    parser.add_argument('--resolution-ps', type=float, default=250)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    root, report = args.root.resolve(), args.report.resolve()
    runner.require(not report.exists() and not report.is_relative_to(root), 'Report must be new and separate')
    result = plan(root, args.resolution_ps, args.prepare)
    report.parent.mkdir(parents=True, exist_ok=True)
    runner.write_json(report, result)
    for key, entry in result['arcs'].items():
        print(key, entry['state'], entry.get('bracket_ps'), entry.get('next_offset_ps'))


if __name__ == '__main__':
    main()

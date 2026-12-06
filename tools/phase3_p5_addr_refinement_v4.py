#!/usr/bin/env python3
"""Plan ADDR refinements from independently audited v2/v3 waveforms."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import phase3_p5_addr_matrix_v3 as runner
from phase3_p5_addr_matrix_reaudit_v2 import recover
from phase3_p5_addr_openmp_v4 import observation
from phase3_p5_addr_matrix_queue_v2 import ARCS, ANCHORS


def classify(points: dict[int, str], resolution: int) -> dict:
    runner.require(resolution > 0, 'Invalid resolution')
    if any(value not in ('PASS', 'FAIL') for value in points.values()):
        return {'state': 'REVIEW_REQUIRED'}
    if not set(ANCHORS).issubset(points):
        return {'state': 'AWAITING_ANCHORS'}
    passing = sorted(p for p, v in points.items() if v == 'PASS')
    failing = sorted(p for p, v in points.items() if v == 'FAIL')
    if not passing:
        return {'state': 'NO_PASS_IN_DOMAIN'}
    if not failing:
        return {'state': 'NO_FAIL_IN_DOMAIN'}
    lo, hi = max(failing), min(passing)
    if lo >= hi:
        return {'state': 'NONMONOTONIC'}
    result = {'bracket_ps': [lo, hi]}
    if hi - lo <= resolution:
        return {**result, 'state': 'BRACKETED_PROVISIONAL'}
    return {**result, 'state': 'REFINEMENT_REQUIRED', 'next_offset_ps': (lo + hi) // 2}


def folder_for(root, corner, pin, direction, mode, offset):
    return root / corner / f'ADDR{pin}_{direction}_{mode}_{offset:+g}ps'


def plan(source: Path, root: Path, resolution: int, prepare: bool) -> dict:
    runner.require(root.is_relative_to(runner.ROOT/'build') and not root.is_relative_to(source)
                   and not source.is_relative_to(root), 'Invalid refinement directory')
    recovered = recover(source)
    arcs = {}
    for corner in runner.CORNERS:
        for pin, direction, mode in ARCS:
            key = f'{corner}/{pin}/{direction}/{mode}'
            points, evidence, pending = {}, {}, []
            for label, case in recovered['cases'].items():
                if label.rsplit('/', 1)[0] != key:
                    continue
                offset = int(label.rsplit('/', 1)[1])
                if case['state'] == 'REAUDITED':
                    points[offset] = case['result']['status']
                    evidence[str(offset)] = case
                elif case['state'] in ('PREPARED', 'RUNNING', 'WAITING_FOR_EDA'):
                    pending.append(offset)
                else:
                    points[offset] = 'REVIEW_REQUIRED'
                    evidence[str(offset)] = case
            directory = root/corner
            if directory.exists():
                for folder in sorted(directory.glob(f'ADDR{pin}_{direction}_{mode}_*ps')):
                    pre = runner.validate(folder)
                    offset = int(pre['offset_ps'])
                    runner.require((pre['corner'], pre['pin'], pre['direction'], pre['mode'], pre['offset_ps']) ==
                                   (corner, pin, direction, mode, offset), 'Refinement identity mismatch')
                    runner.require(folder == folder_for(root,corner,pin,direction,mode,offset), 'Unexpected refinement path')
                    runner.require(offset not in points and offset not in pending, 'Duplicate source/refinement point')
                    observed, auditor = observation(folder)
                    if (observed/'exitcode.txt').is_file():
                        try:
                            result = auditor(observed)
                            if (observed/'audit.json').exists():
                                runner.require(json.loads((observed/'audit.json').read_text()) == result, 'Stored audit differs')
                            points[offset] = result['status']
                            evidence[str(offset)] = {'path': str(observed), 'result': result,
                                                     'attempt_sha256': runner.sha(observed/'attempt.json')}
                        except (ValueError, AssertionError, OSError, KeyError) as exc:
                            points[offset] = 'REVIEW_REQUIRED'
                            evidence[str(offset)] = {'path': str(folder), 'error': str(exc)}
                    else:
                        pending.append(offset)
            entry = classify(points,resolution)
            if pending and entry['state'] != 'REVIEW_REQUIRED':
                entry = {'state': 'AWAITING_OBSERVATIONS'}
            if entry['state'] == 'REFINEMENT_REQUIRED':
                offset = entry['next_offset_ps']
                folder = folder_for(root,corner,pin,direction,mode,offset)
                if prepare:
                    runner.prepare(corner,mode,offset,pin,direction,folder)
                    runner.validate(folder)
                    entry['prepared_path'] = str(folder)
                    entry['preflight_sha256'] = runner.sha(folder/'preflight.json')
            arcs[key] = {**entry, 'points': points, 'pending_offsets_ps': sorted(pending), 'evidence': evidence}
    return {'source_campaign': recovered['source_campaign'], 'source_campaign_sha256': recovered['source_campaign_sha256'],
            'source_runner_sha256': recovered['source_runner_sha256'], 'source_queue_sha256': recovered['source_queue_sha256'],
            'recovery_sha256': recovered['recovery_sha256'], 'runner_sha256': runner.sha(Path(runner.__file__)),
            'planner_sha256': runner.sha(Path(__file__)), 'resolution_ps': resolution, 'arcs': arcs,
            'qualification': 'PROVISIONAL', 'electrical_qualification': 'NOT_CHARACTERIZED', 'signoff_achieved': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('refinements', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--resolution-ps', type=int, default=250)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    source, root, output = args.source.resolve(), args.refinements.resolve(), args.output.resolve()
    runner.require(not output.exists() and not output.is_relative_to(source) and not output.is_relative_to(root),
                   'Report must be new and separate')
    result = plan(source,root,args.resolution_ps,args.prepare)
    output.parent.mkdir(parents=True,exist_ok=True)
    runner.write_json(output,result)
    for key, entry in result['arcs'].items():
        print(key,entry['state'],entry.get('bracket_ps'),entry.get('next_offset_ps'))


if __name__ == '__main__':
    main()

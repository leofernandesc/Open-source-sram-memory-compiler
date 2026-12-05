#!/usr/bin/env python3
"""Inventory traceable provisional P5 observations without promoting qualification."""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path

from phase3_p5_read_liberty import sha, require, PEX, BINDING, GDS, CORNERS

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build/phase3'
LANES = {(str(bit), str(polarity)) for bit in range(8) for polarity in range(2)}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text())


def checked(path: Path, digest: str) -> None:
    require(path.is_file() and sha(path) == digest, f'Artifact hash mismatch: {path}')


def metric_rows(export: Path) -> tuple[dict, list[dict]]:
    manifest = read_json(export / 'manifest.json')
    require(manifest['status'] == 'PROVISIONAL' and
            manifest['electrical_qualification'] == 'NOT_CHARACTERIZED' and
            manifest['signoff_achieved'] is False, 'Invalid export qualification')
    require(manifest['physical_pex_sha256'] == PEX and
            manifest['binding_sha256'] == BINDING, 'Physical identity mismatch')
    checked(export / 'metrics.csv', manifest['metrics_sha256'])
    for source, digest in manifest['sources'].items():
        checked(ROOT / source, digest)
    with (export / 'metrics.csv').open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    keys = set()
    for row in rows:
        key = tuple(row[k] for k in ('metric', 'corner', 'scope', 'cycle', 'bit', 'polarity', 'source'))
        require(key not in keys, f'Duplicate observation: {key}')
        keys.add(key)
        require(manifest['sources'].get(row['source']) == row['source_sha256'], 'Unbound observation source')
        if row['value']:
            require(row['status'] == 'PROVISIONAL' and math.isfinite(float(row['value'])), 'Invalid measurement')
        else:
            require(row['status'] == 'NOT_CHARACTERIZED', 'Invalid missing observation status')
    require(len(rows) == manifest['row_count'] and
            sum(not row['value'] for row in rows) == manifest['missing_value_count'], 'Export count mismatch')
    return manifest, rows


def lane_coverage(rows: list[dict]) -> dict:
    seen = {(r['bit'], r['polarity']) for r in rows if r['value']}
    require(seen <= LANES, 'Invalid measured lane')
    return {'observations': len(rows), 'measured': sum(bool(r['value']) for r in rows),
            'covered_lane_polarities': len(seen), 'required_lane_polarities': len(LANES),
            'missing_lane_polarities': [list(x) for x in sorted(LANES-seen)]}


def nominal_controls(manifest: dict, rows: list[dict]) -> dict:
    groups = {}
    for control in ('CSb', 'OEb', 'WEb'):
        for corner in CORNERS:
            for metric in ('tdis_upper_ps', 'ten_upper_ps'):
                nominal = []
                excluded = []
                for row in rows:
                    if (row['metric'] != metric or row['corner'] != corner or
                            not row['scope'].startswith(control+'_')):
                        continue
                    conditions = manifest['control_conditions'][row['scope']+'/'+corner]
                    if (conditions['period_ns'] != 20 or conditions['clock_high_ns'] != 10 or
                            conditions.get('clock_low_extension_ns', 0) or
                            conditions.get('weak_probe_extension_ns', 0)):
                        excluded.append(row)
                    else:
                        require(conditions['vdd_v'] == 1.8 and conditions['temp_c'] == 27 and
                                conditions['slew_ps'] == 50 and conditions['load_ff_per_bit'] == 10,
                                'Unexpected nominal control conditions')
                        nominal.append(row)
                groups[f'{control}/{corner}/{metric}'] = {
                    **lane_coverage(nominal), 'excluded_non_nominal_observations': len(excluded),
                    'excluded_non_nominal_measured': sum(bool(r['value']) for r in excluded),
                    'nominal_sources': sorted({r['source'] for r in nominal})}
    return groups


def snm_inventory(folder: Path) -> dict:
    manifest = read_json(folder/'manifest.json')
    require(manifest['status'] == 'PROVISIONAL' and
            manifest['electrical_qualification'] == 'NOT_CHARACTERIZED', 'Invalid SNM status')
    for name, digest in manifest['outputs'].items():
        checked(folder/name, digest)
    with (folder/'samples.csv').open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    with (folder/'attempts.csv').open(newline='') as stream:
        attempts = list(csv.DictReader(stream))
    require(len(rows) == manifest['sample_count'] and len(attempts) == manifest['attempt_count'], 'SNM count mismatch')
    require(len({(r['mode'], r['corner'], r['seed']) for r in rows}) == len(rows), 'Duplicate SNM seed')
    return {'samples': len(rows), 'attempts': len(attempts), 'mode_status': {
        '/'.join(k): v for k,v in sorted(Counter((r['mode'], r['corner'], r['status'], r['classification']) for r in rows).items())},
        'scope_approved': False, 'manifest_sha256': sha(folder/'manifest.json')}


def liberty_inventory(folder: Path, sta: Path) -> dict:
    manifest = read_json(folder/'manifest.json')
    receipt = read_json(sta/'receipt.json')
    require(manifest['status'] == 'EXPERIMENTAL_PILOT_NOT_QUALIFIED' and
            manifest['identity'] == {'physical_pex_sha256': PEX, 'binding_sha256': BINDING, 'gds_sha256': GDS},
            'Unexpected Liberty identity or status')
    require(receipt['status'] == 'PASS_EXPERIMENTAL_PARSER_AND_TABLES' and
            receipt['manifest_sha256'] == sha(folder/'manifest.json'), 'STA receipt mismatch')
    for corner in CORNERS:
        item = receipt['corners'][corner]
        name = f'sram_4x8_read_pilot_{corner.lower()}.lib'
        checked(folder/name, item['lib_sha256'])
        require(manifest['files'][name]['sha256'] == item['lib_sha256'] and item['opensta_exitcode'] == 0, 'Liberty/STA mismatch')
        for ext in ('log', 'tcl', 'exitcode'):
            checked(sta/f'{corner.lower()}.{ext}', item[f'{ext}_sha256'])
    return {'status': manifest['status'], 'corners': receipt['corners'],
            'manifest_sha256': sha(folder/'manifest.json'), 'receipt_sha256': sha(sta/'receipt.json')}


def bracket(points: dict[float, str], resolution_ps: float) -> dict:
    require(resolution_ps > 0 and all(math.isfinite(p) for p in points), 'Invalid bracket inputs')
    require(set(points.values()) <= {'PASS', 'FAIL'}, 'Unresolved bracket observation')
    passing = [p for p, v in points.items() if v == 'PASS']
    failing = [p for p, v in points.items() if v == 'FAIL']
    if not passing or not failing:
        return {'state': 'UNBOUNDED'}
    low, high = max(failing), min(passing)
    if low >= high:
        return {'state': 'NONMONOTONIC'}
    return {'state': 'BRACKETED_PROVISIONAL' if high-low <= resolution_ps else 'REFINEMENT_REQUIRED',
            'bracket_ps': [low, high], 'resolution_ps': resolution_ps}


def legacy_addr_inventory() -> dict:
    path = BUILD/'p5_addr_queue_reaudit_20261203.json'
    report = read_json(path)
    campaign = BUILD/'p5_addr_constraint_20261129'
    require(report['status'] == 'PASS_REAUDIT' and report['qualification'] == 'PROVISIONAL' and
            report['electrical_qualification'] == 'NOT_CHARACTERIZED', 'Invalid legacy ADDR replay')
    checked(campaign/'campaign.json', report['campaign_sha256'])
    checked(ROOT/'tools/phase3_p5_addr_constraint.py', report['runner_sha256'])
    checked(ROOT/'tools/phase3_p5_addr_queue.py', report['queue_runner_sha256'])
    points = {f'{c}/0/{direction}/{mode}': {} for c in CORNERS for direction,mode in (('rise','setup'),('fall','hold'))}
    for row in report['records']:
        key = f"{row['corner']}/0/{'rise' if row['mode']=='setup' else 'fall'}/{row['mode']}"
        require(key in points and row['state'] == 'AUDITED' and row['exitcode'] == 0 and
                row['electrical'] == row['recomputed']['status'], 'Invalid legacy point')
        offset = row['offset_ps']
        require(offset not in points[key], 'Duplicate legacy point')
        folder = campaign / row['path']
        require(folder.resolve().is_relative_to(campaign.resolve()), 'Legacy path outside campaign')
        require(set(row['hashes']) == {'preflight.json', 'attempt.json', 'audit.json', 'waveform.dat', 'ngspice.log', 'exitcode.txt'}, 'Incomplete legacy hash set')
        for name,digest in row['hashes'].items():
            checked(folder/name, digest)
        pre = read_json(folder/'preflight.json')
        require(pre['physical_pex_sha256'] == PEX and pre['binding_sha256'] == BINDING and
                (pre['corner'],pre['mode'],pre['offset_ps']) == (row['corner'],row['mode'],offset), 'Legacy identity mismatch')
        points[key][offset] = row['electrical']
    require(all(set(p) == {-1000,-250,0,100,250,1000,3000} for p in points.values()), 'Incomplete legacy matrix')
    return {'report_sha256': sha(path), 'observations': len(report['records']),
            'states': {key: {**bracket(value, 250), 'points':value} for key,value in points.items()}}


def snapshot(refinement: Path) -> dict:
    export = BUILD/'p5_metrics_pos_controles_20261201'
    manifest, rows = metric_rows(export)
    addr = read_json(refinement)
    require(addr['qualification'] == 'PROVISIONAL' and addr['signoff_achieved'] is False and
            addr['electrical_qualification'] == 'NOT_CHARACTERIZED', 'Invalid ADDR status')
    expected_arcs = {f'{corner}/{pin}/{direction}/{mode}' for corner in CORNERS for pin in range(2)
                     for direction, mode in (('fall','setup'), ('rise','setup'), ('rise','hold'), ('fall','hold'))}
    require(set(addr['arcs']) <= expected_arcs, 'Unexpected ADDR arc')
    return {'status': 'PROVISIONAL_COVERAGE_SNAPSHOT', 'electrical_qualification': 'NOT_CHARACTERIZED',
            'signoff_achieved': False, 'physical_pex_sha256': PEX, 'binding_sha256': BINDING, 'gds_sha256': GDS,
            'snapshot_tool_sha256': sha(Path(__file__)), 'metric_manifest_sha256': sha(export/'manifest.json'), 'metrics_sha256': manifest['metrics_sha256'],
            'verified_source_count': len(manifest['sources']), 'metric_status': {
                '/'.join(k): v for k,v in sorted(Counter((r['metric'], r['corner'], r['status']) for r in rows).items())},
            'nominal_control_coverage': nominal_controls(manifest, rows),
            'read_lane_coverage': {f'{c}/{m}': lane_coverage([r for r in rows if r['corner']==c and r['metric']==m])
                                   for c in CORNERS for m in ('tCLK_TO_DATA','DATA_slew')},
            'addr': {'report_sha256': sha(refinement), 'report_path': str(refinement.relative_to(ROOT)),
                     'v2_arc_status': {key: addr['arcs'].get(key, {}).get('state', 'NOT_IN_V2_CAMPAIGN') for key in sorted(expected_arcs)},
                     'legacy': legacy_addr_inventory()},
            'snm': snm_inventory(BUILD/'p5_extracted_snm_export_20261129'),
            'liberty': liberty_inventory(BUILD/'p5_read_liberty_pilot_20261202_v2', BUILD/'p5_read_liberty_sta_20261202_v2'),
            'limits': ['Historical source integrity and coverage inventory only; not an independent waveform audit.',
                       'Domain and numerical acceptance criteria remain unapproved.',
                       'ADDR coverage concerns read constraints; write ADDR, DATA and control setup/hold remain separate.',
                       'No new load/slew or PVT measurements inferred from prepared decks.',
                       'No qualified Liberty, interpolation, or external reproduction established.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('refinement', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = snapshot(args.refinement.resolve())
    with args.output.open('x') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
    print(f'{args.output}: {sha(args.output)}')


if __name__ == '__main__':
    main()

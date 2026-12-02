#!/usr/bin/env python3
"""Reaudit sealed bare-array SNM campaigns without running simulations."""

import argparse
import json
from pathlib import Path
import re
import subprocess

from phase3_p5_extracted_snm_recovery import audit_case
from phase6_array_snm import extract
from run_phase3_snm import ROOT, model_config, pinned, sha256, statistics


def audit_campaign(source, campaign, profile):
    manifest_path = campaign / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    if (manifest['scope'] != 'BARE_ARRAY_EXTRACTED_MOS_CLAMPED_TERMINALS'
            or manifest['status'] != 'PROVISIONAL'
            or (manifest['vdd_v'], manifest['temp_c'], manifest['step_v']) != (1.8, 27, .001)):
        raise ValueError(f'Unexpected campaign scope or conditions: {campaign}')
    for name, key in (
        ('tools/phase6_array_snm.py', 'source_sha256'),
        ('tools/phase3_p5_extracted_snm.py', 'runner_sha256'),
        ('tools/phase3_snm_measure.py', 'measurement_sha256'),
        ('sims/run_bitcell_snm_mismatch.py', 'template_sha256'),
    ):
        pinned(ROOT / name, manifest[key])
    cell = extract(source)
    if cell != manifest['cell'] or model_config(manifest) != manifest['model_config']:
        raise ValueError(f'Physical cell or model closure changed: {campaign}')
    version = subprocess.run(['ngspice', '--version'], capture_output=True, text=True,
                             check=True, timeout=10).stdout
    if version != manifest['ngspice_version']:
        raise ValueError(f'Simulator identity changed: {campaign}')
    conditions = ([('tt_mm', seed) for seed in range(20001, 20241)]
                  if profile == 'mismatch' else [('tt', 1001), ('ss', 1002), ('ff', 1003)])
    cases = [dict(mode=mode, corner=corner, seed=seed)
             for mode in ('hold', 'read') for corner, seed in conditions]
    if manifest['cases'] != cases:
        raise ValueError(f'Unexpected seed population: {campaign}')
    expected_paths = {campaign / case['mode'] / str(case['seed']) / 'result.json' for case in cases}
    if set(campaign.glob('*/*/result.json')) != expected_paths:
        raise ValueError(f'Unexpected or missing attempt receipts: {campaign}')
    records = []
    for case in cases:
        directory = campaign / case['mode'] / str(case['seed'])
        result = audit_case(directory, case, manifest_path, cell)
        if result is None or result['status'] != 'MEASURED':
            raise ValueError(f'Incomplete case: {directory}')
        log = (directory / 'ngspice.log').read_text(errors='replace')
        if (re.search(r'dc simulation aborted|analysis aborted|no convergence|timestep too small|^\s*(?:fatal|error):', log, re.I | re.M)
                or result['samples'] != 1801 or result['seed_reported'] != case['seed']):
            raise ValueError(f'Invalid simulation evidence: {directory}')
        records.append({**case, 'classification': result['classification'], 'snm_v': result['snm_v'],
                        'result_sha256': sha256(directory / 'result.json'),
                        'artifacts': result['artifacts']})
    groups = {}
    for mode in ('hold', 'read'):
        for corner in sorted({case['corner'] for case in cases}):
            selected = [record for record in records if record['mode'] == mode and record['corner'] == corner]
            groups[f'{mode}/{corner}'] = dict(attempted=len(selected), valid=len(selected), invalid=0,
                                            statistics=statistics([record['snm_v'] for record in selected]))
    summary_path = campaign / 'summary.json'
    expected_summary = dict(status='PROVISIONAL', electrical_qualification='NOT_CHARACTERIZED',
                            manifest_sha256=sha256(manifest_path), groups=groups)
    if json.loads(summary_path.read_text()) != expected_summary:
        raise ValueError(f'Summary does not reproduce: {campaign}')
    return dict(path=str(campaign.relative_to(ROOT)), manifest_sha256=sha256(manifest_path),
                summary_sha256=sha256(summary_path), cell=cell, groups=groups, records=records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('array_root', type=Path)
    parser.add_argument('campaign_root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    array_root, campaign_root, output = (path.resolve() for path in (args.array_root, args.campaign_root, args.output))
    campaigns = {}
    for depth, source_name in (('8x8', '8x8_v2'), ('32x8', '32x8')):
        for profile in ('nominal', 'mismatch'):
            key = f'{depth}/{profile}'
            campaigns[key] = audit_campaign(array_root / source_name, campaign_root / depth / profile, profile)
            print(f'{key}: {len(campaigns[key]["records"])} receipts verified', flush=True)
    report = dict(status='PASS_OFFLINE_SNM_REAUDIT', qualification='PROVISIONAL',
                  electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                  audit_sha256=sha256(Path(__file__)),
                  limitation='Central bare-array cell with ideal terminal clamps; local mismatch only. '
                             'No distributed RC, peripheral, full-macro stability or yield qualification.',
                  campaigns=campaigns)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main()

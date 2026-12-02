#!/usr/bin/env python3
"""Extract distributed RC from a DRC/LVS-verified public SRAM stream."""
import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path
import re
import shutil

from phase3_rc_extraction import ROOT, MAGIC_RC, logical_cards, sha256
from phase6_array_pex import audit_block, extract_block, verify
from phase6_public_candidate import ports


def reaudit(previous, output, pins, mos, result, rail_counts):
    """Recheck sealed raw exports without repeating the EDA job."""
    receipt_path = previous/'manifest.json'
    receipt = json.loads(receipt_path.read_text())
    for key in ('scope', 'rows', 'source_receipt_sha256', 'gds_sha256', 'magic_rc_sha256'):
        if receipt.get(key) != result[key]:
            raise ValueError(f'Previous PEX {key} differs')
    if receipt.get('status') != 'PASS_PUBLIC_RC_STRUCTURE' and receipt.get('error') != 'ValueError: RC and C-only capacitance pair totals differ':
        raise ValueError('Previous PEX must have completed conversion and reached capacitance audit')
    for name, digest in receipt['artifacts'].items():
        verify(previous/name, digest)
    required = ('extracted_rc.spice', 'c_only.spice', 'phase3_rc_flat.ext',
                'phase3_rc_flat.res.ext', 'phase3_rc_flat.mag', 'magic.log', 'extract.tcl')
    if any(name not in receipt['artifacts'] for name in required):
        raise ValueError('Previous PEX is missing sealed raw extraction artifacts')
    if 'PHASE3_EXTRACTION_COMPLETE=1' not in (previous/'magic.log').read_text():
        raise ValueError('Previous conversion completion marker missing')
    optional = ('conversion_receipt.json', 'physical_extraction.log', 'physical_extract.tcl',
                'full_extract_template.tcl')
    if 'conversion_receipt.json' in receipt['artifacts']:
        conversion = json.loads((previous/'conversion_receipt.json').read_text())
        if conversion['returncode'] != 0:
            raise ValueError('Previous conversion exit differs from zero')
    output.mkdir(parents=True, exist_ok=False)
    try:
        for name in (*required, *(name for name in optional if name in receipt['artifacts'])):
            shutil.copy2(previous/name, output/name)
            verify(output/name, receipt['artifacts'][name])
        shutil.copy2(receipt_path, output/'source_pex_manifest.json')
        result.update(audit_only=True, source_pex_manifest_sha256=sha256(receipt_path),
                      source_pex=str(previous), audit_code_sha256=sha256(Path(__file__).with_name('phase6_array_pex.py')))
        for key in ('magic_version', 'magic_executable', 'magic_executable_sha256', 'magic_library_sha256'):
            result[key] = receipt[key]
        audit_block(output, pins, mos, result, rail_counts)
        result['status'] = 'PASS_PUBLIC_RC_STRUCTURE'
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    finally:
        result['artifacts'] = {p.name: sha256(p) for p in sorted(output.iterdir())
                               if p.is_file() and p.name != 'manifest.json'}
        (output/'manifest.json').write_text(json.dumps(result, indent=2)+'\n')
        print(json.dumps({k: v for k, v in result.items() if k != 'artifacts'}, indent=2), flush=True)
    return int(result['status'] != 'PASS_PUBLIC_RC_STRUCTURE')


def extract(source, output, magic, timeout, audit_from=None):
    record = json.loads((source/'results.json').read_text())
    if (record['status'] != 'PASS_PUBLIC_STREAM_DRC_LVS'
            or record['stream_drc_groups'] != 0 or not record['lvs_unique']
            or record['expected_mos'] != record['expanded_mos']):
        raise ValueError('Verified public GDS required')
    for name, digest in record['artifacts'].items():
        verify(source/name, digest)
    rows = record['rows']
    if sorted(record['ports']) != sorted(ports(rows)):
        raise ValueError('Unexpected public port contract')
    top = f'sram_{rows}x8_wrapper'
    gds = source/(top+'.gds')
    verify(gds, record['public_gds_sha256'])
    reference = logical_cards((source/'reference.spice').read_text())
    rails = Counter(node for card in reference if card.startswith('M')
                    for node in card.split()[1:5])
    # Magic preserves the bracketed names from DEF/GDS. The LVS reference
    # uses scalar names, so the physical interface is checked independently.
    pins = [re.sub(r'^(ADDR|DATA)(\d+)$', r'\1[\2]', pin) for pin in record['ports']]
    result = dict(status='ERROR', scope='complete public SRAM distributed RC',
                  rows=rows, electrical_qualification='NOT_CHARACTERIZED',
                  source_receipt_sha256=sha256(source/'results.json'),
                  gds_sha256=sha256(gds), magic_rc_sha256=sha256(MAGIC_RC))
    if audit_from is not None:
        return reaudit(audit_from, output, pins, record['expected_mos'], result,
                       (rails['VDD'], rails['VSS']))
    output.mkdir(parents=True, exist_ok=False)
    return extract_block(gds, output, timeout, magic, top, pins, record['expected_mos'],
                         result, (rails['VDD'], rails['VSS']), 'PASS_PUBLIC_RC_STRUCTURE')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--timeout', type=int, default=3600)
    parser.add_argument('--magic', default=str(ROOT/'build/phase3/read_path_20261117/magic-8.3.703/bin/magic'))
    parser.add_argument('--audit-from', type=Path, help='Audit sealed raw exports into a fresh output directory')
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    if args.audit_from is not None:
        raise SystemExit(extract(args.source.resolve(), output, args.magic, args.timeout,
                                 args.audit_from.resolve()))
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(extract(args.source.resolve(), output, args.magic, args.timeout))

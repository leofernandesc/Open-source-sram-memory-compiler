#!/usr/bin/env python3
"""Extract distributed RC from a DRC/LVS-verified public SRAM stream."""
import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path
import re

from phase3_rc_extraction import ROOT, MAGIC_RC, logical_cards, sha256
from phase6_array_pex import extract_block, verify
from phase6_public_candidate import ports


def extract(source, output, magic, timeout):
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
    output.mkdir(parents=True, exist_ok=False)
    return extract_block(gds, output, timeout, magic, top, pins, record['expected_mos'],
                         result, (rails['VDD'], rails['VSS']), 'PASS_PUBLIC_RC_STRUCTURE')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--timeout', type=int, default=3600)
    parser.add_argument('--magic', default=str(ROOT/'build/phase3/read_path_20261117/magic-8.3.703/bin/magic'))
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(extract(args.source.resolve(), output, args.magic, args.timeout))

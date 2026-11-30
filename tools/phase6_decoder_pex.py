#!/usr/bin/env python3
"""Audit standalone decoder distributed RC against the verified native and stream views."""
import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path

from phase3_rc_extraction import ROOT, MAGIC_RC, sha256, logical_cards
from phase6_array_pex import extract_block, verify


def extract(source, stream, output, magic):
    native_path, stream_path = source/'results.json', stream/'results.json'
    native = json.loads(native_path.read_text())
    check = json.loads(stream_path.read_text())
    if (native['status'] != 'PASS_NATIVE_DECODER' or check['status'] != 'PASS_STREAM_DECODER'
            or native['depth'] != check['rows'] or native['expanded_mos'] != check['expanded_mos']):
        raise ValueError('Expected matching native and stream decoder verification')
    verify(native_path, check['source_receipt_sha256'])
    for path, record in [(source, native), (stream, check)]:
        for name, digest in record['artifacts'].items():
            verify(path/name, digest)
    top = f"decoder_{native['depth']}"
    gds = source/(top + '.gds')
    verify(gds, check['gds_sha256'])
    reference = logical_cards((source/'reference.spice').read_text())
    rails = Counter(node for card in reference if card.startswith('M')
                    for node in card.split()[1:5])
    result = dict(status='ERROR', scope='isolated row decoder', rows=native['depth'],
                  electrical_qualification='NOT_CHARACTERIZED', gds_sha256=sha256(gds),
                  source_receipt_sha256=sha256(native_path), stream_receipt_sha256=sha256(stream_path),
                  magic_rc_sha256=sha256(MAGIC_RC))
    output.mkdir(parents=True, exist_ok=False)
    return extract_block(gds, output, 1800, magic, top, native['ports'], native['expanded_mos'],
                         result, (rails['VDD'], rails['VSS']), 'PASS_DECODER_RC_STRUCTURE')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ['source', 'stream', 'output']:
        parser.add_argument(key, type=Path)
    parser.add_argument('--magic', default=str(ROOT/'build/phase3/read_path_20261117/magic-8.3.703/bin/magic'))
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(extract(args.source.resolve(), args.stream.resolve(), output, args.magic))

#!/usr/bin/env python3
"""Prepare a new public capture ECO with a pinned PDK read-select cell."""
import argparse
import json
from pathlib import Path

import phase6_public_capture_candidate as baseline
from phase6_public_candidate import ROOT, audit_core, sha

BASE_GENERATOR_SHA = '8b0b0698ece7bcd4655785a044d832a8d2001a59debfa6845a50c5ecd712ac64'
READ_DRIVERS = ('nor3b_2', 'nor3b_4')


def make_read_select_core(depth, driver, delay, stages, decoder, read_driver):
    if sha(Path(baseline.__file__)) != BASE_GENERATOR_SHA:
        raise ValueError('Baseline capture generator differs from sealed ECO')
    if read_driver not in READ_DRIVERS:
        raise ValueError('Unsupported read-select cell')
    source = baseline.make_capture_core(depth, driver, delay, stages, decoder)
    name = baseline.PREFIX + read_driver
    card = baseline.pdk_definition(read_driver)
    if f'.subckt {name} ' in source:
        if baseline.definition(source, name) != card:
            raise ValueError('Existing read-select definition differs from pinned PDK')
    else:
        source = source.rstrip() + '\n\n' + card + '\n'
    prefix = 'Xmapped12675 OEb CSb WEb VSS VSS VDD VDD n17 '
    source = baseline.replace_once(source, prefix + baseline.PREFIX + 'nor3b_1', prefix + name)
    if source.count('Xmapped12725 n75 n17 VSS VSS VDD VDD n18 ' + baseline.PREFIX + 'dfxtp_1') != 1:
        raise ValueError('Read-select capture topology changed')
    audit_core(source, depth)
    return source


def prepare(depth, driver, delay, stages, decoder, read_driver, output):
    original = baseline.make_capture_core(depth, driver, delay, stages, decoder)
    source = make_read_select_core(depth, driver, delay, stages, decoder, read_driver)
    proof = audit_core(source, depth)
    output.mkdir(parents=True, exist_ok=False)
    (output/'core.spice').write_text(source)
    import hashlib
    proof.update(status='STRUCTURAL_PASS_CAPTURE_ECO', driver=driver, read_driver=read_driver,
                 delay_cell=delay, delay_stages=stages,
                 baseline_core_sha256=sha(ROOT/f'build/phase6_public_20261129/{depth}x8/core.spice'),
                 baseline_capture_generator_sha256=BASE_GENERATOR_SHA,
                 baseline_capture_core_sha256=hashlib.sha256(original.encode()).hexdigest(),
                 core_sha256=sha(output/'core.spice'), hd_spice_sha256=baseline.HD_SHA,
                 generator_sha256=sha(Path(__file__)),
                 decoder_receipt_sha256=sha(decoder/'results.json') if decoder else None)
    (output/'manifest.json').write_text(json.dumps(proof, indent=2)+'\n')
    print(output, proof['status'], proof['core_sha256'], flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('depth', type=int, choices=(8, 16, 32))
    p.add_argument('driver', choices=baseline.DRIVERS)
    p.add_argument('delay', choices=baseline.DELAYS)
    p.add_argument('stages', type=int, choices=(0, 1, 2, 3))
    p.add_argument('output', type=Path)
    p.add_argument('--read-driver', choices=READ_DRIVERS, required=True)
    p.add_argument('--decoder', type=Path)
    args = p.parse_args()
    if not args.output.resolve().is_relative_to(ROOT/'build'):
        p.error('Fresh output under build required')
    prepare(args.depth, args.driver, args.delay, args.stages, args.decoder, args.read_driver, args.output)

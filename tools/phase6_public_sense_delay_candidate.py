#!/usr/bin/env python3
"""Generate a physical sense delay ECO from the sealed read-select candidate."""
import argparse
import hashlib
import json
from pathlib import Path

import phase6_public_capture_candidate as baseline
import phase6_public_read_select_candidate as read_select
from phase6_public_candidate import ROOT, audit_core, sha

BASE_GENERATOR_SHA = read_select.BASE_GENERATOR_SHA
BASE_READ_GENERATOR_SHA = '47107a4a47e5dfe24fed8936f32ceb5ddb9aa8439b0b74173121f9e1dc9e32d8'
BASE_DELAY_STAGES = 2


def make_sense_core(depth, driver, delay, stages, decoder, read_driver):
    if sha(Path(read_select.__file__)) != BASE_READ_GENERATOR_SHA:
        raise ValueError('Sealed read-select generator changed')
    if not BASE_DELAY_STAGES < stages <= 10:
        raise ValueError('Expected three to ten total physical delay stages')
    source = read_select.make_read_select_core(depth, driver, delay, BASE_DELAY_STAGES, decoder, read_driver)
    previous = f'SENSE_DLY{BASE_DELAY_STAGES-1}'
    old = f'Xmapped12837 n18 {previous} VSS VSS VDD VDD n100 {baseline.PREFIX}and2_4'
    cells = []
    for stage in range(BASE_DELAY_STAGES, stages):
        node = f'SENSE_DLY{stage}'
        cells.append(f'Xsense_delay{stage} {previous} VSS VSS VDD VDD {node} {baseline.PREFIX}{delay}')
        previous = node
    cells.append(f'Xmapped12837 n18 {previous} VSS VSS VDD VDD n100 {baseline.PREFIX}and2_4')
    source = baseline.replace_once(source, old, '\n'.join(cells))
    audit_core(source, depth)
    return source


def prepare(depth, driver, delay, stages, decoder, read_driver, output):
    original = baseline.make_capture_core(depth, driver, delay, BASE_DELAY_STAGES, decoder)
    parent = read_select.make_read_select_core(depth, driver, delay, BASE_DELAY_STAGES, decoder, read_driver)
    source = make_sense_core(depth, driver, delay, stages, decoder, read_driver)
    proof = audit_core(source, depth)
    output.mkdir(parents=True, exist_ok=False)
    (output/'core.spice').write_text(source)
    proof.update(status='STRUCTURAL_PASS_SENSE_DELAY_ECO', driver=driver, read_driver=read_driver,
                 delay_cell=delay, delay_stages=stages, baseline_delay_stages=BASE_DELAY_STAGES,
                 baseline_core_sha256=sha(ROOT/f'build/phase6_public_20261129/{depth}x8/core.spice'),
                 baseline_capture_generator_sha256=BASE_GENERATOR_SHA,
                 baseline_read_generator_sha256=BASE_READ_GENERATOR_SHA,
                 baseline_capture_core_sha256=hashlib.sha256(original.encode()).hexdigest(),
                 baseline_read_core_sha256=hashlib.sha256(parent.encode()).hexdigest(),
                 core_sha256=sha(output/'core.spice'), hd_spice_sha256=baseline.HD_SHA,
                 generator_sha256=sha(Path(__file__)),
                 decoder_receipt_sha256=sha(decoder/'results.json') if decoder else None)
    (output/'manifest.json').write_text(json.dumps(proof, indent=2)+'\n')
    print(output, proof['status'], proof['core_sha256'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=(8,16,32))
    parser.add_argument('driver', choices=baseline.DRIVERS)
    parser.add_argument('delay', choices=baseline.DELAYS)
    parser.add_argument('stages', type=int, choices=range(3,11))
    parser.add_argument('output', type=Path)
    parser.add_argument('--read-driver', choices=read_select.READ_DRIVERS, required=True)
    parser.add_argument('--decoder', type=Path)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    prepare(args.depth,args.driver,args.delay,args.stages,args.decoder,args.read_driver,args.output)

#!/usr/bin/env python3
"""Assemble hash-verified physical and behavioral views pending characterization."""
import argparse
import json
from pathlib import Path
import re
import shutil

import gdstk

from export_sram_verilog import DEPTHS, ROOT, sha, specialize


def verify(path, expected):
    if sha(path) != expected:
        raise ValueError(f'Artifact hash mismatch: {path}')


def read_receipt(path):
    return json.loads(path.read_text())


def expected_pins(depth):
    result = {f'ADDR[{i}]': ('INPUT', 'SIGNAL') for i in range(depth.bit_length()-1)}
    result.update({f'DATA[{i}]': ('INOUT', 'SIGNAL') for i in range(8)})
    result.update(CLK=('INPUT', 'CLOCK'), CSb=('INPUT', 'SIGNAL'),
                  OEb=('INPUT', 'SIGNAL'), WEb=('INPUT', 'SIGNAL'),
                  VDD=('INOUT', 'POWER'), VSS=('INOUT', 'GROUND'))
    return result


def verify_interface(gds, lef, model, depth):
    top = f'sram_{depth}x8_wrapper'
    pins = expected_pins(depth)
    text = lef.read_text()
    if re.findall(r'(?m)^MACRO\s+(\S+)\s*$', text) != [top]:
        raise ValueError('LEF macro name mismatch')
    actual = {}
    for pin, body in re.findall(r'(?ms)^\s*PIN (\S+)\s*\n(.*?)^\s*END \1\s*$', text):
        direction = re.findall(r'(?m)^\s*DIRECTION (\S+)\s*;', body)
        use = re.findall(r'(?m)^\s*USE (\S+)\s*;', body)
        if pin in actual or len(direction) != 1 or len(use) != 1:
            raise ValueError(f'Invalid LEF pin {pin}')
        actual[pin] = (direction[0], use[0])
    if actual != pins:
        raise ValueError('LEF pin contract mismatch')
    size, = re.findall(r'(?m)^\s*SIZE ([\d.]+) BY ([\d.]+)\s*;', text)
    physical, = gdstk.read_gds(gds).top_level()
    (left, bottom), (right, upper) = physical.bounding_box()
    if physical.name != top or set(label.text for label in physical.labels) != set(pins):
        raise ValueError('GDS master or public labels mismatch')
    if max(abs(left), abs(bottom), abs(right-float(size[0])), abs(upper-float(size[1]))) > .001:
        raise ValueError('GDS/LEF footprint mismatch')
    source = ROOT/'rtl/sram_model.v'
    if model.read_text() != specialize(source.read_text(), depth):
        raise ValueError('Verilog differs from fixed-depth behavioral source')
    return [float(size[0]), float(size[1])]


def physical_views(depth, stream, abstract):
    proof = read_receipt(stream/'results.json')
    if depth == 4:
        if abstract != stream:
            raise ValueError('4x8 requires the preserved baseline folder for both physical views')
        inventory = read_receipt(stream/'manifest.json')
        if inventory['status'] != 'BASELINE_CAPTURED':
            raise ValueError('Preserved 4x8 baseline required')
        for item in inventory['artifacts'].values():
            verify(stream/Path(item['copied_to']).name, item['sha256'])
        gds, lef = stream/'sram_4x8.gds', stream/'sram_4x8.lef'
        if (proof['status'] != 'PASS_GEOMETRY_LVS' or proof['drc'] != 0
                or proof['lvs'] != 'UNIQUE_MATCH'):
            raise ValueError('4x8 geometry and LVS proof required')
        verify(gds, proof['artifacts'][gds.name])
        return gds, lef, proof['mos'], stream/'manifest.json'
    master = f'sram_{depth}x8_wrapper'
    gds, lef = stream/(master+'.gds'), abstract/(master+'.lef')
    lep = read_receipt(abstract/'results.json')
    if (proof['rows'] != depth or proof['status'] != 'PASS_PUBLIC_STREAM_DRC_LVS'
            or proof['stream_drc_groups'] != 0 or not proof['lvs_unique']
            or proof['expected_mos'] != proof['expanded_mos']):
        raise ValueError('Verified public stream required')
    if (lep['status'] != 'PASS_PUBLIC_GEOMETRY_ABSTRACT' or lep['rows'] != depth
            or lep['master'] != master or lep['gds_sha256'] != proof['public_gds_sha256']
            or lep['source_receipt_sha256'] != sha(stream/'results.json')):
        raise ValueError('LEF receipt does not bind to this GDS stream')
    for folder, record in ((stream, proof), (abstract, lep)):
        for name, digest in record['artifacts'].items():
            verify(folder/name, digest)
    verify(gds, proof['public_gds_sha256'])
    return gds, lef, proof['expanded_mos'], abstract/'results.json'


def package(depth, stream, abstract, behavioral, output):
    gds, lef, mos, physical_receipt = physical_views(depth, stream, abstract)
    verilog_receipt = behavioral/'manifest.json'
    proof = read_receipt(verilog_receipt)
    master = f'sram_{depth}x8_wrapper'
    if (proof['status'] != 'PASS_BEHAVIORAL_VIEW' or proof['depth'] != depth
            or proof['module'] != master or proof['regression']['depth'] != depth):
        raise ValueError('Verified fixed-depth behavioral view required')
    for name, digest in proof['inputs'].items():
        verify(ROOT/name, digest)
    for name, digest in proof['outputs'].items():
        verify(behavioral/name, digest)
    model = behavioral/f'sram_{depth}x8.v'
    size = verify_interface(gds, lef, model, depth)
    output.mkdir(parents=True, exist_ok=False)
    artifacts = {}
    for source, suffix in ((gds, '.gds'), (lef, '.lef'), (model, '.v')):
        target = output/(master+suffix)
        shutil.copyfile(source, target)
        verify(target, sha(source))
        artifacts[target.name] = sha(target)
    result = dict(status='PASS_CANDIDATE_VIEW_INTERFACE', depth=depth, master=master,
                  qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                  liberty_status='PENDING_CHARACTERIZATION',
                  electrical_equivalence='PENDING_QUALIFICATION',
                  size_um=size, mos=mos, pins=expected_pins(depth),
                  behavioral_checks=proof['regression']['checks'],
                  receipts={str(p.relative_to(ROOT)): sha(p) for p in
                            (stream/'results.json', physical_receipt, verilog_receipt)},
                  artifacts=artifacts)
    (output/'manifest.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=DEPTHS)
    parser.add_argument('sources', nargs='*', type=Path, metavar='SOURCE',
                        help='Optional explicit stream, abstract and behavioral folders, in order')
    parser.add_argument('output', type=Path, help='New package directory')
    args = parser.parse_args()
    sources = args.sources
    if not sources:
        build = ROOT/'build'
        size = f'{args.depth}x8'
        if args.depth == 4:
            stream = abstract = build/'phase6_area_p6_20261129/baseline'
        else:
            stream = build/'phase6_public_stream_20261129'/(size+'_v1')
            abstract = build/'phase6_public_lef_20261129'/(size+'_v1')
        sources = [stream, abstract, build/'phase6_verilog_20261129'/size]
    elif len(sources) != 3:
        parser.error('Provide either just the output or all three sources and the output')
    package(args.depth, *(path.resolve() for path in sources), args.output.resolve())

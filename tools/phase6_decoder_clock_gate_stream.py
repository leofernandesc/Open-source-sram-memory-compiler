#!/usr/bin/env python3
"""Independently verify stream placement, full DRC and LVS of the clock ECO."""
from __future__ import annotations

import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

import gdstk

from phase6_array_physical import receipt
from phase6_decoder_clock_gate_physical import candidate
from run_direct_abutment import ROOT, RC, SETUP, normal_mos, run, sha


def check(source, output):
    native = json.loads((source/'results.json').read_text())
    if native['status'] != 'PASS_NATIVE_DECODER' or native.get('placement') != 'clock_gate_row_slices':
        raise ValueError('Verified clock ECO native layout required')
    for name, digest in native['artifacts'].items():
        if sha(source/name) != digest:
            raise ValueError(f'Native artifact changed: {name}')
    depth = native['depth']
    top, ports, slices, groups, _, reference, expected_mos = candidate(depth, native.get('output_pullup_factor', 1))
    if native['expanded_mos'] != expected_mos or native['ports'] != ports:
        raise ValueError('Native reference device count or port order differs')
    if (source/'reference.spice').read_text() != reference:
        raise ValueError('Native reference differs from regenerated candidate')
    gds = source/(top + '.gds')
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status='FAIL', rows=depth, scope=native['scope'],
                  source_receipt_sha256=sha(source/'results.json'),
                  gds_sha256=sha(gds), qualification='NOT_CHARACTERIZED',
                  generator_sha256=sha(Path(__file__)))
    build = Path(tempfile.mkdtemp(prefix='decoder-clock-stream-', dir=ROOT/'build/direct_abutment'))
    try:
        lib = gdstk.read_gds(gds)
        tops = lib.top_level()
        if len(tops) != 1 or tops[0].name != top:
            raise ValueError('Unexpected stream top')
        cell = tops[0]
        # Derive coordinates from the electrical slice list instead of trusting
        # either the native placement receipt or the generated Magic commands.
        expected = Counter({('row_decoder', 0., 0.): 1})
        for band, group in enumerate(groups):
            for column, card in enumerate(slices[group]):
                kind = 'p' if '__pfet_' in card[5] else 'n'
                width = int(float(next(v[2:] for v in card if v.startswith('W='))))
                expected[(f'decoder_mos_{kind}{width}', column*7., 60.+25.*band)] += 1
        declared = Counter((name, round(x*.005, 6), round(y*.005, 6))
                           for name, x, y in native['instances_internal'])
        actual = Counter()
        for ref in cell.references:
            if ref.rotation or ref.x_reflection or ref.magnification != 1:
                raise ValueError('Unexpected stream transform')
            actual[(ref.cell_name, *[round(x, 6) for x in ref.origin])] += 1
        if expected != actual or expected != declared:
            raise ValueError(f'Stream/native placement mismatch: missing {expected-actual}; extra {actual-expected}')
        result.update(bbox_um=cell.bounding_box(), instances=dict(Counter(ref.cell_name for ref in cell.references)))
        commands = f'''gds read {gds}
load {top}
select top cell
expand
flatten stream_flat
load stream_flat
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "STREAM_DRC=[llength [drc listall why]]"
puts "STREAM_DETAILS=[drc listall why]"
save stream_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o {output}/stream_extracted.spice
quit -noprompt
'''
        (output/'stream.tcl').write_text(commands)
        log = run(['magic', '-dnull', '-noconsole', '-rcfile', RC], build, output/'magic.txt', commands)
        if re.findall(r'^STREAM_DRC=(\d+)$', log, re.M) != ['0']:
            raise ValueError('Full stream DRC failed')
        normalized, count = normal_mos((output/'stream_extracted.spice').read_text(), top)
        if count != expected_mos:
            raise ValueError('Stream MOS count differs')
        extracted_ports = re.search(r'(?m)^\.subckt \S+ (.*)$', normalized)[1].split()
        if len(extracted_ports) != len(ports) or set(extracted_ports) != set(ports):
            raise ValueError('Stream ports differ')
        (output/'layout_mos.spice').write_text(normalized)
        shutil.copyfile(source/'reference.spice', output/'reference.spice')
        run(['netgen', '-batch', 'lvs', f'{output}/layout_mos.spice {top}',
             f'{output}/reference.spice {top}', SETUP, output/'lvs.txt'], build, output/'netgen.txt')
        report = (output/'lvs.txt').read_text()
        if ('Final result: Circuits match uniquely.' not in report or
                re.search(r'(?i)property errors|do not match|black.box|placeholder|failed to open', report)):
            raise ValueError('Full stream LVS failed')
        result.update(status='PASS_STREAM_DECODER', drc_groups=0,
                      lvs='UNIQUE_MATCH_W_L_TERMINALS', expanded_mos=count)
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    receipt(output, result)
    print(result['status'], result.get('error', ''), output, flush=True)
    return int(result['status'] != 'PASS_STREAM_DECODER')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    source, output = (ROOT/args.source).resolve(), (ROOT/args.output).resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('Fresh build output required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(check(source, output))

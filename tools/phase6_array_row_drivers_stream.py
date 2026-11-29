#!/usr/bin/env python3
"""Independently reimport wordline-driver GDS and recover each row's 6T topology."""
from __future__ import annotations

import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

import gdstk
from phase6_array_physical import receipt
from run_direct_abutment import ROOT, RC, SETUP, WIDTH, HEIGHT, normal_mos, run, sha
from validate_direct_abutment import cards, inspect_array


def verify_rows(source, rows):
    devices = cards(source)
    used = set()
    wordlines = {}
    for row in range(rows):
        gate = f'ROW{row}'
        for stage, width in enumerate((1.68, 5.04)):
            outputs = []
            for rail, kind in (('VDD', 'pfet'), ('VSS', 'nfet')):
                candidates = []
                for device in devices:
                    if device[2] != gate or device[4] != rail or device[5] != f'sky130_fd_pr__{kind}_01v8' or rail not in (device[1], device[3]):
                        continue
                    params = dict(re.findall(r'(\w+)=([^\s]+)', ' '.join(device)))
                    if float(params['w']) == width and float(params['l']) == .15:
                        candidates.append(device)
                if len(candidates) != 1 or candidates[0][0] in used:
                    raise ValueError(f'Row {row}, stage {stage}: inverter topology differs')
                device = candidates[0]
                used.add(device[0])
                outputs.append(device[3] if device[1] == rail else device[1])
            if outputs[0] != outputs[1] or outputs[0] in ('VDD', 'VSS'):
                raise ValueError(f'Row {row}: inverter output not common')
            gate = outputs[0]
        if gate in wordlines:
            raise ValueError('Wordline outputs alias')
        wordlines[gate] = f'WL{row}'
    storage = []
    for device in devices:
        if device[0] in used:
            continue
        device[2] = wordlines.get(device[2], device[2])
        storage.append(' '.join(device))
    states = inspect_array('\n'.join(storage), rows, 8)
    return dict(driver_mos=len(used), storage_mos=len(storage), storage_nodes=len(states), wordlines=wordlines)


def check(source, output):
    native = json.loads((source/'results.json').read_text())
    if native['status'] != 'PASS_NATIVE_ROW_DRIVERS':
        raise ValueError('Native DRC/LVS gate not passed')
    for name, digest in native['artifacts'].items():
        if sha(source/name) != digest:
            raise ValueError(f'Native artifact changed: {name}')
    rows = native['rows']
    top = f'array_{rows}x8_wl_drivers'
    gds = source/(top+'.gds')
    lib = gdstk.read_gds(gds)
    tops = lib.top_level()
    if len(tops) != 1 or tops[0].name != top:
        raise ValueError('Wrong GDS top')
    cell = tops[0]
    expected = {'bitcell_6t_abut': {(b*WIDTH*.005, (5000+r*HEIGHT)*.005) for r in range(rows) for b in range(8)},
                'wl_driver': {((-400*rows-3600)*.005, (4600+r*5000)*.005) for r in range(rows)}}
    actual = {name: [] for name in expected}
    for ref in cell.references:
        if ref.cell_name not in actual or ref.rotation or ref.x_reflection or ref.magnification != 1:
            raise ValueError('Unexpected GDS instance or transform')
        actual[ref.cell_name].append(tuple(round(x, 6) for x in ref.origin))
    for name, points in expected.items():
        if len(actual[name]) != len(points) or set(actual[name]) != {tuple(round(x, 6) for x in p) for p in points}:
            raise ValueError(f'Unexpected {name} placement')
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status='FAIL', rows=rows, source_receipt_sha256=sha(source/'results.json'), gds_sha256=sha(gds),
                  scope=native['scope'], bbox_um=cell.bounding_box())
    build = Path(tempfile.mkdtemp(prefix='row-driver-stream-', dir=ROOT/'build/direct_abutment'))
    try:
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
            raise ValueError('Stream DRC failed')
        extracted = (output/'stream_extracted.spice').read_text()
        normalized, count = normal_mos(extracted, top)
        if count != rows*52:
            raise ValueError('Stream MOS count differs')
        ports = re.search(r'(?m)^\.subckt \S+ (.*)$', normalized)[1].split()
        if len(ports) != len(native['ports']) or set(ports) != set(native['ports']):
            raise ValueError('Stream ports differ')
        (output/'layout_mos.spice').write_text(normalized)
        shutil.copyfile(source/'reference.spice', output/'reference.spice')
        run(['netgen', '-batch', 'lvs', f'{output}/layout_mos.spice {top}', f'{output}/reference.spice {top}', SETUP, output/'lvs.txt'], build, output/'netgen.txt')
        report = (output/'lvs.txt').read_text()
        if 'Final result: Circuits match uniquely.' not in report or re.search(r'(?i)property errors|do not match|black.box|placeholder|failed to open', report):
            raise ValueError('Stream LVS failed')
        result.update(verify_rows(extracted, rows), status='PASS_STREAM_ROW_DRIVERS', drc_groups=0,
                      lvs='UNIQUE_MATCH_W_L_TERMINALS', expanded_mos=count)
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    receipt(output, result)
    print(result['status'], result.get('error', ''), output)
    return 0 if result['status'].startswith('PASS') else 1


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    source, output = (ROOT/a.source).resolve(), (ROOT/a.output).resolve()
    if not output.is_relative_to(ROOT/'build'):
        p.error('New output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(check(source, output))

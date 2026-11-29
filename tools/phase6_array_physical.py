#!/usr/bin/env python3
"""Generate and independently verify dimensional direct-abutment storage arrays."""
from __future__ import annotations

import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

from phase2_resources import preflight
from run_direct_abutment import (
    ROOT, RC, SETUP, SPICE, WIDTH, HEIGHT, PINS, helpers, physical_checks,
    reference, sha,
)
from validate_direct_abutment import stream

GATE = ROOT / 'physical/phase2_direct_abutment/pilot_gate.json'
COLS = 8


def verified_tile():
    gate = json.loads(GATE.read_text())
    if gate['status'] != 'PASS_2X2_GATE':
        raise ValueError('Qualified abutment tile required')
    tile = ROOT / gate['cell_mag']['path']
    if sha(tile) != gate['cell_mag']['sha256']:
        raise ValueError('Tile hash changed')
    for evidence in gate['evidence'].values():
        if sha(ROOT / evidence['path']) != evidence['sha256']:
            raise ValueError('Pilot evidence hash changed')
    return tile


def placement(top, rows, ports):
    lines = ['snap internal', 'path search +.', f'load {top}', helpers()]
    for row in range(rows):
        for bit in range(COLS):
            lines.append(
                f'getcell bitcell_6t_abut child 0 0 parent {bit * WIDTH} {row * HEIGHT}'
            )
    for index, name in enumerate(ports):
        if name.startswith('WL'):
            layer, x, y = PINS['WL']
            y += int(name[2:]) * HEIGHT
        else:
            layer, x, y = PINS[re.sub(r'\d+$', '', name)]
            if name not in ('VDD', 'VSS'):
                x += int(re.search(r'\d+$', name)[0]) * WIDTH
        lines.extend([
            f'rect {layer} {x-10} {y-10} {x+10} {y+10}',
            f'box values {x-10} {y-10} {x+10} {y+10}',
            f'label {name} center {layer}', f'port make {index} n',
        ])
    lines.append(f'save {top}')
    return '\n'.join(lines) + '\n'


def receipt(out, result):
    result['artifacts'] = {
        p.name: sha(p) for p in sorted(out.iterdir())
        if p.is_file() and p.name != 'results.json'
    }
    (out / 'results.json').write_text(json.dumps(result, indent=2) + '\n')


def generate(rows, output):
    resources = preflight(ROOT)
    tile = verified_tile()
    output.mkdir(parents=True, exist_ok=False)
    native = output / 'native'
    native.mkdir()
    top = f'array_{rows}x8_abut'
    build_root = ROOT / 'build/direct_abutment'
    build_root.mkdir(parents=True, exist_ok=True)
    build = Path(tempfile.mkdtemp(prefix=top+'-', dir=build_root))
    record = dict(
        status='RUNNING', scope='storage array only', rows=rows, cols=COLS,
        resources=resources, build_directory=str(build.relative_to(ROOT)),
        inputs={str(p): sha(p) for p in (GATE, tile, SPICE, RC, SETUP,
            Path(__file__), ROOT/'tools/run_direct_abutment.py',
            ROOT/'tools/validate_direct_abutment.py')},
    )
    try:
        shutil.copyfile(tile, build/'bitcell_6t_abut.mag')
        ref, ports = reference(rows, COLS, top)
        (native/'reference.spice').write_text(ref)
        (build/'generate.tcl').write_text(placement(top, rows, ports))
        result = physical_checks(build, top, ports, rows*COLS*6, native)
        record.update(status='PASS_PHYSICAL', **result,
                      width_um=WIDTH*.005*COLS, height_um=HEIGHT*.005*rows)
    except Exception as exc:
        record.update(status='FAIL', error=f'{type(exc).__name__}: {exc}')
    receipt(native, record)
    if record['status'] != 'PASS_PHYSICAL':
        print(json.dumps(record, indent=2))
        return 1

    independent = output/'stream'
    independent.mkdir()
    checked = dict(status='RUNNING', source_receipt_sha256=sha(native/'results.json'),
                   scope='storage array only')
    try:
        checked.update(stream(native, independent, rows, COLS))
        checked['bbox_um'] = [list(point) for point in checked['bbox_um']]
        checked['tile_dimensions_um'] = list(checked['tile_dimensions_um'])
    except Exception as exc:
        checked.update(status='FAIL', error=f'{type(exc).__name__}: {exc}')
    receipt(independent, checked)
    summary = dict(status=checked['status'], rows=rows, cols=COLS,
                   scope='storage array only; no public interface, PEX RC or Liberty',
                   native_receipt_sha256=sha(native/'results.json'),
                   stream_receipt_sha256=sha(independent/'results.json'),
                   gds_sha256=sha(native/(top+'.gds')))
    if 'error' in checked:
        summary['error'] = checked['error']
    receipt(output, summary)
    print(json.dumps(summary, indent=2))
    return 0 if checked['status'] == 'PASS_STREAM_AND_INDEPENDENT_STRUCTURE' else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', type=int, choices=(4, 8, 16, 32), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = (ROOT / args.output).resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output directory under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return generate(args.rows, output)


if __name__ == '__main__':
    raise SystemExit(main())

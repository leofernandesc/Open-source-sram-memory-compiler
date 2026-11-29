#!/usr/bin/env python3
"""Dimensioned physical storage/wordline-driver integration pilot."""
from __future__ import annotations

import argparse
import fcntl
from pathlib import Path
import shutil
import tempfile

from phase2_core import selected_leaves
from phase6_array_physical import verified_tile, receipt
from run_direct_abutment import ROOT, WIDTH, HEIGHT, PINS, helpers, physical_checks, reference, sha
from run_phase2_physical_pilot import normal_mos


def reference_with_drivers(rows, top, driver):
    base, old_ports = reference(rows, 8, top)
    driver_text, count = normal_mos(driver.read_text(), 'wl_driver')
    if count != 4:
        raise ValueError('Unexpected wordline-driver MOS count')
    ports = [p.replace('WL', 'ROW', 1) if p.startswith('WL') else p for p in old_ports]
    lines = base.splitlines()
    index = next(i for i, line in enumerate(lines) if line.startswith('.subckt '))
    lines[index] = '.subckt ' + top + ' ' + ' '.join(ports)
    for row in range(rows):
        binding = {'VDD': 'VDD', 'VSS': 'VSS', 'WL_IN': f'ROW{row}',
                   'WL': f'WL{row}', 'WL_N': f'WL_N{row}'}
        for line in driver_text.splitlines():
            if line.startswith('M'):
                card = line.split()
                lines.insert(-1, f'{card[0]}_drive{row} ' + ' '.join(binding[n] for n in card[1:5]) + ' ' + ' '.join(card[5:]))
    return '\n'.join(lines) + '\n', ports


def placement(rows, top, ports):
    array_y = 5000
    array_top = array_y + rows * HEIGHT
    driver_x = -400 * rows - 3600
    driver_y = array_y - 400
    pitch = 5000
    header = max(array_top, driver_y + (rows - 1) * pitch + 1200) + 3500
    lines = ['snap internal', 'path search +.', f'load {top}', helpers(), '''proc via45 {x y} {
    rect metal4 [expr {$x-140}] [expr {$y-140}] [expr {$x+140}] [expr {$y+140}]
    rect metal5 [expr {$x-180}] [expr {$y-200}] [expr {$x+180}] [expr {$y+200}]
    box values [expr {$x-118}] [expr {$y-118}] [expr {$x+118}] [expr {$y+118}]
    contact via4
}''']
    for row in range(rows):
        y = driver_y + row * pitch
        for bit in range(8):
            lines.append(f'getcell bitcell_6t_abut child 0 0 parent {bit*WIDTH} {array_y+row*HEIGHT}')
        lines.append(f'getcell wl_driver child 0 0 parent {driver_x} {y}')
    points = {}
    for row in range(rows):
        origin = driver_y + row*pitch
        target = array_y + 450 + row*HEIGHT
        cross_y = origin + 1200
        escape_x = -400*(rows-row)
        out_x = driver_x - 230
        out_y = origin - 2200
        lines.extend([f'promote34 {out_x} {out_y}',
                      f'rect metal4 {out_x-48} {out_y} {out_x+48} {cross_y}',
                      f'via45 {out_x} {cross_y}',
                      f'rect metal5 {out_x-180} {cross_y-200} {escape_x+180} {cross_y+200}',
                      f'via45 {escape_x} {cross_y}',
                      f'rect metal4 {escape_x-48} {min(target,cross_y)} {escape_x+48} {max(target,cross_y)}',
                      f'promote34 {escape_x} {target}',
                      f'rect metal3 {escape_x-48} {target-48} 100 {target+48}'])
        input_x, input_y = driver_x + 1000, origin - 500
        lines.append(f'promote34 {input_x} {input_y}')
        points[f'ROW{row}'] = (input_x, input_y)
    for pin, driver_dx, leaf_y, array_x, escape, jog_offset, top_y in (
            ('VDD', 1800, -300, 2950, 1500, 800, header),
            ('VSS', 2400, -3600, 3150, 4000, 1400, header+1500)):
        driver_rail = driver_x + driver_dx
        lines.append(f'rect metal4 {driver_rail-48} {driver_y+leaf_y-48} {driver_rail+48} {top_y+140}')
        for row in range(rows):
            lines.append(f'promote34 {driver_rail} {driver_y+row*pitch+leaf_y}')
        jog = array_top + jog_offset
        lines.extend([f'via45 {driver_rail} {top_y}',
                      f'rect metal4 {array_x-60} {array_top} {array_x+60} {jog+60}',
                      f'rect metal4 {min(array_x,escape)-60} {jog-60} {max(array_x,escape)+60} {jog+60}',
                      f'rect metal4 {escape-60} {jog} {escape+60} {top_y}',
                      f'via45 {escape} {top_y}',
                      f'rect metal5 {driver_rail-180} {top_y-200} {escape+180} {top_y+200}'])
        points[pin] = (driver_rail, top_y)
    for bit in range(8):
        for pin in ('BL', 'BLB'):
            _, x, y = PINS[pin]
            points[f'{pin}{bit}'] = (bit*WIDTH+x, array_y+y)
    for index, pin in enumerate(ports):
        x, y = points[pin]
        lines.extend([f'rect metal4 {x-10} {y-10} {x+10} {y+10}',
                      f'box values {x-10} {y-10} {x+10} {y+10}',
                      f'label {pin} center metal4', f'port make {index} n'])
    return '\n'.join(lines) + '\n'


def generate(rows, output):
    tile = verified_tile()
    leaf = selected_leaves()['wl_driver']
    driver, source = leaf['files']['layout'], leaf['files'].get('netlist', leaf['files']['schematic'].with_suffix('.spice'))
    output.mkdir(parents=True, exist_ok=False)
    top = f'array_{rows}x8_wl_drivers'
    build_root = ROOT / 'build/direct_abutment'
    build = Path(tempfile.mkdtemp(prefix=top+'-', dir=build_root))
    result = dict(status='FAIL', rows=rows, scope='storage array and wordline drivers; external ROW and BL/BLB',
                  inputs={str(p): sha(p) for p in (tile, driver, source, Path(__file__))})
    try:
        shutil.copyfile(tile, build/'bitcell_6t_abut.mag')
        shutil.copyfile(driver, build/'wl_driver.mag')
        ref, ports = reference_with_drivers(rows, top, source)
        (output/'reference.spice').write_text(ref)
        (build/'generate.tcl').write_text(placement(rows, top, ports))
        result.update(physical_checks(build, top, ports, rows*(8*6+4), output), status='PASS_NATIVE_ROW_DRIVERS')
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    receipt(output, result)
    print(result['status'], result.get('error', ''), output)
    return 0 if result['status'].startswith('PASS') else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', type=int, choices=(8, 16, 32), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = (ROOT/args.output).resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(generate(args.rows, output))

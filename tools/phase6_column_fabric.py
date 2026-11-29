#!/usr/bin/env python3
"""Physical dimensioned SRAM fabric with external decoded row inputs."""
from __future__ import annotations

import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

from phase2_core import selected_leaves
from phase6_array_physical import verified_tile, receipt
from phase6_array_row_drivers import placement
from run_direct_abutment import ROOT, HEIGHT, physical_checks, sha
from run_phase2_physical_pilot import normal_mos

INPUTS = ROOT/'build/phase6_fabric_inputs_20261129'
BASE_TCL_SHA = '6cafc23fa191d11ce1aae44328e4617d9af38b28e39804fdbb1d1c3982c0124e'


def circuit(core, rows, top):
    definitions = {}
    for line in re.sub(r'\n\+\s*', ' ', core.read_text()).splitlines():
        fields = line.split()
        if not fields or line.startswith('*'):
            continue
        if fields[0].lower() == '.subckt':
            name = fields[1]
            if name in definitions:
                raise ValueError(f'Duplicate subcircuit {name}')
            definitions[name] = (fields[2:], [])
        elif fields[0].lower() == '.ends':
            name = None
        elif name and fields[0][0].upper() == 'X':
            definitions[name][1].append(fields)
    formals, instances = definitions['leaf_fabric']
    ports = [p for p in formals if not re.fullmatch(r'A\d+|PCLK|DEC\d+', p)]
    if len(ports) != rows+29:
        raise ValueError('Unexpected fabric interface')
    lines = ['.subckt '+top+' '+' '.join(ports)]

    def flatten(name, pins, prefix):
        formal, children = definitions[name]
        if len(formal) != len(pins):
            raise ValueError(f'Pin mismatch {name}')
        binding = dict(zip(formal, pins))
        def node(pin):
            return binding.get(pin, prefix+'_'+pin)
        for fields in children:
            if name == 'leaf_fabric' and fields[0] == 'Xdecode':
                continue
            instance = prefix+'_'+fields[0][1:]
            if fields[5].startswith('sky130_fd_pr__'):
                lines.append('X'+instance+' '+' '.join(node(p) for p in fields[1:5])+' '+' '.join(fields[5:]))
            else:
                flatten(fields[-1], [node(p) for p in fields[1:-1]], instance)
    # Keep all top-level fabric nets shared, including internal BL and WL.
    flatten('leaf_fabric', [p for p in formals], 'fabric')
    lines.append('.ends '+top)
    ref, count = normal_mos('\n'.join(lines), top)
    return ref, ports, count


def shifted_geometry(rows, top):
    lines = placement(rows, top, []).splitlines()
    start = next(i for i,l in enumerate(lines) if l.startswith('getcell '))
    shifted = []
    for line in lines[start:]:
        fields = line.split()
        if fields[0] == 'getcell':
            indexes = [-1]
        elif fields[0] == 'rect':
            indexes = [3,5]
        elif fields[0] in ('via45','promote34'):
            indexes = [2]
        else:
            raise ValueError(f'Unrecognized geometry {line}')
        for i in indexes:
            fields[i] = str(int(fields[i])+31000)
        shifted.append(' '.join(fields))
    return shifted


def geometry(rows, top, ports):
    source = INPUTS/'fabric.tcl'
    if sha(source) != BASE_TCL_SHA:
        raise ValueError('Unexpected frozen fabric script')
    old = source.read_text().splitlines()
    lines = old[:38]
    lines[2] = 'load '+top
    lines += shifted_geometry(rows, top)
    lines += old[75:96]+old[104:304]+old[360:450]
    driver_x = -400*rows-3600
    header = max(36000+rows*HEIGHT,35600+(rows-1)*5000+1200)+3500
    for pin, x, low, high, driver_dx in [('VDD',-25500,31400,header,1800),('VSS',-24500,32400,header+1500,2400)]:
        lines += [f'rect metal4 {x-48} {low} {x+48} {high}', f'via45 {x} {high}',
                  f'rect metal5 {x-180} {high-200} {driver_x+driver_dx+180} {high+200}',
                  f'pin {pin} {ports.index(pin)+1} {x} {high}']
    for line in old[477:531]:
        if line.startswith('pin '):
            f = line.split(); f[2] = str(ports.index(f[1])+1); line = ' '.join(f)
        lines.append(line)
    for row in range(rows):
        x,y = driver_x+1000,35100+row*5000
        lines += [f'rect metal4 {x-120} {y-80} {x+120} {y+80}',f'pin ROW{row} {ports.index(f"ROW{row}")+1} {x} {y}']
    lines += old[547:830]
    return '\n'.join(lines)+'\n'


def generate(rows, output):
    output.mkdir(parents=True, exist_ok=False)
    top = f'fabric_{rows}x8_external_rows'
    build = Path(tempfile.mkdtemp(prefix=top+'-',dir=ROOT/'build/direct_abutment'))
    result = dict(status='FAIL',rows=rows,scope='Array, WL drivers and hybrid column periphery; external ROW inputs')
    try:
        manifest = json.loads((INPUTS/'manifest.json').read_text())
        for entry in manifest['files']:
            source = INPUTS/Path(entry['destination']).name
            if sha(source) != entry['sha256']:
                raise ValueError(f'Frozen input hash mismatch {source}')
            if source.suffix == '.mag':
                shutil.copyfile(source,build/source.name)
        tile = verified_tile()
        driver = selected_leaves()['wl_driver']['files']['layout']
        shutil.copyfile(tile,build/'bitcell_6t_abut.mag')
        shutil.copyfile(driver,build/'wl_driver.mag')
        core = ROOT/f'build/phase6_public_20261129/{rows}x8/core.spice'
        ref, ports, count = circuit(core,rows,top)
        result['inputs'] = {str(p):sha(p) for p in (INPUTS/'manifest.json',core,tile,driver,Path(__file__))}
        (output/'reference.spice').write_text(ref)
        (build/'generate.tcl').write_text(geometry(rows,top,ports))
        result.update(physical_checks(build,top,ports,count,output),status='PASS_NATIVE_COLUMN_FABRIC')
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    receipt(output,result)
    print(result['status'],result.get('error',''),output)
    return 0 if result['status'].startswith('PASS') else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows',type=int,choices=(8,16,32),required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    output = (ROOT/args.output).resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('Output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        raise SystemExit(generate(args.rows,output))

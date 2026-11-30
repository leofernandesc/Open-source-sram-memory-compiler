#!/usr/bin/env python3
"""Build the public routing abstract from the verified routed DEF and GDS."""
import argparse
from collections import defaultdict
import fcntl
import json
from pathlib import Path
import re

import gdstk
import klayout.db as kdb

from phase6_array_physical import receipt
from phase6_public_candidate import ports
from run_direct_abutment import ROOT, sha, run


LAYERS = {'li1':(67,20),'met1':(68,20),'met2':(69,20),'met3':(70,20),
          'met4':(71,20),'met5':(72,20),'mcon':(67,44),'via':(68,44),
          'via2':(69,44),'via3':(70,44),'via4':(71,44)}


def physical_pins(definition):
    units = int(re.search(r'UNITS DISTANCE MICRONS (\d+)\s*;', definition)[1])
    section = re.search(r'(?ms)^PINS (\d+)\s*;\n(.*?)^END PINS', definition)
    pins = {}
    for name, body in re.findall(r'(?ms)^\s*- (\S+)\s+(.*?);', section[2]):
        if name in pins:
            raise ValueError(f'Duplicate DEF pin {name}')
        locations = re.findall(r'\+ (?:FIXED|PLACED)\s*\( (-?\d+) (-?\d+) \)\s+(\S+)', body)
        if len(locations) != 1 or locations[0][2] != 'N':
            raise ValueError(f'Unsupported pin placement {name}')
        ox, oy = map(int, locations[0][:2])
        shapes = []
        for layer, x1, y1, x2, y2 in re.findall(
                r'\+ LAYER (\S+)\s*\( (-?\d+) (-?\d+) \)\s*\( (-?\d+) (-?\d+) \)', body):
            coords = tuple((int(v)+offset)/units for v, offset in
                           zip((x1,y1,x2,y2), (ox,oy,ox,oy), strict=True))
            if layer not in LAYERS or coords[0] >= coords[2] or coords[1] >= coords[3]:
                raise ValueError(f'Invalid DEF pin rectangle {name}')
            shapes.append((layer, coords))
        if not shapes:
            raise ValueError(f'No DEF pin geometry {name}')
        pins[name] = shapes
    if len(pins) != int(section[1]):
        raise ValueError('DEF pin count mismatch')
    return pins


def abstract(source, output):
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status='FAIL', electrical_qualification='NOT_CHARACTERIZED')
    try:
        proof = json.loads((source/'results.json').read_text())
        if proof['status'] != 'PASS_PUBLIC_STREAM_DRC_LVS':
            raise ValueError('Verified public stream required')
        for name, digest in proof['artifacts'].items():
            if sha(source/name) != digest:
                raise ValueError(f'Changed stream artifact {name}')
        rows = proof['rows']
        top = f'sram_{rows}x8_wrapper'
        gds = source/(top+'.gds')
        if sha(gds) != proof['public_gds_sha256']:
            raise ValueError('Public GDS identity mismatch')
        definition = (source/'final.def').read_text()
        pins = physical_pins(definition)
        expected = {re.sub(r'^(ADDR|DATA)(\d+)$',r'\1[\2]',p) for p in ports(rows)}
        if set(pins) != expected:
            raise ValueError('Public interface differs from routed DEF')
        physical, = gdstk.read_gds(gds).top_level()
        (left,bottom),(width,height) = physical.bounding_box()
        if physical.name != top or abs(left)>1e-6 or abs(bottom)>1e-6:
            raise ValueError('Unexpected public GDS top or origin')
        labels = defaultdict(list)
        for label in physical.labels:
            if label.texttype != 5 or label.text not in expected:
                raise ValueError(f'Unexpected public GDS label {label.text}')
            labels[label.text].append((label.layer,*label.origin))
        for pin, shapes in pins.items():
            centers = sorted((LAYERS[layer][0],(x1+x2)/2,(y1+y2)/2)
                             for layer,(x1,y1,x2,y2) in shapes)
            actual = sorted(labels[pin])
            if len(actual) != len(centers) or any(
                    a[0]!=b[0] or max(abs(a[1]-b[1]),abs(a[2]-b[2]))>.001
                    for a,b in zip(actual,centers)):
                raise ValueError(f'DEF pin rectangles differ from GDS labels: {pin}')
        del physical
        layout = kdb.Layout()
        layout.read(str(gds))
        cell = layout.top_cell()
        unit = layout.dbu
        metal = {name:kdb.Region(cell.begin_shapes_rec(layout.layer(*ids))).merged()
                 for name,ids in LAYERS.items()}
        used = {name:kdb.Region() for name in metal}
        lines = ['VERSION 5.8 ;','BUSBITCHARS "[]" ;','DIVIDERCHAR "/" ;',
                 f'MACRO {top}','  CLASS BLOCK ;','  ORIGIN 0 0 ;',
                 f'  SIZE {width:.6f} BY {height:.6f} ;','  SYMMETRY X Y ;']

        def emit(layer, region):
            if region.is_empty():
                return
            lines.append(f'      LAYER {layer} ;')
            for poly in region.decompose_trapezoids_to_region().each():
                if poly.is_box():
                    box = poly.bbox()
                    kind, coords = 'RECT',(box.left,box.bottom,box.right,box.top)
                else:
                    kind = 'POLYGON'
                    coords = [v for pt in poly.each_point_hull() for v in (pt.x,pt.y)]
                lines.append('        '+kind+' '+' '.join(f'{v*unit:.6f}' for v in coords)+' ;')

        for pin, shapes in pins.items():
            direction = 'INOUT' if pin in ('VDD','VSS') or pin.startswith('DATA[') else 'INPUT'
            use = {'VDD':'POWER','VSS':'GROUND','CLK':'CLOCK'}.get(pin,'SIGNAL')
            lines.extend([f'  PIN {pin}',f'    DIRECTION {direction} ;',f'    USE {use} ;','    PORT'])
            grouped = defaultdict(kdb.Region)
            for layer, coords in shapes:
                grouped[layer].insert(kdb.Box(*(round(v/unit) for v in coords)))
            for layer, region in grouped.items():
                region.merge()
                if not (region-metal[layer]).is_empty() or not (region & used[layer]).is_empty():
                    raise ValueError(f'Pin metal not covered or overlapping: {pin} {layer}')
                emit(layer,region)
                used[layer] += region
            lines.extend(['    END','  END '+pin])
        lines.append('  OBS')
        for layer, region in metal.items():
            emit(layer,region-used[layer])
        lines.extend(['  END','END '+top,'END LIBRARY'])
        lef = output/(top+'.lef')
        lef.write_text('\n'.join(lines)+'\n')
        script = output/'read.tcl'
        script.write_text('read_lef /opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef\n'
                          f'read_lef {lef}\nputs PUBLIC_LEF_READ_OK\nexit\n')
        log = run(['openroad','-exit',script],output,output/'openroad.log')
        if 'PUBLIC_LEF_READ_OK' not in log or '[ERROR' in log:
            raise ValueError('OpenROAD could not load public LEF')
        result.update(status='PASS_PUBLIC_GEOMETRY_ABSTRACT',rows=rows,master=top,
                      gds_sha256=sha(gds),source_receipt_sha256=sha(source/'results.json'),
                      size_um=[width,height],pins=sorted(pins),
                      physical_pin_rectangles=sum(map(len,pins.values())))
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    receipt(output,result)
    print(output,result['status'],result.get('error',''),flush=True)
    return int(result['status']!='PASS_PUBLIC_GEOMETRY_ABSTRACT')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        raise SystemExit(abstract(args.source.resolve(),output))

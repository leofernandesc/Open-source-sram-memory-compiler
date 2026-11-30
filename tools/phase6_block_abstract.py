#!/usr/bin/env python3
"""Build routing LEFs for the independently verified decoder and column fabric."""
import argparse
import fcntl
import json
from pathlib import Path
import re

import klayout.db as kdb

from phase6_array_physical import receipt
from run_direct_abutment import ROOT, RC, sha, run


def abstract(source, stream, output):
    native = json.loads((source/'results.json').read_text())
    proof = json.loads((stream/'results.json').read_text())
    types = {'PASS_NATIVE_DECODER':'PASS_STREAM_DECODER',
             'PASS_NATIVE_COLUMN_FABRIC':'PASS_STREAM_COLUMN_FABRIC'}
    if (proof['status'] != types[native['status']] or
            proof['source_receipt_sha256'] != sha(source/'results.json')):
        raise ValueError('Inconsistent native/stream receipts')
    gds, = source.glob('*.gds')
    if sha(gds) != proof['gds_sha256']:
        raise ValueError('Stream GDS identity mismatch')
    output.mkdir(parents=True, exist_ok=False)
    top = gds.stem
    result = dict(status='FAIL', master=top, gds_sha256=proof['gds_sha256'],
                  stream_receipt_sha256=sha(stream/'results.json'), pins=native['ports'])
    try:
        lay = kdb.Layout()
        lay.read(str(gds))
        cell = lay.top_cell()
        unit = lay.dbu
        if cell.name != top:
            raise ValueError('Unexpected top')
        # The emitted LEF uses a lower-left origin. The GDS is kept intact,
        # with its offset recorded for assembly from routed placements.
        (left,bottom),(right,upper) = proof['bbox_um']
        def coord(value):
            return round(value/unit)
        dx, dy = -coord(left), -coord(bottom)
        width, height = right-left, upper-bottom
        result.update(size_um=[width,height], gds_to_lef_translation_um=[dx*unit,dy*unit])
        commands = f'gds read {gds}\nload {top}\nselect top cell\nexpand\nlef write connected\nquit -noprompt\n'
        run(['magic','-dnull','-noconsole','-rcfile',RC], output, output/'magic.log', commands)
        if native.get('power_stripes'):
            mag = source/(top+'.mag')
            if sha(mag) != native['artifacts'][mag.name]:
                raise ValueError('Changed physical pin labels')
            labels = native['port_locations_internal']
        raw = (output/'connected.lef').read_text()
        pins = re.findall(r'(?ms)^  PIN (\S+)\n(.*?)^  END \1$', raw)
        if sorted(pin for pin,_ in pins) != sorted(native['ports']):
            raise ValueError('Port set differs from physical verification')
        layer_ids = {'li1':(67,20),'met1':(68,20),'met2':(69,20),'met3':(70,20),
                     'met4':(71,20),'met5':(72,20),'mcon':(67,44),'via':(68,44),
                     'via2':(69,44),'via3':(70,44),'via4':(71,44)}
        metal = {name:kdb.Region(cell.begin_shapes_rec(lay.layer(*ids))).merged()
                 for name,ids in layer_ids.items()}
        used = {name:kdb.Region() for name in metal}
        lines = ['VERSION 5.8 ;','BUSBITCHARS "[]" ;','DIVIDERCHAR "/" ;',
                 f'MACRO {top}','  CLASS BLOCK ;','  ORIGIN 0 0 ;',
                 f'  SIZE {width:.6f} BY {height:.6f} ;','  SYMMETRY X Y ;']
        def emit_layer(name, region):
            if region.is_empty():
                return
            lines.append(f'      LAYER {name} ;')
            for poly in region.decompose_trapezoids_to_region().each():
                if poly.is_box():
                    box = poly.bbox().moved(dx,dy)
                    kind, coords = 'RECT', (box.left, box.bottom, box.right, box.top)
                else:
                    kind = 'POLYGON'
                    coords = [v for pt in poly.each_point_hull() for v in (pt.x+dx,pt.y+dy)]
                lines.append('        '+kind+' '+' '.join(f'{v*unit:.6f}' for v in coords)+' ;')
        for pin, body in pins:
            direction = ('INOUT' if pin in ('VSS','VDD') else
                         'OUTPUT' if pin.startswith(('DEC','DOUT')) else 'INPUT')
            use = {'VDD':'POWER','VSS':'GROUND'}.get(pin,'SIGNAL')
            lines.extend([f'  PIN {pin}',f'    DIRECTION {direction} ;',f'    USE {use} ;','    PORT'])
            layers = {}
            layer = None
            for line in body.splitlines():
                tokens = line.split()
                if tokens[:1] == ['LAYER']:
                    layer = tokens[1]
                elif tokens[:1] == ['RECT'] and layer in ('met4','met5'):
                    region = layers.setdefault(layer,kdb.Region())
                    region.insert(kdb.Box(*(coord(float(v)) for v in tokens[1:5])))
            if not layers:
                raise ValueError(f'No M4/M5 access to {pin}')
            for name, region in layers.items():
                region.merge()
                if native.get('power_stripes') and pin in ('VDD','VSS'):
                    # Internal fingers on the same supply connect through M3.
                    # Expose the continuous M4 trunk to the external PDN.
                    x,y = (coord(v*.005) for v in labels[pin])
                    region = region.interacting(kdb.Region(kdb.Box(x-1,y-1,x+1,y+1)))
                    if region.count() != 1 or region.bbox().width()*unit < 2.19:
                        raise ValueError(f'Missing M4 power stripe for {pin}')
                if not (region - metal[name]).is_empty() or not (used[name] & region).is_empty():
                    raise ValueError(f'Pin access outside physical metal or overlapping: {pin} {name}')
                emit_layer(name, region)
                used[name] += region
            lines.append('    END')
            lines.append('  END '+pin)
        lines.append('  OBS')
        for name, region in metal.items():
            emit_layer(name, region - used[name])
        lines.extend(['  END','END '+top,'END LIBRARY'])
        lef = output/(top+'.lef')
        lef.write_text('\n'.join(lines)+'\n')
        tech = '/opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef'
        script = output/'read.tcl'
        script.write_text(f'read_lef {tech}\nread_lef {lef}\nputs BLOCK_LEF_READ_OK\nexit\n')
        log = run(['openroad','-exit',script],output,output/'openroad.log')
        if 'BLOCK_LEF_READ_OK' not in log or '[ERROR' in log:
            raise ValueError('OpenROAD could not load block LEF')
        result['status'] = 'PASS_BLOCK_ROUTING_ABSTRACT'
    except Exception as exc:
        result['error'] = str(exc)
    receipt(output,result)
    print(output,result['status'],result.get('error',''),flush=True)
    return int(result['status'] != 'PASS_BLOCK_ROUTING_ABSTRACT')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ['source','stream','output']:
        parser.add_argument(key,type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        raise SystemExit(abstract(args.source.resolve(),args.stream.resolve(),output))

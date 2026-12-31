"""Read the sealed GDS and hierarchical placement, without modifying layout."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

import klayout.db as db

P = Path('build/phase3/strongarm_uniform_physical_20261202')
GDS = P/'macro_r05/sram_4x8.gds'
assert hashlib.sha256(GDS.read_bytes()).hexdigest() == '05196357a3e19f8f5548a06e2d7e16b5081f6e7a776c839a6e6891af512eb91f'
layout = db.Layout()
layout.read(str(GDS))
top = layout.top_cell()
assert layout.dbu == .001 and top.bbox() == db.Box(0,0,540000,380000)


def coordinates(box):
    return [n/1000 for n in (box.left,box.bottom,box.right,box.top)]


def summarize(boxes):
    region = db.Region()
    for box in boxes:
        region.insert(box)
    region.merge()
    envelope = region.bbox()
    return dict(count=len(boxes), area_um2=region.area()/1e6,
                envelope_um=coordinates(envelope), instances_um=[coordinates(b) for b in boxes])


def digital_group(name, label):
    if name.startswith(('fill_', 'tapvpwrvgnd_')):
        return 'Fill/taps top'
    if 'phase_chain' in label or 'phase_delay' in label:
        return 'Cadeia de fase'
    if name.startswith('dfxtp_'):
        return 'Registradores'
    if name.startswith(('mux2_', 'ebufn_')):
        return 'Mux/tri-state'
    return 'Controle / clocks'


source = (P/'fabric_r05/fabric_hier.mag').read_text()
assert 'magscale 1 2' in source
analog = defaultdict(list)
placed = re.findall(r'^use (\S+)\s+\S+[^\n]*\ntimestamp \d+\ntransform ([\d -]+)\nbox ([\d -]+)',source,re.M)
assert Counter(name for name, _, _ in placed) == Counter({'bitcell_6t':32,'precharge':8,'write_driver':8,
    'wl_driver':4,'row_decoder':1,'strongarm_tt_v0':8,'sky130_fd_sc_hd__buf_1':16,
    'sky130_fd_sc_hd__tapvpwrvgnd_1':16})
for name, transform, box in placed:
    a,b,c,d,e,f = map(int,transform.split())
    x0,y0,x1,y1 = map(int,box.split())
    x,y = zip(*[(135000+5*(a*i+b*j+c), -45000+5*(d*i+e*j+f))
                 for i in (x0,x1) for j in (y0,y1)])
    analog[name].append(db.Box(min(x),min(y),max(x),max(y)))
digital = defaultdict(list)
labels = Counter()
for i in top.each_inst():
    if i.cell.name == 'leaf_fabric':
        continue
    label = str(i.property(61))
    digital[digital_group(i.cell.name.split('__')[-1],label)].append(i.bbox())
    if i.cell.name.endswith('__inv_1'):
        labels[re.sub(r'\d+','N',label)] += 1


def wires(layers):
    r = db.Region()
    for layer in layers:
        idx = layout.find_layer(layer,20)
        r += db.Region(top.begin_shapes_rec(idx))
    r.merge()
    return r


routing = wires([69,70,71])
power = wires([72])
tile_um = 20
tiles = []
for y in range(0,380,tile_um):
    for x in range(0,540,tile_um):
        r = db.Region(db.Box(x*1000,y*1000,(x+tile_um)*1000,(y+tile_um)*1000))
        tiles.append([x,y,(routing&r).area()/4e8,(power&r).area()/4e8])
zones = {}
for name,box in [('alto_y270_380',db.Box(0,270000,540000,380000)),
                 ('leste_x480_540',db.Box(480000,0,540000,380000)),
                 ('alto_y210_270',db.Box(0,210000,480000,270000))]:
    r = db.Region(box)
    zones[name] = dict(box_um=coordinates(box),area_um2=r.area()/1e6,
                       met2_4_um2=(routing&r).area()/1e6,met5_um2=(power&r).area()/1e6)
digital_summary = {k:summarize(v) for k,v in digital.items()}
digital_summary['Fill/taps top'].pop('instances_um')
print(json.dumps(dict(sha256=hashlib.sha256(GDS.read_bytes()).hexdigest(),
    analog={k:summarize(v) for k,v in analog.items()},digital=digital_summary,
    clock_inverter_labels=labels,zones=zones,tile_um=tile_um,tiles=tiles),indent=2))

"""Report coordinate-based lengths from routed DEF and the compact fabric recipe."""
import argparse
import json
from pathlib import Path
import re

TRACKS = {'READ_SELECT':'n17','READ_Q':'n18','PCLK':'n94','SCLK':'n100',
          'CAPTURE_CLK01':'n75','CAPTURE_CLK47':'n76','PRECH':'n95','WE':'n101'}


def measure(definition, fabric):
    units = int(re.search(r'UNITS DISTANCE MICRONS (\d+)', definition)[1])
    nets = re.search(r'(?ms)^NETS \d+ ;\n(.*?)^END NETS', definition)[1]
    routes = {}
    for net, body in re.findall(r'(?ms)^\s*- (\S+)\s+(.*?);',nets):
        lengths = {}
        for route in re.split(r'\+ ROUTED |\bNEW ',body)[1:]:
            layer = route.split()[0]
            pts = re.findall(r'\( (\*|-?\d+) (\*|-?\d+)(?: \d+)? \)', route)
            previous = None
            for point in pts:
                xy = tuple(previous[i] if v == '*' else int(v) for i,v in enumerate(point))
                if previous is not None:
                    lengths[layer] = lengths.get(layer,0) + sum(abs(x-y) for x,y in zip(xy,previous))
                previous = xy
        routes[net]= {k:round(v/units,3) for k,v in lengths.items()}
    pairs = []
    for bit in range(8):
        x = bit * 6000
        lengths = []
        for lane, d in enumerate((600,1200)):
            trunk = next(line.split() for line in fabric.splitlines()
                         if line.startswith(f'rect metal4 {x+d-48} 9000 {x+d+48} '))
            track_y = int(trunk[5])-48
            track = next(line.split() for line in fabric.splitlines()
                         if line.startswith('rect metal3 ') and line.split()[3] == str(track_y-48))
            length = (int(track[4])-int(track[2])-96) * .005
            lengths.append(round(length,3))
        pairs.append({'bit':bit,'M3_BL_fanout_um':lengths[0],'M3_BLB_fanout_um':lengths[1],
                      'delta_BL_minus_BLB_um': round(lengths[0]-lengths[1],3)})
    return {'top_signal_routed_um': {role:{'total_um':round(sum(routes[net].values()),3),
                                           'by_layer':routes[net]} for role,net in TRACKS.items()},
            'column_geometry':pairs,
            'scope':'DEF segment lengths and planar M3 fanout; ignores RC, layer transitions and full sense branch matching.'}


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('definition',type=Path)
    p.add_argument('fabric',type=Path)
    a=p.parse_args()
    print(json.dumps(measure(a.definition.read_text(),a.fabric.read_text()),indent=2))

"""Extend the compact fabric recipe; leave the control decoder outside the block."""
import argparse
from pathlib import Path
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generate import sha, save

BASE = Path('build/phase3/strongarm_area_l1_20261203/fabric_480_v7')
ROW_PITCH = 2800
COLUMN_PITCH = 3450
ARRAY_Y = 35400
DRIVER_PITCH = 3700


def build(depth, source, output):
    text = (source / 'fabric.tcl').read_text()
    # Decoder integration is through OpenROAD. Remove its old 2:4 devices,
    # pins, and power access. The column recipes are retained verbatim.
    text, n = re.subn(r'^getcell row_decoder .*\n', '', text, flags=re.M)
    assert n == 1
    a, b = text.index('promote34 -26500 26200'), text.index('rect metal4 -350 30420')
    text = text[:a] + text[b:]
    a, b = text.index('rect metal4 -18320 28520'), text.index('proc vwire')
    text = text[:a] + text[b:]
    for y in (31400, 32400):
        text = text.replace(f'via45 {-25500 if y==31400 else -24500} {y}\n', '')
    for y in (31200, 32200):
        text = text.replace(f'rect metal5 -27000 {y}', f'rect metal5 -11900 {y}')
    # Move the two matrix power terminals with the added rows.
    start = text.index('rect metal4 2890 46600')
    stop = text.index('rect metal4 -5248 31500')
    old = text[start:stop]
    dy = (depth - 4) * ROW_PITCH
    roof_vdd = 46800 + (depth - 4) * DRIVER_PITCH + 2200
    roof_vss = roof_vdd + 900
    above = []
    for rail, x, bottom, y in [('VDD', 2950, 46600 + dy, roof_vdd),
                               ('VSS', 3150, 46600 + dy, roof_vss)]:
        # Shift the via45 landing outward by the existing lateral dogleg;
        # keep the two via enclosures clear of the opposite rail.
        tap_x = 1500 if rail == 'VDD' else 4000
        elbow = bottom + (120 if rail == 'VDD' else 300)
        above += [f'rect metal4 {x-60} {bottom} {x+60} {elbow+60}',
                  f'rect metal4 {min(x,tap_x)-60} {elbow-60} {max(x,tap_x)+60} {elbow+60}',
                  f'rect metal4 {tap_x-60} {elbow} {tap_x+60} {y}',
                  f'via45 {tap_x} {y}']
    text = text.replace(old, '\n'.join(above)+'\n')
    for x, orig, via, roof in [(-5200, 46548, 44136, roof_vdd), (-4600, 45940, 45800, roof_vss)]:
        top_driver = 46800 + (depth - 4) * DRIVER_PITCH
        driver_terminal = top_driver - (300 if x == -5200 else 3600)
        text = text.replace(f'rect metal4 {x-48} 31500 {x+48} {orig}',
                            f'rect metal4 {x-48} 31500 {x+48} {max(roof, driver_terminal+60)}')
        # Driver supplies picked up at the inherited column supply bars.
        text = text.replace(f'via45 {x} {via}',f'via45 {x} {31400 if x == -5200 else 32400}')
    # Existing SCLK / PRECH / write-side geometry is unchanged. New wordlines
    # use dedicated M4 risers and M5 crossovers outside the bitline columns.
    rows = []
    for row in range(4, depth):
        mat_y = ARRAY_Y + ROW_PITCH * row
        drv_y = 46800 + (row - 3) * DRIVER_PITCH
        offset = drv_y - 35600
        wl_y = mat_y + 450
        cross_y = drv_y + 1200
        x = -2400 - (row - 4) * 420
        if x <= -4100:
            # Route additional depths in the wider west channel.
            x -= 1550
        rows += [f'getcell bitcell_6t child 0 0 parent {col*COLUMN_PITCH} {mat_y}' for col in range(8)]
        rows += [f'getcell wl_driver child 0 0 parent -7000 {drv_y}',
                 f'promote34 -5200 {35300+offset}', f'promote34 -4600 {32000+offset}',
                 f'promote34 -7230 {33400+offset}',
                 f'rect metal4 -7278 {33400+offset} -7182 {cross_y}',
                 f'via45 -7230 {cross_y}', f'via45 {x} {cross_y}',
                 f'rect metal5 {min(x,-7230)-180} {cross_y-200} {max(x,-7230)+180} {cross_y+200}',
                 f'rect metal4 {x-48} {wl_y} {x+48} {cross_y}',
                 f'promote34 {x} {wl_y}', f'rect metal3 {x-48} {wl_y-48} 100 {wl_y+48}',
                 f'promote34 -6000 {35100+offset}',
                 f'rect metal4 -6120 {35020+offset} -5880 {35180+offset}',
                 f'pin ROW{row} {33+row} -6000 {35100+offset}']
    power = []
    for index, (name, x, lower, upper) in enumerate([('VDD', -11200,31400,roof_vdd),
                                                    ('VSS', -10100,32400,roof_vss)], 1):
        power.extend([f'rect metal4 {x-220} 10000 {x+220} {upper+250}',
                      f'via45 {x} {lower}', f'via45 {x} {upper}',
                      f'rect metal5 -11900 {upper-200} 44800 {upper+200}',
                      f'pin {name} {index} {x} {upper-1200}'])
    text = text.replace('save fabric_hier', '\n'.join(rows + power)+'\nsave fabric_hier')
    output.mkdir(parents=True, exist_ok=True)
    masters = re.findall(r'^getcell (\S+)', text, re.M)
    for leaf in sorted(set(masters)):
        path = source / f'{leaf}.mag'
        shutil.copyfile(path, output / path.name)
    (output / 'fabric.tcl').write_text(text)
    save(output / 'inventory.json', {'depth': depth, 'array_pitch_um': [17.25,14],
         'periphery_pitch_um':30, 'source_recipe_sha256':sha(source/'fabric.tcl'),
         'masters': {leaf: masters.count(leaf) for leaf in sorted(set(masters))},
         'leaves_sha256': {leaf: sha(source/f'{leaf}.mag') for leaf in sorted(set(masters))}})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=(8, 16, 32))
    parser.add_argument('output', type=Path)
    parser.add_argument('--source', type=Path, default=BASE)
    args = parser.parse_args()
    build(args.depth, args.source, args.output)

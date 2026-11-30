"""Compact upper decoder slices with local M3 buses and shared M4 trunks."""
from collections import Counter, defaultdict
import re

from phase6_decoder_devices import terminals
from run_direct_abutment import helpers


def compact_layout(top, ports, upper, power_stripes=False):
    # Keep all output slices adjacent at the 25 um WL driver pitch. The
    # address inverters and group gates occupy a separate band below them.
    groups = defaultdict(list)
    for card in upper:
        group = re.fullmatch(r'X([HGR]\d+)[PN]\d*', card[0])[1]
        groups[group].append(card)
    lines = ['snap internal', 'path search +.', f'load {top}', helpers(),
             'getcell row_decoder child 0 0 parent 0 0']
    leaf = defaultdict(list)
    for i, (net, y) in enumerate([('VSS', -1700), ('A0', 200), ('A1', 500),
                                  ('VDD', 1700), ('PCLK', 3200)]):
        x = -3600 + i * 650
        lines += [f'promote34 500 {y}', f'rect metal4 {x-48} {y-48} 548 {y+48}']
        leaf[net].append((x, y))
    for lane, x in enumerate([8800, 12100, 16500, 19800]):
        lines.append(f'promote34 {x} 2600')
        leaf[f'L{lane}'].append((x, 2600))

    slices = [(leaf, 7000)]
    for index, group in enumerate(sorted(groups, key=lambda g: ('HGR'.index(g[0]), int(g[1:])))):
        y = 12000 + index * 5000
        tracks = defaultdict(list)
        for column, card in enumerate(groups[group]):
            x = column * 1400
            kind = 'p' if '__pfet_' in card[5] else 'n'
            width = int(float(next(p[2:] for p in card if p.startswith('W='))))
            lines.append(f'getcell decoder_mos_{kind}{width} child 0 0 parent {x} {y}')
            for net, (dx, dy) in zip(card[1:5], terminals(kind, width).values(), strict=True):
                tracks[net].append((x + dx, y + dy))
        slices.append((tracks, y + 1300))

    occurrences = Counter(net for tracks, _ in slices for net in tracks)
    shared = sorted(net for net, count in occurrences.items()
                    if count > 1 or (net in ports and not net.startswith('DEC')))
    trunks = {net: -4500 - index * 320 for index, net in enumerate(shared)}
    if power_stripes:
        left = min(trunks.values())
        trunks.update(VDD=left-700, VSS=left-1400)
    taps = defaultdict(list)
    locations = {}
    for tracks, bottom in slices:
        # Put DEC first to give every output the same offset in its slice.
        for index, net in enumerate(sorted(tracks, key=lambda n: (not n.startswith('DEC'), n))):
            y = bottom + index * 220
            points = tracks[net]
            xs = [x for x, _ in points]
            for x, start in points:
                lines += [f'rect metal4 {x-48} {start} {x+48} {y}', f'promote34 {x} {y}']
            if net in trunks:
                x = trunks[net]
                xs.append(x)
                taps[net].append(y)
                lines.append(f'promote34 {x} {y}')
            if net.startswith('DEC'):
                xs.append(22000)
                lines.append(f'promote34 22000 {y}')
                locations[net] = (22000, y)
            lines.append(f'rect metal3 {min(xs)-48} {y-48} {max(xs)+48} {y+48}')
    for net, ys in taps.items():
        x = trunks[net]
        half_width = 220 if power_stripes and net in ('VDD','VSS') else 48
        lines.append(f'rect metal4 {x-half_width} {min(ys)-48} {x+half_width} {max(ys)+48}')
        if net in ports:
            locations[net] = (x, min(ys))
    for index, net in enumerate(ports, 1):
        x, y = locations[net]
        lines += [f'box values {x-10} {y-10} {x+10} {y+10}', f'label {net} center metal4',
                  f'port make {index} n']
    return '\n'.join(lines) + '\n', locations

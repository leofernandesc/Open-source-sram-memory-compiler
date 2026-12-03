#!/usr/bin/env python3
"""Isolated routed candidate for the upstream-drive/PCLK decoder experiment."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

from phase6_decoder_electrical import LEAF, circuit, mos
from phase6_decoder_devices import generate as generate_device, terminals
from phase6_decoder_physical import DEVICES, LOW
from phase6_array_physical import receipt
from run_direct_abutment import ROOT, helpers, normal_mos, physical_checks, sha


def candidate(depth, output_pullup_factor=1):
    if output_pullup_factor not in (1, 2):
        raise ValueError("Unsupported output pull-up factor")
    top = f'decoder_{depth}'
    source = circuit(depth).splitlines()
    ports = source[0].split()[2:]
    leaf = LEAF.read_text().splitlines()
    formal = next(line.split()[2:] for line in leaf if line.startswith('.subckt '))
    bindings = dict(zip(formal, source[1].split()[1:-1], strict=True))
    base = []
    for line in leaf:
        if line.startswith('X'):
            card = line.split()
            nodes = [bindings.get(net, 'low_' + net) for net in card[1:5]]
            base.append('XLOW_' + card[0][1:] + ' ' + ' '.join(nodes + card[5:]))
    assert len(base) == 33
    slices = defaultdict(list)
    for lane in range(4):
        for copy in range(3):
            for kind, rail, width in [('p', 'VDD', 3), ('n', 'VSS', 2)]:
                slices[f'L{lane}'].append(mos(f'L{lane}{kind.upper()}{copy}',
                    f'L{lane}', f'low_N{lane}', rail, kind, width).split())
    for line in source[2:]:
        if not line.startswith('X'):
            continue
        card = line.split()
        group = re.fullmatch(r'X([HGR]\d+)[PN]\d*', card[0])[1]
        if group.startswith('R') and card[0] == 'X' + group + 'N1':
            assert card[3] == 'VSS' and card[2].startswith('G')
            card[3] = group + '_CLK_STACK'
        slices[group].append(card)
    for group in range(depth // 4):
        name = f'G{group}'
        for copy in range(3):
            for kind, rail, width in [('p', 'VDD', 2), ('n', 'VSS', 1)]:
                slices[name].append(mos(f'{name}{kind.upper()}C{copy}', name,
                    name + 'N', rail, kind, width).split())
    for row in range(depth):
        name = f'R{row}'
        for copy in range(2):
            slices[name].append(mos(f'{name}PC{copy}', name + 'N', 'PCLK', 'VDD', 'p', 2).split())
            slices[name].append(mos(f'{name}NC{copy}', name + '_CLK_STACK', 'PCLK', 'VSS', 'n', 2).split())
        if output_pullup_factor == 2:
            slices[name].append(mos(f'{name}P_OUT', f'DEC{row}', name + 'N', 'VDD', 'p', 2).split())
    groups = sorted(slices, key=lambda name: ('LHGR'.index(name[0]), int(name[1:])))
    cards = [card for group in groups for card in slices[group]]
    text = '\n'.join(['.subckt ' + top + ' ' + ' '.join(ports), *base,
                     *(' '.join(card) for card in cards), '.ends ' + top]) + '\n'
    ref, count = normal_mos(text, top)
    original = 33 + sum(line.startswith('X') for line in source[2:])
    assert count == original + 24 + 6 * (depth // 4) + (4 + output_pullup_factor - 1) * depth
    assert len({card[0] for card in cards}) == len(cards)
    return top, ports, slices, groups, text, ref, count


def layout(top, ports, slices, groups):
    lines = ['snap internal', 'path search +.', f'load {top}', helpers(),
             'getcell row_decoder child 0 0 parent 0 0']
    placement = [('row_decoder', 0, 0)]
    leaf = defaultdict(list)
    for index, (net, y) in enumerate([('VSS', -1700), ('A0', 200), ('A1', 500),
                                      ('VDD', 1700), ('PCLK', 3200)]):
        x = -3600 + index * 650
        lines += [f'promote34 500 {y}', f'rect metal4 {x-48} {y-48} 548 {y+48}']
        leaf[net].append((x, y))
    for lane, x in enumerate([8800, 12100, 16500, 19800]):
        lines.append(f'promote34 {x} 2600')
        leaf[f'L{lane}'].append((x, 2600))
    # Tap the existing M3 internal-node bars away from their via2 landings.
    # The offsets also separate the new M4 escapes from adjacent DEC outputs.
    for lane, x in enumerate([5900, 9200, 13600, 16900]):
        lines.append(f'promote34 {x} 2000')
        leaf[f'low_N{lane}'].append((x, 2000))
    tracks_by_slice = [(leaf, 7000)]
    for band, group in enumerate(groups):
        y = 12000 + band * 5000
        tracks = defaultdict(list)
        for column, card in enumerate(slices[group]):
            x = column * 1400
            kind = 'p' if '__pfet_' in card[5] else 'n'
            width = int(float(next(value[2:] for value in card if value.startswith('W='))))
            tile = f'decoder_mos_{kind}{width}'
            placement.append((tile, x, y))
            lines.append(f'getcell {tile} child 0 0 parent {x} {y}')
            for net, (dx, dy) in zip(card[1:5], terminals(kind, width).values(), strict=True):
                tracks[net].append((x + dx, y + dy))
        tracks_by_slice.append((tracks, y + 1300))
    occurrences = Counter(net for tracks, _ in tracks_by_slice for net in tracks)
    shared = sorted(net for net, count in occurrences.items()
                    if count > 1 or (net in ports and not net.startswith('DEC')))
    trunks = {net: -4500 - index * 320 for index, net in enumerate(shared)}
    left = min(trunks.values())
    trunks.update(VDD=left - 700, VSS=left - 1400)
    taps = defaultdict(list)
    locations = {}
    for tracks, bottom in tracks_by_slice:
        for index, net in enumerate(sorted(tracks, key=lambda n: (not n.startswith('DEC'), n))):
            y = bottom + index * 220
            xs = []
            for x, start in tracks[net]:
                xs.append(x)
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
        half = 220 if net in ('VDD', 'VSS') else 48
        lines.append(f'rect metal4 {x-half} {min(ys)-48} {x+half} {max(ys)+48}')
        if net in ports:
            locations[net] = (x, min(ys))
    for index, net in enumerate(ports, 1):
        x, y = locations[net]
        lines += [f'box values {x-10} {y-10} {x+10} {y+10}', f'label {net} center metal4',
                  f'port make {index} n']
    return '\n'.join(lines) + '\n', locations, placement


def generate(depth, output, p3, output_pullup_factor=1):
    output.mkdir(parents=True, exist_ok=False)
    top, ports, slices, groups, source, ref, count = candidate(depth, output_pullup_factor)
    build = Path(tempfile.mkdtemp(prefix=top + '-clock-gate-', dir=ROOT/'build/direct_abutment'))
    result = dict(status='FAIL', depth=depth, scope='isolated clock-qualified decoder candidate',
                  qualification='NOT_CHARACTERIZED', placement='clock_gate_row_slices',
                  output_pullup_factor=output_pullup_factor,
                  build_directory=str(build.relative_to(ROOT)))
    try:
        if sha(LOW) != '7073e936176c2e0f887bee8b41dce13621860a23b3da937d9dcf61d0f858eb38':
            raise ValueError('Frozen decoder MAG changed')
        if sha(LEAF) != 'f6dbaf76aadc7910bc23c5e73c6f2fdc686b7ddb7b6557ecbda1603f42770cd4':
            raise ValueError('Frozen decoder SPICE changed')
        shutil.copyfile(LOW, build/'row_decoder.mag')
        inputs = {str(p): sha(p) for p in (LOW, LEAF, Path(__file__))}
        if not p3.exists() and not generate_device('p', 3, p3):
            raise ValueError('P3 tile generation failed')
        for folder in [*sorted(DEVICES.iterdir()), p3]:
            report = json.loads((folder/'results.json').read_text())
            mag = folder/f"decoder_mos_{report['kind']}{report['width_um']}.mag"
            if report['status'] != 'PASS_NATIVE_DECODER_MOS' or sha(mag) != report['artifacts'][mag.name]:
                raise ValueError(f'Unverified MOS tile {folder}')
            shutil.copyfile(mag, build/mag.name)
            inputs[str(mag)] = sha(mag)
            inputs[str(folder/'results.json')] = sha(folder/'results.json')
        script, points, placement = layout(top, ports, slices, groups)
        result.update(inputs=inputs, port_locations_internal=points, instances_internal=placement)
        (output/'candidate.spice').write_text(source)
        (output/'reference.spice').write_text(ref)
        (build/'generate.tcl').write_text(script)
        result.update(physical_checks(build, top, ports, count, output), status='PASS_NATIVE_DECODER')
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    receipt(output, result)
    print(result['status'], result.get('error', ''), output, flush=True)
    return result['status'] == 'PASS_NATIVE_DECODER'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=(8, 16, 32))
    parser.add_argument('output', type=Path)
    parser.add_argument('p3', type=Path)
    parser.add_argument('--output-pullup-factor', type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    output, p3 = (ROOT/args.output).resolve(), (ROOT/args.p3).resolve()
    if not all(path.is_relative_to(ROOT/'build') for path in (output, p3)):
        parser.error('Fresh build paths required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(0 if generate(args.depth, output, p3, args.output_pullup_factor) else 1)

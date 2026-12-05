"""Electrical subset of the Danilo clock-gated decoder at 83d19301.

Device cards and ordering are retained; the caller supplies the pinned keeper.
"""
import re
from collections import defaultdict


def mos(name: str, drain: str, gate: str, source: str, kind: str, width: float) -> str:
    model = 'pfet' if kind == 'p' else 'nfet'
    return (f'X{name} {drain} {gate} {source} '
            f'{"VDD" if kind == "p" else "VSS"} sky130_fd_pr__{model}_01v8 '
            f'L=0.15 W={width:g} nf=1 ad={width * .29:g} as={width * .29:g} '
            f'pd={2 * (width + .29):g} ps={2 * (width + .29):g} '
            f'nrd={.29 / width:g} nrs={.29 / width:g} m=1')


def inverter(name: str, output: str, signal: str) -> list[str]:
    return [mos(name + 'P', output, signal, 'VDD', 'p', 2),
            mos(name + 'N', output, signal, 'VSS', 'n', 1)]


def nand(name: str, output: str, inputs: list[str]) -> list[str]:
    lines = [mos(f'{name}P{i}', output, pin, 'VDD', 'p', 2)
             for i, pin in enumerate(inputs)]
    nodes = [output] + [f'{name}_S{i}' for i in range(1, len(inputs))] + ['VSS']
    lines.extend(mos(f'{name}N{i}', nodes[i], pin, nodes[i+1], 'n', len(inputs))
                 for i, pin in enumerate(inputs))
    return lines


def circuit(depth: int) -> str:
    if depth not in (8, 16, 32):
        raise ValueError('Only 8x8, 16x8 and 32x8 configurations are supported')
    high_bits = depth.bit_length() - 3
    pins = ['VDD', 'VSS', 'PCLK', *[f'A{i}' for i in range(high_bits + 2)],
            *[f'DEC{i}' for i in range(depth)]]
    lines = [f'.subckt decoder_{depth} ' + ' '.join(pins),
             'XLOW VDD PCLK A0 A1 L0 L1 L3 L2 VSS row_decoder']
    for bit in range(2, high_bits + 2):
        lines += inverter(f'H{bit}', f'A{bit}B', f'A{bit}')
    for group in range(depth // 4):
        literals = [f'A{bit}' if (group >> (bit - 2)) & 1 else f'A{bit}B'
                    for bit in range(2, high_bits + 2)]
        # Both old and new high-address groups must be off during precharge.
        # This masks the low decoder's finite PCLK-to-off tail while A2..A4 change.
        lines += nand(f'G{group}', f'G{group}N', [*literals, 'PCLK'])
        lines += inverter(f'G{group}', f'G{group}', f'G{group}N')
        selected = f'G{group}'
        for lane in range(4):
            row = 4 * group + lane
            lines += nand(f'R{row}', f'R{row}N', [f'L{lane}', selected])
            lines += inverter(f'R{row}', f'DEC{row}', f'R{row}N')
    lines.append(f'.ends decoder_{depth}')
    return '\n'.join(lines) + '\n'


def pullup2(depth, keeper):
    output_pullup_factor = 2
    if output_pullup_factor not in (1, 2):
        raise ValueError("Unsupported output pull-up factor")
    top = f'decoder_{depth}'
    source = circuit(depth).splitlines()
    ports = source[0].split()[2:]
    leaf = keeper.splitlines()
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
    count = len(base) + len(cards)
    original = 33 + sum(line.startswith('X') for line in source[2:])
    assert count == original + 24 + 6 * (depth // 4) + (4 + output_pullup_factor - 1) * depth
    assert len({card[0] for card in cards}) == len(cards)
    return text

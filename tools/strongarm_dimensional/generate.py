"""Generate dimensional StrongARM macros from the audited candidate_480_v7 reference."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from decoder import pullup2

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BASE = ROOT / 'build/phase3/strongarm_area_l1_20261203/candidate_480_v7/macro_reference.spice'
BASE_SHA = 'fa011c33c5842ba850a10476d949d752bdcabeec033014b8331144e254097318'
KEEPER = HERE / 'inputs/danilo_keeper_0p84.spice'
KEEPER_SHA = 'f6dbaf76aadc7910bc23c5e73c6f2fdc686b7ddb7b6557ecbda1603f42770cd4'
DANILO = '83d19301d5aa05a3c44139ec7310c03dfa75968b'
DEPTHS = (4, 8, 16, 32)
RTL = ROOT / 'rtl/sram_model.v'
MACRO4 = 'sram_4x8_wrapper'
FABRIC = 'leaf_fabric'
FABRIC_INSTANCE = 'Xmapped12740'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_pinned(path, digest):
    if sha(path) != digest:
        raise ValueError(f'SHA-256 divergente: {path}')
    return path.read_text()


def save(path, data):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    temp.replace(path)


def blocks(text):
    result = {}
    for match in re.finditer(r'(?ms)^\.subckt +([^ \n]+)[^\n]*\n.*?^\.ends[^\n]*', text):
        name = match[1]
        if name in result:
            raise ValueError(f'Subcircuito duplicado: {name}')
        result[name] = match[0]
    return result


def ports(block):
    return block.splitlines()[0].split()[2:]


def cards(block):
    return {line.split()[0]: line.split() for line in block.splitlines() if line.startswith('X')}


def replace_block(text, original, body, pins, name):
    updated = ['.subckt ' + ' '.join([name, *pins])]
    updated.extend(' '.join(card) for card in body.values())
    updated.append(f'.ends {name}')
    return text.replace(original, '\n'.join(updated), 1)


def indexed(prefix, count):
    return [f'{prefix}{i}' for i in range(count)]


def compose(reference, keeper, depth):
    if depth not in DEPTHS:
        raise ValueError(f'Profundidade incompatível: {depth}')
    if depth == 4:
        return reference  # preserve literal model and port order
    src = blocks(reference)
    cols = 8
    abits = depth.bit_length() - 1
    fabric, top = src[FABRIC], src[MACRO4]
    fabric_cards, top_cards = cards(fabric), cards(top)
    f_pins, t_pins = ports(fabric), ports(top)
    amap = dict(zip(f_pins, top_cards[FABRIC_INSTANCE][1:-1], strict=True))
    for bit in range(2, abits):
        dff = top_cards['Xmapped12727'].copy()
        dff[0], dff[2], dff[-2] = f'Xaddr{bit}', f'ADDR{bit}', f'ADDR_Q{bit}'
        top_cards[dff[0]] = dff
        amap[f'A{bit}'] = dff[-2]
    for row in range(4, depth):
        amap.update({f'ROW{row}': f'ROW_EXT{row}', f'DEC{row}': f'DEC_EXT{row}'})
        for bit in range(cols):
            cell = fabric_cards[f'Xbit_r0_b{bit}'].copy()
            cell[0], cell[-2] = f'Xbit_r{row}_b{bit}', f'WL{row}'
            fabric_cards[cell[0]] = cell
        driver = [f'Xdrive{row}', 'VDD', 'VSS', f'ROW{row}', f'WL{row}', 'wl_driver']
        fabric_cards[driver[0]] = driver
        qualifier = top_cards['Xmapped12832'].copy()
        qualifier[0], qualifier[1], qualifier[-2] = f'Xqual{row}', amap[f'DEC{row}'], amap[f'ROW{row}']
        top_cards[qualifier[0]] = qualifier
    new_f_pins = [*f_pins[:2], *indexed('A', abits), *f_pins[4:-8],
                  *indexed('ROW', depth), *indexed('DEC', depth)]
    new_t_pins = [*t_pins[:4], *indexed('ADDR', abits), *t_pins[6:]]
    fabric_cards['Xdecode'] = ['Xdecode', 'VDD', 'VSS', 'PCLK', *indexed('A', abits),
                               *indexed('DEC', depth), f'decoder_{depth}']
    top_cards[FABRIC_INSTANCE] = [FABRIC_INSTANCE, *(amap[p] for p in new_f_pins), FABRIC]
    text = replace_block(reference, fabric, fabric_cards, new_f_pins, FABRIC)
    text = replace_block(text, top, top_cards, new_t_pins, f'sram_{depth}x8_wrapper')
    return text + '\n' + pullup2(depth, keeper)


def validate(text, depth, reference):
    definitions = blocks(text)
    expected = blocks(reference)
    top = definitions[f'sram_{depth}x8_wrapper']
    fabric = definitions[FABRIC]
    top_cards = cards(top)
    f_cards = cards(fabric)
    counts = Counter(card[-1] for card in f_cards.values())
    decoder = 'row_decoder' if depth == 4 else f'decoder_{depth}'
    target = Counter({decoder: 1, 'bitcell_6t': depth * 8, 'wl_driver': depth,
                      'precharge': 8, 'write_driver': 8, 'strongarm_tt_v0': 8,
                      'sky130_fd_sc_hd__buf_1': 16})
    if counts != target:
        raise ValueError(f'Inventário: {counts}')
    assert ports(top) == ['CLK', 'CSb', 'OEb', 'WEb', *indexed('ADDR', depth.bit_length() - 1),
                          *indexed('DATA', 8), 'VDD', 'VSS']
    for name, block in expected.items():
        if name not in (FABRIC, MACRO4):
            assert block == definitions[name], name
    base_top = cards(expected[MACRO4])
    assert all(top_cards[k] == card for k, card in base_top.items() if k != FABRIC_INSTANCE)
    base_fabric = cards(expected[FABRIC])
    assert all(f_cards[k] == card for k, card in base_fabric.items() if k != 'Xdecode')

    binding = dict(zip(ports(fabric), top_cards[FABRIC_INSTANCE][1:-1], strict=True))
    select = f_cards['Xdecode']
    assert dict(zip(ports(definitions[decoder]), select[1:-1], strict=True)) == {
        p: p for p in ports(definitions[decoder])}
    assert binding['PCLK'] == 'n94'
    for bit in range(depth.bit_length() - 1):
        ff = top_cards[(f'Xmapped1272{6 + bit}' if bit < 2 else f'Xaddr{bit}')]
        assert ff[1:] == ['n75', f'ADDR{bit}', 'VSS', 'VSS', 'VDD', 'VDD',
                          binding[f'A{bit}'], 'sky130_fd_sc_hd__dfxtp_1']
    unique_rows, unique_selects, unique_addr = (
        {binding[p] for p in indexed(prefix, size)}
        for prefix, size in [('ROW', depth), ('DEC', depth), ('A', depth.bit_length() - 1)])
    assert len(unique_rows) == len(unique_selects) == depth
    assert len(unique_addr) == depth.bit_length() - 1
    assert not unique_rows & unique_selects
    for row in range(depth):
        assert f_cards[f'Xdrive{row}'][1:] == ['VDD', 'VSS', f'ROW{row}', f'WL{row}', 'wl_driver']
        gate = top_cards[f'Xmapped{12832 + row}' if row < 4 else f'Xqual{row}']
        assert gate[1:] == [binding[f'DEC{row}'], 'n94', 'VSS', 'VSS', 'VDD', 'VDD',
                            binding[f'ROW{row}'], 'sky130_fd_sc_hd__and2_1']
        for bit in range(8):
            assert f_cards[f'Xbit_r{row}_b{bit}'][1:] == [
                'VDD', f'BL{bit}', f'BLB{bit}', 'VSS', f'WL{row}', 'bitcell_6t']
    # Pin cardinality for all hierarchical X instances, including the unchanged leaves.
    for block in definitions.values():
        for card in cards(block).values():
            payload = [token for token in card[1:] if '=' in token]
            if payload:  # PDK MOS cards with parameters/expressions
                assert card[5] in {'sky130_fd_pr__nfet_01v8', 'sky130_fd_pr__pfet_01v8'} or card[5].startswith('sky130_fd_pr__'), card
            else:
                assert len(card[1:-1]) == len(ports(definitions[card[-1]])), card
    if depth != 4:
        assert len(cards(definitions[decoder])) == {8: 171, 16: 293, 32: 543}[depth]
    return {'status': 'STRUCTURAL_PASS', 'depth': depth, 'storage_bits': depth * 8,
            'fabric_instances': dict(counts), 'wrapper_instances': dict(Counter(c[-1] for c in top_cards.values())),
            'decoder_mos': len(cards(definitions[decoder])),
            'scope': 'topologia esquemática; sem aprovação elétrica'}


def probes(depth, structural):
    definitions = blocks(structural)
    # ngspice flattens fabric formal pins to their parent nodes. Probe the
    # wrapper binding because a formal such as xdut.xmapped12740.dec0 disappears.
    instance = cards(definitions[f'sram_{depth}x8_wrapper'])[FABRIC_INSTANCE]
    binding = dict(zip(ports(definitions[FABRIC]), instance[1:-1], strict=True))
    fabric = f'xdut.{FABRIC_INSTANCE.lower()}'
    result = {'clock': 'CLK', 'read_select': 'xdut.n17', 'read_capture_clk': 'xdut.n75',
              'read_q': 'xdut.n18', 'write_select': 'xdut.n44', 'write_q': 'xdut.n77',
              'pclk': 'xdut.n94', 'prech': 'xdut.n95', 'sclk': 'xdut.n100', 'we': 'xdut.n101',
              'wl': [f'{fabric}.wl{i}' for i in range(depth)],
              'dec': [f'xdut.{binding[f"DEC{i}"].lower()}' for i in range(depth)],
              'columns': [], 'storage': []}
    for bit, (din, capture, dout) in enumerate(zip(range(45, 60, 2), range(46, 61, 2), range(42, 20, -3), strict=True)):
        result['columns'].append(dict(data=f'DATA{bit}', din=f'xdut.n{din}', write_d=f'xdut.n{capture}',
            write_clk=f'xdut.n{75 + (bit >= 4)}', bl=f'{fabric}.bl{bit}', blb=f'{fabric}.blb{bit}',
            dout=f'xdut.n{dout}'))
    for row in range(depth):
        result['storage'].append([dict(q=f'{fabric}.xbit_r{row}_b{bit}.q',
                                       qb=f'{fabric}.xbit_r{row}_b{bit}.qb') for bit in range(8)])
    return result


def emit(output, depth, reference_path):
    reference = read_pinned(reference_path, BASE_SHA)
    keeper = read_pinned(KEEPER, KEEPER_SHA)
    structural = compose(reference, keeper, depth)
    inventory = validate(structural, depth, reference)
    top = f'sram_{depth}x8_wrapper'
    output.mkdir(parents=True, exist_ok=False)
    (output / 'macro.spice').write_text(structural)
    abits = depth.bit_length() - 1
    (output / 'model.v').write_text(f"""// Functional public model. Circuit verification uses macro.spice.
`timescale 1ns/1ps
`default_nettype none
module {top} (
    input wire CLK, CSb, OEb, WEb,
    input wire [{abits - 1}:0] ADDR,
    inout wire [7:0] DATA,
    inout wire VDD, VSS
);
    sram_model #(.DEPTH({depth})) functional_view (.*);
endmodule
`default_nettype wire
""")
    save(output / 'inventory.json', inventory)
    save(output / 'pins.json', {'module': top, 'spice_order': ports(blocks(structural)[top]),
                                'verilog_width': {'ADDR': abits, 'DATA': 8},
                                'directions': {'inputs': ['CLK', 'CSb', 'OEb', 'WEb', 'ADDR'],
                                               'inouts': ['DATA', 'VDD', 'VSS']},
                                'controls': {'read_CSb_OEb_WEb': '001', 'write_CSb_OEb_WEb': '010',
                                             'capture_request': 'CLK rising', 'output_capture': 'CLK falling'}})
    save(output / 'probes.json', probes(depth, structural))
    save(output / 'manifest.json', {'reference_sha256': BASE_SHA, 'decoder_source_commit': DANILO,
        'keeper_sha256': KEEPER_SHA, 'rtl_sram_model_sha256': sha(RTL),
        'generator_sha256': sha(Path(__file__)), 'decoder_adapter_sha256': sha(HERE / 'decoder.py'),
        'files': {p.name: sha(p) for p in sorted(output.iterdir())}, 'inventory': inventory})
    return inventory


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=DEPTHS)
    parser.add_argument('output', type=Path)
    parser.add_argument('--reference', type=Path, default=BASE)
    args = parser.parse_args()
    print(json.dumps(emit(args.output, args.depth, args.reference), indent=2))

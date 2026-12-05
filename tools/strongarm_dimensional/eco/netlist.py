"""Apply a scoped, pin-compatible PCLK ECO to a dimensional netlist."""
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generate import blocks, cards, ports

HD = 'sky130_fd_sc_hd__'


@dataclass(frozen=True)
class Options:
    depth: int = 8
    pclk_instance: str = 'Xmapped12749'
    sclk_instance: str = 'Xmapped12837'
    sclk_pairs: int = 0
    pclk_advance_pairs: int = 0


def transform(text, opts):
    top = f'sram_{opts.depth}x8_wrapper'
    core = blocks(text)
    design = core[top]
    instances = cards(design)
    pclk = instances[opts.pclk_instance]
    sclk = instances[opts.sclk_instance]
    old, stronger, inv = [HD + name for name in ('and3_2', 'and3_4', 'inv_1')]
    if pclk[-1] != old or ports(core[old]) != ports(core[stronger]):
        raise ValueError('Driver de PCLK incompatível com a substituição.')
    if sclk[-1] != HD+'and2_4' or ports(core[inv]) != ['A','VGND','VNB','VPB','VPWR','Y']:
        raise ValueError('Driver de SCLK ou inversor incompatível.')
    pclk_nets = dict(zip(ports(core[old]), pclk[1:-1], strict=True))
    sclk_nets = dict(zip(ports(core[sclk[-1]]), sclk[1:-1], strict=True))
    phase = sclk_nets['B']
    if not 0 <= opts.pclk_advance_pairs <= 16:
        raise ValueError('Antecipação de PCLK fora da faixa.')
    inverter_inputs = {c[-2]:c[1] for c in instances.values() if c[-1]==inv}
    tap_path = [pclk_nets['C']]
    for _ in range(2*opts.pclk_advance_pairs):
        if tap_path[-1] not in inverter_inputs or inverter_inputs[tap_path[-1]] in tap_path:
            raise ValueError('Tap PCLK fora da cadeia inverter original.')
        tap_path.append(inverter_inputs[tap_path[-1]])
    pclk_nets['C'] = tap_path[-1]
    replacements = {pclk[0]: ' '.join([pclk[0],*(pclk_nets[k] for k in ports(core[old])),stronger])}
    if not 0 <= opts.sclk_pairs <= 32:
        raise ValueError('Quantidade de pares de inversores fora da faixa.')
    if opts.sclk_pairs:
        rails = [sclk_nets[k] for k in ('VGND','VNB','VPB','VPWR')]
        new_cards = []
        used = {token.lower() for line in instances.values() for token in line[:-1]}
        for k in range(2*opts.sclk_pairs):
            name, output = f'Xeco_sclk_inv{k}', f'eco_sclk_phase_{k}'
            if name.lower() in used or output.lower() in used:
                raise ValueError('Nomes do ECO já usados no circuito.')
            new_cards.append(' '.join([name, phase, *rails, output, inv]))
            phase = output
        # Raw phase deasserts the tail while its delayed copy is still high.
        # Only the sense branch changes; PRECH keeps its original tap.
        sense = sclk_nets | {'C': phase}
        updated = [sense[pin] for pin in ports(core[stronger])]
        replacements[sclk[0]] = '\n'.join([*new_cards, ' '.join([sclk[0], *updated, stronger])])
    lines = design.splitlines(keepends=True)
    changed = [line.split()[0] for line in lines if line.split() and line.split()[0] in replacements]
    if set(changed) != set(replacements) or len(changed) != len(replacements):
        raise ValueError('ECO precisa de uma carta plana por instância alvo.')
    new_design = ''.join(replacements[line.split()[0]]+'\n'
                         if line.split() and line.split()[0] in replacements else line for line in lines)
    if text.count(design) != 1:
        raise ValueError('Wrapper não é único.')
    result = text.replace(design, new_design, 1)
    if ports(blocks(result)[top]) != ports(design):
        raise ValueError('Interface pública alterada.')
    return result, {'driver': pclk[0], 'old_master': old, 'new_master': stronger,
                    'pclk_phase': pclk_nets['C'], 'pclk_net': pclk_nets['X'],
                    'pclk_original_phase': tap_path[0], 'pclk_tap_path': tap_path,
                    'pclk_advance_pairs': opts.pclk_advance_pairs,
                    'sclk_driver': sclk[0], 'sclk_phase_original': sclk_nets['B'],
                    'sclk_phase_eco': phase, 'sclk_pairs': opts.sclk_pairs,
                    'sclk_fall_uses_raw_phase': bool(opts.sclk_pairs)}

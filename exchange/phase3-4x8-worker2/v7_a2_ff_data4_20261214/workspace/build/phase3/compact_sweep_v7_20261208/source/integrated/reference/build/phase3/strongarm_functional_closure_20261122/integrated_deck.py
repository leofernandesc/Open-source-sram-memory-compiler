"""Prepare a 370 ns deck using the sealed historical stimulus and physical v6 PEX."""
import argparse
import re
import shutil
import sys

from closure_prepare import BITS, FF, PEX, RUN, TRIPLE, check_artifacts, load, save, sha
from phase3_rc_characterization import PUBLIC
from phase3_rc_read_path import ARRAY
from run_phase3_integrated_ss import EXTRA

HISTORICAL = RUN.parent / 'integrated_ss_20261119_preflight'
HISTORICAL_TT = RUN.parent / 'integrated_tt_20261120'


def node(vector):
    return re.fullmatch(r'v\(xdut\.(pnode\d+)\)', vector)[1]


def map_probes():
    sys.path.insert(0, str(TRIPLE / 'physical'))
    from prepare_physical_ff import PhysicalMap, circuit
    from prepare_triple import flatten
    pm = PhysicalMap((PEX / 'extracted_rc.spice').read_text(), (PEX / 'phase3_rc_flat.ext').read_text())
    probes, _ = circuit(pm)
    original = load(HISTORICAL / 'probes.json')
    replacement = {}
    for bit, col in probes['columns'].items():
        p = col['voltages']
        replacement.update({f'{ARRAY}.write_driver_{bit}.{pin.upper()}': node(p[pin]) for pin in ('bl', 'blb')})
        replacement[f'{ARRAY}.sense_amp_{bit}.SA_OUTB'] = node(p['core_sab' if bit in BITS else 'sab'])
        replacement[f'SCLK_SENSE_{bit}'] = node(p['sclk' if bit in BITS else 'native_sampler_bl'])
    assert replacement.keys() <= original.keys()
    mapped = {label: replacement[label] if label in replacement else pm.known(old) for label, old in original.items()}
    assert len(probes['columns']) == 8
    assert all(pm.graph.group(n) for n in mapped.values())
    assert len({mapped[k] for k in mapped if k.endswith('.TE_B')}) == 1
    probe_vectors = set(flatten(probes))
    currents = sorted(s for s in probe_vectors if s.startswith('@'))
    voltages = {node(v) for v in probe_vectors if not v.startswith('@')}
    return mapped, probes, currents, sorted(set(mapped.values()) | voltages)


def electrical_lines(deck):
    return [l for l in deck.splitlines() if not l.startswith(('.save ', 'wrdata '))]


def instrument(old, nodes, currents, corner):
    tag = '.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" '
    assert old.count(tag+'ss\n') == 1 and old.count('tran 10p 370n 0 25p') == 1
    sig = (*PUBLIC, *EXTRA, *(f'v(xdut.{n})' for n in nodes))
    assert len(set(s.lower() for s in sig)) == len(sig)
    deck = []
    for line in old.splitlines():
        if line.startswith('.save '):
            line = '.save ' + ' '.join((*sig, *currents))
        elif line.startswith('wrdata waveform.dat '):
            line = 'wrdata waveform.dat ' + ' '.join(sig) + '\nwrdata currents.dat ' + ' '.join(currents)
        deck.append(line)
    new = '\n'.join(deck)+'\n'
    assert electrical_lines(new) == electrical_lines(old)
    return new.replace(tag+'ss\n', tag+corner.lower()+'\n', 1)


def prepare(corner):
    identity = load(RUN / 'identity.json')
    assert identity['gate'] == 'PASS' and sha(PEX / 'extracted_rc.spice') == identity['pex_sha256']
    archived = load(HISTORICAL / 'preparation.json')
    check_artifacts(HISTORICAL, archived['artifacts'])
    assert archived['guard_ns'] == 1.5 and archived['coverage']['cycles'] == 18
    assert sha(HISTORICAL / 'fixture.json') == sha(HISTORICAL_TT / 'fixture.json')
    assert sha(HISTORICAL / 'model_hashes.json') == sha(FF / 'model_hashes.json')
    aliases, probes, currents, voltage_nodes = map_probes()
    old = (HISTORICAL / 'bench.spice').read_text()
    new = instrument(old, voltage_nodes, currents, corner)
    target = RUN / 'integrated' / corner
    target.mkdir(parents=True)
    (target / 'bench.spice').write_text(new)
    for name in ('binding.spice', 'fabric.spice'):
        shutil.copyfile(FF / name, target / name)
    for name in ('model_hashes.json', 'fixture.json'):
        shutil.copyfile(HISTORICAL / name, target / name)
    assert sha(target / 'binding.spice') == identity['binding_sha256']
    save(target / 'probes.json', aliases)
    save(target / 'internals.json', dict(probes=probes, voltage_nodes=voltage_nodes))
    save(target / 'preflight.json', dict(gate='READY', corner=corner, guard_ns=1.5, stop_ns=370,
         conditions=archived['conditions'] | {'corner':corner.lower()}, physical_pex_sha256=identity['pex_sha256'], gds_sha256=identity['gds_sha256'],
         historic_bench_sha256=sha(HISTORICAL / 'bench.spice'),
         outputs={p.name:sha(p) for p in target.iterdir()}))
    print(f'{corner} 370 ns deck prepared with {len(voltage_nodes)} internal voltage probes and {len(currents)} current probes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('corner', choices=('TT','SS','FF'))
    prepare(parser.parse_args().corner)

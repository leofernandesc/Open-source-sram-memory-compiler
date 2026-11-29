#!/usr/bin/env python3
"""Provisional SNM from physical v6 extracted MOS cards with clamped terminals."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
from pathlib import Path
import re
import subprocess
import os

from run_phase3_snm import (ROOT, sha256, model_config, deck, reported_seed,
                            new_directory, pinned, read_vtc, butterfly, statistics)
from phase3_rc_read_path import WORDLINES

SOURCE = ROOT / 'build/phase3/integrated_v6_idle_247p5/TT'
PEX = 'a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f'
BINDING = '3b6f7205476b79d02754ba081a7d2eb2ef9d372670daf26067d3d0cb5745e76d'


def extract():
    preflight = json.loads((SOURCE / 'preflight.json').read_text())
    if (preflight['physical_pex_sha256'] != PEX or
            preflight['outputs']['binding.spice'] != BINDING or
            preflight['topology'] != 'PHYSICAL_V6_READY'):
        raise ValueError('Physical reference identity changed')
    for name, digest in preflight['outputs'].items():
        pinned(SOURCE / name, digest)
    parent = {}

    def root(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    cards = []
    for line in (SOURCE / 'binding.spice').read_text().splitlines():
        fields = line.split()
        if line.startswith('R'):
            parent[root(fields[1])] = root(fields[2])
        elif line.startswith('X'):
            cards.append(fields)
    for card in cards:
        for node in card[1:5]:
            root(node)
    sizes = Counter(root(node) for node in parent)
    probes = json.loads((SOURCE / 'probes.json').read_text())
    columns = json.loads((SOURCE / 'internals.json').read_text())['probes']['columns']

    def probe_node(value):
        match = re.fullmatch(r'v\(xdut\.(\w+)\)', value)
        if not match:
            raise ValueError(f'Unexpected probe {value}')
        return match[1]

    cells = []
    used = set()
    for row in range(4):
        for bit in range(8):
            voltages = columns[str(bit)]['voltages']
            storage = voltages['cells'][str(row)]
            nodes = {name: root(probe_node(storage[name])) for name in ('q', 'qb')}
            nodes.update({name: root(probe_node(voltages[name])) for name in ('bl', 'blb')})
            nodes.update(wl=root(probes[WORDLINES[row]]), vdd=root('VDD'), vss=root('VSS'))
            if len(set(nodes.values())) != 7 or any(sizes[nodes[n]] != 1 for n in ('q', 'qb')):
                raise ValueError(f'Ambiguous or distributed storage at {row}/{bit}')
            names = {node: name for name, node in nodes.items()}
            devices = []
            roles = []
            for card in cards:
                terminals = [root(node) for node in card[1:5]]
                if not {nodes['q'], nodes['qb']}.intersection(terminals):
                    continue
                d, g, s, b = (names.get(node, node) for node in terminals)
                model = card[5]
                for q, qb, bl in [('q', 'qb', 'bl'), ('qb', 'q', 'blb')]:
                    if (d, g, s, b, model) == (q, qb, 'vdd', 'vdd', 'sky130_fd_pr__pfet_01v8'):
                        role = q + '_pu'
                        break
                    if (d, g, s, b, model) == (q, qb, 'vss', 'vss', 'sky130_fd_pr__nfet_01v8'):
                        role = q + '_pd'
                        break
                    if {d, s} == {q, bl} and (g, b, model) == ('wl', 'vss', 'sky130_fd_pr__nfet_01v8'):
                        role = q + '_access'
                        break
                else:
                    raise ValueError(f'Unexpected storage connection {row}/{bit}: {card}')
                if card[0] in used or set(x.split('=')[0] for x in card[6:]) != {'ad','pd','as','ps','w','l'}:
                    raise ValueError(f'Unexpected or reused extracted device {card[0]}')
                used.add(card[0])
                roles.append(role)
                devices.append(dict(role=role, original=card, terminals=[d,g,s,b]))
            if sorted(roles) != sorted(q + '_' + role for q in ('q','qb') for role in ('pu','pd','access')):
                raise ValueError(f'Invalid 6T topology {row}/{bit}: {roles}')
            cells.append(dict(row=row, bit=bit, nodes=nodes, devices=devices))
    if len(used) != 192:
        raise ValueError('Expected 192 unique MOS in 32 cells')
    return dict(physical_pex_sha256=PEX, inputs=preflight['outputs'], cells=cells)


def make_deck(cell, mode, corner, seed):
    template = deck(mode, corner, 1.8, 27., seed, Path('vtc.dat'), .42, 1.26, .60, .001)
    nodes = dict(q='out_l', qb='out_r', vdd='vdd', vss='0', bl='vdd', blb='vdd',
                 wl='vdd' if mode == 'read' else '0')
    parts = []
    for device in cell['devices']:
        card = device['original']
        d,g,s,b = device['terminals']
        parts.append(' '.join([card[0], nodes[d], 'in' if g in ('q','qb') else nodes[g],
                               nodes[s], nodes[b], *card[5:]]))
    return re.sub(r'^XPU_L .*?^(?=\.options ngbehavior=)', '\n'.join(parts)+'\n',
                  template, flags=re.M|re.S)


def run_case(output, cell, case):
    mode, corner, seed = (case[key] for key in ('mode', 'corner', 'seed'))
    work = output / mode / str(seed)
    work.parent.mkdir(exist_ok=True)
    if work.exists():
        result_path = work / 'result.json'
        if not result_path.exists():
            return dict(**case, status='ERROR', error='Interrupted attempt preserved')
        result = json.loads(result_path.read_text())
        if any(result[key] != value for key, value in case.items()):
            raise ValueError(f'Case identity mismatch: {work}')
        for name, digest in result['artifacts'].items():
            pinned(work/name, digest)
        return result
    work.mkdir()
    (work/'bench.spice').write_text(make_deck(cell,mode,corner,seed))
    result = dict(**case, status='ERROR', manifest_sha256=sha256(output/'manifest.json'))
    try:
        with (work/'ngspice.log').open('x') as log:
            proc = subprocess.run(['ngspice','-n','-b','bench.spice'],cwd=work,stdout=log,
                                  stderr=subprocess.STDOUT,timeout=120,
                                  env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'})
        result['returncode'] = proc.returncode
        log = (work/'ngspice.log').read_text(errors='replace')
        result['seed_reported'] = reported_seed(log)
        if (proc.returncode or not re.search(r'^ngspice-\S+ done\s*$',log,re.M) or
                re.search(r'dc simulation aborted|analysis aborted|no convergence|timestep too small|^\s*(?:fatal|error):',log,re.I|re.M) or
                result['seed_reported'] != seed):
            raise ValueError('Incomplete DC simulation or seed mismatch')
        curves = read_vtc(work/'vtc.dat',1.8,.001)
        result.update(butterfly(*curves.T),status='MEASURED',samples=len(curves))
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        result['error'] = str(exc)
    result['artifacts'] = {p.name:sha256(p) for p in work.iterdir() if p.is_file()}
    temp = work/'result.tmp'
    temp.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    temp.replace(work/'result.json')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--mismatch', action='store_true')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    if not 1 <= args.workers <= 4:
        parser.error('Use 1–4 small DC workers')
    extraction = extract()
    output = args.output.resolve()
    corner = 'tt_mm' if args.mismatch else 'tt'
    seeds = range(20001,20241) if args.mismatch else [1001]
    cases = [dict(mode=mode,corner=corner,seed=seed) for mode in ('hold','read') for seed in seeds]
    extraction_text = json.dumps(extraction,indent=2)+'\n'
    if not output.exists():
        new_directory(output)
        (output/'extraction.json').write_text(extraction_text)
        (output/'source.py').write_bytes(Path(__file__).read_bytes())
    elif (output/'extraction.json').read_text() != extraction_text:
        raise ValueError('Extraction changed')
    manifest = dict(scope='EXTRACTED_MOS_CLAMPED_TERMINALS', status='PROVISIONAL',
                    vdd_v=1.8, temp_c=27, step_v=.001, row=0, bit=0,
                    model_config=model_config(dict(cases=cases)), cases=cases,
                    extraction_sha256=sha256(output/'extraction.json'),
                    source_sha256=sha256(Path(__file__)),
                    measurement_sha256=sha256(Path(__file__).with_name('phase3_snm_measure.py')),
                    deck_template_sha256=sha256(ROOT/'sims/run_bitcell_snm_mismatch.py'),
                    ngspice_version=subprocess.run(['ngspice','--version'],text=True,capture_output=True,check=True).stdout,
                    limitation='Local ideal clamps; distributed macro RC and peripherals excluded; mismatch only, no global process or yield estimate.')
    manifest_path = output/'manifest.json'
    if manifest_path.exists():
        if json.loads(manifest_path.read_text()) != manifest:
            raise ValueError('Campaign manifest changed')
    else:
        manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
    pinned(output/'source.py',manifest['source_sha256'])
    with (output/'.run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            results = list(executor.map(lambda case: run_case(output,extraction['cells'][0],case),cases))
        summary = dict(status='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',
                       manifest_sha256=sha256(manifest_path),modes={})
        for mode in ('hold','read'):
            rows = [r for r in results if r['mode']==mode]
            values = [r['snm_v'] for r in rows if r['status']=='MEASURED']
            summary['modes'][mode] = dict(attempted=len(rows),valid=len(values),invalid=len(rows)-len(values),
                                          statistics=statistics(values) if values else None)
        (output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
        print(json.dumps(summary,indent=2),flush=True)


if __name__ == '__main__':
    main()

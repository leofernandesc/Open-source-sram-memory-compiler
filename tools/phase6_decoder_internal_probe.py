#!/usr/bin/env python3
"""Repeat an isolated decoder fixture with internal gate-terminal observations."""
import argparse
from collections import defaultdict
import fcntl
import json
from pathlib import Path
import re
import shutil
import subprocess

import numpy as np

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase3_rc_probe import reference_node_map
from phase6_decoder_check import audit, crossing
from phase6_decoder_timing_diagnostics import inspect


def gate_paths(rc, cap, depth, mos):
    mapping = reference_node_map(rc, cap, expected_mos=mos)
    cards = [c.split() for c in logical_cards(cap) if c.startswith('X')]
    by_name = {c.split()[0]: c.split() for c in logical_cards(rc) if c.startswith('X')}
    by_terminal = defaultdict(list)
    for card in cards:
        for node in {card[1], card[3]}:
            by_terminal[node].append(card)

    def pull_devices(net, rail):
        kind = 'pfet' if rail == 'VDD' else 'nfet'
        return [c for c in by_terminal[net]
                if {c[1], c[3]} == {net, rail} and f'__{kind}_' in c[5]]

    def inverter(net):
        p = pull_devices(net, 'VDD')
        n = pull_devices(net, 'VSS')
        gates = {c[2] for c in p+n}
        if not p or len(p) != len(n) or len(gates) != 1:
            raise ValueError(f'Inverter gates differ for {net}')
        return gates.pop(), p+n

    def endpoints(cards):
        nodes = sorted({by_name[c[0]][2] for c in cards})
        if any(mapping[n] != cards[0][2] for n in nodes):
            raise ValueError('Gate endpoint mapping differs')
        if any(c[2] != cards[0][2] for c in cards):
            raise ValueError('Gate endpoints span multiple nets')
        return nodes

    def diffusion_endpoints(devices, net):
        nodes = sorted({by_name[c[0]][i] for c in devices for i in (1, 3)
                        if c[i] == net})
        if not nodes or any(mapping[n] != net for n in nodes):
            raise ValueError(f'Diffusion endpoint mapping differs for {net}')
        return nodes

    paths = []
    for row in range(depth):
        rn, inv = inverter(f'DEC{row}')
        nand = pull_devices(rn, 'VDD')
        if len(inv) != 2 or len(nand) not in (2, 4):
            raise ValueError('Unexpected final NAND/inverter topology')
        lane = f'row_decoder_0.DEC{row % 4}'
        low, = [c for c in nand if c[2] == lane]
        final_clock = [c for c in nand if c[2] == 'PCLK']
        if len(final_clock) != len(nand)-2:
            raise ValueError('Unexpected final clock qualification')
        high, = [c for c in nand if c[2] not in (lane, 'PCLK')]
        gn, ginv = inverter(high[2])
        gn_pull = pull_devices(gn, 'VDD')
        if len(gn_pull) != depth.bit_length() - 2:
            raise ValueError('Unexpected group NAND fan-in')
        clock, = [c for c in gn_pull if c[2] == 'PCLK']
        signals = {
            'clock_at_group_pfet': endpoints([clock]),
            'group_n_at_inverter': endpoints(ginv),
            'group_at_final_pfet': endpoints([high]),
            'lane_at_final_pfet': endpoints([low]),
            'row_n_at_inverter': endpoints(inv),
        }
        if final_clock:
            lane_n, lane_inv = inverter(lane)
            if len(ginv) != 8 or len(lane_inv) != 8:
                raise ValueError('Unexpected reinforced group/lane inverter count')
            if lane_n != f'row_decoder_0.N{row % 4}':
                raise ValueError('Unexpected dynamic lane node')
            pull_down = [c for c in by_terminal[lane_n]
                         if '__nfet_' in c[5]]
            if len(pull_down) != 1:
                raise ValueError('Unexpected dynamic lane pull-down topology')
            signals.update(clock_at_final_pfet=endpoints(final_clock),
                           lane_n_at_inverter=endpoints(lane_inv),
                           lane_pull_down_drain=diffusion_endpoints(pull_down, lane_n),
                           lane_at_driver=diffusion_endpoints(lane_inv, lane),
                           group_at_driver=diffusion_endpoints(ginv, high[2]))
        elif len(ginv) != 2:
            raise ValueError('Unexpected legacy group inverter count')
        paths.append(dict(row=row, group_net=high[2], signals=signals))
    if len({p['group_net'] for p in paths}) != depth//4 or any(
            len({p['group_net'] for p in paths[i:i+4]}) != 1 for i in range(0, depth, 4)):
        raise ValueError('Physical group topology differs')
    return paths


def probe_vectors(nodes, rc, deck):
    signature, = [card.split()[2:] for card in logical_cards(rc)
                  if card.lower().startswith('.subckt ')]
    instance, = re.findall(r'(?mi)^XDUT\s+(.+)$', deck)
    external = instance.split()[:-1]
    if len(signature) != len(external):
        raise ValueError('Decoder fixture pin binding differs')
    binding = dict(zip(signature, external))
    return {node: f'v({binding[node]})' if node in binding else f'v(xdut.{node})'
            for node in nodes}


def instrument_deck(deck, vectors):
    deck = re.sub(r'(?m)^\.save .*$', lambda m: ' '.join(dict.fromkeys(
        m[0].split() + vectors)), deck)
    return deck.replace('\nquit\n', '\nwrdata internal.dat '+' '.join(vectors)+'\nquit\n')


def prepare(pex, parent, output):
    original = inspect(parent)
    manifest = json.loads((parent/'manifest.json').read_text())
    proof = json.loads((pex/'manifest.json').read_text())
    if (proof['status'] != 'PASS_DECODER_RC_STRUCTURE' or
            sha256(pex/'manifest.json') != manifest['pex_manifest_sha256'] or
            proof['gds_sha256'] != manifest['gds_sha256']):
        raise ValueError('Parent does not match audited PEX')
    for name, digest in proof['artifacts'].items():
        if sha256(pex/name) != digest:
            raise ValueError(f'PEX input changed: {name}')
    rc = parent/'extracted.spice'
    rc_name = 'rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice'
    if sha256(rc) != proof['artifacts'][rc_name]:
        raise ValueError('Parent RC netlist differs')
    cap_name = 'c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice'
    paths = gate_paths(rc.read_text(), (pex/cap_name).read_text(), proof['rows'], proof['raw_extraction']['mos'])
    nodes = sorted({n for p in paths for nodes in p['signals'].values() for n in nodes})
    deck = (parent/'bench.spice').read_text()
    node_vectors = probe_vectors(nodes, rc.read_text(), deck)
    vectors = list(dict.fromkeys(node_vectors.values()))
    deck = instrument_deck(deck, vectors)
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(rc, output/'extracted.spice')
    (output/'bench.spice').write_text(deck)
    (output/'probes.json').write_text(json.dumps(dict(paths=paths,vectors=vectors,
                                                   node_vectors=node_vectors),indent=2)+'\n')
    manifest.update(inputs={n:sha256(output/n) for n in ('extracted.spice','bench.spice','probes.json')},
                    diagnostic_only=True, parent_manifest_sha256=sha256(parent/'manifest.json'),
                    parent_audit_sha256=original['audit_sha256'], original_status=original['original_status'],
                    runner_sha256=sha256(Path(__file__)))
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'{output}: {len(paths)} row paths, {len(vectors)} internal gate endpoints')


def read_wave(path, vectors, depth):
    with path.open() as stream:
        header = stream.readline().split()
        if [v.lower() for v in header] != ['time', *[v.lower() for v in vectors]]:
            raise ValueError(f'Waveform columns differ: {path.name}')
        rows = np.loadtxt(stream, ndmin=2)
    if (rows.shape[1] != len(vectors)+1 or len(rows) < depth*10
            or not np.isfinite(rows).all() or np.any(np.diff(rows[:, 0]) <= 0)
            or rows[0, 0] < 0 or rows[0, 0] > 25e-12
            or rows[-1, 0] < (8*depth+1-.025)*1e-9):
        raise ValueError(f'Invalid or incomplete waveform: {path.name}')
    return rows


def window_crossing(rows, column, start, stop, upward):
    times = rows[:, 0]
    first = max(0, np.searchsorted(times, start*1e-9, side='left')-1)
    last = min(len(rows), np.searchsorted(times, stop*1e-9, side='right')+1)
    return crossing(rows[first:last], column, start, stop, upward)


def verify_parent(parent, info, folder):
    if (sha256(parent/'manifest.json') != info['parent_manifest_sha256']
            or sha256(parent/'audit.json') != info['parent_audit_sha256']):
        raise ValueError('Parent receipt changed')
    original = json.loads((parent/'manifest.json').read_text())
    original_audit = json.loads((parent/'audit.json').read_text())
    if (original_audit['status'] != info['original_status']
            or any(original[k] != info[k] for k in
                   ('depth', 'corner', 'pex_manifest_sha256', 'gds_sha256', 'model_config', 'command'))
            or any(sha256(parent/n) != d for n,d in original['inputs'].items())
            or sha256(parent/'extracted.spice') != sha256(folder/'extracted.spice')):
        raise ValueError('Parent experiment differs')
    for name, key in (
            ('waveform.dat', 'waveform_sha256' if info['original_status'] == 'PASS_EXPLORATORY' else 'waveform.dat_sha256'),
            ('ngspice.log', 'log_sha256' if info['original_status'] == 'PASS_EXPLORATORY' else 'ngspice.log_sha256')):
        if sha256(parent/name) != original_audit[key]:
            raise ValueError(f'Parent output changed: {name}')
    probes = json.loads((folder/'probes.json').read_text())
    vectors = probes['vectors']
    original_deck = (parent/'bench.spice').read_text()
    if 'node_vectors' in probes:
        nodes = sorted({n for p in probes['paths'] for ns in p['signals'].values() for n in ns})
        expected_vectors = probe_vectors(nodes, (folder/'extracted.spice').read_text(), original_deck)
        if probes['node_vectors'] != expected_vectors or vectors != list(dict.fromkeys(expected_vectors.values())):
            raise ValueError('Diagnostic vector binding differs')
        expected = instrument_deck(original_deck, vectors)
    else:
        expected = re.sub(r'(?m)^\.save .*$', lambda m: m[0]+' '+' '.join(vectors), original_deck)
        expected = expected.replace('\nquit\n', '\nwrdata internal.dat '+' '.join(vectors)+'\nquit\n')
    if (folder/'bench.spice').read_text() != expected:
        raise ValueError('Diagnostic deck differs beyond additional probes')


def analyze(folder, info):
    depth = info['depth']
    log = (folder/'ngspice.log').read_text(errors='replace')
    if ('ngspice-44.2 done' not in log or 'No. of Data Rows' not in log
            or re.search(r'^\s*(Error:|Fatal:|.*analysis aborted)', log, re.I | re.M)):
        raise ValueError('Invalid or incomplete simulator log')
    probes = json.loads((folder/'probes.json').read_text())
    rows = read_wave(folder/'internal.dat', probes['vectors'], depth)
    output = read_wave(folder/'waveform.dat', ['v(PCLK)', *[f'v(DEC{i})' for i in range(depth)]], depth)
    if not np.array_equal(rows[:, 0], output[:, 0]):
        raise ValueError('Internal and output time samples differ')
    counts = re.findall(r'No\. of Data Rows\s*:\s*(\d+)', log)
    if len(counts) != 1 or int(counts[0]) != len(rows):
        raise ValueError('Simulator row count differs')
    try:
        repeat_audit = audit(folder)
    except ValueError as exc:
        repeat_audit = dict(status='FAIL', error=str(exc))
    cols = {v:i for i,v in enumerate(probes['vectors'],1)}
    paths = []
    for path in probes['paths']:
        row = path['row']
        record = dict(row=row, signals={})
        plateau = rows[(rows[:,0] >= (8*row+5.5)*1e-9) &
                       (rows[:,0] <= (8*row+7.8)*1e-9)]
        if len(plateau) < 10:
            raise ValueError(f'Insufficient internal plateau samples for row {row}')
        for role, nodes in path['signals'].items():
            up = role in ('clock_at_group_pfet','group_at_final_pfet','lane_at_final_pfet',
                          'clock_at_final_pfet','lane_at_driver','group_at_driver')
            values = []
            for node in nodes:
                column = cols[probes.get('node_vectors', {}).get(node, f'v(xdut.{node})')]
                edges = {}
                for edge,start,stop,direction in [
                    ('evaluation',8*row+4,8*row+7.8,up),
                    ('release',8*row+7.95,8*row+9,not up),
                ]:
                    try:
                        edges[edge+'_crossing_ns'] = window_crossing(rows,column,start,stop,direction)
                    except ValueError:
                        edges[edge+'_crossing_ns'] = None
                values.append(dict(node=node, **edges,
                                   evaluation_min_v=float(plateau[:,column].min()),
                                   evaluation_max_v=float(plateau[:,column].max())))
            record['signals'][role] = values
        paths.append(record)
    return dict(repeat_audit=repeat_audit, paths=paths, samples=len(rows))


def run(folder, timeout, parent):
    info = json.loads((folder/'manifest.json').read_text())
    if not info.get('diagnostic_only') or any(
            sha256(folder/n)!=d for n,d in info['inputs'].items()):
        raise ValueError('Diagnostic inputs changed')
    verify_parent(parent, info, folder)
    for name, digest in info['model_config']['sha256'].items():
        if sha256(Path(name)) != digest:
            raise ValueError(f'PDK model changed: {name}')
    if any((folder/n).exists() for n in ('ngspice.log','waveform.dat','internal.dat','diagnostic.json')):
        raise FileExistsError('Attempt already exists')
    with (folder/'ngspice.log').open('xb') as log:
        try:
            code = subprocess.run(info['command'], cwd=folder, stdout=log,
                                  stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            code = 124
    report = dict(status='INCOMPLETE_DIAGNOSTIC', qualification='NOT_CHARACTERIZED',
                  original_status=info['original_status'], returncode=code,
                  manifest_sha256=sha256(folder/'manifest.json'),
                  executed_runner_sha256=sha256(Path(__file__)),
                  audit_runner_sha256=sha256(Path(__file__).with_name('phase6_decoder_check.py')))
    if code == 0:
        try:
            verify_parent(parent, info, folder)
            if any(sha256(folder/n) != d for n,d in info['inputs'].items()):
                raise ValueError('Diagnostic inputs changed during execution')
            report.update(analyze(folder, info))
            report['status'] = 'DIAGNOSTIC_ONLY'
        except (ValueError, OSError) as exc:
            report.update(status='INVALID_DIAGNOSTIC', error=str(exc))
    report['artifacts'] = {n:sha256(folder/n) for n in ('ngspice.log','waveform.dat','internal.dat') if (folder/n).is_file()}
    (folder/'diagnostic.json').write_text(json.dumps(report,indent=2)+'\n')
    print(folder, report['status'], code, flush=True)
    return report['status'] != 'DIAGNOSTIC_ONLY'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action',required=True)
    p = actions.add_parser('prepare')
    p.add_argument('pex',type=Path)
    p.add_argument('parent',type=Path)
    p.add_argument('output',type=Path)
    p = actions.add_parser('run')
    p.add_argument('folder',type=Path)
    p.add_argument('--timeout',type=int,default=1800)
    p.add_argument('--parent',type=Path,required=True)
    args = parser.parse_args()
    if args.action == 'prepare':
        if not args.output.resolve().is_relative_to(ROOT/'build'):
            parser.error('Fresh output under build required')
        prepare(args.pex.resolve(),args.parent.resolve(),args.output.resolve())
    else:
        with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            raise SystemExit(run(args.folder.resolve(),args.timeout,args.parent.resolve()))

#!/usr/bin/env python3
"""Instrument an existing failed public distributed-RC fixture without changing stimuli."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import shutil

import numpy as np

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase3_rc_probe import reference_node_map
from phase6_public_fixture import run, validate
from phase6_public_rc_fixture import bind


def load(path):
    return json.loads(path.read_text())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def resolve_probes(rc, cap, ext, depth, row, mos, node_map, capture=False, control_eco8=False):
    mapping = reference_node_map(rc, cap, expected_mos=mos)
    cards = [c.split() for c in logical_cards(cap) if c.startswith('X')]
    physical = {c.split()[0]: c.split() for c in logical_cards(rc) if c.startswith('X')}
    by_net = defaultdict(list)
    for card in cards:
        for index in range(1, 5):
            by_net[card[index]].append((card, index))
    aliases = defaultdict(set)
    for left, right in re.findall(r'(?m)^equiv "([^\"]+)" "([^\"]+)"', ext):
        aliases[left].add(right)
        aliases[right].add(left)

    def connected(alias):
        reached, pending = {alias}, [alias]
        while pending:
            for node in aliases[pending.pop()] - reached:
                reached.add(node)
                pending.append(node)
        return reached

    def resolve(alias):
        matches = connected(alias) & by_net.keys()
        check(len(matches) == 1, f'Alias is not a unique MOS net: {alias}')
        return next(iter(matches))

    def mapped_instance(alias, pin, required):
        candidates = {name.rsplit('.', 1)[0] for name in connected(alias)
                      if re.fullmatch(r'Xmapped\d+\.'+pin, name)}
        candidates = {name for name in candidates
                      if all(connected(name+'.'+p) & by_net.keys() for p in required)}
        check(len(candidates) == 1, f'Ambiguous mapped {pin} instance: {alias}')
        return next(iter(candidates))

    def group(net, endpoints=None):
        nodes = sorted({physical[card[0]][index] for card, index in
                        (by_net[net] if endpoints is None else endpoints)})
        check(nodes and all(mapping[n] == net for n in nodes), f'Endpoint mapping differs: {net}')
        return dict(c_only_net=net, rc_nodes=nodes,
                    vectors=[f'v({node_map[n]})' if node_map[n] in public else
                             f'v(xdut.{node_map[n]})' for n in nodes])

    _, _, public = bind(rc, depth)
    if control_eco8:
        check(depth == 8 and not capture, 'Control aliases require the 8-row capture ECO')
        control_aliases = {
            'CLK': 'CLK', 'OEb': 'OEb', 'WEb': 'WEb', 'CSb': 'CSb',
            'READ_SELECT': 'Xmapped12725.D', 'WRITE_SELECT': 'Xmapped12724.D',
            'CLOCK_DELAY_1': 'Xmapped12736.X', 'CAPTURE_CLK': 'Xmapped12737.X',
            'READ_Q': 'Xmapped12725.Q', 'WRITE_Q': 'Xmapped12724.Q',
            'ACCESS_ENABLE': 'Xmapped12739.X', 'EVAL_ENABLE': 'Xmapped12749.C',
            'PCLK': 'decoder_8_inst.PCLK', 'SENSE_DELAY': 'Xsense_delay1.X',
            'SCLK': 'Xmapped12837.X',
        }
        for left, right in [('Xmapped12675.Y', 'Xmapped12725.D'),
                            ('Xmapped12685.Y', 'Xmapped12724.D'),
                            ('Xmapped12737.X', 'Xmapped12725.CLK'),
                            ('Xmapped12737.X', 'Xmapped12724.CLK'),
                            ('Xmapped12725.Q', 'Xmapped12837.A'),
                            ('Xmapped12749.X', 'decoder_8_inst.PCLK')]:
            check(resolve(left) == resolve(right), f'ECO connection differs: {left}, {right}')
        groups = {name: group(resolve(alias)) for name, alias in control_aliases.items()}
        check(len({g['c_only_net'] for g in groups.values()}) == len(groups),
              'Unexpected shared ECO control nets')
        return [dict(bit=-1, groups=groups)]
    prefix = f'fabric_{depth}x8_external_rows_inst.'
    wordlines = [resolve(prefix+f'wl_driver_{r}.WL') for r in range(depth)]
    selected = wordlines[row]
    access = [c for c in cards if c[2] == selected]
    check(len(access) == 16, 'Selected wordline does not drive sixteen access devices')
    bits = []
    for bit in range(8):
        wd = prefix+f'write_driver_{bit}'
        pc = prefix+f'precharge_{bit}'
        bl, blb = (resolve(wd+'.'+pin) for pin in ('BL','BLB'))
        sense = []
        for alias in connected(wd+'.BL'):
            if re.fullmatch(re.escape(prefix)+r'(sense_amp|strongarm_tt_v0)_\d+\.BL', alias):
                instance = alias.rsplit('.',1)[0]
                if resolve(instance+'.BLB') == blb:
                    sense.append(instance)
        check(len(sense) == 1, f'Bit {bit}: sense amplifier binding ambiguous')
        sense, = sense
        groups = {}
        states = []
        for name, net in [('BL',bl),('BLB',blb)]:
            matches = [c for c in access if net in (c[1],c[3])]
            check(len(matches) == 1, f'Bit {bit}: access device ambiguous')
            card, = matches
            check(card[4] == 'VSS' and '__nfet_' in card[5], 'Unexpected access device')
            state = card[3] if card[1] == net else card[1]
            states.append(state)
            groups[name+'_access'] = group(net, [(card, 1 if card[1] == net else 3)])
            groups[name+'_peripheral'] = group(net, [(c,i) for c,i in by_net[net]
                                                     if c[2] not in wordlines])
        q, qb = states
        check(q != qb, 'Aliased cell states')
        for name, node, gate in [('Q',q,qb),('QB',qb,q)]:
            for rail, model in [('VDD','__pfet_'),('VSS','__nfet_')]:
                matches = [c for c in cards if c[2] == gate and {c[1],c[3]} == {node,rail}
                           and c[4] == rail and model in c[5]]
                check(len(matches) == 1, f'Bit {bit}: cross-coupled cell topology differs')
            groups[name] = group(node)
        for name, alias in [('SCLK',sense+'.SCLK'),('PRECH',pc+'.PRECH'),('WE',wd+'.WE'),
                            ('WRITE_DATA',wd+'.DATA'),('WRITE_DATA_B',wd+'.DATA_B')]:
            groups[name] = group(resolve(alias))
        sense_pins = ('SA','SAB') if 'strongarm_tt_v0' in sense else ('SA_OUT',)
        for pin in sense_pins:
            groups[pin] = group(resolve(sense+'.'+pin))
        if capture:
            input_ff = mapped_instance(wd+'.DATA', 'Q', ('D','CLK','Q'))
            input_mux = mapped_instance(input_ff+'.D', 'X', ('A0','A1','S','X'))
            output_mux = mapped_instance(prefix+f'DOUT{bit}', 'A1', ('A0','A1','S','X'))
            output_ff = mapped_instance(output_mux+'.X', 'D', ('D','CLK','Q'))
            output_buffer = mapped_instance(f'DATA[{bit}]', 'Z', ('A','TE_B','Z'))
            check(resolve(input_mux+'.A1') == resolve(f'DATA[{bit}]') and
                  resolve(input_mux+'.A0') == resolve(input_ff+'.Q') and
                  resolve(output_mux+'.A0') == resolve(output_ff+'.Q') and
                  resolve(output_buffer+'.A') == resolve(output_ff+'.Q'),
                  f'Bit {bit}: capture feedback or port binding differs')
            for name, alias in [('INPUT_PORT',input_mux+'.A1'),
                                ('WRITE_CAPTURE_D',input_ff+'.D'),
                                ('WRITE_CAPTURE_CLK',input_ff+'.CLK'),
                                ('WRITE_CAPTURE_SELECT',input_mux+'.S'),
                                ('SENSE_OUTPUT',output_mux+'.A1'),
                                ('READ_CAPTURE_D',output_ff+'.D'),
                                ('READ_CAPTURE_CLK',output_ff+'.CLK'),
                                ('READ_CAPTURE_Q',output_ff+'.Q'),
                                ('READ_CAPTURE_SELECT',output_mux+'.S'),
                                ('OUTPUT_ENABLE_B',output_buffer+'.TE_B')]:
                groups[name] = group(resolve(alias))
        bits.append(dict(bit=bit, sense_instance=sense, groups=groups))
    check(len({b['groups'][n]['c_only_net'] for b in bits for n in ('Q','QB')}) == 16,
          'Selected cell states are not unique')
    return bits


def prepare(pex, parent, output, capture=False, control_eco8=False):
    info, plan = validate(parent)
    proof = load(pex/'manifest.json')
    receipt, original = load(parent/'receipt.json'), load(parent/'audit.json')
    check(info['coverage'] == plan['coverage'] == 'DIAGNOSTIC' and
          original['status'] == 'FAIL_PUBLIC_RC' and receipt['returncode'] == 0 and
          original['receipt_sha256'] == sha256(parent/'receipt.json') and
          receipt['manifest_sha256'] == sha256(parent/'manifest.json') and
          receipt['log_sha256'] == sha256(parent/'ngspice.log') and
          receipt['waveform_sha256'] == sha256(parent/'waveform.dat'), 'Need audited failed original fixture')
    for name, digest in receipt['checkpoint_sha256'].items():
        check(sha256(parent/name) == digest, 'Parent checkpoint changed')
    check(proof['status'] == 'PASS_PUBLIC_RC_STRUCTURE' and proof['capacitance_mismatches'] == 0 and
          info['physical_identity']['pex_receipt_sha256'] == sha256(pex/'manifest.json') and
          info['physical_identity']['gds_sha256'] == proof['gds_sha256'], 'PEX differs from parent fixture')
    for name, digest in proof['artifacts'].items():
        check(sha256(pex/name) == digest, f'PEX input changed: {name}')
    rc_path = pex/('rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice')
    cap_path = pex/('c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice')
    check(info['physical_identity']['rc_sha256'] == sha256(rc_path) and
          info['physical_identity']['c_only_sha256'] == sha256(cap_path), 'Parent extraction changed')
    rc, cap = rc_path.read_text(), cap_path.read_text()
    depth = proof['rows']
    row, = {cycle['address'] for cycle in plan['cycles'] if cycle['operation'] in ('read','write')}
    core, node_map, _ = bind(rc, depth)
    check(core == (parent/'core.spice').read_text() and
          node_map == load(parent/'probe_map.json')['nodes'], 'Parent node binding differs')
    bits = resolve_probes(rc, cap, (pex/'phase3_rc_flat.ext').read_text(), depth, row,
                          proof['raw_extraction']['mos'], node_map, capture=capture,
                          control_eco8=control_eco8)
    vectors = sorted({v for b in bits for g in b['groups'].values() for v in g['vectors']})
    deck = (parent/'bench.spice').read_text()
    deck = re.sub(r'(?m)^\.save .*$', lambda m: ' '.join(dict.fromkeys(m[0].split()+vectors)), deck)
    for filename in [x['file'] for x in plan.get('checkpoints', [])] + ['waveform.dat']:
        target = 'internal.dat' if filename == 'waveform.dat' else 'internal_'+filename
        deck, count = re.subn(r'(?m)^wrdata '+re.escape(filename)+r' .*$',
                              lambda m: m[0]+'\nwrdata '+target+' '+' '.join(vectors), deck)
        check(count == 1, f'Missing original waveform command {filename}')
    output.mkdir(parents=True, exist_ok=False)
    for name in info['inputs']:
        if name != 'bench.spice':
            shutil.copyfile(parent/name, output/name)
    (output/'bench.spice').write_text(deck)
    probes = dict(status='DIAGNOSTIC_ONLY', row=row, bits=bits, vectors=vectors,
                  control_eco8=control_eco8,
                  parent_manifest_sha256=sha256(parent/'manifest.json'),
                  parent_audit_sha256=sha256(parent/'audit.json'),
                  parent_receipt_sha256=sha256(parent/'receipt.json'))
    (output/'internal_probes.json').write_text(json.dumps(probes,indent=2)+'\n')
    info.update(inputs={name:sha256(output/name) for name in [*info['inputs'],'internal_probes.json']},
                internal_diagnostic=True, internal_generator_sha256=sha256(Path(__file__)))
    (output/'manifest.json').write_text(json.dumps(info,indent=2)+'\n')
    print(f'{output}: row {row}, {len(vectors)} additional internal vectors',flush=True)


def read_wave(path, vectors):
    with path.open() as stream:
        check([v.lower() for v in stream.readline().split()] == ['time', *[v.lower() for v in vectors]],
              f'Unexpected header: {path.name}')
        wave = np.loadtxt(stream, ndmin=2)
    check(wave.shape[1] == len(vectors)+1 and len(wave) > 1 and np.isfinite(wave).all() and
          np.all(np.diff(wave[:,0]) > 0), f'Invalid waveform: {path.name}')
    return wave


def audit_internal(folder):
    info, plan = validate(folder)
    probes = load(folder/'internal_probes.json')
    receipt, result = load(folder/'receipt.json'), load(folder/'audit.json')
    check(info.get('internal_diagnostic') and receipt['returncode'] == 0 and
          receipt['manifest_sha256'] == sha256(folder/'manifest.json') and
          result['receipt_sha256'] == sha256(folder/'receipt.json'), 'Incomplete fixture receipt')
    vectors = probes['vectors']
    hashes = {}
    for name in [x['file'] for x in plan.get('checkpoints', [])]+['waveform.dat']:
        internal = 'internal.dat' if name == 'waveform.dat' else 'internal_'+name
        expected = receipt['waveform_sha256'] if name == 'waveform.dat' else receipt['checkpoint_sha256'][name]
        check(sha256(folder/name) == expected, f'Public waveform hash differs: {name}')
        public = read_wave(folder/name, plan['vectors'])
        wave = read_wave(folder/internal, vectors)
        check(np.array_equal(public[:,0],wave[:,0]), f'Waveform time base differs: {internal}')
        hashes[internal] = sha256(folder/internal)
    check(wave[-1,0] >= (plan['stop_ns']-.025)*1e-9, 'Internal waveform stopped early')
    columns = {v:i for i,v in enumerate(vectors,1)}
    times = sorted({cycle['rise_ns']+delta for cycle in plan['cycles'] for delta in (0,5,10,12,15)})
    samples = []
    for ns in times:
        values = {v:float(np.interp(ns*1e-9,wave[:,0],wave[:,i])) for v,i in columns.items()}
        samples.append(dict(time_ns=ns,bits=[dict(bit=b['bit'],groups={name:dict(
            min_v=min(values[v] for v in g['vectors']),max_v=max(values[v] for v in g['vectors']))
            for name,g in b['groups'].items()}) for b in probes['bits']]))
    report = dict(status='DIAGNOSTIC_ONLY',qualification='NOT_CHARACTERIZED',
                  public_status=result['status'],public_audit_sha256=sha256(folder/'audit.json'),
                  manifest_sha256=sha256(folder/'manifest.json'),artifacts=hashes,samples=samples)
    if probes.get('control_eco8'):
        windows = []
        for cycle in plan['cycles']:
            rise = cycle['rise_ns']
            for start, end in ((rise-3, rise), (rise, rise+1), (rise+1, rise+9),
                               (rise+9, rise+12), (rise+12, rise+15)):
                native = wave[(wave[:,0] >= start*1e-9) & (wave[:,0] <= end*1e-9)]
                check(len(native) > 0, f'Empty native window {start}–{end} ns')
                groups = {}
                for name, group in probes['bits'][0]['groups'].items():
                    values = native[:, [columns[v] for v in group['vectors']]]
                    groups[name] = dict(min_v=float(values.min()), max_v=float(values.max()),
                                        max_of_min_v=float(values.min(axis=1).max()),
                                        min_of_max_v=float(values.max(axis=1).min()))
                windows.append(dict(operation=cycle['operation'], start_ns=start, end_ns=end,
                                    native_samples=len(native), groups=groups))
        report['native_control_windows'] = windows
    with (folder/'internal_audit.json').open('x') as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print(f'{folder}: {report["status"]}, public {result["status"]}, {len(wave)} samples',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    p = actions.add_parser('prepare')
    p.add_argument('pex',type=Path)
    p.add_argument('parent',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--capture', action='store_true')
    p.add_argument('--control-eco8', action='store_true')
    p = actions.add_parser('run')
    p.add_argument('folder',type=Path)
    p.add_argument('--timeout',type=int,default=14400)
    args = parser.parse_args()
    if args.action == 'prepare':
        check(args.output.resolve().is_relative_to(ROOT/'build'), 'Fresh build output required')
        prepare(args.pex.resolve(),args.parent.resolve(),args.output.resolve(),capture=args.capture,
                control_eco8=args.control_eco8)
    else:
        folder = args.folder.resolve()
        try:
            run(folder,args.timeout,wait_for_lock=True)
        except RuntimeError:
            if not (folder/'audit.json').is_file():
                raise
        audit_internal(folder)

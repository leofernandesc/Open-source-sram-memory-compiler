#!/usr/bin/env python3
"""Diagnostic parallel-drive sensitivity on an immutable extracted decoder network."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import subprocess

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase6_decoder_check import audit
from phase6_decoder_internal_probe import gate_paths
from phase6_decoder_timing_diagnostics import inspect
from run_phase3_snm import model_config


def write_json(path, record):
    with path.open('x') as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write('\n')


def prepare(pex, parent, output, factor, mode):
    prior = inspect(parent)
    proof = json.loads((pex/'manifest.json').read_text())
    info = json.loads((parent/'manifest.json').read_text())
    if (proof['status'] != 'PASS_DECODER_RC_STRUCTURE' or
            prior['pex_manifest_sha256'] != sha256(pex/'manifest.json') or
            any(sha256(pex/name) != digest for name,digest in proof['artifacts'].items())):
        raise ValueError('Unverified parent extraction')
    rc_path = pex/('rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice')
    cap_path = pex/('c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice')
    if sha256(rc_path) != sha256(parent/'extracted.spice'):
        raise ValueError('Parent fixture extraction differs')
    rc, cap = rc_path.read_text(), cap_path.read_text()
    depth = proof['rows']
    paths = gate_paths(rc,cap,depth,proof['raw_extraction']['mos'])
    nets = []
    if mode in ('lane','both'):
        nets.extend(f'row_decoder_0.DEC{i}' for i in range(4))
    if mode in ('group','both'):
        nets.extend(sorted({p['group_net'] for p in paths}))
    if mode == 'output-pullup':
        nets.extend(f'DEC{i}' for i in range(depth))
    c_cards = [c.split() for c in logical_cards(cap) if c.startswith('X')]
    rc_cards = {c.split()[0]:c for c in logical_cards(rc) if c.startswith('X')}
    devices = {}
    for net in nets:
        pair = []
        for rail,kind in [('VDD','pfet'),('VSS','nfet')]:
            card, = [c for c in c_cards if {c[1],c[3]}=={net,rail}
                     and c[4]==rail and f'__{kind}_' in c[5]]
            pair.append(card)
        if pair[0][2] != pair[1][2]:
            raise ValueError(f'Driver is not an inverter: {net}')
        devices[net] = [pair[0][0]] if mode == 'output-pullup' else [c[0] for c in pair]
    names = [n for group in devices.values() for n in group]
    if len(set(names)) != len(names):
        raise ValueError('Driver device alias')
    copies = []
    for name in names:
        for i in range(1,factor):
            clone = f'Xdrive_{name}_{i}'
            if clone in rc_cards:
                raise ValueError('Cloned device name conflict')
            copies.append(clone+' '+rc_cards[name].split(maxsplit=1)[1])
    patched, count = re.subn(r'(?m)^\.ends\b',lambda m:'\n'.join(copies)+'\n'+m[0],rc)
    if count != 1 or sum(c.startswith('X') for c in logical_cards(patched)) != len(rc_cards)+len(copies):
        raise ValueError('Unexpected netlist modification')
    output.mkdir(parents=True,exist_ok=False)
    (output/'extracted.spice').write_text(patched)
    shutil.copyfile(parent/'bench.spice',output/'bench.spice')
    info.update(status='EXPERIMENTAL_PREPARED',physical_layout=False,
                qualification='NOT_CHARACTERIZED',diagnostic_only=True,
                diagnostic_scope='Parallel MOS copies at original extracted terminals; passive RC fixed',
                drive_factor=factor,drive_mode=mode,drive_devices=devices,
                cloned_mos=len(copies),parent_audit_sha256=prior['audit_sha256'],
                parent_manifest_sha256=sha256(parent/'manifest.json'),
                original_rc_sha256=sha256(rc_path),runner_sha256=sha256(Path(__file__)),
                inputs={n:sha256(output/n) for n in ('extracted.spice','bench.spice')})
    write_json(output/'manifest.json',info)
    print(f'{output}: {len(nets)} drive inverters, {len(copies)} parallel MOS copies',flush=True)


def run(folder,timeout):
    info = json.loads((folder/'manifest.json').read_text())
    if not info.get('diagnostic_only') or info['physical_layout'] or info['runner_sha256'] != sha256(Path(__file__)) or any(
            sha256(folder/name)!=digest for name,digest in info['inputs'].items()):
        raise ValueError('Invalid diagnostic identity')
    if any((folder/n).exists() for n in ('ngspice.log','waveform.dat','receipt.json','audit.json')):
        raise ValueError('Diagnostic already attempted')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if any((folder/n).exists() for n in ('ngspice.log','waveform.dat','receipt.json','audit.json')):
            raise ValueError('Diagnostic already attempted')
        models = model_config({'cases':[{'corner':info['corner'].lower()}]})
        if models != info['model_config']:
            raise ValueError('Model closure differs from parent')
        with (folder/'ngspice.log').open('xb') as log:
            try:
                result = subprocess.run(['ngspice','-n','-b','bench.spice'],cwd=folder,
                                        stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
                code, error = result.returncode, None
            except subprocess.TimeoutExpired:
                code,error = None,'TimeoutExpired'
        receipt=dict(returncode=code,error=error,manifest_sha256=sha256(folder/'manifest.json'),
                     verified_model_hashes=len(models['sha256']),
                     artifacts={n:sha256(folder/n) for n in ('ngspice.log','waveform.dat') if (folder/n).is_file()})
        write_json(folder/'receipt.json',receipt)
        try:
            if code != 0:
                raise ValueError(f'Simulator exit {code}: {error}')
            verdict = audit(folder)
        except (ValueError,OSError) as exc:
            verdict=dict(status='FAIL',error=str(exc),depth=info['depth'],corner=info['corner'])
        verdict.update(status='DIAGNOSTIC_ONLY', isolated_criteria=verdict['status'],
                       qualification='NOT_CHARACTERIZED',physical_layout=False,
                       receipt_sha256=sha256(folder/'receipt.json'))
        write_json(folder/'audit.json',verdict)
        print(json.dumps(verdict),flush=True)
        return code == 0 and verdict['isolated_criteria']=='PASS_EXPLORATORY'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    actions=parser.add_subparsers(dest='action',required=True)
    p=actions.add_parser('prepare')
    p.add_argument('pex',type=Path); p.add_argument('parent',type=Path); p.add_argument('output',type=Path)
    p.add_argument('--factor',type=int,choices=(2,3,4),default=2)
    p.add_argument('--mode',choices=('lane','group','both','output-pullup'),default='both')
    p=actions.add_parser('run'); p.add_argument('folder',type=Path); p.add_argument('--timeout',type=int,default=1800)
    args=parser.parse_args()
    if args.action=='prepare':
        if not args.output.resolve().is_relative_to(ROOT/'build'):
            parser.error('Fresh build directory required')
        prepare(args.pex.resolve(),args.parent.resolve(),args.output.resolve(),args.factor,args.mode)
    else:
        raise SystemExit(0 if run(args.folder.resolve(),args.timeout) else 1)

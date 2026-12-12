#!/usr/bin/env python3
"""Replay sealed failed PVT cases with extra capture-path voltage observations."""
import argparse
import json
from pathlib import Path
import shutil

from phase3_p5_pvt_sweep import ROOT as PVT, validate as validate_pvt
from phase3_replay_integrated_idle import check_models, execute, sha

ROOT = Path('/work/build/phase3/p5_capture_input_diagnostic_20261208_v2')
MAP_SHA = '370d988ccfdca4755d2daf3dc6b18d337a237c1747b77724e6aa1389255d54f0'
CASES = {'mode': ('SS', '1.62v_+27c_50ps_10ff'),
         'din': ('TT', '1.62v_-40c_50ps_10ff'),
         'pass_control': ('SS', '1.8v_+125c_50ps_10ff')}


def voltage_vector(node):
    if node in {f'DATA{bit}' for bit in range(8)}:
        return f'v({node})'
    assert node.startswith('pnode') and node[5:].isdigit(), node
    return f'v(xdut.{node})'


def expected(case):
    corner, name = CASES[case]
    source = PVT / corner / name
    pre = validate_pvt(source, corner)
    receipt = json.loads((source/'simulation.json').read_text())
    assert receipt['status'] == 'COMPLETED' and receipt['returncode'] == 0
    assert receipt['preflight_sha256'] == sha(source/'preflight.json')
    assert receipt['preflight_outputs_verified'] and receipt['simulation_ns'] == 370
    assert receipt['waveform_sha256'] == sha(source/'waveform.dat')
    mapping = ROOT/'capture-map.json'
    assert sha(mapping) == MAP_SHA
    data = json.loads(mapping.read_text())
    assert data['pex_sha256'] == pre['physical_pex_sha256']
    assert data['binding_sha256'] == pre['outputs']['binding.spice']
    vectors = sorted({voltage_vector(node) for group in data['pin_groups'].values() for node in group['nodes'].values()})
    deck = (source/'bench.spice').read_text()
    lines = deck.splitlines(keepends=True)
    for prefix in ('.save ', 'wrdata waveform.dat '):
        indices = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        assert len(indices) == 1
        i = indices[0]
        existing = set(lines[i].lower().split())
        extra = [vector for vector in vectors if vector.lower() not in existing]
        lines[i] = lines[i].rstrip('\n') + ' ' + ' '.join(extra) + '\n'
    diagnostic = {'status':'DIAGNOSTIC_ONLY', 'case':case, 'source_preflight_sha256':sha(source/'preflight.json'),
                  'source_receipt_sha256':sha(source/'simulation.json'), 'mapping_sha256':MAP_SHA,
                  'runner_sha256':sha(Path(__file__)), 'observed_vectors':vectors,
                  'electrical_qualification':'NOT_CHARACTERIZED', 'signoff_achieved':False}
    return source, pre, ''.join(lines), diagnostic


def validate(folder, corner):
    case = folder.name
    assert CASES[case][0] == corner
    source, pre, deck, diagnostic = expected(case)
    assert (folder/'bench.spice').read_text() == deck
    pre['outputs']['bench.spice'] = sha(folder/'bench.spice')
    pre['capture_input_diagnostic'] = diagnostic
    assert json.loads((folder/'preflight.json').read_text()) == pre
    assert all(sha(folder/name) == digest for name, digest in pre['outputs'].items())
    return pre


def prepare(case):
    source, pre, deck, diagnostic = expected(case)
    folder = ROOT/case
    folder.mkdir(exist_ok=False)
    for name in pre['outputs']:
        if name != 'bench.spice':
            shutil.copyfile(source/name, folder/name)
    (folder/'bench.spice').write_text(deck)
    pre['outputs']['bench.spice'] = sha(folder/'bench.spice')
    pre['capture_input_diagnostic'] = diagnostic
    (folder/'preflight.json').write_text(json.dumps(pre, indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare','check','run'))
    parser.add_argument('case', choices=CASES)
    args = parser.parse_args()
    folder, corner = ROOT/args.case, CASES[args.case][0]
    if args.action == 'prepare':
        prepare(args.case)
    pre = validate(folder, corner)
    models = check_models(folder)
    print(f'{args.action.upper()} {args.case}: {sha(folder/"preflight.json")} models={models["sha256_matches"]} vectors={len(pre["capture_input_diagnostic"]["observed_vectors"])}', flush=True)
    if args.action == 'run':
        assert not any((folder/name).exists() for name in ('attempt.json','ngspice.log','waveform.dat','currents.dat','simulation.json'))
        receipt = execute(folder, corner, 14400, validator=validate)
        assert receipt['status'] == 'COMPLETED'


if __name__ == '__main__':
    main()

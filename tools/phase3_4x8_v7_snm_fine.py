#!/usr/bin/env python3
"""Convergence pilot with the same v7 SNM cells, models and seeds at 0.5 mV."""
import fcntl
import os
from pathlib import Path
import re
import subprocess
import sys
import time

import phase3_4x8_supervisor as s
import phase3_4x8_v7_snm_retry as previous
import phase3_4x8_v7_snm_endpoint_replay as replay
from run_phase3_snm import reported_seed
from phase3_snm_measure import read_vtc

OUT = s.BASE / 'v7_snm_fine_20261210'
STEP = .0005
# Exploratory convergence criterion, pending domain acceptance.
TOLERANCE = .001
REPLAY_SHA = '9bf0cc2bc659f579b09efe753da9bce9d87be24a99d7fe074e2a332ab28e3abd'
SCRIPT = Path(__file__).resolve()


def source():
    data = previous.validate()
    s.require(s.sha(previous.OUT/'manifest.json') == replay.MANIFEST and
              s.sha(previous.OUT/'receipt.json') == replay.RECEIPT and
              s.sha(replay.OUT/'receipt.json') == REPLAY_SHA, 'Sealed source identity')
    baseline = s.read(replay.OUT/'receipt.json')
    s.require(baseline['script_sha256'] == s.sha(Path(replay.__file__)) and
              baseline['case_count'] == 18 and set(baseline['results']) == set(data['cases']), 'Replay identity')
    return data, baseline


def prepare():
    data, baseline = source()
    OUT.mkdir(exist_ok=True)
    cases = {}
    for name, case in data['cases'].items():
        work = OUT/name
        work.mkdir(exist_ok=True)
        original = previous.OUT/name/'bench.spice'
        deck = original.read_text()
        s.require(deck.count('.dc VIN 0 1.8 0.001\n') == 1, 'Unexpected source sweep')
        deck = deck.replace('.dc VIN 0 1.8 0.001\n', '.dc VIN 0 1.8 0.0005\n')
        path = work/'bench.spice'
        if not path.exists():
            s.atomic(path, deck)
        s.require(path.read_text() == deck, 'Prepared deck drift')
        cases[name] = dict(case, source_deck_sha256=case['deck_sha256'], deck_sha256=s.sha(path), baseline_snm_v=baseline['results'][name]['snm_v'])
    manifest = dict(candidate=s.V7_PEX_SHA, owner='M1', source_manifest_sha256=replay.MANIFEST,
                    source_receipt_sha256=replay.RECEIPT, replay_receipt_sha256=REPLAY_SHA,
                    runner_sha256=s.sha(SCRIPT), image=previous.IMAGE, model_manifest_sha256=data['model_manifest_sha256'],
                    step_v=STEP, diagnostic_tolerance_v=TOLERANCE, cases=cases,
                    qualification='DIAGNOSTIC_ONLY', signoff_achieved=False)
    path = OUT/'manifest.json'
    if not path.exists():
        s.write(path, manifest)
    s.require(s.read(path) == manifest, 'Fine manifest drift')
    print(path, s.sha(path))


def validate():
    data, baseline = source()
    manifest = s.read(OUT/'manifest.json')
    s.require(manifest['runner_sha256'] == s.sha(SCRIPT) and manifest['candidate'] == s.V7_PEX_SHA and
              manifest['source_manifest_sha256'] == replay.MANIFEST and manifest['source_receipt_sha256'] == replay.RECEIPT and
              manifest['replay_receipt_sha256'] == REPLAY_SHA and manifest['model_manifest_sha256'] == data['model_manifest_sha256'] and
              manifest['owner'] == 'M1' and manifest['image'] == previous.IMAGE and manifest['step_v'] == STEP and
              manifest['diagnostic_tolerance_v'] == TOLERANCE and set(manifest['cases']) == set(data['cases']), 'Fine campaign identity')
    for name, case in manifest['cases'].items():
        old = data['cases'][name]
        original = (previous.OUT/name/'bench.spice').read_text()
        path = OUT/name/'bench.spice'
        s.require(all(case[k] == old[k] for k in ('corner','mode','seed')) and
                  case['source_deck_sha256'] == old['deck_sha256'] and
                  case['baseline_snm_v'] == baseline['results'][name]['snm_v'] and
                  s.sha(path) == case['deck_sha256'] and
                  path.read_text() == original.replace('.dc VIN 0 1.8 0.001\n', '.dc VIN 0 1.8 0.0005\n'), 'Fine deck identity '+name)
    return manifest


def audit(name, case):
    work = OUT/name
    result = s.read(work/'result.json')
    s.require(result['manifest_sha256'] == s.sha(OUT/'manifest.json') and
              all(result[k] == case[k] for k in case) and
              all(s.sha(work/n) == h for n,h in result['artifacts'].items()), 'Fine result identity '+name)
    if result['status'] in ('CONVERGED', 'REFINEMENT_REQUIRED'):
        s.require(result['returncode'] == 0 and result['seed_reported'] == case['seed'], 'Fine simulation identity')
        observed = replay.measure(*read_vtc(work/'vtc.dat',1.8,STEP).T)
        delta = abs(observed['snm_v']-case['baseline_snm_v'])
        s.require(observed == result['measurement'] and delta == result['delta_v'] and
                  result['status'] == ('CONVERGED' if delta <= TOLERANCE else 'REFINEMENT_REQUIRED'), 'Fine replay drift')
    return result


def run_case(name, case):
    work = OUT/name
    if (work/'result.json').exists():
        return audit(name,case)
    s.require(not any((work/n).exists() for n in ('attempt.json','ngspice.log','vtc.dat')), 'Interrupted fine SNM preserved: '+name)
    s.write(work/'attempt.json',dict(at=s.now(),manifest_sha256=s.sha(OUT/'manifest.json')))
    result = dict(case,manifest_sha256=s.sha(OUT/'manifest.json'),status='ERROR')
    start = time.monotonic()
    try:
        with (work/'ngspice.log').open('x') as log:
            proc = subprocess.run(['docker','run','--rm','--pull','never','--network','none','--init','--cpus','1','--memory','2g',
                                   '--mount',f'type=bind,source={OUT},target=/snm','--user',f'{os.getuid()}:{os.getgid()}',
                                   '-e','OMP_NUM_THREADS=1','-w',f'/snm/{name}','--entrypoint','timeout',previous.IMAGE,'240',
                                   '/opt/ngspice/ngspice-44.2/bin/ngspice','-n','-b','bench.spice'],stdout=log,stderr=subprocess.STDOUT,timeout=270)
        result['returncode'] = proc.returncode
        log = (work/'ngspice.log').read_text(errors='replace')
        result['seed_reported'] = reported_seed(log)
        if proc.returncode or result['seed_reported'] != case['seed'] or not re.search(r'^ngspice-\S+ done\s*$',log,re.M) or re.search(r'dc simulation aborted|analysis aborted|no convergence|timestep too small|^\s*(?:fatal|error):',log,re.I|re.M):
            raise ValueError('Incomplete DC sweep or seed mismatch')
        measurement = replay.measure(*read_vtc(work/'vtc.dat',1.8,STEP).T)
        delta = abs(measurement['snm_v']-case['baseline_snm_v'])
        result.update(measurement=measurement,delta_v=delta,status='CONVERGED' if delta <= TOLERANCE else 'REFINEMENT_REQUIRED')
    except (OSError,ValueError,RuntimeError,subprocess.TimeoutExpired) as exc:
        result['error'] = str(exc)
    result['elapsed_s'] = time.monotonic()-start
    result['artifacts'] = {p.name:s.sha(p) for p in work.iterdir() if p.is_file()}
    s.write(work/'result.json',result)
    return audit(name,case)


def status():
    if not (OUT/'manifest.json').exists():
        return {'status':'NOT_PREPARED'}
    data = s.read(OUT/'manifest.json')
    return dict(status='DIAGNOSTIC_ONLY',cases={name:s.read(OUT/name/'result.json')['status'] if (OUT/name/'result.json').exists()
                 else 'ATTEMPT' if (OUT/name/'attempt.json').exists() else 'PREPARED' for name in data['cases']},
                 receipt_sha256=s.sha(OUT/'receipt.json') if (OUT/'receipt.json').exists() else None)


def step():
    if not (OUT/'manifest.json').exists() or (OUT/'receipt.json').exists():
        return False
    data = validate()
    with (s.BASE/'.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        previous.check_models()
        pending = [name for name in data['cases'] if not (OUT/name/'result.json').exists()]
        if pending:
            corner = data['cases'][pending[0]]['corner'].split('_')[0]
            for name in pending:
                if data['cases'][name]['corner'].split('_')[0] == corner:
                    run_case(name,data['cases'][name])
            s.checkpoint(f'SNM v7 malha 0,5 mV {corner.upper()}: {status()}; convergência diagnóstica, aceite pendente.')
            return True
        results = {name:audit(name,case) for name,case in data['cases'].items()}
        counts = {label:sum(r['status']==label for r in results.values()) for label in ('CONVERGED','REFINEMENT_REQUIRED','ERROR')}
        s.write(OUT/'receipt.json',dict(status='DIAGNOSTIC_ONLY',counts=counts,manifest_sha256=s.sha(OUT/'manifest.json'),
                results={name:dict(status=r['status'],delta_v=r.get('delta_v'),result_sha256=s.sha(OUT/name/'result.json')) for name,r in results.items()},
                qualification='NOT_CHARACTERIZED',signoff_achieved=False))
        s.checkpoint(f'SNM v7 convergência 0,5 mV: {counts}; recibo {s.sha(OUT/"receipt.json")}; aceite de domínio e MC pendentes.')
        return True


if __name__ == '__main__':
    if sys.argv[1] == 'prepare':
        prepare()
    elif sys.argv[1] == 'validate':
        print('Validated',len(validate()['cases']),'decks')
    elif sys.argv[1] == 'status':
        print(status())
    else:
        raise SystemExit('Use prepare, validate or status; supervisor owns simulation.')

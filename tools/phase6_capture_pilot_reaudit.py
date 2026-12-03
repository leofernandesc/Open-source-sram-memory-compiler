#!/usr/bin/env python3
"""Independently replay a sealed split pilot without altering prior receipts."""
import argparse
import fcntl
import json
from pathlib import Path
import shutil

from phase6_capture_cells_pilot import (
    HD_SHA, ROOT, atomic_json, case_measurements, fixture, model_config, sha,
)

ORIGINAL_GENERATOR = '03138cef96d66eb53ebc072f12d6a87551a4b1d8623309a23e59e697fa35f867'


def reaudited(source, output):
    source, output = source.resolve(), output.resolve()
    if not output.is_relative_to(ROOT/'build') or output.exists():
        raise ValueError('Fresh output under build required')
    with (source/'.queue.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        manifest = source/'manifest.json'
        parent = json.loads(manifest.read_text())
        binary = Path(shutil.which('ngspice'))
        if (parent['generator_sha256'] != ORIGINAL_GENERATOR
                or parent['hd_spice_sha256'] != HD_SHA
                or parent['ngspice_sha256'] != sha(binary)
                or parent['models'] != model_config({'cases':[
                    {'corner': c.lower()} for c in parent['corners']]})):
            raise ValueError('Original campaign identity changed')
        result = dict(source=str(source), source_manifest_sha256=sha(manifest),
                      verifier_sha256=sha(Path(__file__)),
                      corrected_runner_sha256=sha(Path(__file__).with_name('phase6_capture_cells_pilot.py')),
                      qualification='NOT_CHARACTERIZED', signoff_achieved=False,
                      cases={})
        output.mkdir(parents=True)
        for key, record in parent['cases'].items():
            case = source/key
            pre = case/'preflight.json'
            audit = case/'audit.json'
            try:
                old = json.loads(audit.read_text())
                info = json.loads(pre.read_text())
                corner, selection, mode = (info[k] for k in ('corner','selection','load_mode'))
                deck, expected, _ = fixture(corner, selection, mode)
                if (key != f'{corner}_{selection}_{mode}'
                        or record['audit_sha256'] != sha(audit)
                        or record['exitcode'] != old['exitcode']
                        or old['preflight_sha256'] != sha(pre)
                        or old['load_mode'] != mode
                        or info['expected'] != expected
                        or info['command'] != [str(binary), '-n', '-b', 'bench.spice']
                        or info['bench_sha256'] != sha(case/'bench.spice')
                        or (case/'bench.spice').read_text() != deck
                        or set(old['hashes']) != {'bench.spice','ngspice.log'}
                        or any(sha(case/name) != digest for name,digest in old['hashes'].items())):
                    raise ValueError('Case provenance mismatch')
                replay = case_measurements(case, expected, old['exitcode'], old['error'])
                if any(old[k] != v for k,v in replay.items() if k != 'status'):
                    raise ValueError('Measurements differ from original audit')
                replay.update(original_status=old['status'], original_audit_sha256=sha(audit),
                              preflight_sha256=sha(pre), hashes=old['hashes'], load_mode=mode)
            except Exception as exc:
                replay = dict(status='REVIEW_REQUIRED', error=str(exc))
            path = output/(key+'.json')
            atomic_json(path,replay)
            result['cases'][key] = dict(status=replay['status'], audit_sha256=sha(path))
        real = [f'{c}_{s}_real' for c in parent['corners'] for s in parent['selections']]
        result['real_pass'] = sum(result['cases'].get(k,{}).get('status') ==
                                  'PASS_PILOT_MEASUREMENTS' for k in real)
        result['real_total'] = len(real)
        result['status'] = ('PASS_PILOT_MEASUREMENTS' if result['real_pass'] == len(real)
                            and all(v['status']=='PASS_PILOT_MEASUREMENTS' for v in result['cases'].values())
                            else 'PILOT_INCOMPLETE')
        atomic_json(output/'manifest.json',result)
        print(result['status'],result['real_pass'],result['real_total'], 'all cases',len(result['cases']))
        return int(result['status'] != 'PASS_PILOT_MEASUREMENTS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    raise SystemExit(reaudited(args.source,args.output))

#!/usr/bin/env python3
"""Resume missing nominal read-address arcs, with independent replay and bounded refinement."""
import argparse
import fcntl
import json
from pathlib import Path

from phase3_p5_addr_matrix import (CORNERS, ROOT, NGSPICE, audit_result, prepare,
                                   require, run, sha, validate)

ARCS = ((0, 'fall', 'setup'), (0, 'rise', 'hold'),
        (1, 'rise', 'setup'), (1, 'fall', 'setup'),
        (1, 'rise', 'hold'), (1, 'fall', 'hold'))
ANCHORS = (3000, -1000)


def save(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    tmp.replace(path)


def create_case(root, corner, arc, offset, suffix=''):
    pin, direction, mode = arc
    folder = root / corner / f'ADDR{pin}_{direction}_{mode}_{offset:+g}ps{suffix}'
    if not folder.exists():
        prepare(corner, mode, offset, pin, direction, folder)
    pre = validate(folder)
    require((pre['corner'], pre['pin'], pre['direction'], pre['mode'], pre['offset_ps']) ==
            (corner, pin, direction, mode, offset), 'Prepared case identity mismatch')
    return dict(path=str(folder.relative_to(root)), preflight_sha256=sha(folder/'preflight.json'))


def inspect(root, case, corner, arc, offset):
    folder = root / case['path']
    pre = validate(folder)
    require(sha(folder/'preflight.json') == case['preflight_sha256'] and
            (pre['corner'], pre['pin'], pre['direction'], pre['mode'], pre['offset_ps']) ==
            (corner, *arc, offset), 'Campaign case provenance mismatch')
    if (folder/'audit.json').exists():
        result = json.loads((folder/'audit.json').read_text())
        require(result == audit_result(folder), 'Independent replay differs')
        require(case.get('audit_sha256', sha(folder/'audit.json')) == sha(folder/'audit.json'),
                'Audit changed since observation')
        return dict(state='AUDITED', electrical=result['status'],
                    audit_sha256=sha(folder/'audit.json'),
                    attempt_sha256=sha(folder/'attempt.json'))
    if not any((folder/name).exists() for name in
               ('attempt.json','exitcode.txt','ngspice.log','waveform.dat')):
        return dict(state='PREPARED')
    if case.get('exitcode') == 124 and (folder/'exitcode.txt').read_text().strip() == '124':
        attempt = json.loads((folder/'attempt.json').read_text())
        require(case['log_sha256'] == sha(folder/'ngspice.log') and
                attempt['preflight_sha256'] == case['preflight_sha256'] and
                attempt['simulator_sha256'] == sha(Path(NGSPICE)), 'Timeout provenance mismatch')
        return dict(state='TIMEOUT_VERIFIED')
    return dict(state='REVIEW_REQUIRED')


def settle_case(root, record, corner, arc, offset, timeout, persist):
    attempts = record['attempts']
    case = attempts[-1]
    # Never retain a prior electrical classification when replay fails.
    case.pop('electrical', None)
    current = inspect(root, case, corner, arc, offset)
    case.update(current)
    if case['state'] == 'TIMEOUT_VERIFIED' and len(attempts) == 1:
        case = create_case(root, corner, arc, offset, '_retry1')
        attempts.append(case)
        case['state'] = 'PREPARED'
        persist()
    if case['state'] == 'PREPARED':
        folder = root / case['path']
        case['state'] = 'RUNNING'
        persist()
        try:
            run(folder, timeout * len(attempts))
        except BlockingIOError:
            require(not (folder/'attempt.json').exists(), 'Lock error after simulation started')
            case['state'] = 'WAITING_FOR_EDA'
            persist()
            return False
        except Exception as exc:
            case['error'] = str(exc)
            if (folder/'exitcode.txt').is_file() and (folder/'ngspice.log').is_file():
                case.update(exitcode=int((folder/'exitcode.txt').read_text()),
                            log_sha256=sha(folder/'ngspice.log'))
        case.update(inspect(root, case, corner, arc, offset))
        persist()
        if case['state'] == 'TIMEOUT_VERIFIED' and len(attempts) == 1:
            return settle_case(root, record, corner, arc, offset, timeout, persist)
    return True


def main(root, prepare_only, timeout, bracket_ps):
    require(root.is_relative_to(ROOT/'build') and timeout > 0 and bracket_ps > 0, 'Invalid campaign options')
    root.mkdir(parents=True, exist_ok=True)
    path = root/'campaign.json'
    runner = Path(__file__).with_name('phase3_p5_addr_matrix.py')
    identity = dict(runner_sha256=sha(runner), queue_sha256=sha(Path(__file__)),
                    bracket_ps=bracket_ps, qualification='PROVISIONAL',
                    electrical_qualification='NOT_CHARACTERIZED', signoff_achieved=False)
    with (root/'.campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = json.loads(path.read_text()) if path.exists() else {**identity, 'arcs': {}}
        require(all(state.get(k)==v for k,v in identity.items()), 'Campaign configuration changed')
        def persist():
            save(path, state)
        for corner in CORNERS:
            for arc in ARCS:
                key = '/'.join(map(str,(corner,*arc)))
                entry = state['arcs'].setdefault(key, {'points': {}, 'state':'PREPARED'})
                for offset in ANCHORS:
                    if str(offset) not in entry['points']:
                        case = create_case(root, corner, arc, offset)
                        entry['points'][str(offset)] = {'attempts':[case]}
                    persist()
        if prepare_only:
            return
        for corner in CORNERS:
            for arc in ARCS:
                key = '/'.join(map(str,(corner,*arc)))
                entry = state['arcs'][key]
                while True:
                    for point, record in entry['points'].items():
                        try:
                            settled = settle_case(root, record, corner, arc, int(point), timeout, persist)
                        except Exception as exc:
                            case = record['attempts'][-1]
                            case.pop('electrical', None)
                            case.update(state='REVIEW_REQUIRED', error=f'{type(exc).__name__}: {exc}')
                            persist()
                            continue
                        if not settled:
                            entry['state'] = 'WAITING_FOR_EDA'
                            persist()
                            return
                    observed = {int(p):r['attempts'][-1].get('electrical')
                                if r['attempts'][-1]['state'] == 'AUDITED' else None
                                for p,r in entry['points'].items()}
                    if any(v not in ('PASS','FAIL') for v in observed.values()):
                        entry.pop('bracket_ps', None)
                        entry['state'] = 'REVIEW_REQUIRED'
                        break
                    passing = sorted(p for p,v in observed.items() if v=='PASS')
                    failing = sorted(p for p,v in observed.items() if v=='FAIL')
                    if not passing or not failing:
                        entry['state'] = 'UNBRACKETED'
                        break
                    lo, hi = max(failing), min(passing)
                    if lo >= hi:
                        entry['state'] = 'NONMONOTONIC'
                        break
                    entry['bracket_ps'] = [lo, hi]
                    if hi-lo <= bracket_ps:
                        entry['state'] = 'BRACKETED_PROVISIONAL'
                        break
                    mid = (lo+hi)//2
                    entry['points'][str(mid)] = {'attempts':[create_case(root,corner,arc,mid)]}
                    persist()
                persist()
                print(key, entry['state'], entry.get('bracket_ps'), flush=True)
        state['status'] = ('BRACKETED_PROVISIONAL' if all(a['state']=='BRACKETED_PROVISIONAL' for a in state['arcs'].values())
                           else 'COMPLETE_WITH_REVIEW')
        persist()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--prepare-only', action='store_true')
    parser.add_argument('--timeout', type=int, default=14400)
    parser.add_argument('--bracket-ps', type=int, default=250)
    args = parser.parse_args()
    main(args.root.resolve(), args.prepare_only, args.timeout, args.bracket_ps)

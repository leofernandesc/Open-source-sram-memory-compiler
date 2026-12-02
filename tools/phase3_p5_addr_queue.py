#!/usr/bin/env python3
"""Resume sealed ADDR0 pilots serially, recording verified attempt outcomes."""
import argparse
import fcntl
import json
from pathlib import Path
import time

from phase3_p5_addr_constraint import run, validate, sha


def priority(record):
    corner = record['corner']
    offset = record['offset_ps']
    # Establish brackets at all corners before filling the intermediate points.
    band = 0 if corner == 'TT' else 1 if offset in (-1000, 3000) else 2
    return band, ('TT', 'SS', 'FF').index(corner), abs(offset), record['mode'], offset


def inspect(folder, record):
    preflight = folder / 'preflight.json'
    if sha(preflight) != record['preflight_sha256']:
        raise ValueError(f'Campaign preflight mismatch: {folder}')
    pre = validate(folder)
    if any(pre[key] != record[key] for key in ('corner', 'mode', 'offset_ps')):
        raise ValueError(f'Campaign identity mismatch: {folder}')
    audit_file = folder / 'audit.json'
    if audit_file.exists():
        audit = json.loads(audit_file.read_text())
        attempt = json.loads((folder / 'attempt.json').read_text())
        if ((folder / 'exitcode.txt').read_text().strip() != '0'
                or attempt['preflight_sha256'] != sha(preflight)
                or audit['preflight_sha256'] != sha(preflight)
                or audit['waveform_sha256'] != sha(folder / 'waveform.dat')
                or audit['log_sha256'] != sha(folder / 'ngspice.log')
                or audit['status'] not in ('PASS', 'FAIL')):
            raise ValueError(f'Invalid existing audit: {folder}')
        return dict(state='AUDITED', electrical=audit['status'],
                    audit_sha256=sha(audit_file), attempt_sha256=sha(folder / 'attempt.json'))
    if any((folder / name).exists() for name in
           ('attempt.json', 'ngspice.log', 'exitcode.txt', 'waveform.dat')):
        return dict(state='REVIEW_EXISTING_ATTEMPT')
    return dict(state='PENDING')


def main(campaign_path, status_path, plan_only):
    campaign = json.loads(campaign_path.read_text())
    runner = Path(__file__).with_name('phase3_p5_addr_constraint.py')
    if campaign['runner_sha256'] != sha(runner):
        raise ValueError('Sealed runner changed')
    records = sorted(campaign['records'], key=priority)
    if len({r['path'] for r in records}) != len(records):
        raise ValueError('Duplicate campaign paths')
    state = dict(status='PREPARED', campaign_sha256=sha(campaign_path),
                 queue_sha256=sha(Path(__file__)), qualification='PROVISIONAL',
                 electrical_qualification='NOT_CHARACTERIZED', records=[])

    def save():
        temp = status_path.with_suffix('.tmp')
        temp.write_text(json.dumps(state, indent=2) + '\n')
        temp.replace(status_path)

    with status_path.with_suffix('.lock').open('a') as queue_lock:
        fcntl.flock(queue_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for record in records:
            folder = campaign_path.parent / record['path']
            state['records'].append({**record, **inspect(folder, record)})
        save()
        if plan_only:
            return
        state['status'] = 'RUNNING'
        save()
        for record in state['records']:
            if record['state'] != 'PENDING':
                continue
            folder = campaign_path.parent / record['path']
            while True:
                current = inspect(folder, record)
                if current['state'] != 'PENDING':
                    record.update(current)
                    break
                record.update(state='WAITING_FOR_EDA')
                save()
                try:
                    run(folder, 14400)
                except BlockingIOError:
                    if (folder / 'attempt.json').exists():
                        raise
                    time.sleep(15)
                    continue
                except Exception as error:
                    record.update(state='EXECUTION_ERROR', error=str(error))
                else:
                    record.update(inspect(folder, record))
                break
            save()
            time.sleep(15)
        state['status'] = ('COMPLETE' if all(r['state'] == 'AUDITED' for r in state['records'])
                           else 'COMPLETE_WITH_UNRESOLVED_ATTEMPTS')
        save()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign', type=Path)
    parser.add_argument('status', type=Path)
    parser.add_argument('--plan-only', action='store_true')
    args = parser.parse_args()
    main(args.campaign, args.status, args.plan_only)

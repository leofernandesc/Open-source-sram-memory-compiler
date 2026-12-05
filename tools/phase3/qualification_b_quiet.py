"""Decode nominal quiet-state power from pinned, independently measured runs."""
import json
import math
import re

from phase3_p5_power_quiet import measure

from .qualification_b_sources import measurement, require


def same_measurement(recorded, observed):
    if isinstance(observed, dict):
        return (isinstance(recorded, dict) and recorded.keys() == observed.keys()
                and all(same_measurement(recorded[k], value) for k, value in observed.items()))
    if isinstance(observed, list):
        return (isinstance(recorded, list) and len(recorded) == len(observed)
                and all(same_measurement(a, b) for a, b in zip(recorded, observed)))
    if type(observed) is float:
        return (type(recorded) in (int, float) and
                math.isclose(recorded, observed, rel_tol=1e-12, abs_tol=1e-18))
    return type(recorded) is type(observed) and recorded == observed


def load_quiet_source(root, source, identity, conditions):
    from .qualification_b import digest, pinned_json

    report = pinned_json(root, source['report'])
    require(report['status'] == 'PASS' and report['qualification'] == 'PROVISIONAL' and
            report['electrical_qualification'] == 'NOT_CHARACTERIZED' and
            report['physical_pex_sha256'] == identity['pex_sha256'] and
            report['binding_sha256'] == identity['binding_sha256'], 'Quiet power report identity mismatch')
    run = (root / source['run']).resolve()
    require(run.is_relative_to(root) and run.is_dir(), 'Missing or external quiet run')
    receipt_path = str(run.relative_to(root) / 'receipt.json')
    rows = [row for row in report['results'] if row['receipt'] == receipt_path]
    require(len(rows) == 1, 'Missing or duplicate quiet run evidence')
    row = rows[0]
    corner, mode = row['corner'], row['mode']
    require(corner == conditions['corner'] and mode in ('idle', 'static') and
            run.name == corner and run.parent.name == mode, 'Quiet run corner or mode mismatch')
    receipt = pinned_json(root, {'path': receipt_path, 'sha256': row['receipt_sha256']})
    require(receipt['status'] == 'PROVISIONAL' and receipt['returncode'] == 0 and
            receipt['corner'] == corner and receipt['mode'] == mode and
            receipt['qualification'] == 'PROVISIONAL' and receipt['electrical_qualification'] == 'NOT_CHARACTERIZED' and
            receipt['physical_pex_sha256'] == identity['pex_sha256'] and
            receipt['binding_sha256'] == identity['binding_sha256'] and
            receipt.get('inputs_preserved', True) and not receipt.get('simulator_errors'),
            'Invalid quiet simulation receipt')
    baseline = root / 'build/phase3/integrated_v6_idle_247p5' / corner
    pre = pinned_json(root, {'path': str((baseline/'preflight.json').relative_to(root)),
                             'sha256': receipt['source_preflight_sha256']})
    require(pre['gate'] == 'READY' and pre['topology'] == 'PHYSICAL_V6_READY' and
            pre['gds_sha256'] == identity['gds_sha256'] and pre['physical_pex_sha256'] == identity['pex_sha256'] and
            pre['outputs']['binding.spice'] == identity['binding_sha256'] and
            pre['outputs']['bench.spice'] == receipt['source_deck_sha256'] == digest(baseline/'bench.spice'),
            'Quiet source physical identity mismatch')
    c = pre['conditions']
    require(conditions == {'corner': c['corner'].upper(), 'vdd_v': c['vdd_v'], 'temp_c': c['temp_c'],
                           'period_ns': c['period_ns'], 'duty_cycle': c['clock_high_ns']/c['period_ns'],
                           'slew_ps': c['slew_ps'], 'load_ff': c['load_ff_per_bit']}, 'Quiet power domain mismatch')
    inputs = receipt['input_hashes']
    require(set(inputs) == {'bench.spice', 'binding.spice', 'fabric.spice', 'model_hashes.json'} and
            all(inputs[name] == pre['outputs'][name] for name in ('binding.spice','fabric.spice','model_hashes.json')) and
            receipt['model_check']['sha256_matches'] == 319 and
            receipt['model_check']['manifest_sha256'] == inputs['model_hashes.json'], 'Quiet run input/model mismatch')
    for name in ('waveform_sha256','log_sha256'):
        require(row[name] == receipt[name], 'Quiet output hash mismatch')
    files = {**inputs, 'waveform.dat': receipt['waveform_sha256'], 'ngspice.log': receipt['log_sha256']}
    for name, expected in files.items():
        path = (run/name).resolve()
        require(path.is_relative_to(root) and path.is_file() and digest(path) == expected,
                f'Changed quiet evidence: {name}')
    log = (run/'ngspice.log').read_bytes()
    require(not re.search(rb'^\s*(?:Error:|Fatal:|.*analysis aborted).*', log, re.I | re.M) and
            b'ngspice-44.2 done' in log, 'Quiet simulation log incomplete or erroneous')
    window = [270,290] if mode == 'idle' else [280,295]
    require(receipt['window_ns'] == window, 'Unexpected quiet measurement window')
    observed = measure(run, window)
    require(same_measurement(row['measurement'], observed) and
            same_measurement(receipt['measurement'], observed), 'Quiet power measurement differs from waveform')
    require(observed['mean_power_w'] > 0, 'Nonpositive mean quiet power')
    return {('measurement', f'p_{mode}_w'): measurement(row['measurement']['mean_power_w'], 'W')}

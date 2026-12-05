"""Semantic adapters for the sealed integrated 4x8 PVT observers.

Only explicitly supported observations are available. A complete B profile must
also require the other characterization sources, which remain unsupported here.
"""
import json
import math
from collections import Counter

from .contract import number


OBSERVERS = {
    'public': ('phase3_p5_pvt_public_audit.py', 'PUBLIC_READ_SAMPLE_AND_FULL_CYCLE_SUPPLY_ENERGY_ONLY'),
    'internal': ('phase3_p5_pvt_internal_audit.py', 'EXPLORATORY_INTERNAL_SELECTION_WRITE_RETENTION_READ_CAPTURE'),
    'ownership': ('phase3_p5_pvt_ownership_audit.py', 'EXPLORATORY_PVT_OWNERSHIP'),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def index_records(records, key, expected):
    require(isinstance(records, list), 'Expected a record list')
    indexed = {record[key]: record for record in records}
    require(len(indexed) == len(records) and set(indexed) == set(expected),
            f'Incomplete or duplicate {key} inventory')
    return indexed


def verdict(status):
    require(status in ('PASS', 'FAIL', 'INCONCLUSIVE'), 'Unrecognized electrical verdict')
    return {'status': status}


def measurement(value, unit):
    return {'status': 'PASS', 'value': number(value), 'unit': unit}


def public_observations(report, fixture):
    reads = index_records(report['reads'], 'cycle',
                          [cycle for cycle, row in fixture.items() if row['operation'] == 'read'])
    result = {}
    arcs = {(bit, polarity): [] for bit in range(8) for polarity in ('rise', 'fall')}
    for cycle, read in reads.items():
        row = fixture[cycle]
        require(read['row'] == row['row'] and read['expected'] == row['expected'], 'Public read fixture mismatch')
        lanes = index_records(read['lanes'], 'bit', range(8))
        require(type(read['controls_valid']) is bool, 'Invalid public control verdict')
        result['controls', f'public/cycle/{cycle}'] = verdict('PASS' if read['controls_valid'] else 'FAIL')
        for bit, lane in lanes.items():
            require(lane['expected'] == (row['expected'] >> bit) & 1, 'Public read bit mismatch')
            require(lane['status'] in ('PASS_PUBLIC_SAMPLE', 'FAIL_PUBLIC_SAMPLE'), 'Unknown public sample status')
            status = 'PASS' if lane['status'] == 'PASS_PUBLIC_SAMPLE' else 'FAIL'
            if status == 'PASS':
                witness = lane['witness']
                require(read['controls_valid'] and read['clock'] and witness and
                        witness['native_samples'] >= 3 and number(witness['duration_ns']) >= .05-1e-9,
                        'Passing public sample lacks its witness')
            result['function', f'public/cycle/{cycle}/bit/{bit}'] = verdict(status)
            timing = lane.get('timing_status')
            if status == 'PASS':
                require(timing in ('MEASURED_EXPLORATORY', 'STABLE_DATA', 'UNMEASURED'), 'Unknown timing status')
            if status == 'PASS' and timing == 'MEASURED_EXPLORATORY':
                for metric in ('tclk_to_data_ps', 'data_slew_ps'):
                    value = number(lane[metric])
                    require(value > 0, 'Nonpositive measured transition')
                    result['measurement', f'{metric}/cycle/{cycle}/bit/{bit}'] = measurement(value, 'ps')
                arcs[bit, 'rise' if lane['expected'] else 'fall'].append(cycle)
            else:
                for metric in ('tclk_to_data_ps', 'data_slew_ps'):
                    require(lane[metric] is None, 'Unmeasured or stable lane has a numeric value')
        require(read['status'] == ('PASS_PUBLIC_SAMPLE' if all(lane['status'] == 'PASS_PUBLIC_SAMPLE' for lane in lanes.values())
                                   else 'FAIL_PUBLIC_SAMPLE'), 'Inconsistent public read verdict')
    for (bit, polarity), cycles in arcs.items():
        result['coverage', f'clk_to_data/bit/{bit}/{polarity}'] = verdict('PASS' if cycles else 'INCONCLUSIVE')
    power = report['power']
    require(power['status'] == 'PROVISIONAL' and power['conditions']['cycle_length_ns'] == report['conditions']['period_ns']
            and power['conditions']['supply_setpoint_v'] == report['conditions']['vdd_v'], 'Unexpected energy report conditions')
    cycles = index_records(power['cycle_results'], 'cycle', range(2, 18))
    for cycle, row in cycles.items():
        original = fixture[cycle]
        require(row['operation'] == original['operation'] and row['start_ns'] == original['rise_ns']
                and row['end_ns'] - row['start_ns'] == report['conditions']['period_ns'], 'Energy fixture mismatch')
        require(math.isclose(number(row['average_power_w']), number(row['energy_j']) /
                             ((row['end_ns']-row['start_ns'])*1e-9), rel_tol=1e-12), 'Inconsistent energy and average power')
        if row['operation'] in ('read', 'write'):
            result['measurement', f'energy_j/cycle/{cycle}'] = measurement(row['energy_j'], 'J')
            result['measurement', f'average_power_w/cycle/{cycle}'] = measurement(row['average_power_w'], 'W')
    return result


def combine(statuses):
    statuses = set(statuses)
    return 'FAIL' if 'FAIL' in statuses else 'INCONCLUSIVE' if 'INCONCLUSIVE' in statuses else 'PASS'


def internal_observations(report, fixture):
    cycles = index_records(report['cycles'], 'cycle', fixture)
    result = {}
    for cycle, row in cycles.items():
        expected = fixture[cycle]
        require(all(row[field] == expected[field] for field in ('operation', 'row', 'expected')),
                'Internal cycle fixture mismatch')
        result['controls', f'selection/cycle/{cycle}'] = verdict(row['selection']['status'])
        result['function', f'internal/cycle/{cycle}'] = verdict(row['status'])
        lanes = index_records(row['lanes'], 'bit', range(8) if row['operation'] != 'idle' else [])
        for bit, lane in lanes.items():
            require(lane['expected'] == (row['expected'] >> bit) & 1, 'Internal bit mismatch')
            result['function', f'internal/cycle/{cycle}/bit/{bit}'] = verdict(lane['status'])
        require(row['status'] == combine([row['selection']['status'], *(lane['status'] for lane in lanes.values())]),
                'Internal cycle aggregate differs from its witnesses')
    require(report['status'] == combine(row['status'] for row in cycles.values()) and
            report['cycle_status_counts'] == dict(Counter(row['status'] for row in cycles.values())) and
            report['lane_status_counts'] == dict(Counter(lane['status'] for row in cycles.values() for lane in row['lanes'])),
            'Internal summary differs from its observations')
    return result


def ownership_observations(report, fixture):
    cycles = index_records(report['cycles'], 'cycle', fixture)
    result = {}
    for cycle, row in cycles.items():
        require(row['operation'] == fixture[cycle]['operation'], 'Ownership operation mismatch')
        result['ownership', f'ownership/cycle/{cycle}'] = verdict(row['status'])
    require(report['status'] == combine(row['status'] for row in cycles.values()) and
            report['cycle_counts'] == dict(Counter(row['status'] for row in cycles.values())),
            'Ownership summary differs from its observations')
    return result


ADAPTERS = {'public': public_observations, 'internal': internal_observations, 'ownership': ownership_observations}


def load_source(root, source, identity, conditions):
    # Local import avoids circular dependency with the assessment module.
    from .qualification_b import digest, pinned_json

    require(set(source) == {'kind', 'report', 'run'}, 'Source needs a typed observer and run')
    kind = source['kind']
    if kind == 'quiet':
        from .qualification_b_quiet import load_quiet_source
        return load_quiet_source(root, source, identity, conditions)
    require(kind in OBSERVERS, 'Unsupported semantic evidence source')
    report = pinned_json(root, source['report'])
    run = (root / source['run']).resolve()
    require(run.is_relative_to(root) and run.is_dir(), 'Missing or external simulation run')
    analyzer, scope = OBSERVERS[kind]
    require(report['scope'] == scope and report['analyzer_sha256'] == digest(root / 'tools' / analyzer),
            'Observer scope or source version mismatch')
    require(report['qualification'] == 'PROVISIONAL' and report['signoff_achieved'] is False,
            'Unexpected observer qualification')
    pre = pinned_json(root, {'path': str(run.relative_to(root) / 'preflight.json'), 'sha256': report['preflight_sha256']})
    receipt = pinned_json(root, {'path': str(run.relative_to(root) / 'simulation.json'), 'sha256': report['receipt_sha256']})
    require(pre['gate'] == 'READY' and pre['topology'] == 'PHYSICAL_V6_READY' and
            pre['gds_sha256'] == identity['gds_sha256'] and pre['physical_pex_sha256'] == identity['pex_sha256'] and
            pre['outputs']['binding.spice'] == identity['binding_sha256'], 'Physical source identity mismatch')
    c = pre['conditions']
    require(report['conditions'] == c and conditions == {
        'corner': c['corner'].upper(), 'vdd_v': c['vdd_v'], 'temp_c': c['temp_c'], 'period_ns': c['period_ns'],
        'duty_cycle': c['clock_high_ns']/c['period_ns'], 'slew_ps': c.get('clock_slew_full_ps', c['slew_ps']),
        'load_ff': c['load_ff_per_bit']}, 'Source domain mismatch')
    require(receipt['status'] == 'COMPLETED' and receipt['returncode'] == 0 and not receipt['errors'] and
            receipt['preflight_outputs_verified'] is True and receipt['simulation_ns'] == pre['stop_ns'] and
            receipt['corner'] == c['corner'] and receipt['preflight_sha256'] == report['preflight_sha256'] and
            receipt['waveform_sha256'] == report['waveform_sha256'], 'Source receipt mismatch')
    require(receipt['model_check']['sha256_matches'] == 319 and
            receipt['model_check']['manifest_sha256'] == pre['outputs']['model_hashes.json'], 'Source model closure mismatch')
    files = {**pre['outputs'], 'waveform.dat': receipt['waveform_sha256'], 'ngspice.log': receipt['log_sha256'],
             'currents.dat': receipt['currents_sha256']}
    for name, expected in files.items():
        path = (run / name).resolve()
        require(path.is_relative_to(root) and path.is_file() and digest(path) == expected, f'Changed source artifact: {name}')
    fixture = index_records(json.loads((run/'fixture.json').read_text())['cycles'], 'cycle', range(18))
    require([sum(row['operation'] == op for row in fixture.values()) for op in ('read','write','idle')] == [9,6,3],
            'Unexpected fixture operations')
    if kind == 'ownership':
        require(report['trace_sha256'] == digest(root/'tools/review_phase3_bus_ss.py'), 'Ownership trace implementation mismatch')
    if kind == 'public':
        power = report['power']
        require(report['power_analyzer_sha256'] == digest(root/'tools/phase3_power_integrated_pilot.py') and
                power['gds_sha256'] == identity['gds_sha256'] and power['physical_pex_sha256'] == identity['pex_sha256'] and
                power['simulation_receipt_sha256'] == report['receipt_sha256'] and power['waveform_sha256'] == report['waveform_sha256'] and
                power['fixture_sha256'] == pre['outputs']['fixture.json'], 'Energy source mismatch')
    return ADAPTERS[kind](report, fixture)

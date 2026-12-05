"""Independent B evidence gate; legacy runner qualification is unchanged.

A profile fixes the required observations and numeric limits before evaluation.
Normalized evidence must identify its profile, physical candidate and domain point.
A passing evidence gate is an input to the release decision, not release approval.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from .contract import number
from .qualification_b_sources import load_source

GATES = ('function', 'controls', 'ownership', 'coverage', 'measurement')
CONDITIONS = ('corner', 'vdd_v', 'temp_c', 'period_ns', 'duty_cycle', 'slew_ps', 'load_ff')
IDENTITY = ('gds_sha256', 'pex_sha256', 'binding_sha256')
VERDICTS = {'PASS', 'FAIL', 'ERROR', 'BLOCKED', 'INCONCLUSIVE', 'INCONCLUSIVO', 'NOT_CHARACTERIZED'}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def pinned_json(root, pin):
    require(set(pin) == {'path', 'sha256'}, 'Invalid evidence pin')
    require(isinstance(pin['sha256'], str) and re.fullmatch('[a-f0-9]{64}', pin['sha256']), 'Invalid hash')
    path = (root / pin['path']).resolve()
    require(path.is_relative_to(root) and path.is_file(), 'Missing or external evidence')
    require(digest(path) == pin['sha256'], f'Evidence hash mismatch: {path}')
    return json.loads(path.read_text())


def validate_conditions(conditions):
    require(set(conditions) == set(CONDITIONS), 'Incomplete domain point')
    require(conditions['corner'] in ('TT', 'SS', 'FF'), 'Unknown corner')
    for key in CONDITIONS[1:]:
        number(conditions[key])
    require(all(conditions[key] > 0 for key in ('vdd_v', 'period_ns', 'slew_ps', 'load_ff')),
            'Invalid domain point')
    require(0 < conditions['duty_cycle'] < 1 and conditions['slew_ps']/1000 <
            conditions['period_ns'] * min(conditions['duty_cycle'], 1-conditions['duty_cycle']), 'Invalid clock')
    return tuple(conditions[key] for key in CONDITIONS)


def validate_profile(profile):
    require(set(profile) == {'schema', 'configuration', 'identity', 'approval', 'points'}, 'Invalid B profile fields')
    require(profile['schema'] == 'phase3_b_profile_v1' and profile['configuration'] == '4x8', 'Unsupported B profile')
    identity = profile['identity']
    require(set(identity) == set(IDENTITY) and all(isinstance(v, str) and re.fullmatch('[a-f0-9]{64}', v)
                                                   for v in identity.values()), 'Invalid physical identity')
    require(profile['approval']['status'] in ('PENDING', 'APPROVED'), 'Unknown profile approval')
    if profile['approval']['status'] == 'PENDING':
        require(set(profile['approval']) == {'status'}, 'Invalid pending approval')
    else:
        require(set(profile['approval']) == {'status', 'decision'}, 'Missing approval decision pin')
    points = profile['points']
    require(isinstance(points, dict) and points, 'Empty domain')
    domain = set()
    for name, point in points.items():
        require(isinstance(name, str) and name and set(point) == {'conditions', 'required'}, 'Invalid point')
        key = validate_conditions(point['conditions'])
        require(key not in domain, 'Duplicate domain point')
        domain.add(key)
        required = point['required']
        require(set(required) == set(GATES), 'Missing independent gate')
        for gate, items in required.items():
            require(isinstance(items, dict) and items, f'Empty {gate} inventory')
            for item, spec in items.items():
                require(isinstance(item, str) and item, 'Empty observation identity')
                if gate != 'measurement':
                    require(spec == {}, 'Unexpected nonmeasurement limits')
                    continue
                require(set(spec) == {'unit', 'min', 'max'} and isinstance(spec['unit'], str) and spec['unit'], 'Missing measurement limits')
                require(number(spec['min']) <= number(spec['max']), 'Reversed measurement limits')
    return profile


def assess(root, profile_pin, evidence_pins):
    root = root.resolve()
    profile = validate_profile(pinned_json(root, profile_pin))
    approval = profile['approval']
    if approval['status'] == 'APPROVED':
        decision = pinned_json(root, approval['decision'])
        require(decision['status'] == 'APPROVED' and decision['configuration'] == profile['configuration'] and
                decision['identity'] == profile['identity'] and decision['points'] == profile['points'] and
                all(isinstance(decision.get(k), str) and decision[k].strip() for k in ('responsible', 'date', 'rationale')),
                'Approval decision does not cover this profile')
    expected = {(point, gate, item): spec for point, p in profile['points'].items()
                for gate, items in p['required'].items() for item, spec in items.items()}
    results = {}
    sources = {}
    decoded_sources = {}
    for pin in evidence_pins:
        report = pinned_json(root, pin)
        require(set(report) == {'schema', 'profile_sha256', 'identity', 'point', 'conditions', 'gate', 'observations'},
                'Invalid B evidence report')
        require(report['schema'] == 'phase3_b_evidence_v1' and report['profile_sha256'] == profile_pin['sha256'] and
                report['identity'] == profile['identity'], 'Evidence profile or physical identity mismatch')
        point, gate = report['point'], report['gate']
        require(point in profile['points'] and gate in GATES and report['conditions'] == profile['points'][point]['conditions'],
                'Evidence domain or gate mismatch')
        require((point, gate) not in sources, 'Duplicate independent gate report')
        sources[point, gate] = pin
        for item, observation in report['observations'].items():
            key = point, gate, item
            require(key in expected and key not in results, 'Unexpected or duplicate observation')
            status = observation['status']
            require(status in VERDICTS, 'Unknown observation verdict')
            # Derive the claim from a known, pinned electrical observer and run.
            source = observation['source']
            cache_key = (point, json.dumps(source, sort_keys=True))
            if cache_key not in decoded_sources:
                decoded_sources[cache_key] = load_source(root, source, profile['identity'], report['conditions'])
            derived = decoded_sources[cache_key].get((gate, item))
            require(derived is not None, 'Source does not contain this gate observation')
            require({k: v for k, v in observation.items() if k != 'source'} == derived,
                    'Normalized claim differs from source observation')
            if gate == 'measurement' and status == 'PASS':
                spec = expected[key]
                require(observation['unit'] == spec['unit'], 'Measurement unit mismatch')
                if not spec['min'] <= number(observation['value']) <= spec['max']:
                    status = 'FAIL'
            results[key] = status
    missing = sorted(set(expected) - set(results))
    counts = dict(Counter(results.values()))
    if 'ERROR' in counts:
        status = 'ERROR'
    elif 'FAIL' in counts:
        status = 'FAIL'
    elif missing or set(counts) != {'PASS'} or approval['status'] != 'APPROVED':
        status = 'BLOCKED'
    else:
        status = 'PASS_B_EVIDENCE'
    return {'schema': 'phase3_b_assessment_v1', 'status': status, 'profile': profile_pin,
            'profile_approval': approval['status'], 'expected': len(expected), 'observed': len(results),
            'counts': counts, 'missing': [list(key) for key in missing],
            'observations': [{'point': key[0], 'gate': key[1], 'item': key[2], 'status': value}
                             for key, value in sorted(results.items())],
            'evidence': list(sources.values()), 'electrical_qualification': 'NOT_CHARACTERIZED',
            'signoff_achieved': False}

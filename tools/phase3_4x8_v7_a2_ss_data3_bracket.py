#!/usr/bin/env python3
"""Refine the SS DATA3 setup boundary with isolated sealed allocations."""
from contextlib import contextmanager
from pathlib import Path
import math

import phase3_4x8_supervisor as s
import phase3_4x8_v7_a2_ss_data3_queue as q
import phase3_4x8_v7_a2_ss_data3_pilot as prepare
import phase3_4x8_v7_a2_observer_v4 as observer

PILOT = q.OUT
OUT = s.BASE / 'v7_a2_data3_setup_ss_bracket_20261214'
DECISION = OUT / 'decision.json'
SCRIPT = Path(__file__).resolve()
EXPANSION = (500, 1000, 2000, 4000)


def observation(run, offset):
    path = run / 'a2-observation.json'
    item = s.read(path)
    s.require(item['candidate'] == s.V7_PEX_SHA and
              item['programmed_offset_ps'] == offset and
              item['observer_sha256'] == s.sha(q.OBSERVER) and
              item['preflight_sha256'] == s.sha(run/'preflight.json') and
              item['simulation_sha256'] == s.sha(run/'simulation.json') and
              item['waveform_sha256'] == s.sha(run/'waveform.dat') and
              item['currents_sha256'] == s.sha(run/'currents.dat'),
              'SS observation identity')
    s.require(item['status'] in ('PASS', 'FAIL') and
              all(item['gates'].values()) and
              math.isfinite(item['actual_setup_ps']), 'SS observation requires review')
    return dict(offset=offset, setup=item['actual_setup_ps'],
                status=item['status'], observation_sha256=s.sha(path),
                simulation_sha256=item['simulation_sha256'])


def pilot_points():
    data = q.validate()
    points = [observation(PILOT/name/'SS', case['programmed_offset_ps'])
              for name, case in data['cases'].items()]
    points.sort(key=lambda p: p['offset'])
    s.require(points[0]['status'] == 'PASS', 'SS safe anchor requires review')
    return points


def decision():
    points = pilot_points()
    expected = dict(candidate=s.V7_PEX_SHA, pilot_manifest_sha256=q.MANIFEST_SHA,
                    pilot_admission_sha256=s.sha(q.ADMISSION),
                    observer_sha256=s.sha(q.OBSERVER), runner_sha256=s.sha(SCRIPT),
                    points=points, expansion_offsets_ps=list(EXPANSION),
                    qualification='PROVISIONAL', signoff_achieved=False)
    OUT.mkdir(parents=True, exist_ok=True)
    if DECISION.exists():
        s.require(s.read(DECISION) == expected, 'SS bracket decision drift')
    else:
        s.write(DECISION, expected)
        s.checkpoint(f'A2 DATA3 SS: decisão de refinamento SHA256 {s.sha(DECISION)}; busca até largura de 50 ps com observações verificadas.')
    return points


def next_offset(points):
    ordered = sorted(points, key=lambda p: p['offset'])
    passes = [p for p in ordered if p['status'] == 'PASS']
    fails = [p for p in ordered if p['status'] == 'FAIL']
    s.require(passes and all(a['setup'] > b['setup'] for a, b in zip(ordered, ordered[1:])),
              'SS nonmonotonic measured setup')
    good = passes[-1]
    if not fails:
        remaining = [x for x in EXPANSION if x > good['offset']]
        return (remaining[0] if remaining else None,
                dict(status='EXPANDING' if remaining else 'FAIL_BOUND_NOT_OBSERVED', pass_point=good))
    bad = fails[0]
    s.require(good['offset'] < bad['offset'], 'SS nonmonotonic PASS/FAIL')
    width = good['setup'] - bad['setup']
    result = dict(status='BRACKET_OBSERVED' if width <= 50 else 'REFINING',
                  pass_point=good, fail_point=bad, width_ps=width)
    if width <= 50:
        return None, result
    offset = (good['offset'] + bad['offset']) // 2
    s.require(good['offset'] < offset < bad['offset'], 'No interior SS offset')
    return offset, result


@contextmanager
def allocation(offset):
    original_q = q.OUT, q.MANIFEST_SHA, q.ADMISSION
    original_prepare = prepare.OUT, prepare.OFFSETS
    folder = OUT / f'offset-{offset:+d}ps'
    try:
        prepare.OUT, prepare.OFFSETS = folder, (offset,)
        prepare.prepare()
        q.OUT, q.MANIFEST_SHA, q.ADMISSION = folder, s.sha(folder/'manifest.json'), folder/'admission.json'
        if not q.ADMISSION.exists():
            data, identity = q.inputs()
            regression = observer.regression()
            s.require(regression['status'] == 'PASS_OFFLINE_REGRESSION' and
                      regression['observer_sha256'] == identity['observer_sha256'], 'SS bracket regression')
            s.command(['docker', 'image', 'inspect', data['image']], capture=True)
            code = "import sys; from pathlib import Path; sys.path.insert(0,'/work/tools/phase3'); import compact_sweep as c; [c.model_check(Path(x)) for x in sys.argv[1:]]; print('319 models verified per case')"
            s.command([*q.docker(data), '--entrypoint', 'python3', data['image'],
                       '-B', '-c', code, *[f'/a2/{n}/SS' for n in data['cases']]])
            s.write(q.ADMISSION, dict(identity, status='ADMITTED_PILOT', at=s.now(),
                    regression=regression, models_verified_per_case=319,
                    decision_sha256=s.sha(DECISION)))
        q.validate()
        s.require(s.read(q.ADMISSION)['decision_sha256'] == s.sha(DECISION),
                  'SS bracket allocation decision mismatch')
        yield folder
    finally:
        q.OUT, q.MANIFEST_SHA, q.ADMISSION = original_q
        prepare.OUT, prepare.OFFSETS = original_prepare


def step():
    points = decision()
    while True:
        offset, result = next_offset(points)
        result.update(points=points, decision_sha256=s.sha(DECISION),
                      qualification='PROVISIONAL', signoff_achieved=False)
        s.write(OUT/'status.json', result)
        if offset is None:
            receipt = OUT/'bracket-receipt.json'
            if not receipt.exists():
                s.write(receipt, result)
                s.checkpoint(f'A2 DATA3 SS rise setup: {result["status"]}; recibo SHA256 {s.sha(receipt)}. Demais pinos, bordas e condições pendentes.')
            return False
        with allocation(offset) as folder:
            run = folder/f'SS-DATA3-rise-setup-{offset:+d}ps'/'SS'
            if not (run/'a2-observation.json').exists():
                return q.step()
            points.append(observation(run, offset))


def status():
    path = OUT/'status.json'
    return s.read(path) if path.exists() else {'status': 'AWAITING_PILOT'}

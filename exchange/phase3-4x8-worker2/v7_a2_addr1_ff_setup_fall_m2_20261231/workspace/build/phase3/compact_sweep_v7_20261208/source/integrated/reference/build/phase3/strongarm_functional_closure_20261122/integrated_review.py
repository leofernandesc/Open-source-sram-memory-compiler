"""Replay the historical ownership observer and audit all stored bits and read lanes."""
from pathlib import Path
import argparse
import csv

import numpy as np

from closure_prepare import BITS, check_artifacts, load, save, sha
from integrated_deck import HISTORICAL
from analyze_triple import active_read, clock_metrics, phases, state_range
from analyze_triple import edge, stable_start, state, value, win
from analyze_phase3_integrated_ss import analyze as legacy_analysis, high_phase
from phase3_rc_probe_report import read_waveform
from phase3_rc_read_path import LOCAL_CLOCKS, WORDLINES
from review_phase3_bus_ss import Trace, review_cycles
from run_phase3_integrated_ss import ADDR, EXTRA, MODE
from measure_phase3_access_disable import measure_word

PASS, FAIL, UNKNOWN = 'PASS', 'FAIL', 'INCONCLUSIVO'


def join(statuses):
    statuses = set(statuses)
    return FAIL if FAIL in statuses else UNKNOWN if UNKNOWN in statuses else PASS


def result_range(record):
    if record['opposite_pair_at_end'] or record['wrong_sample_count'] >= 2:
        return FAIL
    if not record['endpoints_correct'] or record['wrong_sample_count']:
        return UNKNOWN
    return PASS


def retention(records, t, signals, cols, legacy):
    writes = [r for r in records if r['operation'] == 'write']
    checks = {(v['cycle'], v['bit']): v for v in legacy['write_diagnostics']
              if v['kind'] == 'write_data_ready_before_we20'}
    result = {}
    for i, r in enumerate(writes):
        later = next((o for o in writes[i+1:] if o['row'] == r['row']), None)
        end = later['rise_ns'] - .1 if later else 370.
        begin = r['fall_ns'] + .55
        storage, inputs = {}, {}
        for bit in range(8):
            lane = cols[str(bit)]['voltages']['cells'][str(r['row'])]
            storage[bit] = state_range(t, signals, lane, begin, end, (r['expected'] >> bit) & 1)
            storage[bit]['verdict'] = result_range(storage[bit])
            detail = checks[r['cycle'], bit]
            capture = r['rise_ns'] + .025
            target = (r['expected'] >> bit) & 1
            observed = state(value(t, signals[f'v(data{bit})'], capture))
            inputs[bit] = dict(data_at_rise=observed, diagnostic=detail,
                               verdict=FAIL if observed == 1-target else PASS if observed == target and detail['status'] == PASS else UNKNOWN)
        result[r['cycle']] = dict(row=r['row'], expected=r['expected'], storage=storage, inputs=inputs,
            data_path=join(v['verdict'] for v in inputs.values()), retention=join(v['verdict'] for v in storage.values()))
    return result


def clock_set(t, signals, mapping, start):
    labels = dict(mapping['control'])
    for b, col in mapping['columns'].items():
        for role, vector in col['voltages'].items():
            if role in ('sclk', 'native_sampler_bl', 'native_sampler_blb') or role.startswith('clk_'):
                labels[f'b{b}_{role}'] = vector
    return {key:dict(triple=clock_metrics(t, signals[signal], start-.1, start+19.9))
            for key, signal in labels.items()}


def band(v, expected):
    found = state(v)
    return PASS if found == expected else UNKNOWN if found is None else FAIL


def read_lane(t, sv, expected, start, end):
    captures = edge(t, sv['clock'], start+10., end, .9, True)
    out = dict(expected=expected, capture=captures[0] if len(captures) == 1 else None)
    if len(captures) != 1:
        return dict(out, verdict=UNKNOWN, first_divergence='unresolved capture clock')
    cap = captures[0]['mid_ns']
    sample = {name:value(t, sv[name], cap if name in ('sense','d') else end)
              for name in ('sense','d','q','data')}
    checks = {name:band(v, expected) for name, v in sample.items()}
    starts = {name:stable_start(t, sv[name], start if name in ('sense','d') else cap,
                               cap if name in ('sense','d') else end, expected)
              for name in sample}
    for name, when in starts.items():
        if checks[name] == PASS and when is None:
            checks[name] = UNKNOWN
    failed = [name for name, v in checks.items() if v == FAIL]
    gap = [name for name, v in checks.items() if v == UNKNOWN]
    margin = cap-starts['d'] if starts['d'] is not None else None
    return dict(out, voltages_v=sample, verified_from_ns=starts, checks=checks, d_correct_margin_ns=margin,
                first_divergence=(failed or gap or [None])[0], verdict=join(checks.values()))


def path_reads(records, rows, cols, mapping, t, signals, currents, stored, matrix):
    result = {}
    array = mapping['columns']
    for rec in records:
        c, r, op = rec['cycle'], rec['row'], rec['operation']
        phase = high_phase(rows, cols, rec)
        other_wl = any(x != r or op == 'idle' for x in phase['active_wordlines'])
        when = phase['access_event_ns']
        levels = [(cols[key], int(op == expected)) for key, expected in zip(MODE, ('write','read'))]
        if op != 'idle':
            levels.extend((cols[key],(r>>bit)&1) for bit,key in enumerate(ADDR))
        wrong_control = any(band(value(t, matrix[col], when), expected) == FAIL
                            for col, expected in levels)
        selection = FAIL if other_wl or wrong_control else PASS if all(phase[k] for k in ('wl_ok','mode_ok','address_ok')) else UNKNOWN
        rec_result = result[c] = dict(row=r, operation=op, expected=rec['expected'], selection=selection,
                                      selection_observation=phase)
        if op != 'read':
            if op == 'write':
                rec_result.update(write=stored[c], verdict=join((selection, stored[c]['retention'],stored[c]['data_path'])))
            else:
                rec_result['verdict'] = selection
            continue
        start, end = rec['rise_ns'], rec['calibration']['weak_on_ns']
        clocks = clock_set(t, signals, mapping, start)
        lanes = []
        clocks_and_prech = dict(clock_phases=phases(clocks), clocks=clocks)
        previous = next(v for v in reversed(records[:c]) if v['operation']=='write' and v['row']==r)
        assert previous['expected'] == rec['expected']
        for bit in range(8):
            wanted = (rec['expected'] >> bit) & 1
            col = array[str(bit)]
            vectors = col['voltages']
            d = f'_{75+bit}_.D'
            q = '_75_.Q' if bit == 0 else f'_{87+bit}_.A'
            sense = f'_{43-bit}_.A1'
            sv = {role:matrix[cols[label]] for role,label in
                  dict(clock=LOCAL_CLOCKS[bit],d=d,q=q,sense=sense).items()}
            sv['data'] = signals[f'v(data{bit})']
            lane = read_lane(t, sv, wanted, start, end)
            local = active_read(t, signals, currents, lane, col, clocks, start, wanted, r, bit)
            retained = state_range(t, signals, vectors['cells'][str(r)], start-.1, start+15.55, wanted)
            retained['verdict'] = result_range(retained)
            recover = PASS if all(v is not None for v in local['recovery'].values()) else (
                FAIL if any(band(v,1)==FAIL for v in local['recovery_final_v'].values()) else UNKNOWN)
            regen = FAIL if local['pair_wrong_from_ns'] is not None else PASS if local['pair_correct_from_ns'] is not None else UNKNOWN
            first = next((name for name,v in [('bitcell',retained['verdict']),('WL/addr/read',selection),('regeneration',regen),
                              (lane['first_divergence'],lane['verdict']),('recovery',recover)] if v==FAIL),None)
            lanes.append(dict(lane, bit=bit, retained=retained, internal=local, recovery_verdict=recover,
                              regeneration_verdict=regen, first_failed=first, q_probe=int(cols[q]),
                              verdict=join((lane['verdict'],retained['verdict'],recover,regen,selection))))
        try:
            observed_word = measure_word(rows, cols, rec)
        except ValueError as error:
            observed_word = {'word_verification':'NOT_CHARACTERIZED','unresolved':str(error)}
        statuses = [lane['verdict'] for lane in lanes]
        if observed_word['word_verification'] != 'VERIFIED':
            statuses.append(UNKNOWN)
        rec_result.update(lanes=lanes, word_measurement=observed_word, **clocks_and_prech, verdict=join(statuses))
    return result


def output_hold(records, result, t, matrix):
    reads = [r for r in records if r['operation']=='read']
    for i, rec in enumerate(reads):
        here = result[rec['cycle']]
        subsequent = result[reads[i+1]['cycle']] if i+1 < len(reads) else None
        for bit, lane in enumerate(here['lanes']):
            if lane['capture'] is None:
                continue
            next_cap = subsequent['lanes'][bit]['capture'] if subsequent else None
            if subsequent and next_cap is None:
                lane['hold_until_next_capture'] = UNKNOWN
                here['verdict'] = join((here['verdict'],UNKNOWN))
                continue
            stop = next_cap['mid_ns'] if next_cap else 370.
            signal = matrix[lane['q_probe']]
            start = rec['calibration']['weak_on_ns']
            hold = PASS if stable_start(t,signal,start,stop,lane['expected']) == start else UNKNOWN
            idx = win(t,start,stop)
            bad = np.asarray([band(v,lane['expected']) == FAIL for v in signal[idx]])
            if np.any(bad[:-1] & bad[1:]):
                hold = FAIL
            lane['hold_until_next_capture'] = hold
            here['verdict'] = join((here['verdict'],hold))


def currents_table(run, t):
    with (run/'currents.dat').open() as f:
        fields = f.readline().lower().split()
        a = np.loadtxt(f, ndmin=2)
    assert len(set(fields)) == len(fields) == a.shape[1] and fields[0]=='time' and np.isfinite(a).all()
    assert np.array_equal(a[:,0]*1e9, t)
    return dict(zip(fields[1:], a[:,1:].T))


def analyze(run):
    pre = load(run/'preflight.json')
    check_artifacts(run,pre['outputs'])
    sim = load(run/'simulation.json')
    if sim['status'] != 'COMPLETED':
        save(run/'analysis.json', dict(verdict=UNKNOWN, reason='simulator/export', simulation=sim))
        return UNKNOWN
    assert sim['simulation_ns'] == 370. and sha(run/'ngspice.log') == sim['log_sha256']
    assert sha(run/'waveform.dat') == sim['waveform_sha256']
    f = load(run/'fixture.json')
    assert pre['guard_ns'] == 1.5 and sha(run/'fixture.json') == sha(HISTORICAL/'fixture.json')
    records = f['cycles']
    aliases, internals = load(run/'probes.json'), load(run/'internals.json')
    rows, columns = read_waveform(run/'waveform.dat',internals['voltage_nodes'],EXTRA,minimum_end=370e-9-1e-15)
    columns.update({k:columns[v] for k,v in aliases.items()})
    legacy = legacy_analysis(rows,columns,records)
    save(run/'historical_observer.json',legacy)
    own = review_cycles(Trace(rows,columns),records,legacy)
    save(run/'revised_ownership.json',own)
    matrix = np.asarray(rows).T
    t = matrix[0] * 1e9
    s = {f'v(xdut.{k})':matrix[columns[k]] for k in internals['voltage_nodes']}
    s.update({f'v(data{bit})':matrix[2+bit] for bit in range(8)})
    # active_read references older canonical WL probe tags; map them offline only.
    from analyze_triple import ROW_WL, V
    s.update({V(old):matrix[columns[label]] for old,label in zip(ROW_WL,WORDLINES)})
    currents = currents_table(run,t)
    observed_storage = retention(records,t,s,internals['probes']['columns'],legacy)
    result = path_reads(records,rows,columns,internals['probes'],t,s,currents,observed_storage,matrix)
    output_hold(records,result,t,matrix)
    for c, rec in result.items():
        if rec['operation']=='write':
            later = next((o for o in records[c+1:] if o['row']==rec['row'] and o['operation'] in ('read','write')),None)
            assert later is not None and later['operation']=='read' and later['expected']==rec['expected']
            rec['readback_cycle'] = later['cycle']
            rec['verdict'] = join((rec['verdict'],result[later['cycle']]['verdict']))
        if rec['operation']=='read':
            rec['words'] = {}
            for name in ('d','q','data'):
                vals = [state(lane.get('voltages_v',{}).get(name, .9)) for lane in rec['lanes']]
                rec['words'][name] = sum(v<<bit for bit,v in enumerate(vals)) if None not in vals else None
        rec['ownership'] = own[c]['verdict']
    status = join([v[k] for v in result.values() for k in ('verdict','ownership')])
    save(run/'analysis.json', dict(verdict=status, cycles=result, samples=len(t), ownership_revised=True,
        current_hash=sha(run/'currents.dat'), waveform_sha256=sim['waveform_sha256'],qual='NOT_CHARACTERIZED'))
    with (run/'cycles.csv').open('w') as f:
        keys = ('cycle','operation','row','expected','D','Q','DATA','readback_cycle','ownership','verdict')
        writer = csv.DictWriter(f,fieldnames=keys)
        writer.writeheader()
        hexword = lambda v: f'0x{v:02X}' if v is not None else ''
        for c, r in result.items():
            writer.writerow(dict(cycle=c,operation=r['operation'],row=r['row'],expected=hexword(r['expected']),
                **{k.upper():hexword(v) for k,v in r.get('words',{}).items()},readback_cycle=r.get('readback_cycle'),
                ownership=r['ownership'],verdict=r['verdict']))
    return status


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    print(analyze(parser.parse_args().run))

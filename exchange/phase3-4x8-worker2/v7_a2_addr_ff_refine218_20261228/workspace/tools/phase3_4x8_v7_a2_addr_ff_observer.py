#!/usr/bin/env python3
"""Audit the isolated FF ADDR0 read-setup pilot on M2."""
import math
import sys
from pathlib import Path

from phase3_4x8_supervisor import V7, V7_BATCH, V7_PEX_SHA, read, require, sha, write

REFERENCE = V7_BATCH / 'source/integrated/reference'
sys.path.insert(0, str(V7 / 'tools/phase3'))
import compact_sweep as compact

ADDR_NODES = ('_85_.Q', '_86_.Q')
LEVELS = (0.36, 0.9, 1.44)


def classify(fixture, target_pass, old_state):
    if not fixture:
        return 'INCONCLUSIVE'
    if target_pass:
        return 'PASS'
    return 'FAIL' if old_state else 'INCONCLUSIVE'


def crossing(rows, col, start, stop, threshold, direction):
    found = []
    for a, b in zip(rows, rows[1:]):
        if a[0] > stop:
            break
        if b[0] < start:
            continue
        lo, hi = a[col], b[col]
        if (lo < threshold <= hi if direction == 'rise' else lo > threshold >= hi):
            t = a[0] + (threshold - lo) * (b[0] - a[0]) / (hi - lo)
            if start <= t <= stop:
                found.append(t)
    return found


def valid_suffix_start(rows, column, start, end, expected):
    threshold = 1.44 if expected else .36
    def at(t):
        if t <= rows[0][0]:
            return rows[0][column]
        for a, b in zip(rows, rows[1:]):
            if a[0] <= t <= b[0]:
                return a[column] + (t-a[0])*(b[column]-a[column])/(b[0]-a[0])
        return rows[-1][column]
    points = [(start, at(start))]
    points.extend((row[0], row[column]) for row in rows if start < row[0] < end)
    points.append((end, at(end)))
    valid = (lambda v: v >= threshold) if expected else (lambda v: v <= threshold)
    if not valid(points[-1][1]):
        return None
    for (t0,v0),(t1,v1) in reversed(list(zip(points,points[1:]))):
        if not valid(v0):
            return t0 + (threshold-v0)*(t1-t0)/(v1-v0)
    return start


def edge(rows, col, begin, end, direction):
    falling = direction == 'fall'
    thresholds = LEVELS[::-1] if falling else LEVELS
    reverse = 'rise' if falling else 'fall'
    marks = [crossing(rows, col, begin, end, value, direction) for value in thresholds]
    if not all(len(mark) == 1 for mark in marks):
        return None
    times = [mark[0] for mark in marks]
    if not (times[0] < times[1] < times[2]):
        return None
    if any(crossing(rows, col, begin, end, value, reverse) for value in thresholds):
        return None
    return times


def valid_level(rows, col, start, end, expected):
    return valid_suffix_start(rows, col, start, end, expected)


def stable_zero(rows, col, start, end):
    # No 20/80 crossings in either direction and remains low at end.
    if crossing(rows, col, start, end, LEVELS[0], 'rise') or crossing(rows, col, start, end, LEVELS[0], 'fall'):
        # Could still be a glitch that returns low; require valid low suffix from start.
        return valid_level(rows, col, start, end, 0) == start
    return valid_level(rows, col, start, end, 0) == start


def verify(run, horizon):
    sim = read(run / 'simulation.json')
    pre = read(run / 'preflight.json')
    attempt = read(run / 'attempt.json')
    require(pre['physical_pex_sha256'] == V7_PEX_SHA, 'PEX identity')
    require(attempt['preflight_sha256'] == sha(run / 'preflight.json'), 'Attempt identity')
    require(all(sha(run / n) == h for n, h in pre['outputs'].items()), 'Input hashes')
    require(sim['model_files_verified'] == attempt['model_files_verified'] == len(read(run / 'model_hashes.json')) == 319, 'Model closure')
    require(sim['status'] == 'COMPLETED' and sim['returncode'] == 0 and not sim['errors'], 'Incomplete simulator receipt')
    require(all(math.isclose(sim[k], horizon, abs_tol=1e-5) for k in ('simulation_ns', 'currents_end_ns')), 'Incomplete horizon')
    for n, k in [('waveform.dat', 'waveform_sha256'), ('currents.dat', 'currents_sha256'), ('ngspice.log', 'log_sha256')]:
        require(sha(run / n) == sim[k], 'Output identity: ' + n)
    return sim


def load_trace(run):
    from integrated_analyzer import observers
    replay = observers(REFERENCE)
    trace, t, signals = compact.nominal.observations(run)
    return replay, trace, t, signals


def addr_transition(rows, cols, target, programmed_offset_ps, run):
    rise_ns = target['rise_ns']
    # ADDR0 falls before CLK rise for setup_fall.
    begin = (target['control_start_ns'] - 1.0) * 1e-9
    end = (rise_ns + 1.0) * 1e-9
    clk = edge(rows, 1, (rise_ns - .1) * 1e-9, (rise_ns + .2) * 1e-9, 'rise')
    # Public pins are ideal PWL voltage sources. Q probes are registered outputs.
    def source(pin):
        prefix = f'V_{pin} {pin} 0 PWL('
        line, = [v for v in (run / 'bench.spice').read_text().splitlines() if v.startswith(prefix)]
        tokens = line[len(prefix):].rstrip(')').split()
        points = [(float(x[:-1])*1e-9, float(y)) for x,y in zip(tokens[::2],tokens[1::2],strict=True)
                  if x.endswith('n')]
        require(len(points)*2 == len(tokens) and all(a[0]<b[0] for a,b in zip(points,points[1:])), 'PWL')
        return points
    addr0 = edge(source('ADDR0'), 1, begin, end, 'fall')
    addr1_ok = stable_zero(source('ADDR1'), 1, begin, end)
    if addr0 is None or clk is None:
        return None, clk, addr0, addr1_ok
    measured_setup_ps = (clk[1] - addr0[1]) * 1e12
    # programmed offset is relative to rise_ns: transition at rise_ns + offset/1000.
    # expected setup = clk_50 - transition_50 = (rise_ns - (rise_ns + offset/1000)) * 1000 = -offset_ps
    expected_setup_ps = -programmed_offset_ps
    require(abs(measured_setup_ps - expected_setup_ps) <= 1, 'ADDR source/clock mismatch')
    return dict(address_reference='ideal_public_PWL', data_crossings_s=addr0, clock_crossings_s=clk,
                measured_setup_ps=measured_setup_ps, expected_setup_ps=expected_setup_ps,
                programmed_offset_ps=programmed_offset_ps), clk, addr0, addr1_ok


def check_deck(run, plan):
    deck = (run / 'bench.spice').read_text()
    lines = deck.splitlines()
    libs = [line.split()[-1].lower() for line in lines if line.lower().startswith('.lib ')]
    require(libs == ['ff'], 'Deck corner')
    require(plan['stop_ns'] == 305.5, 'Stop time')
    tran = [line for line in lines if line.lower().startswith('tran ')]
    require(len(tran) == 1 and '305.5n' in tran[0], 'Tran stop')
    # Validate PWLs exist
    require(any(line.startswith('V_ADDR0 ') for line in lines), 'Missing V_ADDR0')
    require(any(line.startswith('V_ADDR1 ') for line in lines), 'Missing V_ADDR1')
    # Validate ADDR1 stable 0 in target window (107-167ns in this schedule)
    for line in lines:
        if line.startswith('V_ADDR1 '):
            require('107.00000n 1.8 107.05000n 0.0 167.00000n 0.0 167.05000n 1.8' in line,
                    'ADDR1 not stable in target window')
        if line.startswith('V_ADDR0 '):
            # ensure transition around programmed point exists
            off = plan['programmed_offset_ps']
            t = 130.0 + off / 1000.0
            stamp = f'{t:.5f}n'
            require(stamp in line, f'ADDR0 programmed transition missing: {stamp}')
    # probe nodes present
    save = '\n'.join(line for line in lines if line.lower().startswith('.save') or line.startswith('+'))
    for node in ('v(xdut.pnode5464)', 'v(xdut.pnode5502)'):
        require(node in save or node in deck, f'Missing save node {node}')


def read_check(trace, cycle, run):
    # Use the nominal functional path for partial transitions (no invented timing arcs).
    if cycle["kind"] == "prime":
        return compact.nominal.read_metrics(trace, cycle, compact.nominal.Results(run))
    changed = cycle['expected'] ^ cycle['previous_word']
    metrics_cycle = cycle if changed == 255 else dict(cycle, kind='prime')
    good, detail = compact.nominal.read_metrics(trace, metrics_cycle, compact.nominal.Results(run))
    start, end = detail['clk_fall50_s'], detail['observation_end_s']
    for bit, obs in enumerate(detail['bits']):
        if changed & (1 << bit):
            marks = edge(trace.rows, bit+2, start, end, 'rise' if obs['expected'] else 'fall')
            valid = (marks is not None and obs['transition'] is not None
                     and obs['local_capture_s'] <= marks[0] and obs['data_valid_since_s'] <= marks[-1]+1e-15)
        else:
            valid = obs['data_valid_since_s'] == start and obs['q_valid_since_s'] == obs['local_capture_s']
        obs['expected_change'] = bool(changed & (1 << bit))
        obs['behavior_verified'] = bool(valid)
        good = good and valid
    return good, detail


def audit(run):
    import numpy as np
    run = run.resolve()
    plan = read(run / 'schedule.json')
    sim = verify(run, plan['stop_ns'])
    replay, trace, t, signals = load_trace(run)
    from analyze_phase3_integrated_ss import high_phase
    from run_phase3_eco_pex import protocol_checks
    from review_phase3_bus_ss import CONTROL_OFF, bounded_current, currents, le

    cycles = plan['cycles']
    target = cycles[plan['target_cycle']]
    require(plan['timing_kind'] == 'setup_fall', 'Timing kind')
    require(plan['target_pin'] == 'ADDR0', 'Target pin')
    require(plan['target_cycle'] == 6 and target['cycle'] == 6, 'Target cycle')
    require(target['kind'] == 'read' and target['row'] == 0, 'Target read row')
    require(target['expected'] == 0 and target['previous_word'] == 255, 'Target words')
    require(plan['expected_row'] == 0 and plan['alternate_row'] == 1, 'Rows')
    require(plan['expected_target_word'] == 0 and plan['alternate_target_word'] == 255, 'Word contract')
    check_deck(run, plan)

    rows, cols = trace.rows, trace.cols
    require(cols.get('_85_.Q') is not None and cols.get('_86_.Q') is not None, 'ADDR probe columns')
    crossing_receipt, clk, addr0_edge, addr1_ok = addr_transition(rows, cols, target, plan['programmed_offset_ps'], run)
    gates = {
        'effective_stimulus': crossing_receipt is not None and addr1_ok,
        'addr1_stable_zero': bool(addr1_ok),
    }

    # Protocol checks independent of target cycle.
    protocol = protocol_checks(rows, cols, cycles)
    gate_checks = [p for p in protocol if p.get('scope') != 'diagnostic' and p.get('cycle') != target['cycle']]
    gates['independent_protocol'] = bool(gate_checks) and all(p['status'] == 'PASS' for p in gate_checks)
    target_proto = [p for p in protocol if p.get('cycle') == target['cycle'] and p.get('scope') != 'diagnostic']

    # Control/address/wordline phases. Target cycle gets dedicated treatment.
    phases = {c['cycle']: high_phase(rows, cols, c) for c in cycles}
    gates['independent_control_wordlines'] = all(
        all(phases[c['cycle']][k] for k in ('wl_ok', 'mode_ok', 'address_ok'))
        for c in cycles if c['cycle'] != target['cycle'] and c['kind'] != 'idle'
    )
    # Idle cycles: wl/mode/address should still be sane.
    gates['idle_phases'] = all(
        all(phases[c['cycle']][k] for k in ('wl_ok', 'mode_ok', 'address_ok'))
        for c in cycles if c['kind'] == 'idle'
    )

    # Dedicated target-cycle assessment.
    tp = phases[target['cycle']]
    target_addr_obs = tp.get('observed_address')
    target_wl_active = tp.get('active_wordlines', [])
    # For +500ps the address may move during high phase; accept observed linkage to decoded row0 or row1.
    target_addr_linked_row0 = (target_addr_obs == '0x0' and target_wl_active == [0])
    target_addr_linked_row1 = (target_addr_obs == '0x1' and target_wl_active == [1])
    gates['target_address_or_wl_observed'] = bool(target_wl_active) and target_addr_obs is not None
    gates['target_mode_ok'] = bool(tp.get('mode_ok'))
    gates['target_protocol'] = all(p['status'] == 'PASS' for p in target_proto)

    # Retention of all writes.
    pins = read(run / 'internals.json')['probes']['columns']
    retention = {}
    for c in cycles:
        if c['kind'] != 'write':
            continue
        later = next((x for x in cycles[c['cycle'] + 1:] if x['kind'] == 'write' and x['row'] == c['row']), None)
        end = later['control_start_ns'] - .1 if later else plan['stop_ns'] - .2
        for b in range(8):
            cell = pins[str(b)]['voltages']['cells'][str(c['row'])]
            expected = (c['expected'] >> b) & 1
            item = replay.state_range(t, signals, cell, c['fall_ns'] + .55, end, expected)
            item['verdict'] = replay.result_range(item)
            retention[f"{c['cycle']}:{b}"] = item
    gates['all_write_retention'] = all(v['verdict'] == 'PASS' for v in retention.values())

    # Read/prime checks.
    reads = {}
    target_read_good = False
    target_detail = None
    alt_prime_detail = None
    for c in cycles:
        if c['kind'] not in ('read', 'prime'):
            continue
        if c['cycle'] == 5:
            # Alternate row1 0xFF prime: internal witnesses, no measure_word.
            good, detail = witness_prime_row1_ff(trace, rows, cols, c, plan)
            alt_prime_detail = detail
            reads[str(c['cycle'])] = detail
            gates['alt_prime_row1_ff_witness'] = bool(good)
            continue
        observed = c
        if c['cycle'] == target['cycle'] and target_addr_linked_row1:
            observed = dict(c, row=1, expected=plan['alternate_target_word'])
        good, detail = read_check(trace, observed, run)
        detail = dict(detail)
        detail['pass'] = bool(good)
        reads[str(c['cycle'])] = detail
        if c['cycle'] == target['cycle']:
            target_read_good = bool(good)
            target_detail = detail
        else:
            gates[f'read_{c["cycle"]}'] = bool(good)

    # Target ownership / quiet current.
    if target_detail is None:
        gates['target_read_ownership'] = False
        gates['target_quiet_current'] = False
    else:
        blank = [le(cols['v(HOST_WEAK_EN)'], CONTROL_OFF)]
        for b in range(8):
            host, _, weak = currents(cols, b, False)
            blank += bounded_current(host) + bounded_current(weak)
        gates['target_read_ownership'] = bool(trace.through(target_detail['clk_fall50_s'] * 1e9,
                                                             target_detail['observation_end_s'] * 1e9, blank))
        # explicit quiet current <= 50uA check
        arr = np.asarray(rows)
        start = target_detail['clk_fall50_s'] * 1e9
        end = target_detail['observation_end_s'] * 1e9
        mask = (t >= start) & (t <= end)
        quiet_max_ua = 0.0
        if np.any(mask):
            for b in range(8):
                host, _, weak = currents(cols, b, False)
                for spec in (host, weak):
                    quiet_max_ua = max(quiet_max_ua, float(np.max(np.abs(arr[mask, spec])) * 1e6))
        gates['target_quiet_current'] = quiet_max_ua <= 50.0
        target_detail['quiet_max_ua'] = quiet_max_ua

    # Target pass semantics.
    # For the selected read itself we require the observed read metrics to pass.
    # Address/WL linkage is reported and must be coherent (observed), but generic address_ok is not forced.
    gates['target_read_metrics'] = bool(target_read_good)
    gates['target_row0_selected'] = bool(target_addr_linked_row0)
    gates['target_row1_selected'] = bool(target_addr_linked_row1)
    # pass means row0 was selected and read verified. If row1 was selected (address moved too late / wrong), that's a FAIL.
    target_pass = bool(target_read_good and target_addr_linked_row0)
    old_state = bool(target_addr_linked_row1 and alt_prime_detail and alt_prime_detail.get('pass_') and target_read_good)

    status = classify(all(gates.get(k, False) for k in gates if k not in ('target_row1_selected', 'target_row0_selected')),
                      target_pass, old_state)
    result = dict(
        status=status,
        candidate=V7_PEX_SHA,
        signoff_achieved=False,
        qualification='DIAGNOSTIC_ONLY',
        timing_kind=plan['timing_kind'],
        target_pin=plan['target_pin'],
        programmed_offset_ps=plan['programmed_offset_ps'],
        expected_row=plan['expected_row'],
        alternate_row=plan['alternate_row'],
        expected_target_word=plan['expected_target_word'],
        alternate_target_word=plan['alternate_target_word'],
        gates=gates,
        target_phase=tp,
        addr_crossing=crossing_receipt,
        addr0_crossings_ns=[x * 1e9 for x in addr0_edge] if addr0_edge else None,
        clk_crossings_ns=[x * 1e9 for x in clk] if clk else None,
        alt_prime_row1_ff=alt_prime_detail,
        target_read=target_detail,
        reads=reads,
        retention={k: v['verdict'] for k, v in retention.items()},
        retention_detail=retention,
        protocol=protocol,
        target_protocol=target_proto,
        elapsed_s=sim['elapsed_s'],
        simulation_sha256=sha(run / 'simulation.json'),
        preflight_sha256=sha(run / 'preflight.json'),
        observer_sha256=sha(Path(__file__).resolve()),
        waveform_sha256=sim['waveform_sha256'],
        currents_sha256=sim['currents_sha256'],
    )
    return result


def witness_prime_row1_ff(trace, rows, cols, cycle, plan):
    """Witness prime/read of row1=0xFF using internal capture/address/wl/ownership, no measure_word."""
    import numpy as np
    from analyze_phase3_integrated_ss import high_phase
    from phase3_rc_characterization import crossing, valid_suffix_start, at
    from review_phase3_bus_ss import CONTROL_OFF, bounded_current, currents, le

    phase = high_phase(rows, cols, cycle)
    addr_ok = phase.get('address_ok')
    wl_ok = phase.get('wl_ok')
    mode_ok = phase.get('mode_ok')
    obs_addr = phase.get('observed_address')

    rise = cycle['rise_ns'] * 1e-9
    fall = cycle['fall_ns'] * 1e-9
    end = cycle['calibration']['weak_on_ns'] * 1e-9
    # local clock capture edges for all bits
    local_clocks = ('_33_.Y', *(f'_{59 + bit}_.Y' for bit in range(1, 8)))
    captures = []
    for bit, clk_name in enumerate(local_clocks):
        marks = crossing(rows, cols[clk_name], fall, end, 0.9, 'rise')
        captures.append(marks[0] if len(marks) == 1 else None)
    all_captured = all(c is not None for c in captures)

    # internal D/Q/sense capture witnesses for row1=0xFF.
    bit_details = []
    for bit in range(8):
        expected = (cycle['expected'] >> bit) & 1
        q_col = cols['_75_.Q' if bit == 0 else f'_{87 + bit}_.A']
        d_col = cols[f'_{75 + bit}_.D']
        sense_col = cols[f'_{43 - bit}_.A1']
        cap = captures[bit]
        if cap is None:
            bit_details.append(dict(bit=bit, pass_=False, reason='no_capture'))
            continue
        sense = at(rows, cap, sense_col)
        d = at(rows, cap, d_col)
        # q valid after capture through end
        q_valid = valid_suffix_start(rows, q_col, cap, end, expected)
        d_ok = (d >= 1.44) if expected else (d <= 0.36)
        sense_ok = (sense >= 1.44) if expected else (sense <= 0.36)
        q_ok = q_valid is not None
        bit_details.append(dict(bit=bit, expected=expected, capture_ns=cap * 1e9,
                                sense_v=sense, d_v=d, q_valid_since_ns=None if q_valid is None else q_valid * 1e9,
                                d_ok=d_ok, sense_ok=sense_ok, q_ok=q_ok,
                                pass_=bool(d_ok and sense_ok and q_ok)))
    bits_ok = all(b['pass_'] for b in bit_details)

    # ownership/quiet current during observation window
    blank = [le(cols['v(HOST_WEAK_EN)'], CONTROL_OFF)]
    for b in range(8):
        host, _, weak = currents(cols, b, False)
        blank += bounded_current(host) + bounded_current(weak)
    ownership_ok = bool(trace.through(fall * 1e9, end * 1e9, blank))

    # Require a stable 0xFF suffix on the public bus as well.
    bus_ok = True
    for bit in range(8):
        expected = (cycle['expected'] >> bit) & 1
        v = valid_suffix_start(rows, bit + 2, fall, end, expected)
        if v is None:
            bus_ok = False
            break

    ok = bool(addr_ok and wl_ok and mode_ok and obs_addr == '0x1' and all_captured and bits_ok and ownership_ok and bus_ok)
    detail = dict(cycle=cycle['cycle'], kind=cycle['kind'], row=cycle['row'], expected=cycle['expected'],
                  observed_address=obs_addr, wl_ok=wl_ok, mode_ok=mode_ok, address_ok=addr_ok,
                  all_captured=all_captured, bits=bit_details, bits_ok=bits_ok,
                  ownership_ok=ownership_ok, bus_ok=bus_ok, pass_=ok)
    return ok, detail


def regression():
    # classification
    require([classify(*a) for a in [(True, True, False), (True, False, True), (True, False, False), (False, True, False)]]
            == ['PASS', 'FAIL', 'INCONCLUSIVE', 'INCONCLUSIVE'], 'Classification')
    # synthetic edge detection
    rows = [(i * 1e-12, 0.0, 0.0) for i in range(100)]
    # make a clean fall on col 1 from 1.8 to 0 between 1ns and 2ns
    for i, r in enumerate(rows):
        t = i * 0.05e-9
        v = 1.8 if t < 1e-9 else (0.0 if t > 1.05e-9 else 1.8 - (t - 1e-9) / 0.05e-9 * 1.8)
        rows[i] = (t, v, 0.0)
    e = edge(rows, 1, 0.5e-9, 2e-9, 'fall')
    require(e is not None and len(e) == 3 and e[0] < e[1] < e[2], 'Synthetic fall edge')
    require(edge(rows, 1, 0.5e-9, 2e-9, 'rise') is None, 'No rise')
    # stable zero
    rows2 = [(i * 1e-9, 0.0, 0.0) for i in range(10)]
    require(stable_zero(rows2, 1, 0.0, 9e-9), 'Stable zero')
    rows3 = [(i * 1e-9, 0.0, 0.0) for i in range(10)]
    rows3[5] = (5e-9, 1.0, 0.0)
    require(not stable_zero(rows3, 1, 0.0, 9e-9), 'Glitch not stable zero')
    return dict(status='PASS_OFFLINE_REGRESSION', observer_sha256=sha(Path(__file__).resolve()),
                classification=True, synthetic_edge=True, stable_zero=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['regression']:
        print(regression())
    elif len(sys.argv) == 3 and sys.argv[1] == 'audit':
        run = Path(sys.argv[2]).resolve()
        out = run / 'a2-observation.json'
        require(not out.exists(), f'Preserve existing observation: {out}')
        result = audit(run)
        write(out, result)
        print(result['status'], out)
    elif len(sys.argv) == 2 and sys.argv[1] == 'verify-only':
        # no-op placeholder
        pass
    else:
        raise SystemExit('Use regression | audit <run>')

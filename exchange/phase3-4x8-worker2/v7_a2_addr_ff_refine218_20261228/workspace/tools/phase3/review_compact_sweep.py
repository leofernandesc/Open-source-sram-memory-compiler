"""Review sealed compact-sweep results without launching the simulator."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import hashlib
import json
import math
from pathlib import Path


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify(directory, files):
    for name, expected in files.items():
        if digest(directory / name) != expected:
            raise ValueError(f'Hash mismatch: {directory / name}')


def read_vectors(path, signals):
    with path.open() as stream:
        header = stream.readline().lower().split()
        wanted = ['time', *signals]
        indices = [header.index(signal.lower()) for signal in wanted]
        vectors = {name: [] for name in wanted}
        for line in stream:
            fields = line.split()
            if not fields:
                continue
            if len(fields) != len(header):
                raise ValueError('Incomplete waveform sample')
            for name, index in zip(wanted, indices):
                vectors[name].append(float(fields[index]))
    time = vectors.pop('time')
    if (len(time) < 3 or any(a >= b for a, b in zip(time, time[1:]))
            or not all(math.isfinite(v) for values in (time, *vectors.values()) for v in values)):
        raise ValueError('Invalid waveform time axis or sample')
    return time, vectors


def interpolate(time, data, t):
    j = bisect_left(time, t)
    if j < len(time) and time[j] == t:
        return data[j]
    if not 0 < j < len(time):
        raise ValueError('Timestamp outside waveform')
    return data[j-1] + (data[j]-data[j-1]) * (t-time[j-1]) / (time[j]-time[j-1])


def validity_witness(time, data, rise, capture, state, vdd):
    if not time[0] <= rise < capture <= time[-1]:
        return None
    first, last = bisect_right(time, rise), bisect_left(time, capture)
    if last - first < 3:
        return None
    values = [interpolate(time, data, rise), *data[first:last], interpolate(time, data, capture)]
    extreme = min(values) if state else max(values)
    if (state and extreme < .8*vdd) or (not state and extreme > .2*vdd):
        return None
    return dict(clk_rise50_s=rise, capture_s=capture, native_samples=last-first,
                extreme_v=extreme, extreme_kind='minimum' if state else 'maximum',
                threshold_v=(.8 if state else .2)*vdd)


def edge_slew(time, data, start, vdd, direction):
    first = max(0, bisect_left(time, start)-1)
    last = min(len(time)-1, bisect_right(time, start+.35e-9))
    thresholds = (.2*vdd, .8*vdd) if direction == 'rise' else (.8*vdd, .2*vdd)
    edges = []
    for threshold in thresholds:
        found = []
        for j in range(first, last):
            a, b = data[j:j+2]
            crosses = a < threshold <= b if direction == 'rise' else a > threshold >= b
            if crosses:
                cross = time[j]+(threshold-a)*(time[j+1]-time[j])/(b-a)
                if cross >= start-1e-15:
                    found.append(cross)
        if len(found) != 1:
            raise ValueError(f'Expected one {direction} crossing at {threshold} V near {start} s')
        edges.extend(found)
    if not edges[0] < edges[1]:
        raise ValueError('Slew crossings out of order')
    return {'first_crossing_s': edges[0], 'last_crossing_s': edges[1],
            'effective_slew_ps': (edges[1]-edges[0])*1e12}


def review(batch, case):
    manifest_path = batch / 'manifest.json'
    entry = load(manifest_path)['cases'][case]
    run = batch / case / entry['corner']
    verify(run, {'preflight.json': entry['preflight_sha256']})
    verify(run, load(run/'preflight.json')['outputs'])
    receipt_path = run/'receipt.json'
    receipt = load(receipt_path)
    if receipt['candidate'] != load(manifest_path)['physical_pex_sha256']:
        raise ValueError('PEX identity mismatch')
    verify(run, receipt['files'])
    sim = load(run/'simulation.json')
    if sim['status'] != 'COMPLETED' or sim['waveform_sha256'] != receipt['files']['waveform.dat']:
        raise ValueError('Waveform receipt mismatch')

    plan = load(run/'schedule.json')
    cycles = {c['cycle']: c for c in plan['cycles']}
    reads = load(run/'observations.json')['reads']
    report = load(run/'analysis.json')
    rows = report['measurements']
    margins = {(r['cycle'], r['bit']): r for r in rows if r['metric'] == 'tOUT_SETUP'}
    columns = load(run/'internals.json')['probes']['columns']
    raw = {int(bit): c['voltages']['mux_sa'] for bit, c in columns.items()}
    pins = ('CLK', 'CSb', 'OEb', 'WEb')
    time, vectors = read_vectors(run/'waveform.dat', [*(f'v({p})' for p in pins), *raw.values()])
    vdd = plan['conditions']['vdd_v']

    for row in rows:
        if row['metric'] != 'tREAD_INTERNAL' or row['value'] is not None:
            continue
        cycle, bit = row['cycle'], row['bit']
        read = reads[str(cycle)]
        lane = next(lane for lane in read['bits'] if lane['bit'] == bit)
        margin = margins[cycle, bit]
        if (margin['status'] != 'PASS' or margin['bound'] != 'lower'
                or not lane['internal_capture_verified'] or lane['expected'] != row['logic_state']):
            continue
        probe = raw[bit]
        witness = validity_witness(time, vectors[probe], read['clk_rise50_s'],
                                   lane['local_capture_s'], lane['expected'], vdd)
        if witness:
            row.update(classification='ALREADY_VALID', transition_classification='NO_TRANSITION',
                       reason='DOUT_RAW continuously valid at CLK50 through local capture; no resolution latency',
                       validity_witness=dict(witness, vector=probe))

    slews = []
    for c in cycles.values():
        events = [('CLK', direction, c[event], plan['clock_slew_ps'])
                  for direction, event in (('rise', 'rise_ns'), ('fall', 'fall_ns'))
                  if c[event]+.35 < plan['stop_ns']]
        if c['kind'] == 'output':
            pin = c['control']
            disable = 'fall' if pin == 'WEb' else 'rise'
            enable = 'rise' if disable == 'fall' else 'fall'
            events += [(pin, disable, c['disable_ns'], 50), (pin, enable, c['enable_ns'], 50)]
        for pin, direction, start, programmed in events:
            slew = edge_slew(time, vectors[f'v({pin})'], start*1e-9, vdd, direction)
            slews.append(dict(slew, cycle=c['cycle'], pin=pin, transition=direction,
                              programmed_ramp_ps=programmed, thresholds_pct=[20, 80]))
    counts = Counter(r.get('classification', r['status']) for r in rows)
    return dict(report, review_revision=1, case=case, coverage=dict(counts), slews=slews,
                waveform_samples=len(time), source_sha256={
                    'manifest': digest(manifest_path), 'receipt': digest(receipt_path),
                    'analysis': receipt['files']['analysis.json'], 'waveform': sim['waveform_sha256']})


def nominal_review(batch, case):
    case_entry = load(batch/'manifest.json')['cases'][case]
    baseline = load(batch/case/case_entry['corner']/'schedule.json')
    comparisons = {}
    for corner in ('TT', 'SS', 'FF'):
        run = batch/'source'/corner
        receipt_path = run/'receipt.json'
        receipt = load(receipt_path)
        verify(run, {name: receipt['files'][name] for name in
                     ('schedule.json', 'observations.json', 'waveform.dat', 'simulation.json')})
        sim = load(run/'simulation.json')
        if (receipt['physical_pex_sha256'] != load(batch/'manifest.json')['physical_pex_sha256']
                or sim['status'] != 'COMPLETED'
                or sim['waveform_sha256'] != receipt['files']['waveform.dat']):
            raise ValueError(f'Invalid nominal receipt: {corner}')
        plan = load(run/'schedule.json')
        cycles = plan['cycles']
        paired = list(zip(cycles, baseline['cycles'], strict=True))
        keys = ('cycle', 'kind', 'row', 'expected', 'previous_word', 'initial_contents',
                'rise_ns', 'fall_ns', 'energy_ref', 'write_cycle', 'readback_cycle')
        same_operation_sequence = all(all(a.get(k) == b.get(k) for k in keys) for a, b in paired)
        write_offsets = {
            key: sorted({round(c[key]-c['rise_ns'], 6) for c in cycles if c['kind']=='write'})
            for key in ('control_start_ns', 'host_payload_ns', 'host_enable_ns', 'host_off_ns')
        }
        time, vectors = read_vectors(run/'waveform.dat', ['v(CLK)'])
        slew = [edge_slew(time, vectors['v(CLK)'], c[event]*1e-9,
                         plan['conditions']['vdd_v'], direction)['effective_slew_ps']
                for c in cycles for direction, event in (('rise', 'rise_ns'), ('fall', 'fall_ns'))
                if c[event]+.35 < plan['stop_ns']]
        reads = load(run/'observations.json')['reads']
        comparisons[corner] = dict(receipt_status=receipt['status'],
            receipt_sha256=digest(receipt_path), waveform_sha256=sim['waveform_sha256'],
            same_planned_operation_sequence=same_operation_sequence, conditions=plan['conditions'],
            nominal_energy_window=plan['energy_window'], revised_energy_window=baseline['energy_window'],
            nominal_write_offsets_ns=write_offsets,
            clk_programmed_ramp_ps=plan['conditions']['slew_ps'],
            clk_effective_slew_ps_range=[min(slew), max(slew)],
            verifies_whole_fixture_equivalence=False,
            read_words={str(c['cycle']): reads[str(c['cycle'])]['word_verification']
                        for c in cycles if c['kind']=='read'})
    return comparisons


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch', required=True, type=Path)
    parser.add_argument('--case', required=True)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--compare-nominal', action='store_true')
    args = parser.parse_args()
    batch, out = args.batch.resolve(), args.out.resolve()
    if out.is_relative_to(batch):
        parser.error('Use a derived output path outside the sealed batch')
    report = review(batch, args.case)
    if args.compare_nominal:
        report['nominal_comparison'] = nominal_review(batch, args.case)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(report['coverage'])


if __name__ == '__main__':
    main()

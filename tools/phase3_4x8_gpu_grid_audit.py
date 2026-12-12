#!/usr/bin/env python3
"""Diagnostic comparison on both native time grids, preserving the sealed full-run receipts."""
import collections
import re
from pathlib import Path

import numpy as np

from phase3_4x8_supervisor import GPU, read, require, sha, write

CPU = GPU / 'sram4x8-ss-full-recovery-cpu-20261206'
CANDIDATE = GPU / 'sram4x8-ss-full-pivot001-20261208'
RECEIPT = 'comparison-receipt.json'
OUTPUT = CANDIDATE / 'grid-profile-diagnostic.json'


def verified(folder):
    result = read(folder / RECEIPT)
    require(result['model_files_verified'] == 319, 'Incomplete model verification')
    require(all(sha(folder / name) == digest for name, digest in result['hashes'].items()), 'Sealed evidence changed')
    with (folder / 'waveform.dat').open() as stream:
        names = stream.readline().split()
    waveform = np.loadtxt(folder / 'waveform.dat', skiprows=1, ndmin=2)
    require(waveform.shape[1] == 47 and np.isfinite(waveform).all(), 'Invalid waveform')
    require(np.all(np.diff(waveform[:, 0]) > 0) and waveform[0, 0] == 0 and abs(waveform[-1, 0] - 166.95e-9) < 1e-15, 'Incomplete or unordered waveform')
    return result, names, waveform


def compare(names, reference, candidate):
    require(reference[0, 0] >= candidate[0, 0] and reference[-1, 0] <= candidate[-1, 0], 'Interpolation would extrapolate')
    result = {}
    for kind, atol, count in [('v', 1e-8, 22), ('i', 1e-12, 24)]:
        cols = [i for i, name in enumerate(names) if name.startswith(kind + '(')]
        require(len(cols) == count, 'Unexpected vector count')
        interpolated = np.column_stack([np.interp(reference[:, 0], candidate[:, 0], candidate[:, i]) for i in cols])
        delta = np.abs(interpolated - reference[:, cols])
        scaled = delta / (atol + 1e-4 * np.abs(reference[:, cols]))
        row, column = np.unravel_index(scaled.argmax(), scaled.shape)
        result[kind] = {'max_abs': float(delta.max()), 'max_scaled': float(scaled.max()),
                        'fraction_above_tolerance': float(np.mean(scaled > 1)),
                        'worst_vector': names[cols[column]], 'worst_time_ns': float(reference[row, 0] * 1e9)}
    return result


def audit():
    cpu, names, ref = verified(CPU)
    gpu, other_names, wave = verified(CANDIDATE)
    require(names == other_names and sha(CPU / 'model_hashes.json') == sha(CANDIDATE / 'model_hashes.json'), 'Vector or model identity mismatch')
    for key in ('bench.spice', 'binding.spice', 'fabric.spice', 'probes.json', 'events.json'):
        require(sha(CPU / key) == sha(CANDIDATE / key), f'Input mismatch: {key}')
    compare_both = {'gpu_on_cpu': compare(names, ref, wave), 'cpu_on_gpu': compare(names, wave, ref)}
    ce, ge = cpu['events'], gpu['events']
    require(len(ce) == len(ge) and all((a['cycle'], a['expected']) == (b['cycle'], b['expected']) for a, b in zip(ce, ge)), 'Event identity mismatch')
    pairs = [(a, b) for x, y in zip(ce, ge) for a, b in zip(x['bits'], y['bits'])]
    require(len(pairs) == 16 and all((a['bit'], a['data_bit']) == (b['bit'], b['data_bit']) and a['host_quiet'] and b['host_quiet'] for a, b in pairs), 'Bit or ownership mismatch')
    timing = {key: max(abs(a[key] - b[key]) for a, b in pairs) for key in ('tdis_upper_ps', 'ten_upper_ps')}
    timing['control_edge_max_delta_ps'] = max(abs(a[key] - b[key]) * 1000 for a, b in zip(ce, ge) for key in ('disable_50_ns', 'enable_50_ns'))
    log = (CANDIDATE / 'ngspice.log').read_text()
    rows = re.findall(r'PROFILE solve=(\d+) phase=(\d+) prepare_s=(\S+) factor_s=(\S+) solve_copy_s=(\S+)', log)
    sub = re.findall(r'OPTIMIZED solve=(\d+) solve_transfer_s=(\S+) residual_s=(\S+)', log)
    require([int(row[0]) for row in rows] == [int(row[0]) for row in sub] == list(range(gpu['solves'])), 'Incomplete timing evidence')
    total = np.asarray([row[2:] for row in rows], dtype=float).sum(axis=0)
    subtotals = np.asarray([row[1:] for row in sub], dtype=float).sum(axis=0)
    require(np.isfinite(total).all() and np.isfinite(subtotals).all() and (total >= 0).all() and (subtotals >= 0).all(), 'Invalid timing evidence')
    record = {'qualification': 'DIAGNOSTIC_ONLY', 'status': 'INTERPOLATED_TOLERANCE_EXCEEDED' if any(m['max_scaled'] > 1 for direction in compare_both.values() for m in direction.values()) else 'INTERPOLATED_TOLERANCE_MET_DIAGNOSTIC_ONLY',
              'controlled_electrical_equivalence': False, 'campaign_speedup_valid': False, 'gpu_official_weight': 0,
              'source_receipts': {'cpu': sha(CPU / RECEIPT), 'gpu': sha(CANDIDATE / RECEIPT)}, 'auditor_sha256': sha(Path(__file__)),
              'native_samples': [len(ref), len(wave)], 'comparison': compare_both, 'event_deltas_ps': timing,
              'profile_s': {'prepare': float(total[0]), 'factorization': float(total[1]), 'solve_copy_and_local_residual': float(total[2]), 'solve_transfer': float(subtotals[0]), 'local_residual': float(subtotals[1]), 'outside_profile': float(gpu['wall_s'] - total.sum()), 'cpu_total': cpu['wall_s'], 'gpu_total': gpu['wall_s']},
              'phase_counts': dict(collections.Counter(row[1] for row in rows)), 'max_backward_error': gpu['max_backward_error']}
    if OUTPUT.exists():
        require(read(OUTPUT) == record, 'Existing grid diagnostic differs')
    else:
        write(OUTPUT, record)
    print(record['status'], sha(OUTPUT), record['event_deltas_ps'], record['profile_s'])


if __name__ == '__main__':
    audit()

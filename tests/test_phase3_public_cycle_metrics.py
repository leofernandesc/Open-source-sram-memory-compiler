import io
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from phase3_public_cycle_metrics import measure
from phase6_public_fixture import PUBLIC_MEASURE_VECTORS, audit_samples, make_deck


class PublicMeasurementTests(unittest.TestCase):
    def test_native_read_plateau_and_cycle_energy(self):
        _, plan = make_deck(8, 'TT', [7], 'klu', diagnostic=True)
        plan['gate_groups'] = [[i] for i in range(11, 19)]
        plan['row_groups'] = [[i] for i in range(19, 27)]
        plan['public_measure_vectors'] = PUBLIC_MEASURE_VECTORS
        plan['vectors'].extend(PUBLIC_MEASURE_VECTORS)
        ns = np.linspace(0, 90, 3601)
        samples = np.zeros((len(ns), len(plan['vectors']) + 1))
        samples[:, 0] = ns * 1e-9
        samples[:, 11:19] = 1.8
        samples[:, -2] = 1.8
        samples[:, -1] = -.001
        for cycle in plan['cycles']:
            rise = cycle['rise_ns']
            clk = np.clip((ns - rise) / .05, 0, 1) * (ns <= rise + 10)
            samples[:, -6] += 1.8 * clk
            active = (ns >= rise - 3) & (ns < rise + 16)
            if cycle['operation'] != 'idle':
                samples[(clk > .9), 19 + cycle['address']] = 1.8
            if cycle['operation'] == 'idle':
                samples[active, 2] = 1.8
            if cycle['operation'] == 'write':
                samples[active, 1] = 1.8
            if cycle['operation'] == 'read':
                samples[active, -3] = 1.8
                active &= ns >= rise + 11
                samples[active, 11:19] = 0
            for bit in range(8):
                samples[active, 3 + bit] = ((cycle['expected'] >> bit) & 1) * 1.8
        header = 'time ' + ' '.join(plan['vectors'])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'waveform.dat'
            np.savetxt(path, samples, header=header, comments='')
            metrics = measure(path, plan)
            with path.open() as stream:
                overlap, cycles = audit_samples(stream, {'depth': 8}, plan)
        self.assertFalse(overlap)
        self.assertTrue(all(cycle['pass'] for cycle in cycles))
        self.assertEqual(len(metrics), 4)
        for item in metrics:
            self.assertAlmostEqual(item['energy_pj'], 36)
        self.assertAlmostEqual(metrics[2]['observed_read_valid_upper_ns'], 10.975)
        self.assertFalse(metrics[2]['valid_from_first_observed_sample'])

    def test_dropped_public_vector_rejected(self):
        _, plan = make_deck(8, 'TT', [7], 'klu', diagnostic=True)
        plan['public_measure_vectors'] = PUBLIC_MEASURE_VECTORS
        stream = io.StringIO('time ' + ' '.join(plan['vectors']) + '\n')
        with self.assertRaisesRegex(ValueError, 'measurement vectors'):
            audit_samples(stream, {'depth': 8}, plan)


if __name__ == '__main__':
    unittest.main()

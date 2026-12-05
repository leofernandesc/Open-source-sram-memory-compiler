"""Regression coverage for native sample boundaries in ADDR matrix audits."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import phase3_p5_addr_matrix as original
import phase3_p5_addr_matrix_v3 as corrected


class AddressMatrixBoundaryTest(unittest.TestCase):
    def setUp(self):
        self.pins = {label: f'node{i}' for i, label in enumerate(corrected.WL_LABELS)}

    def waveform(self, path, *, start=128.008, target=0xAA):
        def rise(t, begin):
            return max(0., min(1.8, 1.8*(t-begin)/.05))

        with path.open('w') as stream:
            stream.write(' '.join(['time', *corrected.signals(self.pins)]) + '\n')
            times = [start + i*.025 for i in range(int((161.45-start)/.025)+1)] + [161.45]
            for t in times:
                active = t >= 150
                cycle = 150 if active else 130
                word = target if active else 0x55
                selected = 0 if active else 1
                clk = min(rise(t, cycle), 1.8-rise(t, cycle+10))
                addr = 1.8-rise(t, 147)
                values = [t*1e-9, clk, addr, 0., 0., 0., 1.8, 0., 0.,
                          *[1.8 if word & (1<<bit) else 0. for bit in range(8)],
                          *[1.8 if i == selected and cycle+.2 <= t <= cycle+10.05 else 0. for i in range(4)]]
                stream.write(' '.join(f'{v:.17g}' for v in values) + '\n')

    def test_retains_sample_before_observation_start(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'waveform.dat'
            self.waveform(path)
            with self.assertRaisesRegex(ValueError, 'Incomplete observation window'):
                original.measure(path, self.pins, 'setup', 3000, 0, 'fall')
            result = corrected.measure(path, self.pins, 'setup', 3000, 0, 'fall')
            self.assertEqual(result['status'], 'PASS')
            self.assertAlmostEqual(result['measured_offset_ps'], 3000)

    def test_never_extrapolates_missing_start(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'waveform.dat'
            self.waveform(path, start=129.008)
            with self.assertRaisesRegex(ValueError, 'Incomplete observation window'):
                corrected.measure(path, self.pins, 'setup', 3000, 0, 'fall')

    def test_does_not_hide_wrong_readback(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'waveform.dat'
            self.waveform(path, target=0x55)
            self.assertEqual(corrected.measure(path, self.pins, 'setup', 3000, 0, 'fall')['status'], 'FAIL')


if __name__ == '__main__':
    unittest.main()

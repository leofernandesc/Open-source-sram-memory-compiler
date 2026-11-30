"""Reject invalid internal diagnostic waveforms and preserve edge windows."""
import pathlib
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from phase6_decoder_check import crossing
from phase6_decoder_internal_probe import read_wave, window_crossing


class InternalProbeTests(unittest.TestCase):
    def test_window_crossing_matches_full_scan(self):
        ns = np.arange(0, 10.01, .01)
        values = np.interp(ns, [0, 4, 4.05, 7.95, 8, 10], [0, 0, 1.8, 1.8, 0, 0])
        rows = np.column_stack([ns*1e-9, values])
        for start, stop, up in [(4.02, 4.05, True), (7.95, 8, False), (0, 4.1, True)]:
            self.assertEqual(window_crossing(rows, 1, start, stop, up),
                             crossing(rows, 1, start, stop, up))
        with self.assertRaises(ValueError):
            window_crossing(rows, 1, 4.03, 5, True)

    def test_waveform_integrity(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'wave.dat'
            times = np.linspace(0, 65e-9, 6501)
            data = np.column_stack([times, np.zeros(len(times))])
            def write(rows, header='time v(xdut.node)'):
                np.savetxt(path, rows, header=header, comments='')
            write(data)
            self.assertEqual(read_wave(path, ['v(xdut.NODE)'], 8).shape, data.shape)
            write(data, 'time v(wrong)')
            with self.assertRaisesRegex(ValueError, 'columns differ'):
                read_wave(path, ['v(xdut.node)'], 8)
            for variant in [data[:-20], data[10:], data[::-1],
                            np.vstack([data[:10], data[9:]]),
                            np.column_stack([times, np.full(len(times), np.nan)]),
                            np.column_stack([times, data])]:
                with self.subTest(shape=variant.shape):
                    write(variant)
                    with self.assertRaisesRegex(ValueError, 'Invalid or incomplete'):
                        read_wave(path, ['v(xdut.node)'], 8)


if __name__ == '__main__':
    unittest.main()

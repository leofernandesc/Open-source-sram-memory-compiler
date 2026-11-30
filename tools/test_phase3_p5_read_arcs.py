"""Regression checks for public-clock timing and native DATA slew evidence."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

import phase3_p5_collect_metrics as collector
import phase3_p5_read_arcs as arcs


class EdgeTest(unittest.TestCase):
    def test_linear_falling_clock_from_fixture(self):
        times, brackets = arcs.edge_times([(10, 1.8), (10.05, 0.0)], rising=False)
        self.assertAlmostEqual(times[1], 10.025)
        self.assertAlmostEqual(times[2] - times[0], .03)
        self.assertEqual(brackets, [[10, 10.05]] * 3)

    def test_reject_recrossing_and_incomplete_rise(self):
        for trace in [[(0, 0), (1, 1.2), (2, .5), (3, 1.8)], [(0, 0), (1, 1.2)]]:
            with self.subTest(trace=trace), self.assertRaises(ValueError):
                arcs.edge_times(trace, rising=True)


@unittest.skipUnless(arcs.OUTPUT.is_file(), 'Requires sealed 4x8 v6 read evidence')
class PublicClockExportTest(unittest.TestCase):
    def test_public_rows_reproduce_native_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)/'export'
            collector.collect(out, public_clk50=True)
            with (out/'metrics.csv').open() as stream:
                rows = list(csv.DictReader(stream))
        report = json.loads(arcs.OUTPUT.read_text())
        for corner in arcs.CORNERS:
            events = report['corners'][corner]['events']
            for event in events:
                for clock in event['clocks'].values():
                    self.assertAlmostEqual(clock['fixture_to_clk50_ps'], 25, delta=.001)
                    self.assertAlmostEqual(clock['slew_ps'], 30, delta=.001)
            selection = [r for r in rows if r['corner'] == corner]
            for metric in ('tCLK_TO_DATA', 'DATA_slew'):
                samples = [r for r in selection if r['metric'] == metric]
                measured = [r for r in samples if r['value']]
                self.assertEqual(len(samples), 72)
                self.assertEqual(len(measured), 48)
                self.assertEqual(len({(r['bit'], r['polarity']) for r in measured}), 16)
                self.assertTrue(all(r['status'] == 'NOT_CHARACTERIZED'
                                    for r in samples if not r['value']))
            access = [r for r in selection if r['metric'] == 'tACCESS']
            self.assertEqual(len(access), 9)
            for row, event in zip(access, events):
                self.assertEqual(int(row['cycle']), event['cycle'])
                self.assertAlmostEqual(float(row['value']),
                                       event['word_valid_ns'] - event['clocks']['rise']['clk50_ns'])

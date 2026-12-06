import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'phase3'))
import compact_sweep as sweep
from nominal_prepare import render, waveform_sources
from phase3_transfer.archive import verify


class CompactSweepTests(unittest.TestCase):
    def test_nominal_reused_and_grid_has_no_duplicates(self):
        cases = sweep.grid()
        self.assertEqual(len(cases), 24)
        self.assertEqual(len(set(cases)), 24)
        for corner in sweep.CORNERS:
            self.assertNotIn((corner, 50, 10), cases)

    def test_stimulus_and_load_ownership(self):
        plan = sweep.plan_for(100, 20)
        points = waveform_sources(plan)
        self.assertAlmostEqual(points['CLK'][2][0] - points['CLK'][1][0], .1)
        for name, values in points.items():
            self.assertTrue(all(a[0]<b[0] for a,b in zip(values, values[1:])), name)
        for row in plan['cycles']:
            self.assertEqual(row['end_ns']-row['start_ns'], 20)
            if row['operation'] == 'write':
                self.assertEqual(row['rise_ns']-row['control_start_ns'], 5)
                self.assertEqual(row['rise_ns']-row['host_enable_ns'], 3.5)
                self.assertGreater(row['host_enable_ns'], row['start_ns'])
                self.assertLess(row['host_off_ns'], row['end_ns'])

    def test_render_replaces_multiline_sources_and_all_save_cards(self):
        plan = sweep.plan_for(25, 5)
        source = '\n'.join([
            *(f'V_{name} {name} 0 PWL(0 0\n+ obsolete 1.8)' for name in waveform_sources(plan)),
            *(f'C_PHASE3_LOAD{b} DATA{b} 0 5f' for b in range(8)),
            '.save stale', '.save more_stale', 'set wr_vecnames', 'set numdgt=7',
            'tran 10p 99n', 'wrdata waveform.dat x', 'wrdata currents.dat y',
        ])
        mock = {'phase3_rc_characterization': SimpleNamespace(PUBLIC=['v(CLK)']),
                'run_phase3_integrated_ss': SimpleNamespace(EXTRA=['i(VDD_SRC)'])}
        with patch.dict(sys.modules, mock):
            text = render(source, ['testnode'], plan)
            sweep.validate_deck(text, plan, 5, ['testnode'])
            self.assertNotIn('obsolete', text)
            self.assertNotIn('stale', text)
            self.assertEqual(text.count('set numdgt='), 1)
            with self.assertRaises(ValueError):
                sweep.validate_deck(text.replace('wrdata waveform.dat v(CLK)', 'wrdata waveform.dat'), plan, 5, ['testnode'])

    def test_hold_crossing_and_censoring(self):
        rows = [(t, v) for t, v in enumerate([1.8,1.8,1.8,1.8,0.9,0.9])]
        bound, duration = sweep.hold_window(rows, 1, .5, 4.5, True)
        self.assertFalse(bound)
        self.assertAlmostEqual(duration, 2.9)
        self.assertEqual(sweep.hold_window([(t, 0.1) for t in range(6)], 1, .5, 4.5, False),
                         (True, 4.0))
        self.assertEqual(sweep.hold_window(rows, 1, 0, 2, True), (False, None))

    def test_collect_incomplete_mock_and_verify_bundle_cache(self):
        base = sweep.ROOT / 'build/phase3'
        base.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=base) as temp:
            out = Path(temp)
            run = out / 'TT-25ps-5ff' / 'TT'
            run.mkdir(parents=True)
            (out / 'manifest.json').write_text('{}')
            (run / 'simulation.json').write_text('{"status":"INCONCLUSIVE"}')
            with patch.object(sweep, 'checked_case', return_value=(run, out)):
                sweep.analyze(out, 'TT-25ps-5ff')
                sweep.analyze(out, 'TT-25ps-5ff')
            bundle = run.parent / 'audit.zip'
            members = verify(bundle, sweep.ROOT)
            self.assertTrue(any(name.endswith('/receipt.json') for name in members))
            self.assertEqual(json.loads((run / 'analysis.json').read_text())['measurements'], [])


if __name__ == '__main__':
    unittest.main()

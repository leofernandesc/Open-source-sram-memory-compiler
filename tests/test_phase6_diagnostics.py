"""Regression checks for diagnostic-only RC topology and timing evidence."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from phase6_decoder_timing_diagnostics import inspect as timing, sha
from phase6_rc_passive_components import inspect as passive


class PassiveComponentsTests(unittest.TestCase):
    def test_resistors_anchor_mos_and_ports_but_capacitors_do_not(self):
        report = passive(''' .subckt example VDD VSS OUT
X1 d g VSS VSS sky130_fd_pr__nfet_01v8
R1 d OUT 10
R2 x y 20
C1 x VSS 1f
C2 y floating 2f
C3 floating VDD 0
.ends example
'''.strip())
        self.assertEqual(report['anchored_components'], 4)
        self.assertEqual(report['total_components'], 6)
        self.assertEqual({tuple(c['nodes']) for c in report['passive_components']},
                         {('x', 'y'), ('floating',)})
        by_nodes = {tuple(c['nodes']): c for c in report['passive_components']}
        self.assertEqual(len(by_nodes[('floating',)]['capacitors']), 2)
        self.assertEqual(len(by_nodes[('x', 'y')]['capacitors']), 2)

    def test_unexpected_card_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unexpected extracted card'):
            passive('.subckt example P\nV1 P 0 1.8\n.ends example\n')


class TimingDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name)
        self.wave = self.folder/'waveform.dat'
        self.log = self.folder/'ngspice.log'
        self.log.write_text('No. of Data Rows : 100\nngspice-44.2 done\n')
        self.manifest = self.folder/'manifest.json'
        self.manifest.write_text(json.dumps(dict(status='EXPERIMENTAL_PREPARED',
            depth=8, corner='SS', physical_layout=True, inputs={},
            pex_manifest_sha256='a'*64, gds_sha256='b'*64)))

    def write_wave(self, *, late=False, gap=False):
        lines = ['time v(PCLK) ' + ' '.join(f'v(DEC{i})' for i in range(8))]
        for step in range(6501):
            ns = step/100
            address = int(ns//8)
            phase = ns%8
            if gap and address == 0 and 5.5 <= phase <= 7.8:
                continue
            values = [0.0]*8
            if address < 8 and phase >= 4.5:
                values[address] = 1.8
            if address > 0 and phase < (.92 if late and address == 1 else .6):
                values[address-1] = 1.8
            clock = 1.8 if 4.05 <= phase < 8 else 0.0
            lines.append(' '.join(map(str, [ns*1e-9, clock, *values])))
        self.wave.write_text('\n'.join(lines)+'\n')
        (self.folder/'audit.json').write_text(json.dumps(dict(status='FAIL' if late else 'PASS_EXPLORATORY',
            depth=8, corner='SS', input_manifest_sha256=sha(self.manifest),
            **({'waveform.dat_sha256':sha(self.wave),'ngspice.log_sha256':sha(self.log)} if late else
               {'waveform_sha256':sha(self.wave),'log_sha256':sha(self.log)}))))

    def test_all_addresses_and_original_status(self):
        self.write_wave()
        result = timing(self.folder)
        self.assertEqual(result['original_status'], 'PASS_EXPLORATORY')
        self.assertEqual(len(result['rows']), 8)
        self.assertEqual(result['missing_falls'], 0)
        self.assertEqual(result['bad_evaluation_rows'], 0)

    def test_late_crossing_keeps_original_fail(self):
        self.write_wave(late=True)
        result = timing(self.folder)
        self.assertEqual(result['original_status'], 'FAIL')
        self.assertEqual(result['missing_falls'], 1)
        self.assertGreater(result['rows'][0]['late_fall_ns'], 0)

    def test_tampered_waveform_rejected(self):
        self.write_wave()
        self.wave.write_text(self.wave.read_text()+'\n')
        with self.assertRaisesRegex(ValueError, 'changed audit evidence'):
            timing(self.folder)

    def test_missing_plateau_rejected(self):
        self.write_wave(gap=True)
        with self.assertRaisesRegex(ValueError, 'Missing plateau samples'):
            timing(self.folder)


if __name__ == '__main__':
    unittest.main()

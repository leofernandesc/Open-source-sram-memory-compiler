import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import phase3_p5_read_liberty as emitter


class ReadLibertyPilotTest(unittest.TestCase):
    def test_emits_only_hash_bound_measured_arcs(self):
        grouped = {
            'TT': {(0, 1): [(6, 0.5, .11), (7, 0.7, .12)],
                   (1, 0): [(8, 0.8, .13)]},
            'SS': {(2, 1): [(9, 0.9, .14)]},
            'FF': {},
        }
        text, arcs = emitter.liberty_text('TT', grouped['TT'], 'a'*64, 'b'*64, {
            'conditions': {'vdd_v': 1.8, 'nominal_slew_ps': 50, 'nominal_load_ff': 10}
        })
        self.assertIn('timing_type : falling_edge;', text)
        self.assertIn('timing_sense : non_unate;', text)
        self.assertIn('index_1 ("0.03");', text)
        self.assertIn('values ("0.6");', text)
        self.assertIn('values ("0.8");', text)
        self.assertIn('values ("0.115");', text)
        self.assertIn('rise_transition (p5_nominal_1x1)', text)
        self.assertIn('fall_transition (p5_nominal_1x1)', text)
        self.assertIn('cell (sram_4x8_wrapper)', text)
        self.assertIn('direction : inout;', text)
        for edge in ('rise', 'fall'):
            self.assertIn(f'input_threshold_pct_{edge} : 50;', text)
            self.assertIn(f'output_threshold_pct_{edge} : 50;', text)
            self.assertIn(f'slew_lower_threshold_pct_{edge} : 20;', text)
            self.assertIn(f'slew_upper_threshold_pct_{edge} : 80;', text)
        self.assertNotIn('three_state', text)
        self.assertNotIn('DATA[2]', text)
        self.assertEqual({(a['bit'], a['polarity']) for a in arcs}, {(0, 1), (1, 0)})
        self.assertEqual([a['sample_count'] for a in arcs], [2, 1])
        self.assertEqual(arcs[0]['min_delay_ns'], .5)
        self.assertEqual(arcs[0]['max_delay_ns'], .7)

    def test_rejects_csv_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'manifest.json').write_text(json.dumps({
                'status': 'PROVISIONAL', 'electrical_qualification': 'NOT_CHARACTERIZED',
                'signoff_achieved': False, 'metrics_sha256': '0'*64,
            }))
            (root/'metrics.csv').write_text('')
            with self.assertRaisesRegex(ValueError, 'CSV hash mismatch'):
                emitter.load_inputs(root, emitter.DEFAULT_CANDIDATE)


if __name__ == '__main__':
    unittest.main()

"""Validate the provisional metrics export against the sealed local evidence."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import phase3_p5_collect_metrics as collector


@unittest.skipUnless((collector.BUILD/'p5_extracted_snm_export_20261129/manifest.json').exists(),
                     'Local Phase 3 evidence is not available')
class CollectMetricsTest(unittest.TestCase):
    def test_export_integrity_and_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'metrics'
            collector.collect(output)
            manifest = json.loads((output/'manifest.json').read_text())
            with (output/'metrics.csv').open(newline='') as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(manifest['row_count'], len(rows))
            missing = [r for r in rows if not r['value']]
            self.assertEqual(manifest['missing_value_count'], len(missing))
            self.assertTrue(missing)
            self.assertTrue(all(r['status']=='NOT_CHARACTERIZED' for r in missing))
            self.assertTrue(all(r['status']=='PROVISIONAL' for r in rows if r['value']))
            self.assertFalse(manifest['signoff_achieved'])
            self.assertEqual(manifest['electrical_qualification'], 'NOT_CHARACTERIZED')
            self.assertEqual(manifest['metrics_sha256'], collector.sha(output/'metrics.csv'))
            for source, digest in manifest['sources'].items():
                self.assertEqual(collector.sha(collector.ROOT/source), digest)
            for row in rows:
                self.assertEqual(row['source_sha256'], manifest['sources'][row['source']])
            combined = [r for r in rows if r['metric']=='tDIS_combined_upper_ps']
            self.assertEqual(len(combined), 24)
            self.assertEqual({r['scope'] for r in combined}, {'combined_CSb_OEb_read_to_idle'})
            self.assertEqual({r['unit'] for r in combined}, {'ps'})
            self.assertEqual(set(manifest['control_coverage']),
                             {f'{name}/{corner}' for name in collector.CONTROLS for corner in collector.CORNERS})
            for key, entries in manifest['control_coverage'].items():
                _, corner = key.split('/')
                for entry in entries:
                    relevant = [r for r in rows if r['corner']==corner and r['scope']==entry['scope']
                                and r['metric']==entry['metric']]
                    self.assertEqual(entry['total'], len(relevant))
                    self.assertEqual(entry['measured'], sum(bool(r['value']) for r in relevant))
                    self.assertIn(f"{entry['scope']}/{corner}", manifest['control_conditions'])
            with self.assertRaises(FileExistsError):
                collector.collect(output)
            self.assertEqual(manifest['metrics_sha256'], collector.sha(output/'metrics.csv'))

    def test_reject_changed_waveform(self):
        waveform = collector.BUILD/'p5_control_isolated_20261129_recovery/OEb/SS/waveform.dat'
        original_sha = collector.sha

        def changed_sha(path):
            return '0'*64 if path == waveform else original_sha(path)

        with tempfile.TemporaryDirectory() as tmp, patch.object(collector, 'sha', side_effect=changed_sha):
            output = Path(tmp)/'metrics'
            with self.assertRaisesRegex(ValueError, 'Wrong isolated control evidence'):
                collector.collect(output)
            self.assertFalse(output.exists())


if __name__=='__main__':
    unittest.main()

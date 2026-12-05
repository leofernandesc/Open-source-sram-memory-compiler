"""Regression tests for P5 coverage accounting and evidence integrity."""
import tempfile
import unittest
from pathlib import Path
from phase3_p5_coverage_snapshot import bracket, checked, lane_coverage, nominal_controls, sha


class CoverageSnapshotTest(unittest.TestCase):
    def test_bracket_requires_both_outcomes_and_monotonicity(self):
        self.assertEqual(bracket({0:'PASS'},250)['state'],'UNBOUNDED')
        self.assertEqual(bracket({0:'PASS',100:'FAIL'},250)['state'],'NONMONOTONIC')
        self.assertEqual(bracket({-1000:'FAIL',-250:'PASS'},250)['state'],'REFINEMENT_REQUIRED')
        self.assertEqual(bracket({0:'FAIL',250:'PASS'},250)['state'],'BRACKETED_PROVISIONAL')
        with self.assertRaises(ValueError):
            bracket({0:'INCONCLUSIVE'},250)

    def test_missing_measurement_does_not_cover_lane(self):
        result = lane_coverage([{'bit':'0','polarity':'1','value':'0.2'},
                                {'bit':'1','polarity':'0','value':''},
                                {'bit':'0','polarity':'1','value':'0.3'}])
        self.assertEqual(result['covered_lane_polarities'],1)
        self.assertEqual(result['measured'],2)
        self.assertIn(['1','0'],result['missing_lane_polarities'])

    def test_excluded_long_clock_does_not_fill_nominal_gap(self):
        conditions = dict(period_ns=20, clock_high_ns=10,vdd_v=1.8,temp_c=27,slew_ps=50,load_ff_per_bit=10)
        manifest = {'control_conditions':{'OEb_short/SS':conditions,'OEb_long/SS':{**conditions,'clock_low_extension_ns':5}}}
        common = dict(metric='ten_upper_ps',corner='SS',bit='0',polarity='1',source='source')
        result = nominal_controls(manifest,[{**common,'scope':'OEb_short','value':''},{**common,'scope':'OEb_long','value':'200'}])
        group = result['OEb/SS/ten_upper_ps']
        self.assertEqual(group['covered_lane_polarities'],0)
        self.assertEqual(group['excluded_non_nominal_measured'],1)

    def test_changed_artifact_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'artifact';p.write_text('original'); digest=sha(p)
            checked(p,digest)
            p.write_text('changed')
            with self.assertRaises(ValueError):
                checked(p,digest)

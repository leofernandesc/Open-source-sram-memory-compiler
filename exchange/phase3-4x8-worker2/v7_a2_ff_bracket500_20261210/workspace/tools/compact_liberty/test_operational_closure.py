"""Offline checks on the portable 50 MHz evidence bundle."""
import unittest

from close_functional import DEFAULT, replay_witnesses, same_assessment
from diagnostics import digest, load


class ComputationalRoundoff(unittest.TestCase):
    def test_charge_roundoff_does_not_change_electrical_evidence(self):
        ref={'status':'PASS','bits':[dict(status='PASS',transient_dut_charge_c=5e-14,
                                        possible_overlap_charge_c=0.,margin_to_clk_ns=1.4)]}
        def variant(**updates):
            return ref|{'bits':[ref['bits'][0]|updates]}
        self.assertTrue(same_assessment(variant(transient_dut_charge_c=5e-14+1.89e-29),ref))
        self.assertTrue(same_assessment(variant(possible_overlap_charge_c=1.89e-29),ref))
        self.assertFalse(same_assessment(variant(transient_dut_charge_c=5e-14+1e-27),ref))
        self.assertFalse(same_assessment(variant(possible_overlap_charge_c=float('nan')),ref))
        self.assertFalse(same_assessment(variant(status='FAIL',possible_overlap_charge_c=1.89e-29),ref))
        self.assertFalse(same_assessment(variant(margin_to_clk_ns=1.4+1e-12),ref))


class OperationalClosure(unittest.TestCase):
    def setUp(self):
        if not (DEFAULT/'SHA256SUMS').is_file():
            self.skipTest('generate or restore the operational closure first')

    def test_native_ff_witnesses_replay_without_source_archives(self):
        self.assertEqual(set(replay_witnesses(DEFAULT/'ff_witnesses')),{
            'original_grid','grid_8fs','grid_4fs','grid_4fs_shift',
            'TT:c8','TT:c10','SS:c8','SS:c10','FF:c8'})

    def test_manifest_and_condition_preserve_historical_verdicts(self):
        for line in (DEFAULT/'SHA256SUMS').read_text().splitlines():
            h,name=line.split('  ',1)
            self.assertEqual(digest(DEFAULT/name),h,name)
        point=load(DEFAULT/'operating_point.json')
        self.assertEqual(point['status'],'PASS_TESTED_OPERATING_DOMAIN')
        self.assertEqual((point['ss_joint']['raw_status'],point['ss_data_only']['raw_status'],
                          point['ff_c8_original'],point['ff_c8_derived']),
                         ('PASS','INVALID_EVIDENCE','INCONCLUSIVE','PASS_DERIVED'))
        self.assertFalse(point['liberty_or_setup_hold_limits'])
        w=point['write']
        self.assertEqual((w['control_lead_ns'],w['data_valid_before_clk_ns'],w['data_valid_after_clk_ns']),(5,3,1))
        self.assertEqual((w['prior_cells_passed'],w['captures_passed'],w['din_passed'],
                          w['retentions_passed'],w['readback_hex']),(32,8,8,8,'0x00'))

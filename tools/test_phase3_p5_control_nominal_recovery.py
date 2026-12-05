"""Regression tests for the nominal-clock control recovery stimulus."""
import unittest

from phase3_p5_control_nominal_recovery import advance_mask
from phase3_p5_control_pilot import parse_pwl, value_at


class NominalRecoveryTest(unittest.TestCase):
    def setUp(self):
        self.events = [dict(cycle=cycle, rise_ns=rise, fall_ns=rise+10,
                            calibration=dict(weak_on_ns=rise+11.5,
                                             mask_ns=rise+12.5,
                                             restore_ns=rise+14,
                                             weak_off_ns=rise+16.8))
                       for cycle, rise in ((6, 130), (7, 150))]
        self.clock = ('V_CLK CLK 0 PWL(0n 0 130n 0 130.05n 1.8 140n 1.8 '
                      '140.05n 0 150n 0 150.05n 1.8 160n 1.8 160.05n 0 166.95n 0)')
        self.probe = ('V_HOST_WEAK_EN HOST_WEAK_EN 0 PWL(0n 0 141.5n 0 141.55n 1.8 '
                      '146.8n 1.8 146.85n 0 161.5n 0 161.55n 1.8 166.8n 1.8 '
                      '166.85n 0 166.95n 0)')

    def test_all_controls_keep_clock_and_probe(self):
        for control in ('CSb', 'OEb', 'WEb'):
            active = 1.8 if control == 'WEb' else 0
            disabled = 1.8-active
            stimulus = (f'V_{control} {control} 0 PWL(0n {active} 142.5n {active} '
                        f'142.55n {disabled} 144n {disabled} 144.05n {active} '
                        f'162.5n {active} 162.55n {disabled} 164n {disabled} '
                        f'164.05n {active} 166.95n {active})')
            deck = '\n'.join([self.clock, self.probe, stimulus])+'\n'
            modified, events = advance_mask(deck, self.events, control)
            self.assertEqual(modified.splitlines()[:2], [self.clock, self.probe])
            points = parse_pwl(modified.splitlines()[2])[1]
            for original, revised in zip(self.events, events):
                before, after = original['calibration'], revised['calibration']
                self.assertEqual(before['weak_on_ns'], after['weak_on_ns'])
                self.assertEqual(before['weak_off_ns'], after['weak_off_ns'])
                self.assertEqual(before['mask_ns']-.5, after['mask_ns'])
                self.assertEqual(before['restore_ns']-.5, after['restore_ns'])
                self.assertEqual(after['restore_ns']-after['mask_ns'], 1.5)
                self.assertAlmostEqual(after['weak_off_ns']-after['restore_ns'], 3.3)
                self.assertAlmostEqual(value_at(points, after['mask_ns']+.05), disabled)
                self.assertAlmostEqual(value_at(points, after['restore_ns']+.05), active)
                self.assertEqual(original['rise_ns'], revised['rise_ns'])
                self.assertEqual(original['fall_ns'], revised['fall_ns'])

    def test_missing_edge_endpoint_rejected(self):
        stimulus = ('V_CSb CSb 0 PWL(0n 0 142.5n 0 142.56n 1.8 144n 1.8 '
                    '144.05n 0 162.5n 0 162.55n 1.8 164n 1.8 164.05n 0 166.95n 0)')
        with self.assertRaisesRegex(ValueError, 'Missing unique control edge endpoint'):
            advance_mask(stimulus, self.events, 'CSb')


if __name__ == '__main__':
    unittest.main()

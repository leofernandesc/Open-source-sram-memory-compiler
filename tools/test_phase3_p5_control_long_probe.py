"""Test the stretched-clock diagnostic stimulus independently of ngspice."""
import unittest

from phase3_p5_control_long_probe import STOP_NS, extend_deck, extend_events
from phase3_p5_control_pilot import parse_pwl, value_at


class LongProbeTest(unittest.TestCase):
    def setUp(self):
        self.events = [dict(cycle=6, rise_ns=130, fall_ns=140, expected=0xAA,
                            calibration=dict(mask_ns=142.5, restore_ns=144., weak_off_ns=146.8)),
                       dict(cycle=7, rise_ns=150, fall_ns=160, expected=0x55,
                            calibration=dict(mask_ns=162.5, restore_ns=164., weak_off_ns=166.8))]
        self.deck = '\n'.join([
            'V_CLK CLK 0 PWL(0n 0 130n 0 130.05n 1.8 140n 1.8 140.05n 0 150n 0 150.05n 1.8 160n 1.8 160.05n 0 166.95n 0)',
            'V_ADDR0 ADDR0 0 PWL(0n 0 147n 0 147.05n 1.8 166.95n 1.8)',
            'V_HOST_WEAK_EN HOST_WEAK_EN 0 PWL(0n 0 141.5n 0 141.55n 1.8 146.8n 1.8 146.85n 0 161.5n 0 161.55n 1.8 166.8n 1.8 166.85n 0 166.95n 0)',
            'tran 10p 166.95n 0 25p',
        ])

    def test_extension_and_isolation(self):
        deck = extend_deck(self.deck, self.events)
        signals = {line.split()[0][2:]:parse_pwl(line)[1]
                   for line in deck.splitlines() if line.startswith('V_')}
        for start, end in ((141.55,149.8),(166.55,174.8)):
            for instant in (start, (start+end)/2, end):
                self.assertAlmostEqual(value_at(signals['HOST_WEAK_EN'],instant),1.8)
                self.assertAlmostEqual(value_at(signals['CLK'],instant),0.)
            self.assertAlmostEqual(value_at(signals['HOST_WEAK_EN'],end+.05),0.)
        self.assertAlmostEqual(value_at(signals['ADDR0'],151.99),0.)
        self.assertAlmostEqual(value_at(signals['ADDR0'],152.05),1.8)
        self.assertAlmostEqual(value_at(signals['CLK'],155.05),1.8)
        self.assertIn(f'tran 10p {STOP_NS:g}n 0 25p',deck)
        self.assertTrue(all(points[-1][0]==STOP_NS for points in signals.values()))
        events=extend_events(self.events)
        self.assertEqual(events[0]['calibration']['weak_off_ns'],149.8)
        self.assertEqual(events[1]['rise_ns'],155.)
        self.assertEqual(events[1]['calibration']['restore_ns'],169.)
        self.assertEqual(events[1]['calibration']['weak_off_ns'],174.8)
        self.assertEqual(self.events[1]['rise_ns'],150.)

    def test_rejects_nonconstant_split(self):
        deck = self.deck.replace('147n 0 147.05n 1.8','147n 1.8 147.05n 1.8')
        with self.assertRaisesRegex(ValueError,'Nonconstant split interval'):
            extend_deck(deck,self.events)


if __name__=='__main__':
    unittest.main()

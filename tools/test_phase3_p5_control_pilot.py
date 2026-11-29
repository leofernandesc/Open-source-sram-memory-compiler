"""Regression tests for isolation of the live public control stimulus."""

import unittest

from phase3_p5_control_pilot import CONTROLS, OUTPUT_ENABLES, STOP_NS, make_deck, parse_pwl, value_at


class PublicControlPilotTest(unittest.TestCase):
    def test_rejects_unordered_breakpoints(self):
        with self.assertRaisesRegex(ValueError, 'Nonmonotonic'):
            parse_pwl('V_X X 0 PWL(0n 0 1n 0 1n 1.8)')

    def test_rejects_inconsistent_time_units(self):
        with self.assertRaisesRegex(ValueError, 'nanosecond'):
            parse_pwl('V_X X 0 PWL(0n 0 1p 1.8)')

    def test_only_requested_control_is_masked_and_probe_ends_before_stop(self):
        original = '\n'.join([
            '.include "binding.spice"',
            'V_CSb CSb 0 PWL(0n 0 142.5n 0 142.55n 1.8 144n 1.8 144.05n 0 370n 0)',
            'V_OEb OEb 0 PWL(0n 0 370n 0)',
            'V_WEb WEb 0 PWL(0n 1.8 370n 1.8)',
            'V_HOST_WEAK_EN HOST_WEAK_EN 0 PWL(0n 0 141.5n 0 141.55n 1.8 168.4n 1.8 168.45n 0 370n 0)',
            '.save v(CLK)',
            'tran 10p 370n 0 25p',
            'wrdata waveform.dat v(CLK)',
        ])
        event = dict(source_weak_off_ns=168.4, calibration=dict(
            mask_ns=142.5, restore_ns=144., weak_on_ns=141.5, weak_off_ns=146.8))
        pins = {label: f'node{index}' for index, label in enumerate(OUTPUT_ENABLES)}
        for control in CONTROLS:
            with self.subTest(control=control):
                deck = make_deck(original, control, [event], pins)
                signals = {line.split()[0][2:]: parse_pwl(line)[1]
                           for line in deck.splitlines() if line.startswith('V_')}
                for name in CONTROLS:
                    active = 1.8 if name == 'WEb' else 0.
                    self.assertAlmostEqual(value_at(signals[name], 142.4), active)
                    self.assertAlmostEqual(value_at(signals[name], 143.), 1.8-active if name == control else active)
                    self.assertAlmostEqual(value_at(signals[name], 144.1), active)
                self.assertEqual(value_at(signals['HOST_WEAK_EN'], 146.7), 1.8)
                self.assertEqual(value_at(signals['HOST_WEAK_EN'], 146.9), 0.)
                self.assertEqual(value_at(signals['HOST_WEAK_EN'], STOP_NS), 0.)
                self.assertIn(f'tran 10p {STOP_NS:g}n 0 25p', deck)


if __name__ == '__main__':
    unittest.main()

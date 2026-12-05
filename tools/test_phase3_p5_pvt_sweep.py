"""Regress the full set of fixture rail and switch transformations."""
from decimal import Decimal
from pathlib import Path
import unittest
from phase3_p5_pvt_sweep import transform_deck, RAIL_SOURCES, ZERO_SOURCES


class PVTSweepTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck = (Path(__file__).resolve().parents[1]/'build/phase3/integrated_v6_idle_247p5/TT/bench.spice').read_text()

    def test_nominal_is_identical(self):
        self.assertEqual(transform_deck(self.deck, Decimal('1.8'), 27, 50, 10), self.deck)

    def test_combined_parameters(self):
        result = transform_deck(self.deck, Decimal('1.62'), -40, 100, 20)
        self.assertIn('.temp -40\n', result)
        self.assertIn('VDD_SRC VDD 0 PWL(0 0 1n 1.62)', result)
        self.assertEqual(result.count('vt=0.81 vh=0.09'), 2)
        for line in result.splitlines():
            name = line.split()[0] if line.split() else ''
            if name in RAIL_SOURCES:
                values = line.split('PWL(')[1][:-1].split()[1::2]
                self.assertLessEqual(set(values), {'0', '1.62'})
            if name in ZERO_SOURCES:
                self.assertEqual(line, next(x for x in self.deck.splitlines() if x.startswith(name+' ')))
        for bit in range(8):
            self.assertIn(f'C_PHASE3_LOAD{bit} DATA{bit} 0 20f', result)
        clock = next(x for x in result.splitlines() if x.startswith('V_CLK '))
        values = clock.split('PWL(')[1][:-1].split()
        for i in range(1, 73, 2):
            t0, t1 = Decimal(values[2*i][:-1]), Decimal(values[2*i+2][:-1])
            self.assertEqual((t0+t1)/2, Decimal(10*((i+1)//2))+Decimal('.025'))
            self.assertEqual(t1-t0, Decimal('.1'))

    def test_invalid_stimulus_or_domain(self):
        for malformed in (self.deck.replace('V_HOST_EN HOST_EN', 'V_UNKNOWN HOST_EN'),
                          self.deck.replace('VDD_SRC VDD 0 PWL(0 0 1n 1.8)', 'VDD_SRC VDD 0 PWL(0 0 1n 1.9)'),
                          self.deck.replace('vt=.9 vh=.1','vt=.8 vh=.1')):
            with self.assertRaises(ValueError):
                transform_deck(malformed, Decimal('1.62'), -40, 50, 10)
        with self.assertRaises(ValueError):
            transform_deck(self.deck, Decimal('1.95'), 27, 50, 10)

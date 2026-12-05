"""Check isolated exploratory load transformation."""
import unittest
from phase3_p5_load_sweep import transform_deck


class LoadSweepTest(unittest.TestCase):
    def setUp(self):
        self.nominal = 'V_CLK CLK 0 0\n' + ''.join(f'C_PHASE3_LOAD{i} DATA{i} 0 10f\n' for i in range(8)) + 'tran 10p 370n 0 25p\n'

    def test_only_eight_loads_change(self):
        for load in (5,20):
            result = transform_deck(self.nominal, load)
            self.assertEqual(result.replace(f' 0 {load}f\n', ' 0 10f\n'), self.nominal)

    def test_rejects_missing_duplicate_wrong_node_or_wrong_load(self):
        for source in (self.nominal.replace('C_PHASE3_LOAD0 DATA0 0 10f\n',''),
                       self.nominal + 'C_PHASE3_LOAD0 DATA0 0 10f\n',
                       self.nominal.replace('LOAD0 DATA0','LOAD0 DATA1'),
                       self.nominal.replace('0 10f','0 11f')):
            with self.assertRaises(ValueError):
                transform_deck(source,5)
        with self.assertRaises(ValueError):
            transform_deck(self.nominal,10)

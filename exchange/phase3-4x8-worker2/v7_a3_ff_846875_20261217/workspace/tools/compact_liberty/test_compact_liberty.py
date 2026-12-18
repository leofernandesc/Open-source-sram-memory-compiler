import unittest

from build import liberty, observations, parasitic_caps


class TestLiberty(unittest.TestCase):
    def rows(self):
        return [dict(source='nominal_TT', status='PASS', value=(r+1)*1e-9,
                     unit='s', bit=0, address=r, transition=edge, metric=metric)
                for r in range(4) for edge in ('rise','fall')
                for metric in ('tCLK_TO_DATA','tOUTPUT_SLEW')]

    def test_all_addresses_and_edges_required(self):
        valid, _ = observations(self.rows(),4,'TT')
        self.assertAlmostEqual(valid[0]['cell_fall']['value'],4e-9)
        d, gap = observations(self.rows()[:-1],4,'TT')
        self.assertNotIn(0,d)
        self.assertEqual(gap['0']['fall_transition'],[3])

    def test_alternative_ss_never_fills_nominal(self):
        rows = [r | dict(source='ss_public_advance') for r in self.rows()]
        self.assertEqual(observations(rows,4,'SS')[0],{})

    def test_depth_and_missing_fields(self):
        d = liberty(32,'FF','sram32',1,{})
        self.assertIn('bit_width : 5;',d)
        for absent in ('capacitance :', 'cell_leakage_power', 'timing ()'):
            self.assertNotIn(absent,d)

    def test_parasitics_partition(self):
        net = b'.subckt m CLK VSS\nR0 CLK n 5\nC1 CLK n 9f\nC2 n VSS 1.25f ; flag\nC3 CLK VSS 0\n'
        self.assertEqual(parasitic_caps(net)['CLK'],dict(nodes=2,boundary_ff=1.25))

if __name__=='__main__':
    unittest.main()

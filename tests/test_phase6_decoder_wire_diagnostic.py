"""Check passive wire resistance against exact small circuits."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from phase6_decoder_wire_diagnostic import effective_resistances


class WireResistanceTests(unittest.TestCase):
    def test_parallel_route_and_series_tap(self):
        edges = [('s','a',100), ('s','a',100), ('a','b',20)]
        result = effective_resistances(edges,'s',['s','a','b'])
        self.assertAlmostEqual(result['s'],0)
        self.assertAlmostEqual(result['a'],50)
        self.assertAlmostEqual(result['b'],70)

    def test_same_extracted_node(self):
        self.assertEqual(effective_resistances([],'s',['s']),{'s':0.0})

    def test_disconnected_or_invalid_edge_rejected(self):
        with self.assertRaisesRegex(ValueError,'Disconnected'):
            effective_resistances([('s','a',100)],'s',['b'])
        for invalid in (0,-1,float('nan')):
            with self.assertRaisesRegex(ValueError,'Invalid resistive'):
                effective_resistances([('s','a',invalid)],'s',['a'])


if __name__ == '__main__':
    unittest.main()

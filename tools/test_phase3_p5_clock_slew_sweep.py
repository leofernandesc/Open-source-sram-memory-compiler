"""Check isolated clock ramp transformations and preserve the nominal clock centers."""
from decimal import Decimal
import unittest
from phase3_p5_clock_slew_sweep import clock_line, transform_deck, SLEWS


class ClockSlewSweepTest(unittest.TestCase):
    def test_clock_edges(self):
        for slew in SLEWS:
            nominal = clock_line(50).replace('.000n','n').replace('.050n','.05n')
            deck = 'before\n'+nominal+'after\n'
            result = transform_deck(deck,slew)
            self.assertEqual(result,'before\n'+clock_line(slew)+'after\n')
            values = clock_line(slew).split('PWL(')[1].strip()[:-1].split()
            points = [(Decimal(t[:-1]),Decimal(v)) for t,v in zip(values[::2],values[1::2])]
            self.assertEqual(len(points),73)
            for index,(start,end) in enumerate(zip(points[1::2],points[2::2]),1):
                self.assertEqual((start[0]+end[0])/2,Decimal(10*index)+Decimal('.025'))
                self.assertEqual((end[0]-start[0])*1000,slew)
                self.assertEqual(abs(end[1]-start[1]),Decimal('1.8'))

    def test_reject_unexpected_clock(self):
        nominal = clock_line(50).replace('.000n','n').replace('.050n','.05n')
        with self.assertRaises(ValueError):
            transform_deck(nominal.replace('10.05n','10.06n'),100)
        with self.assertRaises(ValueError):
            transform_deck(nominal+nominal,100)
        with self.assertRaises(ValueError):
            transform_deck(nominal,50)

import json
from pathlib import Path
import unittest

from phase3_p5_control_pilot import parse_pwl, value_at
from phase3_p5_write_data import CLOCK50_NS, SOURCE, STOP_NS, WORDS, make_deck, rail, stimulus


def sources(deck):
    return {line.split()[0]:parse_pwl(line)[1] for line in deck.splitlines()
            if line.startswith('V_') and ' PWL(' in line}


class WriteDataPilotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source=SOURCE/'TT'
        cls.deck=(source/'bench.spice').read_text()
        cls.pins=json.loads((source/'probes.json').read_text())
        cls.original=sources(cls.deck)

    def test_all_lanes_modes_directions_and_anchors(self):
        for bit in range(8):
            for direction in ('rise','fall'):
                for mode in ('setup','hold'):
                    for offset in (-1000,1000):
                        with self.subTest(bit=bit,direction=direction,mode=mode,offset=offset):
                            row,target,before,after,edge=stimulus(bit,direction,mode,offset)
                            self.assertEqual(target,WORDS[row]^(1<<bit))
                            self.assertEqual(before^after,1<<bit)
                            self.assertEqual(bool(after & (1<<bit)),direction=='rise')
                            self.assertEqual(before if mode=='hold' else after,target)
                            self.assertAlmostEqual(edge,CLOCK50_NS+(-1 if mode=='setup' else 1)*offset/1000)
                            deck=make_deck(self.deck,self.pins,bit,direction,mode,offset)
                            new=sources(deck)
                            self.assertEqual(set(new),set(self.original))
                            for name in new:
                                self.assertAlmostEqual(value_at(new[name],246.),value_at(self.original[name],246.),places=9)
                            self.assertEqual(new['V_CLK'],[(t,v) for t,v in self.original['V_CLK'] if t<STOP_NS]+[(STOP_NS,value_at(self.original['V_CLK'],STOP_NS))])
                            for lane in range(8):
                                host=new[f'V_HOST{lane}']
                                self.assertAlmostEqual(value_at(host,edge-.025),rail(before,lane))
                                self.assertAlmostEqual(value_at(host,edge+.025),rail(after,lane))
                                self.assertEqual(value_at(new[f'V_WPAY{lane}'],282+row*20),1.8-rail(target,lane))
                            self.assertEqual(value_at(new['V_ADDR0'],250),rail(row,0))
                            self.assertEqual(value_at(new['V_ADDR1'],250),0.)
                            self.assertEqual(value_at(new['V_HOST_EN'],250),1.8)
                            self.assertEqual(value_at(new['V_HOST_WEAK_EN'],250),0.)
                            self.assertEqual(value_at(new['V_CSb'],250),0.)
                            self.assertEqual(value_at(new['V_WEb'],250),0.)
                            self.assertEqual(value_at(new['V_OEb'],250),1.8)
                            for t in (270,290,310,330):
                                self.assertEqual(value_at(new['V_HOST_EN'],t),0.)
                                self.assertEqual(value_at(new['V_HOST_WEAK_EN'],t),0.)
                                self.assertEqual(value_at(new['V_CSb'],t),0.)
                                self.assertEqual(value_at(new['V_WEb'],t),1.8)
                                self.assertEqual(value_at(new['V_OEb'],t),0.)
                            self.assertIn(f'tran 10p {STOP_NS}n 0 25p',deck)
                            self.assertNotIn('wrdata currents.dat ',deck)

    def test_invalid_domain_rejected(self):
        for offset in (-1001,1001,float('nan')):
            with self.assertRaises((ValueError,RuntimeError,AssertionError)):
                stimulus(0,'rise','setup',offset)


if __name__=='__main__':
    unittest.main()

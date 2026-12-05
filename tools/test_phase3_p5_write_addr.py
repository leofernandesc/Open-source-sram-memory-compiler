import json
import unittest

from phase3_p5_control_pilot import parse_pwl, value_at
from phase3_p5_write_addr import PAYLOAD, SOURCE, data, make_deck, stimulus


def sources(deck):
    return {line.split()[0]:parse_pwl(line)[1] for line in deck.splitlines()
            if line.startswith('V_') and ' PWL(' in line}


class WriteAddressPilotTest(unittest.TestCase):
    def test_all_address_arcs_preserve_write_and_readback(self):
        self.assertNotIn(PAYLOAD,data.WORDS)
        for corner in data.CORNERS:
            source=SOURCE/corner
            text=(source/'bench.spice').read_text()
            pins=json.loads((source/'probes.json').read_text())
            original=sources(text)
            for pin in (0,1):
                for direction in ('rise','fall'):
                    for mode in ('setup','hold'):
                        for offset in (-1000,1000,2000):
                            with self.subTest(corner=corner,pin=pin,direction=direction,mode=mode,offset=offset):
                                before,after,target,edge=stimulus(pin,direction,mode,offset)
                                self.assertEqual(before^after,1<<pin)
                                self.assertEqual(bool(after&(1<<pin)),direction=='rise')
                                self.assertEqual(target,after if mode=='setup' else before)
                                new=sources(make_deck(text,pins,pin,direction,mode,offset))
                                self.assertEqual(set(original),set(new))
                                for name in new:
                                    self.assertAlmostEqual(value_at(new[name],246.),value_at(original[name],246.))
                                for bit in (0,1):
                                    p=new[f'V_ADDR{bit}']
                                    self.assertAlmostEqual(value_at(p,edge-.025),data.rail(before,bit))
                                    self.assertAlmostEqual(value_at(p,edge+.025),data.rail(after,bit))
                                    for row in range(4):
                                        self.assertEqual(value_at(p,270+row*20),data.rail(row,bit))
                                for bit in range(8):
                                    for instant in (248.5,250.025,259.95):
                                        self.assertEqual(value_at(new[f'V_HOST{bit}'],instant),data.rail(PAYLOAD,bit))
                                    for row in range(4):
                                        expected=PAYLOAD if row==target else data.WORDS[row]
                                        self.assertEqual(value_at(new[f'V_WPAY{bit}'],281.5+row*20),1.8-data.rail(expected,bit))
                                for instant in (249.,250.025,259.95):
                                    for name,value in (('V_CSb',0.),('V_WEb',0.),('V_OEb',1.8),('V_HOST_EN',1.8),('V_HOST_WEAK_EN',0.)):
                                        self.assertEqual(value_at(new[name],instant),value)
                                for row in range(4):
                                    for name,value in (('V_CSb',0.),('V_WEb',1.8),('V_OEb',0.),('V_HOST_EN',0.),('V_HOST_WEAK_EN',0.)):
                                        self.assertEqual(value_at(new[name],270+row*20),value)


if __name__=='__main__':
    unittest.main()

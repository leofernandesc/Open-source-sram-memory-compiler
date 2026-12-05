import json
import unittest

from phase3_p5_control_pilot import parse_pwl, value_at
from phase3_p5_control_constraints import ACTIVE, CONTROLS, SOURCE, addr, data, make_deck, stimulus, vectors


def sources(deck):
    return {line.split()[0]:parse_pwl(line)[1] for line in deck.splitlines()
            if line.startswith('V_') and ' PWL(' in line}


class ControlConstraintPilotTest(unittest.TestCase):
    def test_each_control_direction_mode_and_operation(self):
        for corner in data.CORNERS:
            source=SOURCE/corner
            text=(source/'bench.spice').read_text(); pins=json.loads((source/'probes.json').read_text())
            original=sources(text)
            for operation,command in ACTIVE.items():
                for control in CONTROLS:
                    for direction in ('rise','fall'):
                        for mode in ('setup','hold'):
                            for offset in (-1000,1000):
                                with self.subTest(corner=corner,operation=operation,control=control,direction=direction,mode=mode,offset=offset):
                                    before,after,active,edge=stimulus(operation,control,direction,mode,offset)
                                    self.assertEqual(after>before,direction=='rise')
                                    self.assertEqual(active,(after if mode=='setup' else before)==command[control])
                                    deck=make_deck(text,pins,operation,control,direction,mode,offset); new=sources(deck)
                                    self.assertEqual(set(original),set(new))
                                    for name in new:
                                        self.assertAlmostEqual(value_at(new[name],246.),value_at(original[name],246.))
                                    self.assertIn('.save '+' '.join(vectors(pins)),deck)
                                    self.assertIn('wrdata waveform.dat '+' '.join(vectors(pins)),deck)
                                    for ctrl,val in command.items():
                                        p=new[f'V_{ctrl}']
                                        self.assertAlmostEqual(value_at(p,edge-.025),before if ctrl==control else val)
                                        self.assertAlmostEqual(value_at(p,edge+.025),after if ctrl==control else val)
                                        self.assertAlmostEqual(value_at(p,254.05),val)
                                    self.assertEqual(value_at(new['V_HOST_EN'],250.025),1.8 if operation=='write' else 0.)
                                    self.assertEqual(value_at(new['V_HOST_WEAK_EN'],250.025),0.)
                                    if operation=='read':
                                        self.assertEqual(value_at(new['V_HOST_WEAK_EN'],262.),1.8)
                                        self.assertEqual(value_at(new['V_CSb'],263.),1.8 if active else 0.)
                                    for bit in range(8):
                                        if operation=='write':
                                            self.assertEqual(value_at(new[f'V_HOST{bit}'],250.025),data.rail(addr.PAYLOAD,bit))
                                        else:
                                            probe_word=(data.WORDS[0] if active else data.WORDS[1])^255
                                            self.assertEqual(value_at(new[f'V_WPAY{bit}'],262.),data.rail(probe_word,bit))
                                        for row in range(4):
                                            expected=addr.PAYLOAD if operation=='write' and active and row==0 else data.WORDS[row]
                                            self.assertEqual(value_at(new[f'V_WPAY{bit}'],281.5+row*20),1.8-data.rail(expected,bit))
                                    for row in range(4):
                                        instant=270+row*20
                                        for bit in (0,1): self.assertEqual(value_at(new[f'V_ADDR{bit}'],instant),data.rail(row,bit))
                                        for name,val in ACTIVE['read'].items(): self.assertEqual(value_at(new[f'V_{name}'],instant),val)
                                        self.assertEqual(value_at(new['V_HOST_EN'],instant),0.)
                                        self.assertEqual(value_at(new['V_HOST_WEAK_EN'],instant),0.)


if __name__=='__main__': unittest.main()

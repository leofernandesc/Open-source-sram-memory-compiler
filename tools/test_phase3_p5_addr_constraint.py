"""Regression tests for the nominal ADDR0 constraint stimulus."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from phase3_p5_addr_constraint import CLOCK50_NS, STOP_NS, WL_LABELS, make_deck, measure, signals
from phase3_p5_control_pilot import parse_pwl, value_at


class AddrConstraintTest(unittest.TestCase):
    def setUp(self):
        self.source = '\n'.join([
            'V_ADDR0 ADDR0 0 PWL(0n 0 107n 0 107.05n 1.8 127n 1.8 127.05n 0 147n 0 147.05n 1.8 167n 1.8 167.05n 0)',
            'V_CLK CLK 0 PWL(0n 0 130n 0 130.05n 1.8 140n 1.8 140.05n 0 150n 0 150.05n 1.8 160n 1.8 160.05n 0 170n 0)',
            'V_ADDR1 ADDR1 0 PWL(0n 0 370n 0)',
            '.save v(CLK)', 'tran 10p 370n 0 25p', 'wrdata waveform.dat v(CLK)',
        ])
        self.pins = {label: f'node{i}' for i,label in enumerate(WL_LABELS)}

    def test_setup_and_hold_offsets(self):
        for mode in ('setup','hold'):
            for offset in (-1000,-250,0,100,250,1000,3000):
                with self.subTest(mode=mode,offset=offset):
                    deck=make_deck(self.source,self.pins,mode,offset)
                    signals={line.split()[0][2:]:parse_pwl(line)[1] for line in deck.splitlines() if line.startswith('V_')}
                    edge=CLOCK50_NS+(-1 if mode=='setup' else 1)*offset/1000
                    before,after=(0.,1.8) if mode=='setup' else (1.8,0.)
                    self.assertAlmostEqual(value_at(signals['ADDR0'],edge-.025),before,places=7)
                    self.assertAlmostEqual(value_at(signals['ADDR0'],edge),.9,places=7)
                    self.assertAlmostEqual(value_at(signals['ADDR0'],edge+.025),after,places=7)
                    self.assertEqual(value_at(signals['ADDR0'],130),0.)
                    self.assertEqual(value_at(signals['ADDR0'],STOP_NS),after)
                    self.assertAlmostEqual(value_at(signals['CLK'],CLOCK50_NS),.9)
                    self.assertEqual(value_at(signals['ADDR1'],STOP_NS),0.)
                    self.assertIn(f'tran 10p {STOP_NS:g}n 0 25p',deck)

    def test_rejects_out_of_domain(self):
        for offset in (-1001,3001,float('nan')):
            with self.assertRaises(ValueError):
                make_deck(self.source,self.pins,'setup',offset)

    def observe(self, prior=0xAA, target=0x55, host=False, wrong_row=False):
        with TemporaryDirectory() as directory:
            path=Path(directory)/'waveform.dat'
            with path.open('w') as stream:
                stream.write(' '.join(['time',*signals(self.pins,include_addr=False)])+'\n')
                for sample in range(5160,6481):
                    t=sample/40
                    is_target=t>=150
                    selected=(0 if wrong_row else 1) if is_target else 0
                    read_start=150 if is_target else 130
                    word=target if is_target else prior
                    clock=1.8 if read_start+.05<=t<=read_start+10 else 0.
                    host_en=1.8 if host and is_target else 0.
                    values=[t*1e-9,clock,0.,0.,1.8,host_en,0.,
                            *[1.8 if word & (1<<bit) else 0. for bit in range(8)],
                            *[1.8 if i==selected and read_start+.2<=t<=read_start+10 else 0. for i in range(4)]]
                    stream.write(' '.join(map(str,values))+'\n')
            return measure(path,self.pins)['status']

    def test_observer_classifies_wrong_word_and_wordline(self):
        self.assertEqual(self.observe(),'PASS')
        self.assertEqual(self.observe(target=0xAA),'FAIL')
        self.assertEqual(self.observe(wrong_row=True),'FAIL')

    def test_observer_requires_prior_read_and_quiet_host(self):
        self.assertEqual(self.observe(prior=0x55),'INCONCLUSIVE')
        self.assertEqual(self.observe(host=True),'INCONCLUSIVE')


if __name__=='__main__':
    unittest.main()

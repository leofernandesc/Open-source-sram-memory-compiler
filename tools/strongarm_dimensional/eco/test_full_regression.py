"""Dry-run coverage, deck and serial gates without SPICE."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import full_regression as flow


class Tests(unittest.TestCase):
    def test_pinned_deck_and_coverage(self):
        src=(flow.SOURCE/'corners/TT/bench.spice').read_text()
        cfg=dict(cycles=flow.schedule(),vectors=flow.probes(flow.load(flow.SOURCE/'pex/physical_probes.json')['probes']))
        for c in flow.ORDER:
            d=flow.deck(src,c,cfg)
            self.assertIn('tran 10p 690n 0 25p',d)
            flow.validate_deck(d)
            self.assertNotRegex(d,r'(?m)^(?:stop|resume)\b')
            self.assertEqual(d.count('wrdata '),1)
            for line in src.splitlines():
                if line.startswith(('XDUT ','.options ','.temp ','C_LOAD','S_HOST','S_WEAK','VDD_SRC')):
                    self.assertIn(line+'\n',d)
        ops=cfg['cycles']
        self.assertEqual(len(ops),34)
        for row in range(8):
            for op in ('read','write'):
                a,b=[c['expected'] for c in ops if c['operation']==op and c['address']==row]
                self.assertEqual(a^b,255)

    def test_real_pause_regression(self):
        old=flow.PRIOR/'SS'
        with self.assertRaises(ValueError):
            flow.validate_deck((old/'bench.spice').read_text())
        report=flow.load(old/'result.json')
        last=float(flow.Trace(old/'waveform.dat').t[-1])
        self.assertAlmostEqual(last,26.0670602)
        self.assertEqual(report['returncode'],0)
        self.assertTrue(report['markers']['export_returned'])
        self.assertEqual(flow.result_status(0,None,last,report),'INCOMPLETE')
        self.assertEqual(flow.result_status(0,None,689.99,report),'INCOMPLETE')
        self.assertEqual(flow.result_status(0,None,690,report),'TRANSIENT_COMPLETED')
        self.assertEqual(flow.result_status(124,None,690,report),'TIMEOUT')
        with self.assertRaisesRegex(ValueError,'Onda incompleta'):
            flow.analyze(old,flow.load(old/'observations.json'))

    def test_waveform_positive_and_negative(self):
        cfg=dict(cycles=flow.schedule(),stop_ns=690,
                 vectors=flow.probes(flow.load(flow.SOURCE/'pex/physical_probes.json')['probes']))
        # Give each semantic probe a unique synthetic column.
        cfg['vectors']={x:f'v({x})' for x in cfg['vectors']}
        t=np.arange(0,690.01,.25)
        signals={n:np.zeros(t.shape) for n in cfg['vectors']}
        stored={}
        for c in cfg['cycles']:
            r=c['rise_ns']
            x=t-r
            def put(n,val,lo=0,hi=20):
                signals[n][(x>=lo)&(x<hi)]=1.8*val
            def pulse(n,lo,hi):
                put(n,1,lo,hi)
            op,row,word=c['operation'],c['address'],c['expected']
            pulse('clk',.25,10)
            if op!='idle':
                pulse(f'wl{row}',6,11)
            if op=='write':
                pulse('we',4,10)
                pulse('host',0,16)
            if op=='read':
                pulse('readq',2,16)
                pulse('pclk',4,10)
            if op=='idle':
                pulse('weak',0,16)
            for b in range(8):
                bit=(word>>b)&1
                put(f'data{b}',bit)
                put(f'te{b}',1)
                if op!='idle':
                    for n in cfg['vectors']:
                        if n.startswith(f'pre{b}_'):
                            pulse(n,3,15)
                    for s in ('l','r'):
                        pulse(f'wl_{s}{row}_{b}',6,11)
                if op=='read':
                    put(f'te{b}',0,1,16)
                    pulse(f'sclk{b}',8,14)
                    pulse(f'capture{b}',10,19)
                    put(f'd{b}',bit,9,16)
                    put(f'bl{b}',bit,6,16)
                    put(f'blb{b}',1-bit,6,16)
                    pulse(f'bl{b}',16,20)
                    pulse(f'blb{b}',16,20)
            previous=stored.get(row,0)
            if op=='write':
                stored[row]=word
            for a,data in stored.items():
                for b in range(8):
                    bit=(data>>b)&1
                    put(f'q{a}_{b}',bit)
                    put(f'qb{a}_{b}',1-bit)
                    if op=='write' and a==row:
                        before=(previous>>b)&1
                        put(f'q{a}_{b}',before,0,6)
                        put(f'qb{a}_{b}',1-before,0,6)
        # Endpoints lie on the sampled next cycle, including the final interval.
        for n,signal in signals.items():
            signal[-1]=signal[-2]
        # Idle ownership gates before the first rising edge.
        for b in range(8):
            signals[f'te{b}'][t<10]=1.8
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            def run():
                np.savetxt(p/'waveform.dat',np.column_stack([t*1e-9,*signals.values()]),fmt='%.8g',
                           header='time '+' '.join(cfg['vectors'].values()),comments='')
                return flow.analyze(p,cfg)
            good=run()
            self.assertEqual(good['read_polarities'],128)
            self.assertEqual(good['status'],'PASS_REGRESSION',
                             [(c['rise_ns'],[k for k,v in c['checks'].items() if not v])
                              for c in good['cycles'] if not c['passed']])
            signals['host'][(t>=195)&(t<196)]=1.8
            self.assertEqual(run()['status'],'FAIL_REGRESSION')

    def test_gate_and_restart(self):
        for initial, result, expected in [('PENDING','FAIL_REGRESSION',['SS']),
                                          ('PASS_REGRESSION','PASS_REGRESSION',['FF','TT']),
                                          ('INTERRUPTED','PASS_REGRESSION',[])]:
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)
                states={'SS':initial,'FF':'PENDING','TT':'PENDING'}
                called=[]
                def run(c):
                    called.append(c.name)
                    states[c.name]=result
                with (patch.object(flow,'OUT',p),patch.object(flow,'BUILD',p),patch.object(flow,'check',return_value=states.copy()),
                      patch.object(flow,'state',side_effect=lambda c:states[c.name]),patch.object(flow,'resources'),
                      patch.object(flow,'execute',side_effect=run),patch.object(flow,'package') as archive):
                    flow.run()
                    self.assertEqual(called,expected)
                    archive.assert_called_once()


if __name__=='__main__':
    unittest.main(verbosity=2)

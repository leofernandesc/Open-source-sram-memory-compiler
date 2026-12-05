"""Mocked campaign gates and sizing/physical binding checks."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import coordinated as flow
from netlist import Options, blocks, cards, transform


class Tests(unittest.TestCase):
    def test_netlist_scope(self):
        old=flow.physical.P2/'spec.spice'
        raw=old.read_text()
        new,meta=transform(raw,Options(sclk_pairs=8,pclk_advance_pairs=8))
        self.assertEqual(meta['pclk_phase'],'n128')
        self.assertEqual(len(meta['pclk_tap_path']),17)
        a,b=map(blocks,(raw,new))
        top='sram_8x8_wrapper'
        self.assertTrue(all(a[k]==b[k] for k in a if k!=top))
        base,eco=cards(a[top]),cards(b[top])
        self.assertEqual({k for k in base if base[k]!=eco[k]},{'Xmapped12749','Xmapped12837'})
        self.assertEqual(len(set(eco)-set(base)),16)
        self.assertEqual(eco['Xmapped12837'][1:4],['n18','n179','eco_sclk_phase_15'])

    def test_case_preflight_and_archived_observer(self):
        with tempfile.TemporaryDirectory() as d,patch.object(flow,'OUT',Path(d)):
            for n in ('physical','pex'):
                (flow.OUT/n).symlink_to(flow.corners.FROZEN/n,target_is_directory=True)
            flow.prepare_corners()
            flow.prepare_corners()
            for c in flow.ORDER:
                p=flow.OUT/'corners'/c
                self.assertEqual(flow.corners.state(p),'PENDING')
                self.assertEqual(flow.sha(p/'core.spice'),flow.corners.BINDING_SHA)
                self.assertTrue(next(x for x in (p/'bench.spice').read_text().splitlines() if x.startswith('.lib')).endswith(c.lower()))
            tt=flow.OUT/'corners/TT'
            # The mock reuses real sample data to exercise the observer.
            for n in ('waveform.dat','internal.dat','receipt.json'):
                (tt/n).symlink_to(flow.corners.FROZEN/'tt'/n)
            flow.observe(tt)
            verdict=flow.load(tt/'verdict.json')
            self.assertEqual(verdict['status'],'PASS_CAUSAL_90NS')
            self.assertTrue(all(x['write_we_before_wl_ns']>0 for x in verdict['sequence_margins']))

    def test_serial_gates_and_resume(self):
        for prior,fail,wanted in (
                ({},'SS',['SS']), ({'SS':'PASS_CAUSAL_90NS'},'FF',['FF']),
                ({'SS':'PASS_CAUSAL_90NS','FF':'PASS_CAUSAL_90NS'},None,['TT']),
                ({'SS':'INTERRUPTED'},None,[]), ({},None,['SS','FF','TT'])):
            with self.subTest(prior=prior,fail=fail),tempfile.TemporaryDirectory() as d,patch.object(flow,'OUT',Path(d)):
                states=prior.copy()
                order=[]
                for c in flow.ORDER:
                    case=flow.OUT/'corners'/c
                    case.mkdir(parents=True)
                    flow.save(case/'manifest.json',{'actual_resources':{'disk_margin_mib':1024}})
                    (case/'ngspice').touch()
                def launch(case):
                    order.append(case.name)
                    states[case.name]='ANALYZE_OFFLINE'
                def observe(case):
                    states[case.name]='FAIL_CAUSAL_90NS' if case.name==fail else 'PASS_CAUSAL_90NS'
                with (patch.object(flow,'prepare_corners'),patch.object(flow.corners,'state',side_effect=lambda c: states.get(c.name,'PENDING')),
                      patch.object(flow.corners,'run_case',side_effect=launch),patch.object(flow,'observe',side_effect=observe),
                      patch.object(flow,'sha',return_value=flow.corners.fixture.EXPECTED),
                      patch.object(flow.PILOT,'preflight'),patch.object(flow.PILOT,'available',return_value={'disk_mib':3000}),
                      patch.object(flow.corners.fixture,'resource_check')):
                    self.assertEqual(flow.run_corners(),int(fail is not None or 'INTERRUPTED' in prior.values()))
                self.assertEqual(order,wanted)


if __name__=='__main__':
    unittest.main(verbosity=2)

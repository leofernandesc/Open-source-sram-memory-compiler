"""Archived-wave and mocked SS/FF supervisor tests, with no EDA execution."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import frozen_corners as flow
from corner_checks import Trace, analyze


class PilotTests(unittest.TestCase):
    tt=flow.FROZEN/'tt'
    cfg=flow.load(tt/'observations.json')

    def test_deck_delta(self):
        src=(self.tt/'bench.spice').read_text()
        reduced=flow.reduced_vectors(self.cfg)
        self.assertLess(len(reduced['internal']),len(self.cfg['internal']))
        for c in flow.CORNERS:
            deck=flow.deck_for(src,c,reduced)
            delta=[(a,b) for a,b in zip(src.splitlines(),deck.splitlines(),strict=True) if a!=b]
            self.assertEqual(len(delta),6)
            self.assertTrue(delta[0][1].endswith(' '+c.lower()))
            self.assertTrue(all(a.split()[:2]==b.split()[:2] and b.startswith('wrdata internal')
                                for a,b in delta[1:]))

    def test_causal_assessment_of_archived_tt(self):
        report=analyze(self.tt,self.cfg)
        self.assertEqual(report['status'],'PASS_CAUSAL_90NS')
        self.assertGreater(min(b['signed_bl_diff_at_sclk_v'] for b in report['lanes']),1.37)
        self.assertGreater(min(b['output_d_margin_ns'] for b in report['lanes']),2.48)
        self.assertGreater(min(b['precharge_margin_ns'] for b in report['lanes']),.177)

    def test_reduced_export_and_receipt_observer(self):
        with tempfile.TemporaryDirectory() as folder:
            case=Path(folder)
            cfg=flow.reduced_vectors(self.cfg)
            flow.save(case/'observations.json',cfg)
            (case/'waveform.dat').symlink_to(self.tt/'waveform.dat')
            with (self.tt/'internal.dat').open() as src, (case/'internal.dat').open('w') as dst:
                head=src.readline().split()
                selected=['time',*cfg['internal']]
                positions=[head.index(v) for v in selected]
                dst.write(' '.join(selected)+'\n')
                for line in src:
                    row=line.split()
                    dst.write(' '.join(row[i] for i in positions)+'\n')
            with patch.object(flow.fixture,'OUT',case):
                raw=flow.fixture.evidence()
            self.assertEqual(raw['summary']['readback']['observed'],0xA4)
            self.assertEqual(analyze(case,cfg)['status'],'PASS_CAUSAL_90NS')

    def test_no_absolute_sclk_target(self):
        original=Trace.edges
        nodes={f'v({self.cfg["labels"][f"sclk_local{i}"]})' for i in range(8)}
        def edge(t,vector,lo,hi,rising=True,level=.9):
            e=original(t,vector,lo,hi,rising,level)
            return [57.2] if vector in nodes and rising else e
        with patch.object(Trace,'edges',edge):
            report=analyze(self.tt,self.cfg)
            self.assertEqual(report['status'],'PASS_CAUSAL_90NS')
        def bad_edge(t,vector,lo,hi,rising=True,level=.9):
            return [54.9] if vector in nodes and rising else original(t,vector,lo,hi,rising,level)
        with patch.object(Trace,'edges',bad_edge):
            report=analyze(self.tt,self.cfg)
            self.assertEqual(report['status'],'FAIL_CAUSAL_90NS')
            self.assertTrue(all(not b['checks']['wl_sclk_capture'] for b in report['lanes']))

    def cases(self,root):
        for corner in flow.CORNERS:
            case=root/corner
            case.mkdir()
            flow.save(case/'manifest.json',{'actual_resources':{},'timeout_s':1800})
            flow.save(case/'observations.json',self.cfg)

    def mock_case(self,case,done=True):
        flow.save(case/'launch.json',{'manifest_sha256':flow.sha(case/'manifest.json')})
        if not done:
            return
        for n in ('internal.dat','waveform.dat'):
            (case/n).symlink_to(self.tt/n)
        flow.save(case/'result.json',{'status':'TRANSIENT_COMPLETED'})
        flow.save(case/'receipt.json',{'status':'TRANSIENT_COMPLETED',
                  'files':{n:flow.sha(case/n) for n in ('result.json','internal.dat','waveform.dat')}})

    def test_supervision_and_resume(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            self.cases(root)
            states=lambda:{c:flow.state(root/c) for c in flow.CORNERS}
            with (patch.object(flow,'OUT',root),patch.object(flow,'BUILD',root),
                  patch.object(flow,'check',side_effect=states),patch.object(flow.fixture,'resource_check'),
                  patch.object(flow,'package') as package,
                  patch.object(flow,'run_case',side_effect=self.mock_case) as launch):
                # Existing monitored SS run has a raw receipt but no observer output.
                self.mock_case(root/'SS')
                self.assertEqual(flow.run(),0)
                launch.assert_called_once_with(root/'FF')
                self.assertEqual(flow.run(),0)
                launch.assert_called_once_with(root/'FF')
                self.assertEqual(package.call_count,2)

    def test_interruption_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            self.cases(root)
            self.mock_case(root/'SS',done=False)
            with (patch.object(flow,'OUT',root),patch.object(flow,'BUILD',root),
                  patch.object(flow,'check',return_value={'SS':'INTERRUPTED','FF':'PENDING'}),
                  patch.object(flow,'package') as package,patch.object(flow,'run_case') as launch):
                self.assertEqual(flow.run(),1)
                launch.assert_not_called()
                package.assert_called_once()

    def test_runner_binding_mock(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            self.cases(root)
            old=flow.fixture.OUT,flow.fixture.CONTAINER,flow.fixture.LIMIT
            def pretend(limits):
                self.assertEqual(flow.fixture.OUT,root/'SS')
                self.assertEqual(flow.fixture.LIMIT,1800)
                self.assertEqual(flow.fixture.CONTAINER,'sram8-sclk24-ss')
            with patch.object(flow.fixture,'execute',side_effect=pretend) as run:
                flow.run_case(root/'SS')
                run.assert_called_once()
            self.assertEqual(old,(flow.fixture.OUT,flow.fixture.CONTAINER,flow.fixture.LIMIT))


if __name__=='__main__':
    unittest.main(verbosity=2)

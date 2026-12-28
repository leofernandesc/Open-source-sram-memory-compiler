import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import numpy as np

import nominal_ss
import ss_c26
from prepare import PWL, pwl_points
from review_ownership import pin_assessment


class Ownership(unittest.TestCase):
    def inputs(self):
        t=np.arange(0,2.001,.01)
        active=(t>=.2)&(t<=.5)
        pad=np.where(t<.26,0,1.8)
        pad[np.argmin(abs(t-.27))]=1.80024
        te=np.full_like(t,1.79)
        host=np.where(active,300e-6,0)
        macro=-host
        # Reverse current when the pad slews just above the host rail.
        host[np.argmin(abs(t-.27))]=-244e-6
        return t,pad,te,host,macro,np.zeros_like(t)

    def assess(self,inputs):
        return pin_assessment(*inputs,1,start=.18,end=1.8,capture=.8)

    def test_full_charge_response_and_reverse_sample_with_gate_off(self):
        r=self.assess(self.inputs())
        self.assertEqual(r['status'],'PASS')
        self.assertEqual(r['possible_overlap_charge_c'],0)
        self.assertGreater(r['margin_to_clk_ns'],0)

    def test_real_contention_fails_even_if_data_and_readback_can_recover(self):
        signals=self.inputs()
        t,_,te,*_=signals
        te[(t>=.28)&(t<=.46)]=.1
        r=self.assess(signals)
        self.assertEqual(r['status'],'FAIL')
        self.assertGreater(r['overlap_duration_ns'],.05)
        self.assertGreater(r['possible_overlap_energy_proxy_j'],4.5e-15)

    def test_late_settle_or_weak_host_keeps_evidence_inconclusive(self):
        signals=self.inputs()
        t,pad,*_=signals
        pad[t<=.85]=.8
        self.assertEqual(self.assess(signals)['status'],'INCONCLUSIVE')
        signals=self.inputs()
        signals[-1][30]=80e-6
        self.assertEqual(self.assess(signals)['status'],'INCONCLUSIVE')

    def test_indeterminate_gate_is_distinct_from_confirmed_contention(self):
        signals=self.inputs()
        signals[2][30]=.9
        r=self.assess(signals)
        self.assertEqual(r['status'],'INCONCLUSIVE')
        self.assertGreater(r['possible_overlap_charge_c'],0)
        self.assertEqual(r['overlap_duration_ns'],0)


class SSComplement(unittest.TestCase):
    def test_old_prefix_and_new_only_two_types_of_source_ramps(self):
        archive,=Path.home().glob('Downloads/*nominal_SS_investigacao.zip')
        with zipfile.ZipFile(archive) as z:
            historical=z.read(ss_c26.SOURCE+'bench.spice').decode()
            plan=json.loads(z.read(ss_c26.SOURCE+'schedule.json'))
        deck,src=ss_c26.change_deck(historical,plan)
        self.assertEqual(src['cycles'][:26],plan['cycles'][:26])
        self.assertEqual(src['cycles'][27],plan['cycles'][27])
        self.assertEqual(src['stop_ns'],566.5)
        self.assertEqual(deck.count('\ntran '),1)
        old={m[2]:pwl_points(m[3]) for m in PWL.finditer(historical)}
        new={m[2]:pwl_points(m[3]) for m in PWL.finditer(deck)}
        moved={}
        for name in old:
            base=[x for x in old[name] if x[0]<=566.5]
            if base!=new[name]:
                old_ramps=set(base)-set(new[name])
                new_ramps=set(new[name])-set(base)
                self.assertEqual(len(old_ramps),2)
                self.assertEqual({(round(t-1.5,5),v) for t,v in old_ramps},new_ramps)
                moved[name]=new_ramps
        self.assertEqual(set(moved),{'HOST_EN',*(f'HOST{b}' for b in range(8))})
        for key in ('control_start_ns','rise_ns','fall_ns','host_off_ns','expected','row','initial_contents'):
            self.assertEqual(src['cycles'][26][key],plan['cycles'][26][key])

    def test_joint_point_uses_archived_leads_without_changing_prior_accesses(self):
        archive,=Path.home().glob('Downloads/*nominal_SS_investigacao.zip')
        with zipfile.ZipFile(archive) as z:
            original=z.read(ss_c26.SOURCE+'bench.spice').decode()
            plan=json.loads(z.read(ss_c26.SOURCE+'schedule.json'))
        deck,new=ss_c26.change_deck(original,plan,joint=True)
        self.assertEqual(new['cycles'][:26],plan['cycles'][:26])
        self.assertEqual(new['cycles'][27],plan['cycles'][27])
        c=new['cycles'][26]
        self.assertEqual((c['control_start_ns'],c['host_payload_ns'],c['host_enable_ns']),(525,525.1,526.5))
        self.assertEqual((c['rise_ns'],c['host_off_ns'],new['data_setup_witness_ns']),(530,544,3))
        self.assertGreater(c['control_start_ns']-new['cycles'][25]['fall_ns'],2)
        old_points={m[2]:[x for x in pwl_points(m[3]) if x[0]<=ss_c26.STOP]
                    for m in PWL.finditer(original)}
        points={m[2]:pwl_points(m[3]) for m in PWL.finditer(deck)}
        changed={name for name,old in old_points.items() if old!=points[name]}
        self.assertEqual(changed,{'CSb','WEb','HOST_EN',*(f'HOST{b}' for b in range(8))})
        for name in changed:
            original_edges=set(old_points[name])-set(points[name])
            self.assertEqual(len(original_edges),2)
            self.assertEqual({(round(t-2,5),v) for t,v in original_edges},
                             set(points[name])-set(old_points[name]))

    def test_actual_data_only_vectors_and_causal_failure(self):
        case=ss_c26.DATA_ONLY/'SS'
        if not (case/'waveform.dat').is_file():
            self.skipTest('restore the sealed DATA-only wave to exercise integration')
        receipt=ss_c26.DIGEST(case/'receipt.json')
        sim=ss_c26.completed_waveform(case)
        self.assertEqual(sim['simulation_ns'],566.5)
        result=ss_c26.worker(case)
        with (case/'waveform.dat').open() as waveform:
            public=waveform.readline().lower().split()
        self.assertEqual((result['status'],result['observed_word']['word_hex']),('FUNCTIONAL_FAILED','0xF0'))
        self.assertEqual([b['bit'] for b in result['lanes'] if b['din_before_we20']['status']=='FAIL'],
                         [4,5,6,7])
        self.assertTrue(all(result['prior_low_phase']['gates_low'].values()))
        for bit,lane in enumerate(result['lanes']):
            vector=f'v(DATA{bit})'
            self.assertEqual(lane['public_data_vector'],dict(name=vector,column=public.index(vector.lower())))
            self.assertAlmostEqual(lane['pad_valid_lead_ns'],2.997,places=3)
        self.assertEqual(ss_c26.DIGEST(case/'receipt.json'),receipt)

    def test_existing_supervisor_uses_causal_observer_and_automatic_zip(self):
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            s=nominal_ss.supervisor
            with patch.object(s,'LOCK',root/'lock'), patch.object(ss_c26,'check') as gate, \
                 patch.object(s,'check_models'), patch.object(s,'run_case',return_value='FUNCTIONAL_FAILED') as run, \
                 patch.object(s,'archive_run') as archive:
                result=nominal_ss.execute(root,checker=ss_c26.check,analyst=ss_c26.analyze,
                                          extra=(ss_c26.WORKER,))
                self.assertEqual(result,1)
                gate.assert_called_once_with(root)
                run.assert_called_once_with(root/'SS',analyst=ss_c26.analyze)
                archive.assert_called_once_with(root,ss_c26.RUNTIME)
            self.assertEqual(s.load(root/'status.json')['status'],'FUNCTIONAL_FAILED')

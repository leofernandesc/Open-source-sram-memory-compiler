import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from phase3.qualification_b import assess, digest, GATES, pinned_json


class QualificationBTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        # Isolate aggregation from the semantic adapter, which has its own tests.
        self.adapter = patch('phase3.qualification_b.load_source', side_effect=self.synthetic_source)
        self.adapter.start()
        self.addCleanup(self.adapter.stop)
        self.profile = {'schema': 'phase3_b_profile_v1', 'configuration': '4x8',
                        'identity': {name: 'a'*64 for name in ('gds_sha256','pex_sha256','binding_sha256')},
                        'approval': {'status':'PENDING'}, 'points': {'TT': {
                            'conditions': dict(corner='TT',vdd_v=1.8,temp_c=27,period_ns=20,duty_cycle=.5,slew_ps=50,load_ff=10),
                            'required': {gate: {'check': {'unit':'s','min':0,'max':1e-8} if gate=='measurement' else {}}
                                         for gate in GATES}}}}

    @staticmethod
    def synthetic_source(root, source, identity, conditions):
        raw = pinned_json(root, source['report'])
        return {(raw['gate'], 'check'): raw['observation']}

    def attach_source(self, gate, observation):
        raw = {k:v for k,v in observation.items() if k != 'source'}
        observation['source'] = {'kind':'synthetic', 'run':'unused',
                                 'report':self.write(f'raw_{gate}.json', {'gate':gate,'observation':raw})}

    def write(self, name, data):
        path = self.root/name
        path.write_text(json.dumps(data))
        return {'path':name,'sha256':digest(path)}

    def approve(self):
        decision = {k:self.profile[k] for k in ('configuration','identity','points')}
        decision.update(status='APPROVED',responsible='synthetic reviewer',date='2026-12-05',rationale='test fixture only')
        self.profile['approval'] = {'status':'APPROVED','decision':self.write('decision.json',decision)}

    def reports(self, profile_pin):
        reports=[]
        for gate in GATES:
            observation = {'status':'PASS'}
            if gate=='measurement': observation.update(value=5e-9,unit='s')
            self.attach_source(gate, observation)
            reports.append({'schema':'phase3_b_evidence_v1','profile_sha256':profile_pin['sha256'],
                            'identity':self.profile['identity'],'point':'TT','conditions':self.profile['points']['TT']['conditions'],
                            'gate':gate,'observations':{'check':observation}})
        return reports

    def evaluate(self, pin, reports):
        return assess(self.root,pin,[self.write(f'report{i}.json',r) for i,r in enumerate(reports)])

    def test_pending_approval_and_missing_coverage_block(self):
        pin=self.write('profile.json',self.profile)
        self.assertEqual(self.evaluate(pin,self.reports(pin))['status'],'BLOCKED')
        self.approve(); pin=self.write('profile.json',self.profile)
        result=self.evaluate(pin,self.reports(pin)[:-1])
        self.assertEqual(result['status'],'BLOCKED'); self.assertEqual(len(result['missing']),1)

    def test_complete_approved_gate_is_not_signoff(self):
        self.approve(); pin=self.write('profile.json',self.profile)
        result=self.evaluate(pin,self.reports(pin))
        self.assertEqual(result['status'],'PASS_B_EVIDENCE')
        self.assertFalse(result['signoff_achieved'])
        self.assertEqual(result['electrical_qualification'],'NOT_CHARACTERIZED')

    def test_negative_and_inconclusive_verdicts(self):
        self.approve(); pin=self.write('profile.json',self.profile)
        for verdict,expected in [('FAIL','FAIL'),('ERROR','ERROR'),('INCONCLUSIVE','BLOCKED'),('NOT_CHARACTERIZED','BLOCKED')]:
            reports=self.reports(pin); reports[2]['observations']['check']['status']=verdict
            self.attach_source('ownership', reports[2]['observations']['check'])
            self.assertEqual(self.evaluate(pin,reports)['status'],expected)
        reports=self.reports(pin); reports[-1]['observations']['check']['value']=2e-8
        with self.assertRaises(ValueError): self.evaluate(pin,reports)
        self.attach_source('measurement', reports[-1]['observations']['check'])
        self.assertEqual(self.evaluate(pin,reports)['status'],'FAIL')

    def test_identity_domain_duplicate_and_hash_rejected(self):
        self.approve(); pin=self.write('profile.json',self.profile)
        reports=self.reports(pin); bad=copy.deepcopy(reports)
        bad[0]['identity']['pex_sha256']='b'*64
        with self.assertRaises(ValueError): self.evaluate(pin,bad)
        bad=copy.deepcopy(reports); bad[0]['conditions']['vdd_v']=1.62
        with self.assertRaises(ValueError): self.evaluate(pin,bad)
        with self.assertRaises(ValueError): self.evaluate(pin,reports+[reports[0]])
        (self.root/'raw_function.json').write_text('{}')
        with self.assertRaises(ValueError): self.evaluate(pin,reports)

    def test_cannot_override_source_verdict(self):
        self.approve(); pin=self.write('profile.json',self.profile)
        reports=self.reports(pin)
        observation=reports[2]['observations']['check']
        observation['status']='INCONCLUSIVE'
        self.attach_source('ownership',observation)
        observation['status']='PASS'
        with self.assertRaises(ValueError): self.evaluate(pin,reports)

    def test_decision_does_not_cover_changed_profile(self):
        self.approve(); self.profile['points']['TT']['required']['measurement']['check']['max']=2e-8
        pin=self.write('profile.json',self.profile)
        with self.assertRaises(ValueError): self.evaluate(pin,self.reports(pin))


if __name__=='__main__': unittest.main()

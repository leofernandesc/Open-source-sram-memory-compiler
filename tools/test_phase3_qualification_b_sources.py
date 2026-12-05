"""Regression tests for semantic evidence adapters, using synthetic observations."""
import copy
import unittest
from phase3.qualification_b_sources import public_observations, internal_observations, ownership_observations, load_source


class SourcesTest(unittest.TestCase):
    def setUp(self):
        self.fixture = {i: dict(cycle=i, operation='idle' if i in (0,1,12) else
                                'read' if i in (6,7,9,11,13,14,15,16,17) else 'write',
                                row=i%4, expected=255 if i%2 else 0, rise_ns=10+20*i)
                        for i in range(18)}
        reads=[]
        for i,row in self.fixture.items():
            if row['operation']!='read':
                continue
            lanes=[dict(bit=bit,expected=row['expected']>>bit&1,status='PASS_PUBLIC_SAMPLE',
                        witness=dict(native_samples=4,duration_ns=.1), timing_status='STABLE_DATA',
                        tclk_to_data_ps=None,data_slew_ps=None) for bit in range(8)]
            reads.append(dict(cycle=i,row=row['row'],expected=row['expected'],controls_valid=True,
                              clock={'clk50_ns':row['rise_ns']+10},status='PASS_PUBLIC_SAMPLE',lanes=lanes))
        powers=[dict(cycle=i,operation=row['operation'],start_ns=row['rise_ns'],end_ns=row['rise_ns']+20,
                     energy_j=2e-12,average_power_w=1e-4) for i,row in self.fixture.items() if i>=2]
        self.public=dict(reads=reads,conditions=dict(period_ns=20,vdd_v=1.8),
                         power=dict(status='PROVISIONAL',conditions=dict(cycle_length_ns=20,supply_setpoint_v=1.8),cycle_results=powers))

    def test_stable_data_cannot_supply_transition_or_coverage(self):
        observations=public_observations(self.public,self.fixture)
        self.assertEqual(observations['coverage','clk_to_data/bit/0/rise']['status'],'INCONCLUSIVE')
        self.assertNotIn(('measurement','tclk_to_data_ps/cycle/7/bit/0'),observations)
        lane=self.public['reads'][1]['lanes'][0]
        lane.update(timing_status='MEASURED_EXPLORATORY',tclk_to_data_ps=51.,data_slew_ps=22.)
        observations=public_observations(self.public,self.fixture)
        self.assertEqual(observations['coverage','clk_to_data/bit/0/rise']['status'],'PASS')
        self.assertEqual(observations['measurement','tclk_to_data_ps/cycle/7/bit/0']['value'],51.)
        self.assertEqual(observations['coverage','clk_to_data/bit/0/fall']['status'],'INCONCLUSIVE')

    def test_reject_mismatched_witness_fixture_and_energy(self):
        for change in ('witness','row','power','duplicate'):
            report=copy.deepcopy(self.public)
            if change=='witness': report['reads'][0]['lanes'][0]['witness']=None
            elif change=='row': report['reads'][0]['row']=8
            elif change=='power': report['power']['cycle_results'][0]['average_power_w']=0
            else: report['reads'][0]['lanes'][1]['bit']=0
            with self.subTest(change=change), self.assertRaises(ValueError):
                public_observations(report,self.fixture)

    def test_internal_and_ownership_inconclusive_preserved(self):
        cycles=[]
        for i,row in self.fixture.items():
            lanes=[] if row['operation']=='idle' else [dict(bit=bit,expected=row['expected']>>bit&1,status='PASS') for bit in range(8)]
            cycles.append(dict(cycle=i,row=row['row'],operation=row['operation'],expected=row['expected'],
                               status='PASS',selection={'status':'PASS'},lanes=lanes))
        cycles[6]['lanes'][0]['status']='INCONCLUSIVE'; cycles[6]['status']='INCONCLUSIVE'
        report=dict(cycles=cycles,status='INCONCLUSIVE',cycle_status_counts={'PASS':17,'INCONCLUSIVE':1},
                    lane_status_counts={'PASS':119,'INCONCLUSIVE':1})
        obs=internal_observations(report,self.fixture)
        self.assertEqual(obs['function','internal/cycle/6/bit/0']['status'],'INCONCLUSIVE')
        cycles[6]['status']='PASS'
        with self.assertRaises(ValueError): internal_observations(report,self.fixture)
        ownership=dict(cycles=[dict(cycle=i,operation=row['operation'],status='INCONCLUSIVE' if i==2 else 'PASS')
                               for i,row in self.fixture.items()],status='INCONCLUSIVE',cycle_counts={'PASS':17,'INCONCLUSIVE':1})
        self.assertEqual(ownership_observations(ownership,self.fixture)['ownership','ownership/cycle/2']['status'],'INCONCLUSIVE')
        ownership['status']='PASS'
        with self.assertRaises(ValueError): ownership_observations(ownership,self.fixture)

    def test_unsupported_source_rejected(self):
        with self.assertRaises(ValueError): load_source(None,{'kind':'generic','report':{},'run':'unused'},{},{})


if __name__=='__main__': unittest.main()

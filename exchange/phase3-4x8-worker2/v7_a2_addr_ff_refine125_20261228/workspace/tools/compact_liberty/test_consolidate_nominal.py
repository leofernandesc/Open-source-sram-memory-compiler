import unittest

from consolidate_nominal import coverage, normalize
from query_nominal import select


class ConsolidatedNominal(unittest.TestCase):
    def test_query_requires_condition_and_preserves_nulls(self):
        rows=[dict(condition=k,corner='ss',metric='tACCESS',value=v,status=s)
              for k,v,s in [('original',None,'NOT_CHARACTERIZED'),
                            ('conditioned_history_nominal_edges',10e-9,'PASS'),
                            ('advanced_operating_point:+1ns',9e-9,'PASS')]]
        db={'measurements':rows}
        with self.assertRaises(ValueError):
            select(db,corner='ss')
        self.assertEqual(select(db,condition='original',corner='ss'),[])
        self.assertEqual(select(db,condition='conditioned_history_nominal_edges',corner='ss'),[rows[1]])
        self.assertEqual(select(db,condition='conditioned_history_nominal_edges',corner='tt'),[])

    def test_refuses_unmapped_supplement(self):
        with self.assertRaisesRegex(ValueError,'SS gap mapping'):
            normalize([],{},[dict(nominal_cycle=26,metric='E_WRITE')],
                      {'schedule':{'cycles':[]}},[])

    def test_refuses_nonfinite_pass(self):
        row={'condition':'original','corner':'tt','metric':'P_STATIC','status':'PASS','value':float('nan')}
        with self.assertRaisesRegex(ValueError,'measurement validity'):
            coverage([row])

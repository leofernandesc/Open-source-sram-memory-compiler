"""Test bracket decisions without running EDA or manufacturing observations."""
import unittest
from phase3_p5_addr_refinement_v3 import classify


class RefinementTest(unittest.TestCase):
    def test_pending_and_inconclusive(self):
        self.assertEqual(classify({3000:'PASS'},250)['state'],'AWAITING_ANCHORS')
        self.assertEqual(classify({3000:'PASS',-1000:'INCONCLUSIVE'},250)['state'],'REVIEW_REQUIRED')

    def test_domain_censoring(self):
        self.assertEqual(classify({3000:'PASS',-1000:'PASS'},250)['state'],'NO_FAIL_IN_DOMAIN')
        self.assertEqual(classify({3000:'FAIL',-1000:'FAIL'},250)['state'],'NO_PASS_IN_DOMAIN')

    def test_bracket_and_refinement(self):
        self.assertEqual(classify({3000:'PASS',-1000:'FAIL'},250)['next_offset_ps'],1000)
        result = classify({3000:'PASS',-1000:'FAIL',-500:'FAIL',-250:'PASS'},250)
        self.assertEqual(result,{'state':'BRACKETED_PROVISIONAL','bracket_ps':[-500,-250]})

    def test_nonmonotonic(self):
        self.assertEqual(classify({3000:'PASS',-1000:'FAIL',0:'PASS',1000:'FAIL'},250)['state'],'NONMONOTONIC')

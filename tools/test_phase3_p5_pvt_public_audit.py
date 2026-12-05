import unittest

import numpy as np

from phase3_p5_pvt_public_audit import edge_times, inspect_read, suffix


class PublicAuditTest(unittest.TestCase):
    def test_edges_scale_at_both_supplies(self):
        t = np.array([0., .025, .05, .075, .1])
        for vdd in (1.62, 1.8):
            for rising in (True, False):
                values = vdd*np.linspace(0,1,5)
                times, brackets = edge_times(t,values if rising else values[::-1],vdd,rising)
                np.testing.assert_allclose(times,[.02,.05,.08])
                self.assertEqual(len(brackets),3)

    def test_recrossing_rejected(self):
        with self.assertRaises(ValueError):
            edge_times(np.arange(5),np.array([0.,1.,0.,1.,1.62]),1.62,True)

    def test_suffix_requires_native_support_and_duration(self):
        time = np.array([0.,.025,.05,.075,.1])
        margins = np.ones((5,2))
        margins[1,0] = -1
        result = suffix(time,margins,time)
        self.assertAlmostEqual(result['valid_from_ns'],.0375)
        self.assertEqual(result['native_samples'],3)
        self.assertIsNone(suffix(time,margins,time[[0,4]]))
        margins[3,1] = -1
        self.assertIsNone(suffix(time,margins,time))

    def test_public_read_uses_scaled_rails_and_absolute_current_limit(self):
        vdd = 1.62
        time = np.linspace(19.8,21.1,131)
        signals = np.zeros((len(time),31))
        signals[:,0] = vdd*np.clip((20.05-time)/.05,0,1)
        signals[:,1:9] = vdd*np.clip((time-20.2)/.1,0,1)[:,None]
        signals[:,9] = vdd
        signals[:,14] = vdd
        cycle = dict(fall_ns=20,sample_ns=21,expected=255,cycle=6,row=0)
        report = inspect_read(time,signals,cycle,vdd)
        self.assertEqual(report['status'],'PASS_PUBLIC_SAMPLE')
        self.assertTrue(all(l['timing_status']=='MEASURED_EXPLORATORY' for l in report['lanes']))
        signals[:,15] = 51e-6
        self.assertEqual(inspect_read(time,signals,cycle,vdd)['status'],'FAIL_PUBLIC_SAMPLE')
        signals[:,15] = 0
        signals[time>=20.95,1] = .79*vdd
        self.assertEqual(inspect_read(time,signals,cycle,vdd)['status'],'FAIL_PUBLIC_SAMPLE')


if __name__ == '__main__':
    unittest.main()

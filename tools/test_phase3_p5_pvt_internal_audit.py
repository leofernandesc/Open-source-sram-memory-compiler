import unittest

import numpy as np

from phase3_p5_pvt_internal_audit import continuous, crossings, selection, write_lane, read_lane


class InternalAuditTest(unittest.TestCase):
    def test_continuous_bands_and_native_support(self):
        for vdd in (1.62, 1.8):
            t = np.array([0., .025, .05, .075, .1])
            values = np.tile([.81*vdd, .19*vdd], (5, 1))
            self.assertEqual(continuous(t, values, 0., .1, [1, 0], vdd)['status'], 'PASS')
            self.assertEqual(continuous(t[[0, 4]], values[[0, 4]], 0., .1, [1, 0], vdd)['status'], 'INCONCLUSIVE')
            values[2, 0] = .5*vdd
            self.assertEqual(continuous(t, values, 0., .1, [1, 0], vdd)['status'], 'INCONCLUSIVE')
            values[2, 0] = .1*vdd
            self.assertEqual(continuous(t, values, 0., .1, [1, 0], vdd)['status'], 'FAIL')
            self.assertAlmostEqual(crossings(t, vdd*np.linspace(0, 1, 5), 0., .1, .8*vdd)[0], .08)

    def test_selection_rejects_second_wordline(self):
        t = np.linspace(0, 10.1, 1011)
        vdd = 1.62
        ramp = vdd*np.clip((t-1)/.1, 0, 1)
        wl = np.column_stack([ramp, np.zeros((len(t), 3))])
        s = dict(wl=wl, mode=np.tile([0., vdd], (len(t), 1)), addr=np.zeros((len(t), 2)))
        rec = dict(rise_ns=0., fall_ns=10., row=0, operation='read')
        self.assertEqual(selection(t, s, rec, vdd)['status'], 'PASS')
        wl[:, 1] = ramp
        self.assertEqual(selection(t, s, rec, vdd)['status'], 'FAIL')

    def test_write_rejects_late_din(self):
        t = np.linspace(0, 20, 2001)
        vdd = 1.62
        s = dict(cell=np.tile([vdd, 0.], (len(t), 1)), din=vdd*np.clip((t-1)/.1, 0, 1), pad=np.full(len(t), vdd))
        rec = dict(rise_ns=0., fall_ns=10., expected=1)
        self.assertEqual(write_lane(t, s, rec, 0, vdd, 2., 19.)['status'], 'PASS')
        self.assertEqual(write_lane(t, s, rec, 0, vdd, .5, 19.)['status'], 'FAIL')
        self.assertEqual(write_lane(t, s, rec, 0, vdd, None, 19.)['status'], 'INCONCLUSIVE')

    def test_read_order_and_wrong_capture(self):
        t = np.linspace(0, 40, 4001)
        vdd = 1.62
        one = np.full(len(t), vdd)
        zero = np.zeros(len(t))
        s = dict(cell=np.column_stack([one, zero]), recovery=np.column_stack([one, one]),
                 sense=np.column_stack([one, zero]), d=one, q=one, pad=one,
                 capture=vdd*np.clip((t-20.1)/.1, 0, 1),
                 sclk=vdd*np.clip((t-14)/.1, 0, 1), bl=np.column_stack([one, zero]))
        rec = dict(rise_ns=10., fall_ns=20., sample_ns=21., expected=1, calibration={'weak_on_ns':21.5})
        self.assertEqual(read_lane(t, s, rec, 0, vdd, 13.)['status'], 'PASS')
        self.assertEqual(read_lane(t, s, rec, 0, vdd, 15.)['status'], 'INCONCLUSIVE')
        s['q'] = zero
        self.assertEqual(read_lane(t, s, rec, 0, vdd, 13.)['status'], 'FAIL')


if __name__ == '__main__':
    unittest.main()

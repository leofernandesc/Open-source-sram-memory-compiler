import unittest

import numpy as np

from phase3_p5_pvt_ownership_audit import Ownership, OUTPUT_ENABLES, LIMIT_A
from review_phase3_bus_ss import Trace


def fixture(vdd):
    time = np.linspace(0, 1, 101)
    names = ['time', 'v(HOST_EN)', 'v(HOST_WEAK_EN)', *(f'v(DATA{i})' for i in range(8)),
             *OUTPUT_ENABLES, *(f'i({prefix}{i})' for prefix in
                               ('v_sense_host', 'v_dut', 'v_sense_weak') for i in range(8))]
    cols = {name:i for i,name in enumerate(names)}
    rows = np.zeros((len(time),len(names)))
    rows[:,0] = time*1e-9
    return time, rows, cols, Ownership(Trace(rows,cols),vdd)


class OwnershipTest(unittest.TestCase):
    def test_drive_release_and_scaled_thresholds(self):
        for vdd in (1.62, 1.8):
            time, rows, cols, observer = fixture(vdd)
            rows[:,cols['v(HOST_WEAK_EN)']] = vdd
            active = time < .5
            for bit in range(8):
                pad, te, host, dut, weak = observer.lane(bit)
                rows[:,pad] = np.where(active,.5*vdd,vdd)
                rows[:,te] = np.where(active,0,vdd)
                rows[:,weak] = np.where(active,2*LIMIT_A,0)
                rows[:,dut] = np.where(active,-2*LIMIT_A,0)
            report = observer.probe(255,.1,.4,.9)
            self.assertEqual(report['status'],'PASS')
            self.assertAlmostEqual(observer.on, vdd*5/9)
            self.assertAlmostEqual(observer.off, vdd*4/9)
            rows[:,observer.lane(3)[1]] = 0
            self.assertEqual(observer.probe(255,.1,.4,.9)['lanes'][3]['status'],'INCONCLUSIVE')

    def test_strong_write_and_sustained_opposition(self):
        vdd = 1.62
        time, rows, cols, observer = fixture(vdd)
        rows[:,cols['v(HOST_EN)']] = vdd
        for bit in range(8):
            pad, te, *_ = observer.lane(bit)
            rows[:,pad] = rows[:,te] = vdd
        self.assertEqual(observer.write(.1,.9,.2,255)['status'],'PASS')
        pad, te, host, dut, _ = observer.lane(4)
        active = (time>=.3)&(time<=.6)
        rows[active,te] = 0
        rows[active,host] = 2*LIMIT_A
        rows[active,dut] = -2*LIMIT_A
        result = observer.write(.1,.9,.2,255)
        self.assertEqual(result['status'],'FAIL')
        self.assertIsNotNone(result['lanes'][4]['sustained_opposition'])

    def test_isolated_gap_requires_native_quiet(self):
        time, rows, cols, observer = fixture(1.62)
        for bit in range(8):
            rows[:,observer.lane(bit)[1]] = 1.62
        self.assertIsNotNone(observer.gap(.1,.9))
        self.assertIsNone(observer.gap(.1,.12))
        rows[(time>=.3)&(time<=.6),observer.lane(0)[3]] = 2*LIMIT_A
        self.assertIsNone(observer.gap(.1,.9))


if __name__ == '__main__':
    unittest.main()

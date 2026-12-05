"""Native interpolation and incorrect clock ramp rejection."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from phase3_p5_clock_slew_audit import measure_clock


class ClockSlewAuditTest(unittest.TestCase):
    def waveform(self,path,slew):
        with path.open('w') as stream:
            stream.write('time v(CLK)\n')
            for index in range(1,37):
                center=10*index+.025
                half = slew/2000
                for offset in (-.11,-half,-half/2,0,half/2,half,.11):
                    v=max(0.,min(1.8,1.8*(offset/(slew/1000)+.5)))
                    if index%2==0:
                        v=1.8-v
                    stream.write(f'{(center+offset)*1e-9:.17g} {v:.17g}\n')

    def test_measured_edges(self):
        with TemporaryDirectory() as directory:
            path=Path(directory)/'waveform.dat'
            for slew in (25,50,100):
                self.waveform(path,slew)
                events=measure_clock(path,slew)
                self.assertEqual(len(events),36)
                self.assertAlmostEqual(events[-1]['slew_20_80_ps'],.6*slew,places=6)

    def test_reject_wrong_slew(self):
        with TemporaryDirectory() as directory:
            path=Path(directory)/'waveform.dat'
            self.waveform(path,50)
            with self.assertRaisesRegex(ValueError,'Clock crossing differs'):
                measure_clock(path,100)

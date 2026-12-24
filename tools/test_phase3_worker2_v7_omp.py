import tempfile
import unittest
from pathlib import Path

import phase3_worker2_v7_omp as omp


class BenchmarkTests(unittest.TestCase):
    def test_admission(self):
        states = {'_decision_FF-DATA%d' % b: 'BRACKET_OBSERVED' for b in range(1,8)}
        self.assertTrue(omp.ready(states))
        self.assertFalse(omp.ready(dict(states, next='PENDING')))
        states['_decision_FF-DATA7'] = 'REVIEW_REQUIRED'
        self.assertFalse(omp.ready(states))
        del states['_decision_FF-DATA7']
        self.assertFalse(omp.ready(states))

    def test_integrity_and_gain(self):
        ref = omp.reference()
        sim = dict(status='COMPLETED', returncode=0, errors=[], model_files_verified=319,
                   elapsed_s=ref['elapsed_s']/1.16, waveform_sha256=ref['artifacts']['waveform.dat'],
                   currents_sha256=ref['artifacts']['currents.dat'])
        self.assertTrue(omp.compare(ref, sim, ref)['eligible_for_review'])
        for k,v in [('elapsed_s',ref['elapsed_s']),('waveform_sha256','x'),('currents_sha256','x')]:
            self.assertFalse(omp.compare(ref, dict(sim, **{k:v}), ref)['eligible_for_review'])
        self.assertFalse(omp.compare(ref,sim,dict(ref,status='FAIL'))['eligible_for_review'])
        with self.assertRaises(RuntimeError):
            omp.compare(ref,dict(sim,returncode=1),ref)

    def test_decks(self):
        work = omp.q.BUNDLE/'workspace'
        with tempfile.TemporaryDirectory() as tmp:
            for n in omp.ORDER:
                dest = Path(tmp)/str(n)
                omp.prepare(work,dest,n)
                text = (dest/'bench.spice').read_text()
                self.assertEqual(text.replace(f'set num_threads={n}','set num_threads=1'),
                                 (work/omp.REL/'bench.spice').read_text())
                for name,digest in omp.read(dest/'preflight.json')['outputs'].items():
                    self.assertEqual(omp.sha(dest/name),digest)
                with self.assertRaises(FileExistsError):
                    omp.prepare(work,dest,n)


if __name__ == '__main__':
    unittest.main()

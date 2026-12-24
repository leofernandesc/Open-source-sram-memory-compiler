import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
        metrics = omp.compare(ref, sim, ref)
        self.assertTrue(metrics['eligible_for_review'])
        self.assertEqual(metrics['status'], ref['status'])
        self.assertEqual(metrics['gates'], ref['gates'])
        self.assertEqual(metrics['crossings'], ref['crossings'])
        self.assertEqual(metrics['model_files_verified'], 319)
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
                run = dest/omp.RUN_DIR
                self.assertTrue((dest/'monitor.py').is_file())
                self.assertFalse((dest/'bench.spice').exists())
                text = (run/'bench.spice').read_text()
                self.assertEqual(text.replace(f'set num_threads={n}','set num_threads=1'),
                                 (work/omp.REL/'bench.spice').read_text())
                for name,digest in omp.read(run/'preflight.json')['outputs'].items():
                    self.assertEqual(omp.sha(run/name),digest)
                with self.assertRaises(FileExistsError):
                    omp.prepare(work,dest,n)

    def test_legacy_incomplete_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'omp'
            dest = root/'4'
            dest.mkdir(parents=True)
            (dest/'preflight.json').write_text('{"gate": "READY"}\n')
            (dest/'monitor.py').write_text('# monitor\n')
            (dest/'bench.spice').write_text('deck\n')
            with mock.patch.object(omp, 'ROOT', root):
                self.assertTrue(omp.legacy_incomplete(dest))
                self.assertEqual(omp.progress(), (4, []))
                manifest = omp.archive_legacy(dest, 4)
                self.assertFalse(dest.exists())
                self.assertFalse(omp.legacy_incomplete(dest))
                archive = root/manifest['archive']
                self.assertTrue((archive/'bench.spice').is_file())
                self.assertEqual(manifest['files'],
                                 {p.relative_to(archive).as_posix(): omp.sha(p)
                                  for p in archive.rglob('*') if p.is_file()})
                receipt = root/omp.ARCHIVE_DIR/(archive.name + '.json')
                self.assertEqual(omp.read(receipt), manifest)
                self.assertEqual(omp.progress(), (4, []))

    def test_interrupted_new_attempt_requires_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'omp'
            dest = root/'4'
            (dest/omp.RUN_DIR).mkdir(parents=True)
            (dest/omp.RUN_DIR/'attempt.json').write_text('{}\n')
            with mock.patch.object(omp, 'ROOT', root):
                self.assertFalse(omp.legacy_incomplete(dest))
                with self.assertRaisesRegex(RuntimeError, 'Interrupted OMP attempt'):
                    omp.progress()
                (dest/omp.RUN_DIR/'attempt.json').unlink()
                with self.assertRaisesRegex(RuntimeError, 'Interrupted OMP attempt'):
                    omp.progress()


if __name__ == '__main__':
    unittest.main()

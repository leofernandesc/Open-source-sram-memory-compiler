"""Exercise distributed ownership/wordline checks in the public fixture auditor."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from phase6_public_fixture import audit_checkpoints, audit_samples, make_deck, sha, validate
from phase6_public_rc_fixture import checkpoint_deck


class PublicFixtureTests(unittest.TestCase):
    def setUp(self):
        _, self.plan = make_deck(8, 'TT', [7], 'klu', diagnostic=True)
        self.plan['gate_groups'] = [[11, 12]] + [[i] for i in range(13, 20)]
        self.plan['row_groups'] = [[20, 21]] + [[i] for i in range(22, 29)]
        self.plan['vectors'] = [f'v(n{i})' for i in range(28)]
        self.info = {'depth': 8}

    def waveform(self, *, bad_owner=False, bad_row=False, overlap=False):
        samples = [[0.] * 29]
        for cycle in self.plan['cycles']:
            row = [0.] * 29
            row[0] = (cycle['rise_ns'] + 3) * 1e-9
            if cycle['operation'] != 'idle':
                for i in self.plan['row_groups'][cycle['address']]:
                    row[i] = 1.8
                if overlap:
                    row[21] = 1.8
                if bad_row:
                    row[self.plan['row_groups'][cycle['address']][0]] = .5
            samples.append(row)
            for offset in (12.1, 13, 14):
                row = [0.] * 29
                row[0] = (cycle['rise_ns'] + offset) * 1e-9
                row[1] = 1.8 if cycle['operation'] == 'write' else 0.
                row[2] = 1.8 if cycle['operation'] == 'idle' else 0.
                for bit in range(8):
                    row[3 + bit] = 1.8 if cycle['expected'] & (1 << bit) else 0.
                for i in range(11, 20):
                    row[i] = 0. if cycle['operation'] == 'read' else 1.8
                if bad_owner and cycle['operation'] == 'read':
                    row[12] = 1.8
                samples.append(row)
        samples.append([self.plan['stop_ns'] * 1e-9] + [0.] * 28)
        return io.StringIO('time ' + ' '.join(self.plan['vectors']) + '\n' +
                           '\n'.join(' '.join(map(str, row)) for row in samples))

    def test_all_distributed_gates_pass(self):
        overlap, cycles = audit_samples(self.waveform(), self.info, self.plan)
        self.assertEqual(overlap, 0)
        self.assertTrue(all(c['pass'] for c in cycles))

    def test_one_bad_ownership_endpoint_fails_read(self):
        _, cycles = audit_samples(self.waveform(bad_owner=True), self.info, self.plan)
        self.assertFalse(cycles[2]['gate_ok'])
        self.assertFalse(cycles[2]['pass'])

    def test_missing_selected_level_fails(self):
        _, cycles = audit_samples(self.waveform(bad_row=True), self.info, self.plan)
        self.assertFalse(cycles[1]['selected_row_ok'])

    def test_partial_nonselected_wordline_overlap_fails(self):
        overlap, cycles = audit_samples(self.waveform(overlap=True), self.info, self.plan)
        self.assertEqual(overlap, 2)
        self.assertFalse(cycles[1]['selected_row_ok'])

    def test_diagnostic_checkpoints_preserve_final_waveform(self):
        deck, plan = make_deck(8, 'TT', [7], 'klu', diagnostic=True)
        revised = checkpoint_deck(deck, plan)
        self.assertEqual([entry['after_ns'] for entry in plan['checkpoints']], [26, 46, 66, 86])
        self.assertEqual(revised.count('\ntran '), 1)
        self.assertEqual(revised.count('\nresume\n'), 4)
        self.assertEqual(revised.count('\ndelete all\n'), 4)
        for entry in plan['checkpoints']:
            self.assertIn(f"wrdata {entry['file']} " + ' '.join(plan['vectors']), revised)
        self.assertIn('wrdata waveform.dat ' + ' '.join(plan['vectors']), revised)
        self.assertIn('tran 10p 90n 0 25p', revised)

    def test_checkpoints_reject_qualification_fixture(self):
        deck, plan = make_deck(8, 'TT', list(range(8)), 'klu')
        with self.assertRaisesRegex(ValueError, 'diagnostic coverage'):
            checkpoint_deck(deck, plan)

    def test_sensitivity_requires_diagnostic_coverage_and_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder/'core.spice').write_text('modified')
            (folder/'plan.json').write_text(json.dumps(dict(coverage='DIAGNOSTIC')))
            (folder/'sensitivity.json').write_text(json.dumps(dict(status='DIAGNOSTIC_ONLY',
                modified_core_sha256=sha(folder/'core.spice'), parent_manifest_sha256='a'*64)))
            info = dict(coverage='DIAGNOSTIC', physical_identity={'gds_sha256':'b'*64},
                inputs={n:sha(folder/n) for n in ('core.spice','plan.json','sensitivity.json')},
                diagnostic_sensitivity=dict(report_sha256=sha(folder/'sensitivity.json'),
                                            parent_manifest_sha256='a'*64))
            def write():
                (folder/'manifest.json').write_text(json.dumps(info))
            write()
            validate(folder)
            info['coverage'] = 'FULL'
            write()
            with self.assertRaisesRegex(ValueError, 'diagnostic coverage'):
                validate(folder)
            info['coverage'] = 'DIAGNOSTIC'
            info['diagnostic_sensitivity']['parent_manifest_sha256'] = 'c'*64
            write()
            with self.assertRaisesRegex(ValueError, 'provenance mismatch'):
                validate(folder)
            info.pop('diagnostic_sensitivity')
            write()
            with self.assertRaisesRegex(ValueError, 'diagnostic coverage'):
                validate(folder)

    def test_partial_checkpoint_audit_preserves_diagnostic_scope(self):
        self.plan['checkpoints'] = [dict(file='checkpoint_01.dat', after_ns=26),
                                    dict(file='checkpoint_02.dat', after_ns=46)]
        lines = self.waveform().getvalue().splitlines()
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            first = folder / 'checkpoint_01.dat'
            first.write_text('\n'.join([*lines[:6], ' '.join(['2.6001e-8'] + ['0']*28)])+'\n')
            second = folder / 'checkpoint_02.dat'
            second.write_bytes(first.read_bytes())
            receipt = {'returncode': 124, 'checkpoint_sha256': {p.name: sha(p) for p in (first, second)}}
            (folder / 'receipt.json').write_text(json.dumps(receipt))
            audit_checkpoints(folder, self.info, self.plan, receipt)
            report = json.loads((folder / 'checkpoint_audit.json').read_text())
            self.assertEqual(report['status'], 'DIAGNOSTIC_ONLY')
            self.assertEqual(report['prefixes'][0]['status'], 'DIAGNOSTIC_PREFIX_AUDITED')
            self.assertEqual(report['prefixes'][0]['cycles_passed'], 1)
            self.assertEqual(report['prefixes'][1]['status'], 'INCOMPLETE_OR_INVALID_PREFIX')
            self.assertFalse((folder / 'audit.json').exists())


if __name__ == '__main__':
    unittest.main()

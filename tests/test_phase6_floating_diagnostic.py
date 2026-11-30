"""Check floating-star reduction and diagnostic-only provenance."""
from decimal import Decimal
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from phase6_public_floating_diagnostic import reduce_star
from phase6_public_fixture import validate, sha


class FloatingDiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.cards = [['C1', 'a', 'f', '2f'], ['C2', 'f', 'b', '3f'],
                      ['C3', 'f', 'c', '5f'], ['C4', 'f', 'd', '0']]
        self.core = '.subckt example a b c d\n' + '\n'.join(
            ' '.join(c) for c in self.cards) + '\nR1 a b 10\n.ends\n'

    def test_exact_reduced_capacitance_matrix(self):
        core, report = reduce_star(self.core, 'f', self.cards)
        self.assertEqual(report['total_ff'], '10')
        self.assertEqual(report['zero_literals'], 1)
        self.assertEqual(report['positive_neighbors'], 3)
        self.assertEqual({(a,b): Decimal(v[:-1]) for _,a,b,v in report['added']},
                         {('a','b'): Decimal('.6'), ('a','c'): Decimal('1'),
                          ('b','c'): Decimal('1.5')})
        self.assertIn('R1 a b 10\n', core)
        self.assertNotIn(' f ', core)

    def test_mos_resistor_port_and_incidence_rejected(self):
        for core, message in [
            (self.core.replace('.ends', 'R2 f a 1\n.ends'), 'non-capacitive'),
            (self.core.replace('.ends', 'X1 f a b c model\n.ends'), 'non-capacitive'),
            (self.core.replace('example a b c d', 'example a b c d f'), 'port'),
            (self.core.replace('2f', '2.1f'), 'incidence differs'),
        ]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                reduce_star(core, 'f', self.cards)

    def test_reduced_provenance_requires_diagnostic_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'core.spice').write_text('reduced')
            (folder/'plan.json').write_text(json.dumps(dict(coverage='DIAGNOSTIC')))
            (folder/'reduction.json').write_text(json.dumps(dict(status='DIAGNOSTIC_ONLY',
                reduced_core_sha256=sha(folder/'core.spice'), parent_manifest_sha256='a'*64)))
            info = dict(coverage='DIAGNOSTIC', physical_identity={'gds_sha256':'b'*64},
                inputs={n:sha(folder/n) for n in ('core.spice','plan.json','reduction.json')},
                diagnostic_reduction=dict(report_sha256=sha(folder/'reduction.json'),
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
            info.pop('diagnostic_reduction')
            write()
            with self.assertRaisesRegex(ValueError, 'diagnostic coverage'):
                validate(folder)


if __name__ == '__main__':
    unittest.main()

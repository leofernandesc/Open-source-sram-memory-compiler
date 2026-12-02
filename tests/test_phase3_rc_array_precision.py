"""Protect the source-derived C-only precision recovery."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from phase6_array_pex import restore_rounded_c_only


class ArrayPrecisionTests(unittest.TestCase):
    def setUp(self):
        self.cap = 'C0 VDD VSS 297.01f\nC1 other VSS 1f\n'
        self.ext = 'scale 1000 1 500000\nnode "VDD" 197 297006 20 30 pdif\n'
        self.pairs = [dict(net_a='VDD', net_b='VSS', rc_ff=297.00528,
                           c_only_ff=297.01, match=False)]

    def test_recovers_native_literal_without_fitting_rc(self):
        fixed, repairs = restore_rounded_c_only(self.cap, self.ext, self.pairs)
        self.assertEqual(fixed, 'C0 VDD VSS 2.97006E-13\nC1 other VSS 1f\n')
        self.assertEqual(repairs[0]['source_capacitance_af'], '297006')

    def test_preserves_floating_annotation(self):
        cap = self.cap.replace('297.01f', '297.01f ; **FLOATING')
        fixed, repairs = restore_rounded_c_only(cap, self.ext, self.pairs)
        self.assertEqual(fixed, 'C0 VDD VSS 2.97006E-13 ; **FLOATING\nC1 other VSS 1f\n')
        self.assertEqual(len(repairs), 1)

    def test_rejects_unrecognized_trailing_tokens(self):
        cap = self.cap.replace('297.01f', '297.01f unexpected')
        self.assertEqual(restore_rounded_c_only(cap, self.ext, self.pairs), (cap, []))

    def test_rejects_difference_larger_than_print_precision(self):
        self.assertEqual(restore_rounded_c_only(self.cap, self.ext.replace('297006', '297000'), self.pairs), (self.cap, []))

    def test_rejects_explicit_coupling(self):
        self.assertEqual(restore_rounded_c_only(self.cap, self.ext + 'cap "VDD" "VSS" 10\n', self.pairs), (self.cap, []))

    def test_rejects_ambiguous_cards(self):
        cap = self.cap + 'C2 VDD VSS 297.01f\n'
        self.assertEqual(restore_rounded_c_only(cap, self.ext, self.pairs), (cap, []))

    def test_rejects_duplicate_native_nodes(self):
        self.assertEqual(restore_rounded_c_only(self.cap, self.ext + self.ext.splitlines()[1] + "\n", self.pairs), (self.cap, []))

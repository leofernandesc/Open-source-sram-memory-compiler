"""Offline assertions on the sealed deck. Run with SOURCE_PHASE3 and UNIFORM_RUN."""
from copy import deepcopy
import os
from pathlib import Path
import tempfile
import unittest

from build_variant import Circuit, LEAF, PHYSICAL, REPLACE, audit_sources, build, cards, load, sha, strongarm


class UniformTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = Path(os.environ['SOURCE_PHASE3']).resolve()
        cls.directory = Path(os.environ['UNIFORM_RUN']).resolve()
        cls.record = load(cls.directory/'changes.json')
        cls.base = cards(audit_sources(cls.source, cls.directory.name)[0]['binding'].read_text())
        cls.text = (cls.directory/'binding.spice').read_text()
        cls.candidate = cards(cls.text)
        cls.leaf = cards((cls.directory/'strongarm_pex.spice').read_text())

    def test_reproducible_preflight(self):
        with tempfile.TemporaryDirectory() as output:
            fresh = Path(output)/self.directory.name
            build(self.source, fresh, self.directory.name)
            seal = load(self.directory/'preflight.json')
            self.assertEqual(seal, load(fresh/'preflight.json'))
            for name, expected in seal['outputs'].items():
                self.assertEqual(expected, sha(self.directory/name))

    def test_exact_delta_and_instance_ports(self):
        old = self.base
        new = self.candidate
        expected = set(self.record['removed_cards'])
        self.assertEqual(old.keys() - new.keys(), expected)
        self.assertEqual(sum(name.startswith('x') for name in expected), 35)
        self.assertTrue(all(old[n] == new[n] for n in old.keys() & new.keys()))
        self.assertEqual(set(self.record['physical_lanes']), set(map(str, PHYSICAL)))
        self.assertEqual(set(self.record['replaced_lanes']), set(map(str, REPLACE)))
        self.assertEqual(self.record['audited_storage_nodes'], 64)
        ports = ('bl', 'blb', 'sclk', 'vdd', 'vss', 'sa', 'sab')
        self.assertEqual(sum(d[-1] == LEAF for d in new.values()), 5)
        for bit in REPLACE:
            lane = self.record['replaced_lanes'][str(bit)]
            nets = lane['nets']
            self.assertEqual(new[f'xuniform{bit}'], [*(nets[p] for p in ports), LEAF])
            self.assertEqual(len(lane['old_roles']), 7)
            for side in ('sa', 'sab'):
                buf = new[f'xuniform_buf{bit}_{side}']
                self.assertEqual(buf[:-1], [nets[side], *[nets['vss']]*2, *[nets['vdd']]*2, lane[side+'_route']])
            self.assertTrue(all(n in new for n in lane['mux_gates']))
            self.assertFalse(set(lane['tail_nodes']) & {pin for d in new.values() for pin in d[:-1]})

    def test_no_new_capacitive_only_plates(self):
        def active_nets(elements):
            return {net for key, unit in elements.items() if key[0] in 'rx'
                    for net in (unit[:-1] if key.startswith('xuniform')
                                else unit[:4] if key[0] == 'x' else unit[:2])}
        orphaned = active_nets(self.base) - active_nets(self.candidate)
        self.assertFalse({net for key, unit in self.candidate.items() if key[0] == 'c'
                          for net in unit[:2] if net in orphaned})

    def test_negative_connectivity(self):
        ports = 'BL BLB SCLK VDD VSS SA SAB'.split()
        roles = strongarm(Circuit(self.leaf), ports)
        with self.assertRaises(AssertionError):
            strongarm(Circuit(self.leaf), 'BLB BL SCLK VDD VSS SA SAB'.split())
        with self.assertRaises(AssertionError):
            cards(self.text + '\nXUNIFORM0 invalid duplicate\n')
        for terminal, bad in ((1, '0'), (3, 'VDD')):
            edited = deepcopy(self.leaf)
            edited[roles['tail']][terminal] = bad
            with self.assertRaises(AssertionError):
                strongarm(Circuit(edited), ports)

    def test_stimulus_and_wrapper_preservation(self):
        reference = audit_sources(self.source, self.directory.name)[0]['bench'].read_text()
        deck = (self.directory/'bench.spice').read_text()
        allowed = ('.save ', 'wrdata ', '.include "strongarm_pex.spice"', '.include "buf_1.spice"')
        self.assertEqual([l for l in reference.splitlines() if not l.startswith(allowed)],
                         [l for l in deck.splitlines() if not l.startswith(allowed)])
        self.assertIn('tran 10p 250n 0 25p', deck)
        self.assertIn('.subckt sram_4x8_wrapper ' + ' '.join(self.record['ports']), self.text)


if __name__ == '__main__':
    unittest.main()

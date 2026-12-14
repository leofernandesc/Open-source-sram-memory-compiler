import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import nominal_ss


class NominalComplement(unittest.TestCase):
    def test_schedule_groups_missing_nominal_points_without_extra_lead(self):
        input_path,=(nominal_ss.ROOT/'build/liberty4x8_inputs').glob('*acesso_io_potencia.zip')
        with zipfile.ZipFile(input_path) as z:
            raw=json.loads(z.read('SS/schedule.json'))['cycles']
        compact=nominal_ss.plan_cycles(raw)
        self.assertEqual(compact[-1]['end_ns'],546.5)
        for c,h in zip(compact[:5],raw[:5]):
            for name in ('kind','row','rise_ns','fall_ns','control_start_ns'):
                self.assertEqual(c[name],h[name])
        writes=[c for c in compact if c['kind']=='write']
        for c in writes:
            self.assertEqual(c['host_enable_ns']-c['rise_ns'],-1.5)
            self.assertAlmostEqual(c['host_payload_ns']-c['rise_ns'],-2.9)
            read=compact[c['readback_cycle']]
            self.assertEqual((read['row'],read['expected']),(c['row'],c['expected']))
            self.assertEqual(read['write_cycle'],c['cycle'])
        for c in compact:
            if c.get('nominal_cycle') in (26,29):
                preceding=next(w for w in reversed(writes) if w['cycle']<c['cycle'])
                self.assertEqual(preceding['expected'],c['expected'])
                self.assertNotEqual(preceding['row'],c['row'])
            if 'energy_ref' in c:
                ref=compact[c['energy_ref']]
                self.assertEqual((ref['row'],ref['initial_contents']),(c['row'],c['initial_contents']))
                self.assertEqual(ref['end_ns']-ref['start_ns'],20)
        self.assertEqual([(c['row'],c['previous_word'],c['expected']) for c in compact if c['kind']=='read'],
                         [(0,255,0),(1,0,255),(2,255,0),(3,0,255)])

    def test_mocked_supervisor_archives_each_terminal_result(self):
        for status,code in [('PASS',0),('CHARACTERIZATION_GAPS',2),
                            ('FUNCTIONAL_FAILED',1),('SIMULATION_FAILED',1)]:
            with tempfile.TemporaryDirectory() as work:
                root=Path(work)
                s=nominal_ss.supervisor
                with patch.object(s,'LOCK',root/'lock'), patch.object(nominal_ss,'check'), \
                     patch.object(s,'check_models') as models, \
                     patch.object(s,'run_case',return_value=status) as simulate, \
                     patch.object(s,'archive_run') as package:
                    self.assertEqual(nominal_ss.execute(root),code)
                    models.assert_called_once_with(root,'SS')
                    simulate.assert_called_once_with(root/'SS',analyst=nominal_ss.analyze)
                    package.assert_called_once_with(root,nominal_ss.EXTRA)
                self.assertEqual(nominal_ss.LOAD(root/'status.json')['status'],status)

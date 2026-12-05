"""Offline tests for the ECO restart, using a fake Netgen and transient."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

spec=spec_from_file_location('clock_eco_campaign',Path(__file__).with_name('campaign.py'))
eco=module_from_spec(spec)
spec.loader.exec_module(eco)

SOURCE = eco.BUILD/'sram8x8_clock_eco_pclk'


def fake_transient(command, log, path, working, container, limits):
    assert command[:5]==['timeout','--foreground','-k','10s',str(eco.TIMEOUT)]
    cfg=eco.PILOT.load(path/'observations.json')
    labels=cfg['labels']
    for file,group in (('waveform.dat','main'),('internal.dat','internal')):
        vectors=cfg[group]
        with (path/file).open('w') as wave:
            wave.write('time '+' '.join(vectors)+'\n')
            for t in (0,22,25,42,45,50,52,54,56,58,60,62,64,66,82,85,90):
                values={}
                for b in range(8):
                    bit=(0xA4>>b)&1
                    values[f'v(DATA{b})']=1.8*bit
                    for key,val in {f'r7_q{b}':bit,f'r7_qb{b}':1-bit,
                                    f'r7_wl_left_gate{b}':t>=52,f'r7_wl_right_gate{b}':t>=52,
                                    f'sclk_local{b}':56<=t<64,f'output_capture_clk{b}':t>=60,
                                    f'prech_local{b}':52<=t<66,
                                    f'bl{b}':.7+.05*bit,f'blb{b}':.75-.05*bit,
                                    f'output_capture_d{b}':bit if t>=56 else 1-bit}.items():
                        if key in labels:
                            values[f'v({labels[key]})']=1.8*val
                for key,node in labels.items():
                    if key.startswith('prech_gate'):
                        values[f'v({node})']=1.8*(52<=t<66)
                # Shared nodes can appear under multiple aliases. Use the local
                # terminals exported by the deck, not independent fake columns.
                wave.write(f'{t*1e-9:.12e} '+' '.join(str(values.get(v,0)) for v in vectors)+'\n')
    log.write('TRACE_TRAN_RETURNED\nPILOT_TRANSIENT_RETURNED\n')
    log.flush()
    return 0,None


def fake_telemetry(path,*_):
    (path/'telemetry.jsonl').write_text('{}\n')


class ResumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workspace=tempfile.TemporaryDirectory(dir=eco.BUILD,prefix='eco_mock_')
        cls.addClassCleanup(cls.workspace.cleanup)
        cls.root=Path(cls.workspace.name)
        cls.audit=cls.root/'pex_verified'
        raw=SOURCE/'pex'
        cls.audit.mkdir()
        for p in raw.iterdir():
            (cls.audit/p.name).symlink_to(Path("../..")/SOURCE.name/"pex"/p.name)
        # Model the new delayed-tap label in the already archived extraction.
        # Only the fixture copy is edited. No geometry/extractor is exercised.
        ext=cls.audit/'phase3_rc_flat.ext'
        ext.unlink()
        ext.write_text((raw/ext.name).read_text()+'equiv "Xmapped12749.C" "Xmapped12837.C"\n')
        hashes=cls.audit/'PHYSICAL_SHA256SUMS'
        hashes.unlink()
        hashes.write_text(''.join(f'{eco.sha(ext)}  {ext.name}\n' if line.endswith('  '+ext.name+'\n') else line
                                  for line in (raw/hashes.name).read_text().splitlines(keepends=True)))
        stubs=cls.root/'bin'
        stubs.mkdir()
        stub=stubs/'netgen'
        stub.write_text('#!/bin/sh\nset -eu\ntest "$1 $2" = "-batch lvs"\n'
                        'test -s "${3% *}"\ntest -s "${4% *}"\n'
                        'printf "%s\\n" "Final result: Circuits match uniquely." > "$6"\n')
        stub.chmod(0o755)
        wrapper=cls.root/'mock-eda.sh'
        wrapper.write_text('#!/bin/bash\nset -eu\n'
            'export PATH="$(dirname "$0")/bin"\n'
            'shift\nexec /bin/bash "$@"\n')
        wrapper.chmod(0o755)
        # Run the real CLI chain under the pinned Python environment. The
        # replacement wrapper exposes only the fake Netgen and Python.
        (stubs/'python3').symlink_to('/usr/bin/python3')
        cmd=eco.audit_command(eco.ROOT,cls.audit,SOURCE/'physical',wrapper.relative_to(eco.ROOT),delayed=True)
        subprocess.run([eco.FLOW/'physical/eda.sh',*cmd],check=True,timeout=90)

    def test_real_outputs_and_mock_tt(self):
        out=self.root/'success'
        out.mkdir()
        (out/'physical').symlink_to(SOURCE/'physical',target_is_directory=True)
        sealed=eco.PILOT.load(self.audit/'manifest.json')
        physical=eco.PILOT.load(SOURCE/'physical/results.json')
        self.assertEqual(sealed['counts']['X'],physical['verification']['mos_actual'])
        self.assertEqual(len(sealed['ports']),physical['verification']['public_pin_count'])
        self.assertEqual(sealed['final_mismatches'],0)
        self.assertEqual(sealed['gds_sha256'],physical['artifacts']['sram_8x8_wrapper.gds'])
        prior=eco.fixture.OUT
        with (patch.object(eco.PILOT,'preflight'),
              patch.object(eco.fixture,'resource_check'),
              patch.object(eco.fixture,'telemetry',fake_telemetry),
              patch.object(eco.PILOT,'monitor',fake_transient),
              patch.object(eco.fixture.subprocess,'check_output',return_value=b'')):
            eco.tt_run(out,self.audit)
        self.assertEqual(eco.fixture.OUT,prior)
        tt=out/'tt'
        receipt=eco.PILOT.load(tt/'receipt.json')
        eco.PILOT.verify(tt,receipt['files'])
        self.assertEqual(receipt['status'],'TRANSIENT_COMPLETED')
        self.assertIn('sclk_delayed_phase',eco.PILOT.load(tt/'observations.json')['labels'])
        gate=eco.PILOT.load(out/'electrical_gate.json')
        self.assertTrue(all(l['prech_after_sclk_ns']>0 for l in gate['lanes']))

    def test_timeout_preserves_receipt(self):
        out=self.root/'timeout'
        out.mkdir()
        (out/'physical').symlink_to(SOURCE/'physical',target_is_directory=True)
        with (patch.object(eco.PILOT,'preflight'),patch.object(eco.fixture,'resource_check'),
              patch.object(eco.fixture,'telemetry',fake_telemetry),
              patch.object(eco.PILOT,'monitor',return_value=(124,None)),
              patch.object(eco.fixture.subprocess,'check_output',return_value=b'')):
            self.assertFalse(eco.tt_run(out,self.audit))
        self.assertEqual(eco.PILOT.load(out/'tt/result.json')['status'],'TIMEOUT')
        self.assertEqual(eco.PILOT.load(out/'electrical_gate.json')['status'],'INCOMPLETE')

    def test_audit_failure_stops_and_packages(self):
        out=self.root/'failure'
        out.mkdir()
        (out/'resume_pex.json').write_text('{"scripts":{}}\n')
        (self.root/'Downloads').mkdir(exist_ok=True)
        with (patch.object(eco,'pex_preflight',return_value={'retained':{}}),
              patch.object(eco,'serial',side_effect=subprocess.CalledProcessError(2,['mock'])),
              patch.object(eco,'tt_run') as tt,
              patch.object(eco.Path,'home',return_value=self.root)):
            with self.assertRaises(subprocess.CalledProcessError):
                eco.resume_pex(out)
            tt.assert_not_called()
            zipfile=self.root/'Downloads/failure_retomada_pex.zip'
            self.assertTrue(zipfile.is_file())
            self.assertEqual(zipfile.with_suffix('.zip.sha256').read_text().split()[0],eco.sha(zipfile))
            with ZipFile(zipfile) as archive:
                self.assertIn(str((out/'status_pex_resume.json').relative_to(eco.ROOT)),archive.namelist())
            with self.assertRaises(ValueError):
                eco.resume_pex(out)
        self.assertEqual(eco.PILOT.load(out/'status_pex_resume.json')['stage'],'PEX_AUDIT')


    def test_stage_resume_skips_completed_and_blocks_partial(self):
        out=self.root/'staged'
        out.mkdir()
        (out/'preparation.json').write_text('{}\n')
        calls=[]
        def physical():
            calls.append('physical')
            (out/'physical.ok').write_text('routed')
        def pex():
            calls.append('pex')
            (out/'pex.partial').touch()
            raise RuntimeError('mock interruption')
        def stages(*_):
            return [('PHYSICAL_DRC_LVS',physical,('physical.ok',),('physical.ok',)),
                    ('PEX_EXTRACT',pex,('pex.ok',),('pex.partial',))]
        with (patch.object(eco,'check',return_value={'spec_sha256':'mock'}),
              patch.object(eco,'stage_plan',side_effect=stages),patch.object(eco,'package'),
              patch.object(eco,'tt_run') as tt):
            with self.assertRaisesRegex(RuntimeError,'mock interruption'):
                eco.run(out)
            with self.assertRaisesRegex(ValueError,'saídas sem recibo'):
                eco.run(out,continuing=True)
            tt.assert_not_called()
        self.assertEqual(calls,['physical','pex'])


if __name__=='__main__':
    unittest.main(verbosity=2)

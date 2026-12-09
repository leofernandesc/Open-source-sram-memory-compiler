import json
import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import zipfile

import numpy as np

from analyze_diag import analyze, measure
import diagnostics
from prepare import FREEZE, INPUT_FILES, PILOT_STOP, PORTS, PWL, REPLAY, SHIFT, STATIC, STOP, main as prepare, modify, pwl_points, voltage

ARCHIVES=diagnostics.ROOT/'build/liberty4x8_inputs'
V2=diagnostics.ROOT/'build/liberty4x8_diagnostics_v2'
sys.path.insert(0, str(diagnostics.ROOT/'tools/strongarm_uniform'))
import run_once



class Diagnostics(unittest.TestCase):
    def decks(self):
        (path,)=ARCHIVES.glob('*nominal_acesso_io_potencia.zip')
        with zipfile.ZipFile(path) as z:
            for c in ('TT','SS','FF'):
                yield c,z.read(f'{c}/bench.spice').decode()

    def test_interpolated_rails_and_replay(self):
        def source(deck):
            return {m[2]:pwl_points(m[3]) for m in PWL.finditer(deck)}
        for corner,original in self.decks():
            with self.subTest(corner=corner):
                deck, plan=modify(original)
                a,b=source(original),source(deck)
                self.assertEqual(set(a),set(b))
                for name,points in a.items():
                    new=b[name]
                    for t in np.linspace(0,FREEZE,900):
                        self.assertAlmostEqual(voltage(points,t),voltage(new,t))
                    for t in np.linspace(*STATIC,101):
                        self.assertAlmostEqual(voltage(new,t),voltage(points,FREEZE))
                    for t in np.linspace(REPLAY,STOP-SHIFT,900):
                        self.assertAlmostEqual(voltage(points,t),voltage(new,t+SHIFT),places=8)
                    for (t,v),(u,w) in zip(new,new[1:]):
                        if v!=w:
                            self.assertAlmostEqual(u-t,.05,places=8)
                for pin,e in plan['pulse_windows'].items():
                    source_pin='HOST'+pin[4:] if pin.startswith('DATA') else pin
                    for k,t in enumerate((e['first_ns'],e['second_ns'])):
                        baseline=e['baseline_v'] if k==0 else 1.8-e['baseline_v']
                        self.assertAlmostEqual(voltage(b[source_pin],t+.025),.9,places=8)
                        for x in np.linspace(.05,4.15,41):
                            self.assertAlmostEqual(voltage(b[source_pin],t+x),1.8-baseline)
                        self.assertEqual(voltage(b['HOST_EN'],t),1.8)
                        self.assertEqual(voltage(b['HOST_WEAK_EN'],t+4),0)
                        for other in PORTS:
                            if other!=pin:
                                name='HOST'+other[4:] if other.startswith('DATA') else other
                                for x in np.linspace(-.8,4,21):
                                    self.assertAlmostEqual(voltage(b[name],t+x),voltage(b[name],t-.8))
                export=next(l for l in deck.splitlines() if l.startswith('wrdata waveform.dat '))
                for p in (*PORTS,'VDD','VSS'):
                    self.assertIn(f'v({p})',export.split())
                self.assertEqual(deck.count('\ntran '),1)
                self.assertNotIn('SRC_CLK', deck)
                for pin in PORTS[:6]:
                    self.assertIn(f'V_{pin} {pin} 0 PWL(',deck)
                    self.assertNotIn(f'V_SENSE_{pin}',deck)
                    self.assertEqual(plan['pulse_windows'][pin]['current'],f'i(v_{pin.lower()})')
                    self.assertEqual(plan['pulse_windows'][pin]['sign'],-1)
                self.assertEqual([l for l in deck.splitlines() if l.startswith(('.options','.temp','.ic',
                                 '.nodeset','set ','VDD_SRC','VSS_SRC'))],
                                 [l for l in original.splitlines() if l.startswith(('.options','.temp',
                                  '.ic','.nodeset','set ','VDD_SRC','VSS_SRC'))])
                old=(V2/corner/'bench.spice').read_text()
                self.assertEqual(source(old),b)
                old_cards=[l for l in PWL.sub('', old).splitlines()
                           if l and not l.lower().startswith(('v_sense_', '.save ', 'wrdata '))]
                new_cards=[l for l in PWL.sub('', deck).splitlines()
                           if l and not l.lower().startswith(('v_sense_', '.save ', 'wrdata '))]
                self.assertEqual(old_cards,new_cards)
                if corner=='TT':
                    pilot, meta=modify(original,pilot=True)
                    self.assertEqual(pilot.replace('tran 10p 3n','tran 10p 376.5n'),deck)
                    self.assertEqual(meta['horizon_ns'],PILOT_STOP)
                    self.assertNotIn('pulse_windows',meta)

    def test_synthetic_measurement_and_containment(self):
        _,source=next(self.decks())
        reads=[dict(start_ns=313+20*j,end_ns=315+20*j,word=(255 if j%2==0 else 0),address=j)
               for j in range(4)]
        deck,plan=modify(source,reads)
        sources={m[2]:pwl_points(m[3]) for m in PWL.finditer(deck)}
        t=np.linspace(0,STOP,37651)
        vectors=next(l.split()[2:] for l in deck.splitlines() if l.startswith('wrdata waveform.dat '))
        data={k.lower():np.zeros_like(t) for k in vectors}
        for pin in (*PORTS,'HOST_EN','HOST_WEAK_EN'):
            host='HOST'+pin[4:] if pin.startswith('DATA') else pin
            data[f'v({pin.lower()})']=np.interp(t,*np.asarray(sources[host]).T)
        data['v(vdd)'][:]=1.8
        data['i(vdd_src)'][:]=-2e-6
        for r in reads:
            w=(t>=r['start_ns']-.02)&(t<=r['end_ns']+.02)
            for pin,val in dict(csb=0,oeb=0,web=1.8,addr0=1.8*(r['address']&1),
                                addr1=1.8*(r['address']>>1)).items():
                data[f'v({pin})'][w]=val
            for bit in range(8):
                data[f'v(data{bit})'][w]=1.8*((r['word']>>bit)&1)
        for pin,e in plan['pulse_windows'].items():
            for n,t0 in enumerate((e['first_ns'],e['second_ns'])):
                direction=1 if (e['baseline_v']==0)==(n==0) else -1
                data[e['current']][(t>=t0+.02)&(t<t0+.15)]=-direction*1e-4
        r=measure(t,data,plan)
        self.assertEqual(r['status'],'PASS',r)
        json.dumps(r,allow_nan=False)
        self.assertAlmostEqual(r['static']['power_w'],3.6e-6)
        self.assertGreater(r['pins']['CLK']['rise']['q_c'],0)
        self.assertLess(r['pins']['CLK']['fall']['q_c'],0)
        clk=plan['pulse_windows']['CLK']['first_ns']
        late=(t>clk+3.08)&(t<clk+3.15)
        data['i(v_clk)'][late]=-1e-4
        self.assertIsNone(measure(t,data,plan)['pins']['CLK']['rise']['effective_f'])
        data['i(v_clk)'][late]=0
        data['v(addr1)'][(t>=124)&(t<=134)]=1
        r=measure(t,data,plan)
        self.assertFalse(r['static']['passed'])
        self.assertIsNone(r['static']['power_w'])
        self.assertIsNone(r['pins']['CLK']['rise']['effective_f'])
        data['v(addr1)'][(t>=124)&(t<=134)]=plan['static_levels']['ADDR1']
        data['i(v_dut0)'][(t>=145)&(t<=149)]=.0002
        self.assertFalse(measure(t,data,plan)['pins']['CLK']['rise']['passed'])

    def test_orchestrator_mocks_gate_and_package(self):
        with tempfile.TemporaryDirectory() as work, \
             patch.object(diagnostics,'check',return_value=('TT','SS','FF')), \
             patch.object(diagnostics,'check_models'), patch.object(diagnostics,'pilot_gate',return_value={}), \
             patch.object(diagnostics,'run_case',side_effect=['PASS','INTERRUPTED']) as run, \
             patch.object(diagnostics,'package') as pack:
            root=Path(work)
            (root/'TT').mkdir()
            diagnostics.save(root/'TT/plan.json',dict(version=3))
            with patch.object(diagnostics,'LOCK',root/'global.lock'):
                self.assertEqual(diagnostics.execute(root),1)
            self.assertEqual([a.args[0].name for a in run.call_args_list],['TT','SS'])
            self.assertEqual(diagnostics.load(root/'status.json')['status'],'INTERRUPTED')
            pack.assert_called_once_with(root)

    def test_completed_receipt_is_reused(self):
        with tempfile.TemporaryDirectory() as work, patch.object(diagnostics,'docker') as docker:
            case=Path(work)
            (case/'ngspice.log').write_text('sealed')
            diagnostics.save(case/'receipt.json',dict(status='PASS',
                 files={'ngspice.log':diagnostics.digest(case/'ngspice.log')}))
            self.assertEqual(diagnostics.run_case(case),'PASS')
            docker.assert_not_called()


    def test_launch_wait_and_analyze_with_mock_docker(self):
        from subprocess import CompletedProcess
        with tempfile.TemporaryDirectory(dir=diagnostics.ROOT/'build') as work:
            case=Path(work)
            diagnostics.save(case/'plan.json',dict(horizon_ns=STOP,files={}))
            active=[]
            def docker(*args,**kwargs):
                if args[0]=='run':
                    self.assertIn(diagnostics.MONITOR,args)
                    active.append(args[args.index('--name')+1])
                elif args[0]=='wait':
                    if not (case/'simulation.json').exists():
                        diagnostics.save(case/'simulation.json',dict(status='COMPLETED'))
                        from subprocess import TimeoutExpired
                        raise TimeoutExpired(args,1)
                    self.assertEqual(args[1],active.pop())
                return CompletedProcess(args,0,stdout='\n'.join(active))
            with patch.object(diagnostics,'docker',side_effect=docker), \
                 patch.object(diagnostics,'idle'), \
                 patch.object(diagnostics,'analyze',return_value={'status':'PASS'}) as analyze:
                from subprocess import TimeoutExpired
                with self.assertRaises(TimeoutExpired):
                    diagnostics.run_case(case)
                self.assertEqual(diagnostics.run_case(case),'PASS')
                analyze.assert_called_once_with(case)
                self.assertEqual(diagnostics.run_case(case),'PASS')
                analyze.assert_called_once_with(case)

    def test_abort_with_zero_exit_and_partial_exports(self):
        aborted=(V2/'TT/ngspice.log').read_bytes()
        with tempfile.TemporaryDirectory() as work:
            case=Path(work)
            diagnostics.save(case/'preflight.json',dict(gate='READY',active_strongarm=8,
                                                        outputs={},stop_ns=3))
            diagnostics.save(case/'model_hashes.json',{})
            def popen(command, **kwargs):
                log=kwargs['stdout']
                log.write(aborted)
                log.flush()
                for name in ('waveform.dat','currents.dat'):
                    (case/name).write_text('time v(vdd)\n1.04082e-9 1.8\n')
                from unittest.mock import MagicMock
                proc=MagicMock()
                proc.__enter__.return_value=proc
                proc.poll.return_value=proc.returncode=0
                return proc
            with patch.object(run_once.subprocess,'Popen', side_effect=popen), \
                 patch('builtins.print'):
                run_once.simulate(case,600,1200)
            sim=diagnostics.load(case/'simulation.json')
            self.assertEqual((sim['status'],sim['termination'],sim['last_stage'],sim['returncode']),
                             ('INCONCLUSIVE','SIMULATOR_ERROR','SIMULATOR_ERROR',0))
            self.assertEqual(len(sim['errors']),2)
            self.assertIn('v_sense_addr1#branch',sim['errors'][0])
            self.assertIn('aborted',sim['errors'][1])
            diagnostics.save(case/'plan.json',{})
            self.assertEqual(analyze(case)['status'],'SIMULATION_FAILED')
        (archive,)=ARCHIVES.glob('*nominal_acesso_io_potencia.zip')
        with zipfile.ZipFile(archive) as source:
            for c in ('TT','SS','FF'):
                log=source.read(f'{c}/ngspice.log')
                self.assertFalse(run_once.ERROR.search(log))
                self.assertIn(b'xdut.pnode6996',log)
                self.assertEqual(source.read(f'{c}/binding.spice'),(V2/c/'binding.spice').read_bytes())

    def test_pilot_validates_both_exports_and_gates_full(self):
        with tempfile.TemporaryDirectory() as work:
            base=Path(work)
            full, pilot=base/'full',base/'full_pilot'
            args=['prepare.py',str(ARCHIVES)]
            with patch.object(sys,'argv',[*args,str(pilot),'--pilot']), patch('builtins.print'):
                prepare()
            with patch.object(sys,'argv',[*args,str(full)]), patch('builtins.print'):
                prepare()
            case=pilot/'TT'
            plan=diagnostics.load(case/'plan.json')
            t=np.r_[0,1,2.5,2.75,3]*1e-9
            values=dict(vdd=[0,1.8,1.8,1.8,1.8],csb=1.8,oeb=1.8,web=1.8)
            data={v:np.broadcast_to(values.get(v[2:-1],0),t.shape) for v in plan['vectors']}
            for name, keys in [('waveform',plan['vectors']),('currents',['v(vdd)','i(vdd_src)'])]:
                np.savetxt(case/f'{name}.dat',np.column_stack([t,*(data[k] for k in keys)]),
                           header='time '+' '.join(keys),comments='')
            sim=dict(status='COMPLETED',errors=[],returncode=0,
                     **{name+'_sha256':diagnostics.digest(case/f'{name}.dat')
                        for name in ('waveform','currents')})
            diagnostics.save(case/'simulation.json',sim)
            self.assertFalse((case/'receipt.json').exists())
            with self.assertRaisesRegex(ValueError,'Expected a sealed TT pilot'):
                diagnostics.pilot_gate(full)
            analysis=analyze(case)
            self.assertEqual((analysis['status'],analysis['electrical_measurements']),('PASS',0))
            diagnostics.save(case/'analysis.json',analysis)
            diagnostics.save(case/'receipt.json',dict(status='PASS',files={
                n:diagnostics.digest(case/n) for n in (*INPUT_FILES,'plan.json','analysis.json')}))
            self.assertIn('pilot_receipt_sha256',diagnostics.pilot_gate(full))
            with (full/'TT/bench.spice').open('a') as stream:
                stream.write('* drift')
            with self.assertRaisesRegex(ValueError,'differs beyond'):
                diagnostics.pilot_gate(full)
            (case/'currents.dat').write_text('time v(vdd) i(vdd_src)\n')
            with self.assertRaisesRegex(ValueError,'currents'):
                analyze(case)

    def test_retry_keeps_partial_and_package_is_sealed(self):
        with tempfile.TemporaryDirectory() as work:
            base=Path(work)
            root=base/'pilot'
            case=root/'TT'
            case.mkdir(parents=True)
            (case/'bench.spice').write_text('prepared')
            diagnostics.save(case/'plan.json',dict(version=3,kind='pilot',files={'bench.spice':''}))
            diagnostics.save(case/'launch.json',dict(container='old'))
            (case/'ngspice.log').write_text('partial history')
            diagnostics.save(case/'simulation.json',dict(errors=['tran simulation(s) aborted']))
            with patch.object(diagnostics,'LOCK',base/'lock'), patch.object(diagnostics,'idle'), \
                 patch.object(diagnostics,'check',return_value=('TT',)), patch('builtins.print'):
                with self.assertRaisesRegex(ValueError,'Review simulator errors'):
                    diagnostics.retry(root,'TT')
                diagnostics.save(case/'simulation.json',dict(errors=[]))
                diagnostics.retry(root,'TT')
            archived=Path(diagnostics.load(root/'status.json')['archived'])
            self.assertEqual((archived/'ngspice.log').read_text(),'partial history')
            self.assertEqual(sorted(p.name for p in case.iterdir()),['bench.spice','plan.json'])
            with patch.object(Path,'home',return_value=base), patch('builtins.print'):
                diagnostics.package(root)
            (zpath,)=(base/'Downloads').glob('*.zip')
            self.assertEqual(zpath.with_suffix('.zip.sha256').read_text().split()[0],
                             diagnostics.digest(zpath))
            with zipfile.ZipFile(zpath) as z:
                self.assertIn('SHA256SUMS',z.namelist())
                self.assertEqual(len(z.read('measurements.csv').splitlines()),1)

    def test_parallel_override_is_limited_to_pilot_and_keeps_duplicate_guard(self):
        from subprocess import CompletedProcess
        with patch.object(diagnostics,'docker',return_value=CompletedProcess(
                [],0,stdout='sram8-nominal-ss-123\n')) as docker:
            with self.assertRaisesRegex(ValueError,'Outra campanha SRAM'):
                diagnostics.idle()
            diagnostics.idle(allow_parallel=True)
            docker.return_value.stdout += 'sram-compact-diag-tt-456\n'
            with self.assertRaisesRegex(ValueError,'Outro diagnóstico'):
                diagnostics.idle(allow_parallel=True)
        with patch.object(diagnostics,'check',return_value=('TT','SS','FF')):
            with self.assertRaisesRegex(ValueError,'exclusivo do piloto'):
                diagnostics.execute(Path('/tmp/full'),allow_parallel=True)

    def test_v4_decks_preserve_prefix_and_replay(self):
        for corner,source in self.decks():
            kind='complement' if corner=='TT' else 'full'
            deck,plan=modify(source,v4_kind=kind)
            self.assertEqual(deck.count('\ntran '),1)
            self.assertEqual(set(plan['pulse_windows']),{'CLK'} if corner=='TT' else set(PORTS))
            self.assertEqual(plan['horizon_ns'],401.5 if corner=='TT' else 518.5)
            clk=plan['pulse_windows']['CLK']
            self.assertEqual((clk['first_ns'],clk['second_ns'],clk['post_baseline_ns']),(271,283,(10,11)))
            original={m[2]:pwl_points(m[3]) for m in PWL.finditer(source)}
            revised={m[2]:pwl_points(m[3]) for m in PWL.finditer(deck)}
            for name,points in revised.items():
                for t in np.linspace(0,FREEZE,100):
                    self.assertAlmostEqual(voltage(points,t),voltage(original[name],t))
                for t in np.linspace(REPLAY,STOP-SHIFT,100):
                    self.assertAlmostEqual(voltage(points,t+plan['history_shift_ns']),voltage(original[name],t))
                for (a,v),(b,w) in zip(points,points[1:]):
                    self.assertGreater(b,a)
                    if v!=w:
                        self.assertAlmostEqual(b-a,.05)
            for pin,e in plan['pulse_windows'].items():
                for t0 in (e['first_ns'],e['second_ns']):
                    end=e.get('post_baseline_ns',(3.2,4))[1]
                    for name,points in revised.items():
                        active='HOST'+pin[4:] if pin.startswith('DATA') else pin
                        if name!=active:
                            self.assertTrue(all(abs(voltage(points,t)-voltage(points,t0))<1e-8
                                                for t in np.linspace(t0-.8,t0+end,40)))
            self.assertEqual([voltage(revised['HOST_EN'],t) for t in (108.5,250,260,270)],[0,0,0,1.8])

    def test_v4_extended_integration_and_independent_static_gate(self):
        _,source=next(self.decks())
        reads=[dict(start_ns=338+20*j,end_ns=340+20*j,word=255 if j%2==0 else 0,address=j)
               for j in range(4)]
        deck,plan=modify(source,reads,v4_kind='complement')
        t=np.arange(40151)*.01
        data={key:np.zeros_like(t) for key in plan['vectors']}
        for m in PWL.finditer(deck):
            name=m[2].lower()
            if name.startswith('host') and name[4:].isdigit():
                name='data'+name[4:]
            if f'v({name})' in data:
                data[f'v({name})']=np.interp(t,*np.array(pwl_points(m[3])).T)
        data['v(vdd)'][:]=1.8
        data['i(vdd_src)'][:]=-2e-6
        for r in reads:
            w=(t>=r['start_ns']-.02)&(t<=r['end_ns']+.02)
            for pin,v in dict(csb=0,oeb=0,web=1.8,addr0=1.8*(r['address']&1),
                              addr1=1.8*(r['address']>>1)).items():
                data[f'v({pin})'][w]=v
            for i in range(8):
                data[f'v(data{i})'][w]=1.8*((r['word']>>i)&1)
        for ns,sign in [(271,-1),(283,1)]:
            data['i(v_clk)'][(t>ns+.01)&(t<ns+.2)]=sign*100e-6
        self.assertEqual(measure(t,data,plan,partial=True)['status'],'PASS')
        data['i(vdd_src)'][(t>=255)&(t<=260)]=-1e-6
        r=measure(t,data,plan,partial=True)
        self.assertIsNone(r['static']['power_w'])
        self.assertGreater(r['pins']['CLK']['rise']['effective_f'],0)
        data['i(v_clk)'][(t>276)&(t<276.2)]=-100e-6
        r=measure(t,data,plan,partial=True)
        self.assertFalse(r['pins']['CLK']['rise']['charge_agreement'])
        self.assertIsNone(r['pins']['CLK']['rise']['effective_f'])
        self.assertGreater(r['pins']['CLK']['fall']['effective_f'],0)
        data['v(data0)'][(t>338.1)&(t<338.2)]=0
        r=measure(t,data,plan,partial=True)
        self.assertEqual(r['status'],'FUNCTIONAL_FAILED')
        self.assertIsNone(r['pins']['CLK']['fall']['effective_f'])

    def test_v4_supervisor_advances_on_gaps_and_stops_on_hard_failures(self):
        for statuses,expected,code in [
            (['CHARACTERIZATION_GAPS','PASS','PASS'],'PARTIAL',2),
            (['CHARACTERIZATION_GAPS','FUNCTIONAL_FAILED'],'FUNCTIONAL_FAILED',1),
            (['SIMULATION_FAILED'],'SIMULATION_FAILED',1),
            (['INVALID_EVIDENCE'],'INVALID_EVIDENCE',1),
        ]:
            with tempfile.TemporaryDirectory() as work:
                root=Path(work)
                (root/'TT').mkdir()
                diagnostics.save(root/'TT/plan.json',dict(version=4))
                with patch.object(diagnostics,'LOCK',root/'lock'), \
                     patch.object(diagnostics,'check',return_value=('TT','SS','FF')), \
                     patch.object(diagnostics,'check_models'), patch.object(diagnostics,'package') as pack, \
                     patch.object(diagnostics,'pilot_gate') as pilot, \
                     patch.object(diagnostics,'run_case',side_effect=statuses) as run:
                    self.assertEqual(diagnostics.execute(root),code)
                    self.assertEqual(run.call_count,len(statuses))
                    pilot.assert_not_called()
                    pack.assert_called_once_with(root)
                self.assertEqual(diagnostics.load(root/'status.json')['status'],expected)

    def test_v4_package_projects_recovered_rows_with_provenance(self):
        import csv
        with tempfile.TemporaryDirectory() as work:
            base=Path(work)
            root=base/'campaign'
            for corner in diagnostics.CORNERS:
                case=root/corner
                case.mkdir(parents=True)
                diagnostics.save(case/'plan.json',dict(version=4,kind='complement' if corner=='TT' else 'full'))
            diagnostics.save(root/diagnostics.RECOVERY,
                             dict(pins={'DATA0':{'rise':{'effective_f':10e-15}}}))
            case=root/'TT'
            diagnostics.save(case/'analysis.json',dict(status='FUNCTIONAL_FAILED'))
            diagnostics.save(case/'receipt.json',dict(files={}))
            with patch.object(Path,'home',return_value=base), patch('builtins.print'):
                diagnostics.package(root)
            with (root/'measurements.csv').open() as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),87)
            def find(c,p,e):
                return next(r for r in rows if (r['corner'],r['metric_or_pin'],r['edge'])==(c,p,e))
            recovered=find('TT','DATA0','rise')
            self.assertEqual((recovered['value'],recovered['source']),('1e-14','v3:TT:offline_reanalysis'))
            self.assertEqual((find('TT','CLK','rise')['value'],find('TT','CLK','rise')['status']),
                             ('','FUNCTIONAL_FAILED'))
            self.assertEqual(find('FF','CLK','fall')['status'],'PENDING')

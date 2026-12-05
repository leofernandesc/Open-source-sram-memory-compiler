"""Prepare and run one serial try3 clock ECO candidate."""
import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from netlist import Options, transform
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT/'tools'), str(HERE.parent/'post_layout')]
import try3_danilo_fixture as fixture
from phase2_resources import preflight as resources

BUILD = ROOT/'build/phase3'
P2 = BUILD/'sram8x8_p2/try3'
BASE = BUILD/'strongarm_area_l1_20261203/pex_480_v7/verified'
MAGIC = BUILD/'sram8x8_magic_703/install'
FLOW = HERE.parent
PILOT = fixture.pilot
save, sha = fixture.save, fixture.sha
TIMEOUT = 1200
MIN_DISK_MIB = 1600  # 1024 host reserve + 384 TT + 96 physical/PEX + 96 ZIP


def check(out, resumed=False, require_physical_resources=True):
    if subprocess.check_output(['git','branch','--show-current'],text=True).strip() != 'feature/sram8x8-strongarm-leonardo':
        raise ValueError('Checkout incompatível.')
    m = PILOT.load(out/'preparation.json')
    if resumed:
        resume = PILOT.load(out/'resume.json')
        PILOT.verify(out,resume['retained'])
        PILOT.verify(ROOT,resume['scripts'])
        if sha(interrupted_zip(out)) != resume['interrupted_zip_sha256']:
            raise ValueError('ZIP interrompido divergente.')
    else:
        PILOT.verify(ROOT,m['scripts'])
    PILOT.verify(ROOT,m['sources'])
    PILOT.verify(out, {'spec.spice':m['spec_sha256'],**m.get('sizing_evidence',{})})
    import numpy  # required by the TT observer
    fixture.preflight()
    subprocess.run([str(FLOW/'physical/eda.sh'),'bash','-ec',
        'for t in openroad netgen magic; do command -v "$t"; done; '
        'python3 -B -c "import gdstk, klayout.db, numpy, scipy"'],check=True)
    if require_physical_resources:
        print(resources(BUILD,minimum_disk_mb=MIN_DISK_MIB,minimum_memory_mb=2048),flush=True)
    return m


def prepare(out, pairs, pclk_advance_pairs=0):
    original = PILOT.load(P2/'results.json')
    if original['status'] != 'PASS_PHYSICAL_PILOT':
        raise ValueError('P2 original indisponível.')
    PILOT.verify(P2,{n:original['artifacts'][n] for n in ('spec.spice','sram_8x8_wrapper.gds')})
    prior = PILOT.load(fixture.OUT/'receipt.json')
    PILOT.verify(fixture.OUT, prior['files'])
    result = PILOT.load(fixture.OUT/'result.json')
    if (result['status'] != 'TRANSIENT_COMPLETED' or result['summary']['storage_q']['observed'] != 164
            or result['summary']['storage_qb']['observed'] != 91 or result['summary']['readback']['observed'] != 0):
        raise ValueError('Evidência try3 de referência divergente.')
    receipt=PILOT.load(fixture.PEX/'manifest.json')
    if receipt['baseline_pex_sha256'] != sha(BASE/'extracted_rc.spice'):
        raise ValueError('Baseline usada pelo auditor PEX divergiu.')
    for key, path in [('launcher_sha256',MAGIC/'bin/magic'),
                      ('tcl_library_sha256',MAGIC/'lib/magic/tcl/tclmagic.so')]:
        if receipt['magic'][key] != sha(path):
            raise ValueError('Magic auditado divergente.')
    cfg=PILOT.load(P2/'inputs.json')
    sources=[P2/n for n in ('inputs.json','results.json','spec.spice','sram_8x8_wrapper.gds')]
    for block in cfg['blocks']:
        for ext in ('gds','lef','lib'):
            p=P2/'blocks'/f'{block["master"]}.{ext}'
            if ext!='lib' and sha(p)!=block[f'{ext}_sha256']:
                raise ValueError(f'Bloco físico divergente: {p}')
            sources.append(p)
    sources += [fixture.OUT/n for n in ('manifest.json','bench.spice','bench_control.spice','receipt.json',
                                        'result.json','observations.json')]
    sources += [fixture.PEX/'manifest.json',BASE/'extracted_rc.spice',BASE/'parasites.json',
                MAGIC/'bin/magic', MAGIC/'lib/magic/tcl/tclmagic.so']
    scripts=[p for directory in (HERE,FLOW/'physical',FLOW/'pex',FLOW/'post_layout')
             for p in sorted(directory.iterdir()) if p.suffix in ('.sh','.py','.patch')]
    scripts += [FLOW/'pilot.py',FLOW/'generate.py',FLOW/'decoder.py',FLOW/'review_read_q.py',
                ROOT/'tools/phase3_transfer/archive.py',ROOT/'tools/phase2_resources.py',
                ROOT/'tools/run_direct_abutment.py',ROOT/'tools/run_phase2_physical_pilot.py',
                ROOT/'tools/strongarm_uniform_physical/audit_pex.py']
    spec, changes=transform((P2/'spec.spice').read_text(),Options(sclk_pairs=pairs,pclk_advance_pairs=pclk_advance_pairs))
    out.mkdir()
    (out/'spec.spice').write_text(spec)
    save(out/'preparation.json',dict(eco=changes,spec_sha256=sha(out/'spec.spice'),
         sources={str(p.relative_to(ROOT)):sha(p) for p in sources},
         scripts={str(p.relative_to(ROOT)):sha(p) for p in scripts},
         reference_wall_s=result['wall_s'],reference_write_read=result['summary'],tt_timeout_s=TIMEOUT))
    assess(out,fixture.OUT,report_name='baseline_electrical.json')


def physical(out):
    sys.path.insert(0,str(FLOW/'physical'))
    from flow import route, stream, verify, seal
    cfg=PILOT.load(P2/'inputs.json')
    cfg.update(schematic=str(out/'spec.spice'),blocks_path=str(P2/'blocks'))
    p=out/'physical'
    p.mkdir()
    routed=p/'routed'
    routed.mkdir()
    save(p/'inputs.json',cfg)
    dims=route(cfg,routed)
    gds,counts=stream(cfg,routed,p)
    proof=verify(cfg,gds,p,stop_on_drc=True)
    save(p/'verification.json',proof)
    if proof['drc']==0 and proof['lvs_unique'] and proof['ports_match']:
        finish_lef(out,gds,p,proof,dims,counts)
    return seal(p,dims,counts,proof)


def interrupted_zip(out):
    return Path.home()/'Downloads'/f'{out.name}.zip'


def register_resume(out):
    from archive import INDEX, verify
    original = interrupted_zip(out)
    expected = original.with_suffix('.zip.sha256').read_text().split()[0]
    if sha(original) != expected:
        raise ValueError('SHA-256 do ZIP interrompido divergente.')
    verify(original)
    with ZipFile(original) as archive:
        index = json.loads(archive.read(INDEX))['files']
    selected = ('launch.json','status.json','preparation.json','spec.spice','physical.log',
                'physical/inputs.json','physical/verification.json','physical/routed/final.def',
                'physical/sram_8x8_wrapper.gds','physical/verify.log','physical/lvs.txt',
                'physical/layout.spice','physical/layout_mos.spice','physical/reference_mos.spice',
                'physical/vss_export.json')
    retained = {name:index[str((out/name).relative_to(ROOT))]['sha256'] for name in selected}
    PILOT.verify(out,retained)
    vss = PILOT.load(out/'physical/vss_export.json')
    if (vss['gds_sha256'] != retained['physical/sram_8x8_wrapper.gds']
            or sha(out/'physical/verified_flat.ext') != vss['ext_sha256']
            or sha(out/'physical/layout.spice') != vss['raw_spice_sha256']):
        raise ValueError('Vínculo do GDS e da extração física divergente.')
    retained['physical/verified_flat.ext'] = vss['ext_sha256']
    launch = PILOT.load(out/'launch.json')
    if (launch['preparation_sha256'] != retained['preparation.json']
            or launch['spec_sha256'] != retained['spec.spice']
            or 'FileNotFoundError' not in (out/'physical.log').read_text()
            or 'physical/spec.spice' not in (out/'physical.log').read_text()):
        raise ValueError('A tentativa arquivada não demonstra a interrupção esperada na geração do LEF.')
    with (out/'resume.json').open('x') as stream:
        scripts = PILOT.load(out/'preparation.json')['scripts']
        json.dump(dict(retained=retained,interrupted_zip_sha256=expected,
                       scripts={n:sha(ROOT/n) for n in scripts}),stream,indent=2)
        stream.write('\n')


def def_inventory(definition):
    unit = int(re.search(r'(?m)^UNITS DISTANCE MICRONS (\d+) ;$', definition)[1])
    x0,y0,x1,y1 = map(int,re.search(r'(?m)^DIEAREA \( (-?\d+) (-?\d+) \) \( (-?\d+) (-?\d+) \) ;$',definition).groups())
    count,section = re.search(r'(?ms)^COMPONENTS (\d+)\s*;\n(.*?)^END COMPONENTS',definition).groups()
    masters = Counter(re.findall(r'(?m)^\s*-\s+\S+\s+(\S+)',section))
    dims = [(x1-x0)/unit,(y1-y0)/unit]
    if sum(masters.values()) != int(count) or min(dims)<=0:
        raise ValueError('Contagem de instâncias ou dimensões do DEF inconsistentes.')
    return dims,masters


def finish_lef(out,gds,p,proof,dims,counts):
    sys.path.insert(0,str(FLOW/'physical'))
    from flow import TECH, bus, public_lef, run as eda_run
    from generate import blocks, ports
    spec=p/'spec.spice'
    if not spec.exists():
        shutil.copyfile(out/'spec.spice',spec)
    if sha(spec)!=sha(out/'spec.spice'):
        raise ValueError('Cópia da referência SPICE divergente.')
    public_lef(p/'routed',gds,p)
    lef=p/f'{gds.stem}.lef'
    expected=[bus(pin) for pin in ports(blocks(spec.read_text())[gds.stem])]
    names=re.findall(r'(?m)^  PIN (\S+)\s*$',lef.read_text())
    if set(names)!=set(expected) or len(names)!=len(expected):
        raise ValueError('A interface pública do LEF diverge do contrato.')
    script=p/'lef_check.tcl'
    script.write_text(f'read_lef {TECH}\nread_lef {lef}\nputs LEF_READ_OK\nexit\n')
    if 'LEF_READ_OK' not in eda_run(['openroad','-exit',script],p,p/'lef_check.log'):
        raise ValueError('OpenROAD recusou o LEF.')
    proof.update(lef_openroad_read=True,public_pin_count=len(names))


def seal_resumed_lef(out):
    sys.path.insert(0,str(FLOW/'physical'))
    from flow import seal
    m=PILOT.load(out/'resume.json')
    PILOT.verify(out,m['retained'])
    p=out/'physical'
    gds=p/'sram_8x8_wrapper.gds'
    if (p/'results.json').exists():
        r=PILOT.load(p/'results.json')
        PILOT.verify(p,r['artifacts'])
        if (r['status']!='PASS_PHYSICAL_PILOT' or not r['verification'].get('lef_openroad_read')
                or r['verification'].get('public_pin_count')!=17
                or r['artifacts'][gds.name]!=m['retained']['physical/'+gds.name]
                or sha(p/'lef_resume.json')!=r['artifacts']['lef_resume.json']):
            raise ValueError('Recibo físico incompatível com a retomada.')
        return
    proof=PILOT.load(p/'verification.json')
    if (proof!={'drc':0,'lvs_unique':True,'mos_actual':2243,'mos_expected':2243,'ports_match':True}
            or 'Total DRC errors found: 0' not in (p/'verify.log').read_text()
            or 'Final result: Circuits match uniquely.' not in (p/'lvs.txt').read_text()):
        raise ValueError('DRC e LVS arquivados não comprovam a retomada.')
    definition=p/'routed/final.def'
    dims,counts=def_inventory(definition.read_text())
    finish_lef(out,gds,p,proof,dims,counts)
    PILOT.verify(out,m['retained'])
    save(p/'lef_resume.json',dict(final_def_sha256=sha(definition),retained_gds_sha256=sha(gds),
         previous_launch_sha256=m['retained']['launch.json'],interrupted_zip_sha256=m['interrupted_zip_sha256'],
         scripts=m['scripts']))
    if seal(p,dims,counts,proof):
        raise ValueError('Falha no recibo físico derivado.')


def tt_prepare(out, pex=None, target=None):
    pex=pex or out/'pex'
    m=PILOT.load(pex/'manifest.json')
    if m['status']!='PASS_DISTRIBUTED_RC_DC_LVS_AND_PROBES':
        raise ValueError('PEX não aprovado.')
    physical_receipt=PILOT.load(out/'physical/results.json')
    gds=out/'physical/sram_8x8_wrapper.gds'
    if (m['counts']['X']!=physical_receipt['verification']['mos_actual']
            or len(m['ports'])!=physical_receipt['verification']['public_pin_count']
            or physical_receipt['status']!='PASS_PHYSICAL_PILOT' or sha(gds)!=m['gds_sha256']
            or sha(out/'physical/results.json')!=m['geometry_receipt_sha256']):
        raise ValueError('Vínculo do PEX com DRC/LVS divergente.')
    PILOT.verify(pex,{n:m['artifacts'][n] for n in ('physical_probes.json','binding.spice','extracted_rc.spice')})
    probes=PILOT.load(pex/'physical_probes.json')
    if probes['binding_sha256']!=sha(pex/'binding.spice') or probes['pex_sha256']!=m['extracted_sha256']:
        raise ValueError('Sondas desvinculadas do candidato.')
    previous=fixture.OUT
    main,internal,labels=fixture.probes(probes['probes'])
    taps={key:fixture.node(point) for key,point in probes['probes']['clock_eco_taps'].items()}
    labels.update(taps)
    internal=list(dict.fromkeys([*internal,*(f'v({n})' for n in taps.values())]))
    deck,changes=fixture.adapt((previous/'bench_control.spice').read_text(),(pex/'binding.spice').read_text(),main,internal)
    tt=target or out/'tt'
    tt.mkdir()
    for name in ('entry.sh','ngspice','sky130_models.json'):
        shutil.copy2(previous/name,tt/name)
    (tt/'core.spice').write_bytes((pex/'binding.spice').read_bytes())
    (tt/'bench.spice').write_text(deck)
    save(tt/'observations.json',dict(main=main,internal=internal,labels=labels,changed_cards=changes,
                         cycles=PILOT.load(previous/'observations.json')['cycles']))
    origin=PILOT.load(previous/'manifest.json')
    save(tt/'manifest.json',dict(files={f.name:sha(f) for f in tt.iterdir()},
         runner_sha256=origin['runner_sha256'],image=origin['image'],resource_defaults=origin['resource_defaults'],
         actual_resources=origin['actual_resources'],simulator_sha256=origin['simulator_sha256'],
         pex_manifest_sha256=sha(pex/'manifest.json'),timeout_s=TIMEOUT))
    return tt


def tt_run(out, pex=None):
    tt=tt_prepare(out,pex)
    PILOT.preflight(tt)
    limits=PILOT.load(tt/'manifest.json')['actual_resources']
    fixture.resource_check(tt,limits,1)
    # This invocation exclusively owns the serial EDA lock. Redirect the
    # existing TT supervisor to the ECO directory without editing its receipts.
    previous=fixture.OUT,fixture.CONTAINER,fixture.LIMIT
    try:
        fixture.OUT,fixture.CONTAINER,fixture.LIMIT=tt,'sram8-try3-clock-eco',TIMEOUT
        fixture.execute(limits)
    finally:
        fixture.OUT,fixture.CONTAINER,fixture.LIMIT=previous
    return assess(out,tt)


def assess(out,tt,report_name="electrical_gate.json"):
    import numpy as np
    result=PILOT.load(tt/'result.json')
    if result['status']!='TRANSIENT_COMPLETED':
        save(out/report_name,dict(status='INCOMPLETE', transient=result['status']))
        return False
    cfg=PILOT.load(tt/'observations.json')
    a=np.loadtxt(tt/'internal.dat',skiprows=1,ndmin=2)
    t=a[:,0]*1e9
    def signal(name):
        return a[:,cfg['internal'].index(f'v({cfg["labels"][name]})')+1]
    def edge(name, rising=True):
        if name not in cfg['labels']:
            return None
        v=signal(name)
        crossed=((v[:-1]<.9)&(v[1:]>=.9) if rising else (v[:-1]>=.9)&(v[1:]<.9))
        hits=np.flatnonzero((t[:-1]>=50)&(t[1:]<=(62 if rising else 67))&crossed)
        if len(hits)!=1:
            return None
        i=hits[0]
        return float(t[i]+(.9-v[i])*(t[i+1]-t[i])/(v[i+1]-v[i]))
    rise=edge
    delayed='sclk_delayed_phase' in cfg['labels']
    lanes=[]
    for bit in range(8):
        exp=(0xA4>>bit)&1
        wl=max((rise(f'r7_wl_{side}_gate{bit}') or float('inf')) for side in ('left','right'))
        s,c=rise(f'sclk_local{bit}'),rise(f'output_capture_clk{bit}')
        diff=None if s is None else float(np.interp(s,t,signal(f'bl{bit}')-signal(f'blb{bit}'))*(2*exp-1))
        d=signal(f'output_capture_d{bit}')
        # Detect continuous receiver-valid D up to the local sampling edge.
        margin=None
        if s is not None and c is not None and s<c:
            idx=np.flatnonzero((t>s)&(t<c))
            values=np.r_[np.interp(s,t,d),d[idx],np.interp(c,t,d)]
            times=np.r_[s,t[idx],c]
            bad=np.flatnonzero(values<1.44 if exp else values>.36)
            if not len(bad):
                margin=c-s
            elif bad[-1]<len(times)-1:
                i=bad[-1]
                limit=1.44 if exp else .36
                valid_at=times[i]+(limit-values[i])*(times[i+1]-times[i])/(values[i+1]-values[i])
                margin=float(c-valid_at)
        passed=s is not None and wl<s and diff is not None and diff>=.005 and margin is not None and margin>0
        sf=edge(f'sclk_local{bit}',rising=False)
        precharge_targets=([k for k in cfg['labels'] if k.startswith(f'prech_gate{bit}_')]
                           if delayed else ['prech'])
        precharge_edges=[edge(k,rising=False) for k in precharge_targets]
        pf=min(precharge_edges) if precharge_edges and None not in precharge_edges else None
        fall_margin=pf-sf if sf is not None and pf is not None else None
        lanes.append(dict(bit=bit,wl50_ns=wl if np.isfinite(wl) else None,sclk50_ns=s,capture50_ns=c,
                          signed_bl_at_sclk_v=diff,output_d_valid_before_capture_ns=margin,
                          sclk_fall50_ns=sf,prech_fall50_ns=pf,prech_after_sclk_ns=fall_margin,
                          sclk_target_56_57_ns=s is not None and 56<=s<=57,
                          passed=passed and (not delayed or (fall_margin is not None and fall_margin>0))))
    words=all(row['observed']==row['expected'] for row in result['summary'].values())
    read_window=result['windows']['62']['signals']
    retained=all(read_window[f'r7_q{i}']['logic']==((0xA4>>i)&1)
                 and read_window[f'r7_qb{i}']['logic']==((0x5B>>i)&1) for i in range(8))
    passed=words and retained and all(row['passed'] for row in lanes)
    save(out/report_name,dict(status='PASS_TT_DIAGNOSTIC' if passed else 'FAIL_TT_DIAGNOSTIC',
         lanes=lanes, words=result['summary'], storage_retained_during_read=retained,
         controls_50_ns={name:rise(name) for name in
         ('pclk','pclk_decoder','pclk_row7','dec7','sclk','pclk_phase','sclk_phase','sclk_delayed_phase',
          *(k for k in cfg['labels'] if k.startswith('pclk_decoder_gate')))},
         controls_fall_50_ns={n:edge(n,rising=False) for n in ('sclk_phase','sclk_delayed_phase','sclk','prech')},
         scope='One address/word in TT; margins are observed and do not characterize setup/hold.'))
    return passed


def serial(command, log):
    with (BUILD/'.eco_simulator.lock').open('a') as lock, log.open('x') as stream:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        subprocess.run(command,check=True,stdout=stream,stderr=subprocess.STDOUT)


def audit_command(root, pex, physical, launcher, delayed=False):
    scripts='tools/strongarm_dimensional/pex'
    rel=lambda p:str(p.relative_to(root))
    return [str(launcher),'bash','-ec',
            'python3 -B "$1/audit.py" "$2" "$3" --derived && '
            'python3 -B "$1/probes.py" "$2" "$4" --clock-eco "${@:6}" && '
            'python3 -B "$1/seal.py" "$2" "$5" "$3" "$4" --derived',
            'eco',scripts,rel(pex),rel(physical),rel(BASE),rel(MAGIC),
            *(['--delayed-sclk'] if delayed else [])]


def pex_failure_zip(out):
    return Path.home()/'Downloads'/f'{out.name}_retomada.zip'


def register_pex_resume(out):
    from archive import INDEX, verify
    old=pex_failure_zip(out)
    verify(old)
    digest=sha(old)
    if digest!=old.with_suffix('.zip.sha256').read_text().split()[0]:
        raise ValueError('ZIP da interrupção do PEX divergente.')
    with ZipFile(old) as z:
        index=json.loads(z.read(INDEX))['files']
    prefix=str(out.relative_to(ROOT))+'/'
    retained={p.removeprefix(prefix):v['sha256'] for p,v in index.items()
              if p.startswith(prefix+'pex/') or p in [prefix+n for n in
                  ('status_resume.json','launch_resume.json','resume.json','pex_audit.log',
                   'physical/results.json','physical/sram_8x8_wrapper.gds')]}
    previous=PILOT.load(out/'resume.json')
    retained.update(previous['retained'])
    PILOT.verify(out,retained)
    launch=PILOT.load(out/'launch_resume.json')
    stopped=PILOT.load(out/'status_resume.json')
    if (launch['resume_sha256']!=retained['resume.json']
            or stopped['stage']!='PEX_AUDIT' or stopped['status']!='STOP'
            or 'unrecognized arguments: --derived' not in (out/'pex_audit.log').read_text()
            or (out/'tt').exists() or (out/'pex_verified').exists()):
        raise ValueError('A retomada exige a interrupção arquivada antes da auditoria.')
    validate_raw(out,retained)
    scripts={n:sha(ROOT/n) for n in previous['scripts']}
    scripts.update({str(p.relative_to(ROOT)):sha(p) for p in (HERE/'test_pex_resume.py',
            ROOT/'tools/run_direct_abutment.py',ROOT/'tools/run_phase2_physical_pilot.py',
            ROOT/'tools/strongarm_uniform_physical/audit_pex.py')})
    with (out/'resume_pex.json').open('x') as stream:
        json.dump(dict(retained=retained,scripts=scripts,interrupted_zip_sha256=digest),stream,indent=2)
        stream.write('\n')


def validate_raw(out,retained):
    pex=out/'pex'
    required={'PHYSICAL_SHA256SUMS': {'phase3_rc_flat.mag','phase3_rc_flat.ext',
               'phase3_rc_flat.res.ext','extract.tcl','extract.log'},
              'CONVERSION_SHA256SUMS': {'rc_raw.spice','c_only_raw.spice','convert.tcl','convert.log'}}
    for name, expected in required.items():
        if retained['pex/'+name]!=sha(pex/name):
            raise ValueError(f'Manifesto arquivado divergente: {name}')
        declared={member:digest for digest,member in
                  (line.split(maxsplit=1) for line in (pex/name).read_text().splitlines())}
        if set(declared)!=expected or any(retained.get('pex/'+p)!=v for p,v in declared.items()):
            raise ValueError(f'Inventário de extração/conversão divergente: {name}')
        PILOT.verify(pex,declared)
    paths=pex.joinpath('extract.tcl').read_text().splitlines()
    if paths[0]!=f'gds read {{/work/{out.relative_to(ROOT)}/physical/sram_8x8_wrapper.gds}}':
        raise ValueError('Extração sem vínculo com o GDS retido.')
    r=PILOT.load(out/'physical/results.json')
    PILOT.verify(out/'physical',r['artifacts'])
    if (r['status']!='PASS_PHYSICAL_PILOT' or not r['verification']['lef_openroad_read']):
        raise ValueError('Recibo físico inválido.')
    expected_mos=r['verification']['mos_actual']
    for name in ('rc_raw.spice','c_only_raw.spice'):
        if sum(line.startswith('X') for line in (pex/name).read_text().splitlines())!=expected_mos:
            raise ValueError(f'Contagem MOS divergente no exportado {name}.')


def pex_preflight(out):
    if subprocess.check_output(['git','branch','--show-current'],text=True).strip()!='feature/sram8x8-strongarm-leonardo':
        raise ValueError('Checkout incompatível.')
    m=PILOT.load(out/'resume_pex.json')
    PILOT.verify(out,m['retained'])
    PILOT.verify(ROOT,m['scripts'])
    PILOT.verify(ROOT,PILOT.load(out/'preparation.json')['sources'])
    if sha(pex_failure_zip(out))!=m['interrupted_zip_sha256']:
        raise ValueError('ZIP interrompido divergente.')
    validate_raw(out,m['retained'])
    previous=fixture.OUT
    PILOT.verify(previous,PILOT.load(previous/'manifest.json')['files'])
    if sha(previous/'ngspice')!=fixture.EXPECTED:
        raise ValueError('Executável TT divergente.')
    import numpy
    PILOT.preflight(previous)
    fixture.resource_check(out,PILOT.load(previous/'manifest.json')['actual_resources'],1)
    print('READY: PEX_AUDIT → TT, originais e hashes verificados.',flush=True)
    return m


def audit_inputs(out, audit, retained):
    audit.mkdir()
    for name in sorted(retained):
        if name.startswith('pex/'):
            member=Path(name).name
            (audit/member).symlink_to(Path('..')/'pex'/member)


def resume_pex(out):
    m=pex_preflight(out)
    launch=out/'launch_pex_resume.json'
    status=out/'status_pex_resume.json'
    audit=out/'pex_verified'
    with (out/'.run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if launch.exists() or audit.exists() or (out/'tt').exists():
            raise ValueError('Tentativa de retomada já iniciada; saídas preservadas.')
        save(launch,dict(resume_pex_sha256=sha(out/'resume_pex.json'),first_stage='PEX_AUDIT'))
        stage='PEX_AUDIT'
        try:
            save(status,dict(stage=stage,status='RUNNING'))
            audit_inputs(out,audit,m['retained'])
            serial(audit_command(ROOT,audit,out/'physical',FLOW/'physical/eda.sh'),out/'pex_audit_resume.log')
            stage='TT_90NS'
            save(status,dict(stage=stage,status='RUNNING'))
            with (BUILD/'.eco_simulator.lock').open('a') as shared:
                fcntl.flock(shared,fcntl.LOCK_EX|fcntl.LOCK_NB)
                passed=tt_run(out,audit)
            save(status,dict(stage=stage,status='PASS' if passed else 'STOP_ELECTRICAL'))
            return 0 if passed else 1
        except Exception as exc:
            save(status,dict(stage=stage,status='STOP',error=str(exc)))
            raise
        finally:
            package(out,pex_resume=True)


def stage_plan(out,m):
    eda=str(FLOW/'physical/eda.sh')
    rel=lambda p:str(p.relative_to(ROOT))
    pex=out/'pex'
    return [
        ('PHYSICAL_DRC_LVS', lambda: serial([eda,'python3','-B',rel(Path(__file__)),
                                'physical',rel(out)],out/'physical.log'),
         ('physical/results.json','physical/sram_8x8_wrapper.gds','physical/sram_8x8_wrapper.lef'),
         ('physical','physical.log')),
        ('PEX_EXTRACT', lambda: subprocess.run([FLOW/'pex/extract.sh',rel(pex),rel(out/'physical')],check=True),
         ('pex/PHYSICAL_SHA256SUMS','pex/phase3_rc_flat.res.ext'), ('pex',)),
        ('PEX_CONVERT', lambda: subprocess.run([FLOW/'pex/convert.sh',rel(pex)],check=True),
         ('pex/CONVERSION_SHA256SUMS','pex/rc_raw.spice','pex/c_only_raw.spice'), ('pex/convert.tcl',)),
        ('PEX_AUDIT', lambda: serial(audit_command(ROOT,pex,out/'physical',eda,
                                    delayed=bool(m['eco']['sclk_pairs'])),out/'pex_audit.log'),
         ('pex/manifest.json','pex/physical_probes.json','pex/binding.spice'), ('pex_audit.log',)),
    ]


def run(out, resumed=False, continuing=False):
    m=check(out,resumed=resumed)
    steps=stage_plan(out,m)
    launch=out/('launch_resume.json' if resumed else 'launch.json')
    status=out/('status_resume.json' if resumed else 'status.json')
    checkpoints=out/'stage_receipts.json'
    if resumed:
        steps[0]=('PHYSICAL_LEF',lambda:finish_resumed_physical(out),steps[0][2],())
    with (out/'.run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if resumed and ((out/'pex').exists() or (out/'tt').exists()):
            raise ValueError('PEX ou TT já iniciados; resultados preservados.')
        if continuing:
            previous=PILOT.load(launch)
            if (previous['preparation_sha256']!=sha(out/'preparation.json') or (out/'tt').exists()):
                raise ValueError('Proveniência divergente ou TT já iniciado.')
        elif launch.exists():
            raise ValueError('Tentativa já iniciada; use continue para uma etapa ainda não iniciada.')
        else:
            save(launch,dict(spec_sha256=m['spec_sha256'],preparation_sha256=sha(out/'preparation.json'),
                             resume_sha256=sha(out/'resume.json') if resumed else None))
        done=PILOT.load(checkpoints) if checkpoints.exists() else {}
        stage='START'
        try:
            for stage,action,outputs,started in steps:
                if stage in done:
                    PILOT.verify(out,done[stage])
                    continue
                if any((out/name).exists() for name in started):
                    raise ValueError(f'{stage} tem saídas sem recibo; preservadas para diagnóstico.')
                save(status,dict(stage=stage,status='RUNNING'))
                action()
                done[stage]={name:sha(out/name) for name in outputs}
                tmp=checkpoints.with_suffix('.tmp')
                save(tmp,done)
                tmp.replace(checkpoints)
            stage='TT_90NS'
            save(status,dict(stage=stage,status='RUNNING'))
            with (BUILD/'.eco_simulator.lock').open('a') as shared:
                fcntl.flock(shared,fcntl.LOCK_EX|fcntl.LOCK_NB)
                passed=tt_run(out)
            save(status,dict(stage=stage,status='PASS' if passed else 'STOP_ELECTRICAL'))
            return 0 if passed else 1
        except Exception as exc:
            save(status,dict(stage=stage,status='STOP',error=str(exc)))
            raise
        finally:
            package(out,resumed=resumed,continuing=continuing)


def finish_resumed_physical(out):
    command=[str(FLOW/'physical/eda.sh'),'python3','-B',str(Path(__file__).relative_to(ROOT)),
             'seal-lef',str(out.relative_to(ROOT))]
    if (out/'physical/results.json').exists():
        # The container checks the complete receipt without repeating OpenROAD.
        subprocess.run(command,check=True)
    else:
        with tempfile.NamedTemporaryFile(dir=out,prefix='lef_resume_',suffix='.log',delete=True) as reservation:
            # Keep a distinct log even if an earlier LEF attempt failed.
            log=Path(reservation.name).with_name(Path(reservation.name).stem+'_run.log')
            serial(command,log)


def package(out,resumed=False,physical_only=False,pex_resume=False,continuing=False):
    from archive import pack, verify
    m=PILOT.load(out/('resume_pex.json' if pex_resume else 'resume.json' if resumed else 'preparation.json'))
    zipfile=Path.home()/'Downloads'/f'{out.name}{"_preparo" if not (out/"launch.json").exists() else ""}.zip'
    if resumed:
        suffix='_retomada_fisica' if physical_only else '_retomada'
        zipfile=zipfile.with_name(out.name+suffix+'.zip')
    if pex_resume:
        zipfile=zipfile.with_name(out.name+'_retomada_pex.zip')
    if continuing:
        prefix=zipfile.stem+'_continue'
        number=1
        while zipfile.with_name(f'{prefix}_{number:02}.zip').exists():
            number+=1
        zipfile=zipfile.with_name(f'{prefix}_{number:02}.zip')
    if zipfile.exists():
        verify(zipfile)
        return
    paths=[p for p in out.rglob('*') if p.is_file() and p.name != 'verified_flat.ext'
           and p.name not in ('campaign.log','campaign_pex_resume.log','ngspice','.run.lock')]
    paths += [HERE/'README.md',fixture.OUT/'receipt.json',fixture.OUT/'result.json',fixture.OUT/'bench.spice']
    with tempfile.TemporaryDirectory(dir=zipfile.parent) as staging:
        temporary=Path(staging)/zipfile.name
        pack(ROOT,temporary,[str(p.relative_to(ROOT)) for p in paths]+list(m['scripts']))
        temporary.rename(zipfile)
        temporary.with_suffix('.zip.sha256').rename(zipfile.with_suffix('.zip.sha256'))
    print(zipfile,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','check','run','status','physical','zip','register-resume',
                                          'check-resume','resume-lef','seal-lef','resume','continue',
                                          'register-pex-resume','check-pex-resume','resume-pex'))
    parser.add_argument('directory',type=Path)
    parser.add_argument('--sclk-pairs',type=int,default=0)
    a=parser.parse_args()
    out=a.directory.resolve()
    if out.parent!=BUILD or not out.name.startswith('sram8x8_clock_eco_'):
        parser.error('Use um novo build/phase3/sram8x8_clock_eco_*')
    if a.action=='prepare':
        prepare(out,a.sclk_pairs)
    elif a.action=='check':
        check(out)
    elif a.action=='run':
        raise SystemExit(run(out))
    elif a.action=='continue':
        raise SystemExit(run(out,continuing=True))
    elif a.action=='register-pex-resume':
        register_pex_resume(out)
    elif a.action=='check-pex-resume':
        pex_preflight(out)
    elif a.action=='resume-pex':
        raise SystemExit(resume_pex(out))
    elif a.action=='register-resume':
        register_resume(out)
    elif a.action=='check-resume':
        check(out,resumed=True)
    elif a.action=='resume':
        run(out,resumed=True)
    elif a.action=='resume-lef':
        check(out,resumed=True)
        with (out/'.run.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            finish_resumed_physical(out)
            package(out,resumed=True,physical_only=True)
    elif a.action=='seal-lef':
        seal_resumed_lef(out)
    elif a.action=='physical':
        raise SystemExit(physical(out))
    elif a.action=='zip':
        package(out)
    else:
        status=out/'status_pex_resume.json'
        if not status.exists():
            status=out/'status_resume.json'
        if not status.exists():
            status=out/'status.json'
            if (out/'physical/results.json').exists() and (out/'resume.json').exists():
                print('LEF validado. Recibo físico fechado. Aguardando retomada do PEX.')
                return
        print(status.read_text().strip() if status.exists() else 'Aguardando início.')
        t=out/'tt/telemetry.jsonl'
        if t.exists() and t.stat().st_size:
            print(t.read_text().splitlines()[-1])


if __name__=='__main__':
    main()

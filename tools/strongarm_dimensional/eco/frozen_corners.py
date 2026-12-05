"""Prepare and supervise only SS and FF for the frozen 8x8 clock ECO."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'post_layout'),str(ROOT/'tools/phase3_transfer')]
import try3_danilo_fixture as fixture
from archive import pack, verify
from corner_checks import analyze

PILOT=fixture.pilot
BUILD=fixture.BUILD
FROZEN=BUILD/'sram8x8_clock_eco_sclk24'
OUT=BUILD/'sram8x8_clock_eco_sclk24_ss_ff'
CORNERS=('SS','FF')
GDS_SHA='b535070ddba22535a9cf4dd89efc4f36f4b74786c3a3277402acfe79c36fc537'
BINDING_SHA='0c8150733cf76254778d5165330b74e0ec993148409dddf994333c88d5acb4dd'
GDSPATH='physical/sram_8x8_wrapper.gds'
TIMEOUT=1800
OUTPUT_MIB=120
ZIP_MIB=80
load, save, sha=PILOT.load,fixture.save,fixture.sha


def approved():
    pex=load(FROZEN/'pex/manifest.json')
    physical=load(FROZEN/'physical/results.json')
    tt=FROZEN/'tt'
    manifest=load(tt/'manifest.json')
    receipt=load(tt/'receipt.json')
    native=load(tt/'result.json')
    probes=load(FROZEN/'pex/physical_probes.json')
    if (pex['status']!='PASS_DISTRIBUTED_RC_DC_LVS_AND_PROBES' or not pex['dc_lvs_unique']
            or pex['final_mismatches']!=0 or pex['counts']['X']!=2341 or len(pex['ports'])!=17
            or physical['status']!='PASS_PHYSICAL_PILOT'
            or pex['geometry_receipt_sha256']!=sha(FROZEN/'physical/results.json')
            or physical['artifacts'][Path(GDSPATH).name]!=GDS_SHA or pex['gds_sha256']!=GDS_SHA
            or manifest['pex_manifest_sha256']!=sha(FROZEN/'pex/manifest.json')
            or manifest['simulator_sha256']!=fixture.EXPECTED
            or receipt['status']!='TRANSIENT_COMPLETED' or native['returncode']!=0
            or load(FROZEN/'electrical_gate.json')['status']!='PASS_TT_DIAGNOSTIC'
            or probes['binding_sha256']!=BINDING_SHA or probes['pex_sha256']!=pex['extracted_sha256']):
        raise ValueError('Aprovação do candidato congelado ou identidade TT divergente.')
    PILOT.verify(tt,receipt['files'])
    PILOT.verify(tt,manifest['files'])
    PILOT.verify(FROZEN,{GDSPATH:GDS_SHA,'pex/binding.spice':BINDING_SHA,'tt/core.spice':BINDING_SHA,
                         'tt/ngspice':fixture.EXPECTED,'pex/extracted_rc.spice':pex['extracted_sha256'],
                         'pex/physical_probes.json':pex['artifacts']['physical_probes.json']})
    return manifest,pex


def reduced_vectors(cfg):
    names=('read_q','readq_pclk','readq_sclk','pclk','dec7','sclk_phase','sclk_delayed_phase',
           'read_select','read_capture_clk','pclk_decoder','pclk_row7','sclk','prech','we')
    families=('r7_q','r7_qb','r7_wl_left_gate','r7_wl_right_gate','bl','blb','sclk_local',
              'output_capture_d','output_capture_clk','din','write_d','write_clk','dout')
    use=set(names)|{f'{family}{i}' for family in families for i in range(8)}
    use|={name for name in cfg['labels'] if name.startswith('prech_gate')}
    if not all(any(name.startswith(f'prech_gate{i}_') for name in use) for i in range(8)):
        raise ValueError('Gates físicos de precharge ausentes.')
    labels={name:cfg['labels'][name] for name in sorted(use)}
    selected={f'v({node})' for node in labels.values()}
    internal=[v for v in cfg['internal'] if v in selected]
    if set(internal)!=selected:
        raise ValueError('Sondas selecionadas ausentes da exportação TT.')
    return cfg | {'labels':labels,'internal':internal}


def deck_for(source, corner, cfg):
    reference=r'(?m)^(\.lib "[^"\n]+sky130\.lib\.spice") tt$'
    deck,n=re.subn(reference,rf'\g<1> {corner.lower()}',source)
    deck,m=re.subn(r'(?m)^(wrdata internal(?:_checkpoint_0[1-4])?\.dat) .*',
                   lambda match:match[1]+' '+' '.join(cfg['internal']),deck)
    if (n,m)!=(1,5) or len(re.findall(r'(?m)^stop when time > (?:26|46|66|86)n$',deck))!=4 or '\ntran 10p 90n 0 25p\n' not in deck:
        raise ValueError('Estrutura do deck congelado divergente.')
    return deck


def prepare():
    original,pex=approved()
    OUT.mkdir()
    tt=FROZEN/'tt'
    cfg=reduced_vectors(load(tt/'observations.json'))
    for corner in CORNERS:
        path=OUT/corner
        path.mkdir()
        for n in ('core.spice','entry.sh','ngspice','sky130_models.json'):
            shutil.copy2(tt/n,path/n)
        (path/'bench.spice').write_text(deck_for((tt/'bench.spice').read_text(),corner,cfg))
        save(path/'observations.json',cfg)
        save(path/'manifest.json',{k:original[k] for k in (
            'runner_sha256','image','resource_defaults','simulator_sha256','pex_manifest_sha256')} |
            dict(corner=corner,actual_resources=original['actual_resources'] | {'output_mib':OUTPUT_MIB},
                 timeout_s=TIMEOUT,files={p.name:sha(p) for p in path.iterdir()}))
    roots={name:sha(FROZEN/name) for name in (GDSPATH,'physical/results.json','pex/manifest.json',
            'pex/binding.spice','pex/extracted_rc.spice','pex/physical_probes.json','tt/manifest.json',
            'tt/receipt.json','tt/bench.spice','tt/observations.json','electrical_gate.json')}
    sources=[Path(__file__),HERE/'corner_checks.py',HERE/'test_frozen_corners.py',
             ROOT/'tools/phase3_transfer/archive.py',HERE.parent/'pilot.py',HERE.parent/'generate.py',
             HERE.parent/'decoder.py',HERE.parent/'review_read_q.py']
    sources.extend(HERE.parent/'post_layout'/name for name in ('try3_danilo_fixture.py','campaign.py',
        'danilo_control.py','alternate_ngspice.py','startup_trace.py','startup_diagnostic.py'))
    save(OUT/'freeze.json',dict(frozen_files=roots,simulator_sha256=fixture.EXPECTED,
         counts=pex['counts'],ports=pex['ports'],gds_sha256=GDS_SHA,binding_sha256=BINDING_SHA,
         case_manifests={c:sha(OUT/c/'manifest.json') for c in CORNERS},
         scripts={str(p.relative_to(ROOT)):sha(p) for p in sources}))


def state(case):
    launch=case/'launch.json'
    receipt=case/'receipt.json'
    verdict=case/'verdict.json'
    if not launch.is_file():
        if receipt.exists() or verdict.exists():
            raise ValueError(f'{case.name}: saídas sem lançamento.')
        return 'PENDING'
    if load(launch)['manifest_sha256']!=sha(case/'manifest.json'):
        raise ValueError(f'{case.name}: lançamento sem vínculo com o manifesto.')
    if not receipt.is_file():
        return 'INTERRUPTED'
    raw=load(receipt)
    PILOT.verify(case,raw['files'])
    if raw['status']!=load(case/'result.json')['status']:
        raise ValueError(f'{case.name}: estado bruto divergente.')
    if raw['status']!='TRANSIENT_COMPLETED':
        return raw['status']
    if not verdict.is_file():
        return 'ANALYZE_OFFLINE'
    v=load(verdict)
    if v['transient_receipt_sha256']!=sha(receipt) or v['corner']!=case.name or v['status'] not in (
            'PASS_CAUSAL_90NS','FAIL_CAUSAL_90NS'):
        raise ValueError(f'{case.name}: veredito incompatível.')
    return v['status']


def check():
    branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
    if branch!='feature/sram8x8-strongarm-leonardo':
        raise ValueError('Branch incompatível.')
    frozen=load(OUT/'freeze.json')
    PILOT.verify(ROOT,frozen['scripts'])
    PILOT.verify(FROZEN,frozen['frozen_files'])
    state_by_corner={}
    for c in CORNERS:
        path=OUT/c
        PILOT.verify(path,{'manifest.json':frozen['case_manifests'][c]})
        m=load(path/'manifest.json')
        PILOT.verify(path,m['files'])
        if m['files']['core.spice']!=BINDING_SHA or m['files']['ngspice']!=fixture.EXPECTED:
            raise ValueError('Identidade do binding ou executável divergente.')
        state_by_corner[c]=state(path)
    states=set(state_by_corner.values())
    pending=list(c for c in CORNERS if state_by_corner[c]=='PENDING')
    if pending and states-{'PENDING','ANALYZE_OFFLINE','PASS_CAUSAL_90NS','FAIL_CAUSAL_90NS'}:
        raise ValueError(f'Supervisor bloqueado por tentativa incompleta: {state_by_corner}')
    limits=load(OUT/CORNERS[0]/'manifest.json')['actual_resources']
    if pending:
        PILOT.preflight(OUT/pending[0])
        probe = ('import pathlib,re; '
                 f'text=pathlib.Path({PILOT.LIB!r}).read_text(); '
                 r'assert all(re.search(r"^\.lib\s+"+c+r"\s*(?:$|\*)",text,re.M|re.I) '
                 'for c in ("ss","ff")); print("Seções SKY130A ss/ff verificadas.")')
        subprocess.run(['docker','run','--rm','--pull=never',*PILOT.docker_args(OUT/pending[0]),
                '--entrypoint','python3',PILOT.IMAGE,'-B','-c',probe],check=True)
        subprocess.run(['docker','run','--rm','--pull=never',*PILOT.docker_args(OUT/pending[0]),
                '--entrypoint','/lib64/ld-linux-x86-64.so.2',PILOT.IMAGE,'--list','/pilot/ngspice'],
                check=True,stdout=subprocess.DEVNULL)
        fixture.resource_check(OUT,limits,len(pending))
        required=limits['disk_margin_mib']+len(pending)*OUTPUT_MIB+ZIP_MIB
        available=PILOT.available(OUT)['disk_mib']
        print(f'Disco com reserva de ZIP: {available} MiB disponíveis / {required} MiB exigidos',flush=True)
        if available<required:
            raise ValueError('Margem de disco insuficiente para SS/FF e ZIP.')
    print(state_by_corner,flush=True)
    return state_by_corner


def run_case(case):
    m=load(case/'manifest.json')
    old=fixture.OUT,fixture.CONTAINER,fixture.LIMIT
    try:
        fixture.OUT,fixture.CONTAINER,fixture.LIMIT=case,'sram8-sclk24-'+case.name.lower(),m['timeout_s']
        fixture.execute(m['actual_resources'])
    finally:
        fixture.OUT,fixture.CONTAINER,fixture.LIMIT=old


def analyze_case(case):
    cfg=load(case/'observations.json')
    observations=analyze(case,cfg)
    observations.update(corner=case.name,transient_receipt_sha256=sha(case/'receipt.json'))
    tmp=case/'verdict.tmp'
    save(tmp,observations)
    tmp.replace(case/'verdict.json')


def package(prep=False):
    dest=Path.home()/'Downloads'
    name='sram8x8_clock_eco_sclk24_ss_ff'
    frozen=load(OUT/'freeze.json')
    if prep:
        zipfile=dest/f'{name}_preparo.zip'
    else:
        i=1
        while (dest/f'{name}_{i:02}.zip').exists():
            i+=1
        zipfile=dest/f'{name}_{i:02}.zip'
    if zipfile.exists():
        verify(zipfile)
        return
    paths=[OUT/'freeze.json',HERE/'README_frozen_corners.md',*(OUT/n for n in ('static.log','dry_run.log','preflight.log','status.json') if (OUT/n).is_file())]
    paths.extend(FROZEN/n for n in ('physical/results.json','pex/manifest.json','pex/physical_probes.json',
                                    'tt/receipt.json','tt/result.json','electrical_gate.json'))
    paths.extend(p for c in CORNERS for p in (OUT/c).iterdir() if p.is_file() and p.name!='ngspice')
    if shutil.disk_usage(dest).free<sum(p.stat().st_size for p in paths)+4*PILOT.MIB:
        raise ValueError('Sem espaço para empacotar localmente; os arquivos de evidência foram preservados.')
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        stage=Path(tmp)/zipfile.name
        pack(ROOT,stage,[str(p.relative_to(ROOT)) for p in paths]+list(frozen['scripts']))
        stage.rename(zipfile)
        stage.with_suffix('.zip.sha256').rename(zipfile.with_suffix('.zip.sha256'))
    print(zipfile,flush=True)


def run():
    with (BUILD/'.eco_simulator.lock').open('a') as serial:
        fcntl.flock(serial,fcntl.LOCK_EX|fcntl.LOCK_NB)
        active='PREFLIGHT'
        try:
            states=check()
            for c in CORNERS:
                active=c
                case=OUT/c
                if states[c]=='PENDING':
                    fixture.resource_check(case,load(case/'manifest.json')['actual_resources'],1)
                    save(OUT/'status.json',dict(corner=c,status='RUNNING'))
                    run_case(case)
                current=state(case)
                if current=='ANALYZE_OFFLINE':
                    analyze_case(case)
                    current=state(case)
                if current not in ('PASS_CAUSAL_90NS','FAIL_CAUSAL_90NS'):
                    save(OUT/'status.json',dict(corner=c,status=current,progression='STOP'))
                    return 1
            results={c:state(OUT/c) for c in CORNERS}
            save(OUT/'status.json',dict(status='COMPLETED',results=results))
            return int('FAIL_CAUSAL_90NS' in results.values())
        except Exception as exc:
            save(OUT/'status.json',dict(corner=active,status='STOP',error=str(exc)))
            raise
        finally:
            package()


def status():
    status=OUT/'status.json'
    print(status.read_text().strip() if status.exists() else 'Aguardando início.')
    for c in CORNERS:
        case=OUT/c
        if (case/'verdict.json').exists():
            print(c,load(case/'verdict.json')['status'])
        elif (case/'telemetry.jsonl').exists():
            lines=(case/'telemetry.jsonl').read_text().splitlines()
            print(c,lines[-1] if lines else 'Inicializando')
        elif (case/'launch.json').exists():
            print(c,'Lançado, aguardando telemetria.')
        else:
            print(c,'PENDENTE')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','check','run','status','prep-zip'))
    action=parser.parse_args().action
    if action=='prepare':
        prepare()
    elif action=='check':
        check()
    elif action=='run':
        return run()
    elif action=='prep-zip':
        package(prep=True)
    else:
        status()
    return 0


if __name__=='__main__':
    raise SystemExit(main())

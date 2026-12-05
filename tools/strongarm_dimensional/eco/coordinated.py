"""Single coordinated PCLK/SCLK ECO with SS → FF → TT gates."""
import argparse
import fcntl
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import shutil
import tempfile

# The archived fixture also imports a module named campaign.
spec=spec_from_file_location('clock_eco_campaign',Path(__file__).with_name('campaign.py'))
physical=module_from_spec(spec)
spec.loader.exec_module(physical)

import frozen_corners as corners
from size_coordinated import size
from corner_checks import Trace, analyze

ROOT, BUILD, HERE=physical.ROOT,physical.BUILD,physical.HERE
OUT=BUILD/'sram8x8_clock_eco_coordinated'
ORDER=('SS','FF','TT')
load,save,sha=corners.load,corners.save,corners.sha
PILOT=corners.PILOT
MIN_DISK=1664


def prepare(advance, delay):
    sizing=size(advance,delay)
    if any(min(m['min_wl_to_sclk_ns'],m['min_d_margin_ns'],m['write_we_to_wl_ns'],
               m['read_prech_release_to_wl_ns'])<=0 or m['min_diff_v_shifted_from_archive']<.005
           for m in sizing['corners'].values()):
        raise ValueError('Estimativa offline sem margem nos três corners.')
    physical.prepare(OUT,delay,advance)
    preparation=load(OUT/'preparation.json')
    save(OUT/'dimensionamento.json',sizing)
    preparation['sources'].update(sizing['sources'])
    preparation['sizing_evidence']={'dimensionamento.json':sha(OUT/'dimensionamento.json')}
    save(OUT/'preparation.json',preparation)


def check():
    m=physical.check(OUT,require_physical_resources=not (OUT/'corners').exists())
    # Allow for three reduced exports, new GDS/PEX, and audit ZIP.
    free=PILOT.available(OUT)['disk_mib']
    print(f'Disco da campanha: {free} MiB / {MIN_DISK} MiB',flush=True)
    if free<MIN_DISK and not (OUT/'corners').exists():
        raise ValueError('Espaço insuficiente para a campanha física e três corners.')
    estimates=load(OUT/'dimensionamento.json')
    eco=m['eco']
    if ((eco['pclk_advance_pairs'],eco['sclk_pairs']) !=
            (estimates['advance_pairs'],estimates['delay_pairs'])):
        raise ValueError('Parâmetros do ECO divergem do dimensionamento.')
    return m


def prepare_corners():
    destination=OUT/'corners'
    if destination.exists():
        m=load(destination/'identity.json')
        if m['pex_manifest_sha256']!=sha(OUT/'pex/manifest.json'):
            raise ValueError('PEX do candidato divergiu.')
        for c,key in m['manifests'].items():
            PILOT.verify(destination/c,{'manifest.json':key})
            manifest=load(destination/c/'manifest.json')
            PILOT.verify(destination/c,manifest['files'])
        if tuple(m['manifests'])!=ORDER:
            raise ValueError('Ordem de execução divergente.')
        return
    with tempfile.TemporaryDirectory(dir=OUT,prefix='.corner_prepare_') as temporary:
        tmp=Path(temporary)
        template=physical.tt_prepare(OUT,target=tmp/'template')
        cfg=corners.reduced_vectors(load(template/'observations.json'))
        stage=tmp/'corners'
        stage.mkdir()
        base=load(template/'manifest.json')
        for c in ORDER:
            case=stage/c
            case.mkdir()
            for name in ('core.spice','entry.sh','ngspice','sky130_models.json'):
                # These files are only read by each isolated simulator.
                (case/name).hardlink_to(template/name)
            (case/'bench.spice').write_text(corners.deck_for((template/'bench.spice').read_text(),c,cfg))
            save(case/'observations.json',cfg)
            save(case/'manifest.json',base | dict(corner=c,timeout_s=corners.TIMEOUT,
                 actual_resources=base['actual_resources']|{'output_mib':corners.OUTPUT_MIB},
                 files={p.name:sha(p) for p in case.iterdir()}))
        save(stage/'identity.json',dict(pex_manifest_sha256=sha(OUT/'pex/manifest.json'),
                manifests={c:sha(stage/c/'manifest.json') for c in ORDER}))
        stage.rename(destination)


def observe(case):
    cfg=load(case/'observations.json')
    result=analyze(case,cfg)
    t=Trace(case/'internal.dat')
    write,=(c for c in cfg['cycles'] if c['operation']=='write')
    write_start=write['rise_ns']
    read_start=result['public_read_clock_ns']
    def edge(name,lo,hi):
        v=f'v({cfg["labels"][name]})'
        times=t.edges(v,lo,hi)
        return times[0] if len(times)==1 else None
    we=edge('we',write_start,read_start)
    read_end=result['next_public_clock_ns']
    margins=[]
    for i,lane in enumerate(result['lanes']):
        ww=[edge(f'r7_wl_{s}_gate{i}',write_start,read_start) for s in ('left','right')]
        gates=[name for name in cfg['labels'] if name.startswith(f'prech_gate{i}_')]
        def margin(a,b):
            return min(b)-max(a) if a and b and None not in a+b else None
        margins.append(dict(bit=i,write_we_before_wl_ns=margin([we],ww),
                   write_precharge_release_before_wl_ns=margin([edge(n,write_start,read_start) for n in gates],ww),
                   read_precharge_release_before_wl_ns=margin([edge(n,read_start,read_end) for n in gates],lane['wl50_ns'])))
    result.update(corner=case.name, sequence_margins=margins,transient_receipt_sha256=sha(case/'receipt.json'))
    if any(v is None or v<=0 for m in margins for k,v in m.items() if k!='bit'):
        result['status']='FAIL_CAUSAL_90NS'
    temp=case/'verdict.tmp'
    save(temp,result)
    temp.replace(case/'verdict.json')


def run_corners():
    prepare_corners()
    cases=OUT/'corners'
    pending=sum(corners.state(cases/c)=='PENDING' for c in ORDER)
    for c in ORDER:
        case=cases/c
        current=corners.state(case)
        if current=='PENDING':
            m=load(case/'manifest.json')
            limits=m['actual_resources']
            corners.fixture.resource_check(case,limits,pending)
            if PILOT.available(case)['disk_mib']<limits['disk_margin_mib']+pending*corners.OUTPUT_MIB+corners.ZIP_MIB:
                raise ValueError('Espaço insuficiente para os corners pendentes e respectivo ZIP.')
            PILOT.preflight(case)
            if sha(case/'ngspice')!=corners.fixture.EXPECTED:
                raise ValueError('Executável mudou.')
            save(OUT/'status.json',dict(stage=c,status='RUNNING'))
            corners.run_case(case)
            pending-=1
            current=corners.state(case)
        if current=='ANALYZE_OFFLINE':
            observe(case)
            current=corners.state(case)
        if current!='PASS_CAUSAL_90NS':
            save(OUT/'status.json',dict(stage=c,status=current,progression='STOP'))
            return 1
    save(OUT/'status.json',dict(stage='TT',status='PASS',corners=list(ORDER)))
    return 0


def package(prep=False):
    from archive import pack,verify
    dest=Path.home()/'Downloads'
    name='sram8x8_clock_eco_coordinated'
    n=1
    if prep:
        z=dest/f'{name}_preparo.zip'
        if z.exists():
            verify(z)
            return
    else:
        while (dest/f'{name}_{n:02}.zip').exists():
            n+=1
        z=dest/f'{name}_{n:02}.zip'
    paths=[p for p in OUT.rglob('*') if p.is_file() and p.name not in (
        'verified_flat.ext','campaign.log','ngspice') and not p.name.endswith('.lock')]
    paths.append(HERE/'README_coordinated.md')
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        work=Path(tmp)/z.name
        pack(ROOT,work,[str(p.relative_to(ROOT)) for p in paths]+list(load(OUT/'preparation.json')['scripts']))
        work.rename(z)
        work.with_suffix('.zip.sha256').rename(z.with_suffix('.zip.sha256'))
    print(z,flush=True)


def run():
    with (OUT/'.run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        stage='PREFLIGHT'
        try:
            m=check()
            checkpoints=OUT/'stage_receipts.json'
            done=load(checkpoints) if checkpoints.exists() else {}
            for stage, action, outputs, started in physical.stage_plan(OUT,m):
                if stage in done:
                    PILOT.verify(OUT,done[stage])
                    continue
                if any((OUT/n).exists() for n in started):
                    raise ValueError(f'{stage}: arquivos parciais preservados.')
                save(OUT/'status.json',dict(stage=stage,status='RUNNING'))
                action()
                done[stage]={name:sha(OUT/name) for name in outputs}
                temp=checkpoints.with_suffix('.tmp')
                save(temp,done)
                temp.replace(checkpoints)
            stage='CORNERS'
            with (BUILD/'.eco_simulator.lock').open('a') as shared:
                fcntl.flock(shared,fcntl.LOCK_EX|fcntl.LOCK_NB)
                return run_corners()
        except Exception as exc:
            save(OUT/'status.json',dict(stage=stage,status='STOP',error=str(exc)))
            raise
        finally:
            package()


def status():
    path=OUT/'status.json'
    print(path.read_text().strip() if path.exists() else 'Aguardando início.')
    for c in ORDER:
        case=OUT/'corners'/c
        if (case/'verdict.json').exists():
            print(c,load(case/'verdict.json')['status'])
        elif (case/'telemetry.jsonl').exists():
            lines=(case/'telemetry.jsonl').read_text().splitlines()
            print(c,lines[-1] if lines else 'Inicializando.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','check','run','status','prep-zip'))
    p.add_argument('--pclk-advance-pairs',type=int,default=8)
    p.add_argument('--sclk-pairs',type=int,default=8)
    a=p.parse_args()
    if a.action=='prepare':
        prepare(a.pclk_advance_pairs,a.sclk_pairs)
    elif a.action=='check':
        check()
    elif a.action=='run':
        return run()
    elif a.action=='status':
        status()
    else:
        package(prep=True)
    return 0


if __name__=='__main__':
    raise SystemExit(main())

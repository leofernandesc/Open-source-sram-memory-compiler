"""Single TT startup run with the byte-identical simulator from Danilo's receipt."""
import argparse
import fcntl
import json
from pathlib import Path
import shutil
import subprocess

from startup_trace import (OUT as TRACE, HERE, BUILD, ROOT, execute, stage,
                           pilot, resource_check, save, sha)
from archive import pack, verify

SOURCE = BUILD/'sram8x8_ngspice_alternative'
OUT = BUILD/'sram8x8_try3_startup_danilo'
EXPECTED = 'a038cdf47d266a6251942cbb8036cfb35029d87513fec5cd21ae0987d1689d86'


def prepare():
    traced=pilot.load(TRACE/'manifest.json')
    pilot.verify(TRACE,traced['files'])
    receipt=pilot.load(SOURCE/'danilo_receipt.json')
    metadata=pilot.load(SOURCE/'danilo_manifest.json')
    binary=SOURCE/'ngspice_110_full'
    if (sha(binary)!=EXPECTED or receipt['simulator_sha256']!=EXPECTED
            or sha(SOURCE/'danilo_manifest.json')!=receipt['manifest_sha256']
            or sha(SOURCE/'danilo_model_hashes.json')!=metadata['inputs']['model_hashes.json']
            or pilot.load(SOURCE/'danilo_model_hashes.json')!=pilot.load(TRACE/'sky130_models.json')):
        raise ValueError('Proveniência do binário ou modelos divergente.')
    OUT.mkdir()
    for name in ('bench.spice','loaded.spice','sky130_models.json'):
        shutil.copyfile(TRACE/name,OUT/name)
    shutil.copy(binary,OUT/'ngspice')
    entry=(TRACE/'entry.sh').read_text().replace(pilot.NGSPICE+' -b bench.spice',
                                                   '/pilot/ngspice -n -b bench.spice')
    if '/pilot/ngspice -n -b bench.spice' not in entry:
        raise ValueError('Launcher não substituído.')
    (OUT/'entry.sh').write_text(entry)
    save(OUT/'manifest.json',{'runner_sha256':sha(Path(pilot.__file__)),'image':pilot.IMAGE,
         'resource_defaults':pilot.DEFAULT_RESOURCES,'simulator_sha256':EXPECTED,
         'pex_sha256':traced['pex_sha256'],'vectors':traced['vectors'],
         'source_trace_manifest_sha256':sha(TRACE/'manifest.json'),
         'danilo_receipt_sha256':sha(SOURCE/'danilo_receipt.json'),
         'simulator_args':['-n','-b','bench.spice'],
         'files':{p.name:sha(p) for p in OUT.iterdir()},
         'scripts':{str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'startup_trace.py',
                    HERE/'startup_diagnostic.py',HERE/'campaign.py',Path(pilot.__file__))}})


def check(limits):
    m=pilot.load(OUT/'manifest.json')
    pilot.verify(ROOT,m['scripts'])
    if (m['simulator_sha256']!=EXPECTED or sha(OUT/'ngspice')!=EXPECTED
            or m['source_trace_manifest_sha256']!=sha(TRACE/'manifest.json')):
        raise ValueError('Identidade da alternativa divergente.')
    pilot.preflight(OUT)
    loader=subprocess.run(['docker','run','--rm','--pull=never',*pilot.docker_args(OUT),
                        '--entrypoint','/lib64/ld-linux-x86-64.so.2',pilot.IMAGE,'--list','/pilot/ngspice'],
                        check=True,text=True,capture_output=True)
    if 'not found' in loader.stdout:
        raise RuntimeError('Biblioteca ausente no contêiner.')
    print('ELF: dependências resolvidas pelo carregador, sem executar ngspice.',flush=True)
    resource_check(OUT,limits,int(not (OUT/'launch.json').exists()))


def package(suffix=''):
    path=Path.home()/f'Downloads/sram8x8_try3_startup_danilo{suffix}.zip'
    if path.exists():
        verify(path)
        return
    meta=['danilo_receipt.json','danilo_manifest.json','danilo_model_hashes.json',
          'origin.json','elf_comparison.log']
    items=[OUT,HERE/'README_alternate_ngspice.md',HERE.parent/'review_read_q.py',HERE.parent/'generate.py',
           HERE.parent/'decoder.py',ROOT/'tools/phase3_transfer/archive.py',TRACE/'receipt.json',
           *(SOURCE/n for n in meta)]
    pack(ROOT,path,[str(p.relative_to(ROOT)) for p in items]+list(pilot.load(OUT/'manifest.json')['scripts']))
    print(f'ZIP verificado: {path}',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','check','run','status','prep-zip'))
    a=p.parse_args().action
    limits=pilot.policy(None)
    if a=='prepare':
        prepare()
    elif a=='check':
        check(limits)
    elif a=='status':
        result=OUT/'result.json'
        print(json.dumps(pilot.load(result) if result.exists() else stage(OUT/'ngspice.log'),indent=2))
        telemetry=OUT/'telemetry.jsonl'
        if telemetry.is_file() and telemetry.stat().st_size:
            print(telemetry.read_text().splitlines()[-1])
    elif a=='prep-zip':
        package('_preparo')
    else:
        with (BUILD/'.eco_simulator.lock').open('a') as eda,(OUT/'.run.lock').open('a') as lock:
            for handle in (eda,lock):
                fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
            check(limits)
            try:
                execute(OUT,limits)
            finally:
                if (OUT/'launch.json').exists():
                    package()


if __name__=='__main__':
    main()

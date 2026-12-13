"""Seal the single SS experiment with its waveform and provenance."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from prepare_ss import CLOSURE, TOOLS, load, save, sha

ROOT = TOOLS.parent
REPORT = Path('docs/phase3_oito_strongarm_fisico_ss_20261202.md')


def add(members, relative, root=ROOT, prefix=''):
    path = root/relative
    assert path.is_file(), path
    members[prefix+str(relative)] = path


def package(run, ref, virtual, output):
    entries = {}
    campaign = run.relative_to(ROOT)
    for path in sorted(run.rglob('*')):
        if path.is_file() and not path.name.startswith('.') and path.name!='manifest.json':
            add(entries,path.relative_to(ROOT))
    add(entries,REPORT)
    for pattern in ('strongarm_physical_ss/*.py','strongarm_uniform/analyze_variant.py',
                    'strongarm_uniform/build_variant.py','strongarm_uniform/run_once.py',
                    'strongarm_uniform_physical/audit_pex.py','strongarm_uniform_physical/prepare_uniform.py'):
        for path in TOOLS.glob(pattern):
            add(entries,path.relative_to(ROOT))
    for path in (run/'observer_sources.sha256').read_text().splitlines():
        digest,relative = path.split('  ',1)
        resolved = ref/relative
        assert sha(resolved) == digest
        add(entries,relative,ref,'referencias/')
    p = ref/'build/phase3'/CLOSURE/'c250/SS'
    for path in ('analysis.json','simulation.json','qualification.json','map.json','preflight.json','bench.spice'):
        add(entries,(p/path).relative_to(ref),ref,'referencias/')
        add(entries,(virtual/path).relative_to(ROOT))
    manifest = load(run/'SS/preflight.json')
    gate = load(run/'SS/qualification.json')
    attempt = load(run/'SS/attempt.json')
    assert attempt['preflight_sha256'] == sha(run/'SS/preflight.json')
    for name,digest in manifest['outputs'].items():
        assert sha(run/'SS'/name)==digest, name
    receipt = load(run/'SS/simulation.json')
    for name,key in [('ngspice.log','log_sha256'),('waveform.dat','waveform_sha256'),
                     ('currents.dat','currents_sha256')]:
        if receipt.get(key) is not None:
            assert sha(run/'SS'/name)==receipt[key], name
    hashes = {name:sha(path) for name,path in sorted(entries.items())}
    meta = run/'manifest.json'
    save(meta,dict(verdict=gate['verdict'], branch='feature/phase3-infra-leonardo',
                   head=(run/'head_start.txt').read_text().strip(),
                   identity=manifest['pinned'], simulation=receipt,
                   preflight_sha256=sha(run/'SS/preflight.json'),
                   model_manifest_sha256=sha(run/'SS/model_hashes.json'),
                   dependencias_checkpoints=(run/'checkpoints.sha256').read_text().splitlines(),
                   files=hashes))
    name = str(campaign/'manifest.json')
    entries[name] = meta
    hashes[name] = sha(meta)
    lines = ''.join(f'{digest}  {name}\n' for name,digest in sorted(hashes.items()))
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=6) as z:
        for name,path in sorted(entries.items()):
            z.write(path,name)
        z.writestr('SHA256SUMS',lines)
    with ZipFile(output) as z:
        assert z.testzip() is None and set(z.namelist())==set(entries)|{'SHA256SUMS'}
        for name,digest in hashes.items():
            check = hashlib.sha256()
            with z.open(name) as blob:
                for chunk in iter(lambda: blob.read(1024*1024),b''):
                    check.update(chunk)
            assert check.hexdigest()==digest,name
    with output.with_suffix('.zip.sha256').open('x') as stream:
        stream.write(f'{sha(output)}  {output.name}\n')
    print(f'{len(entries)} artifacts verified, {output.stat().st_size} bytes, {sha(output)}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ('campaign','reference','virtual','zip'):
        parser.add_argument(field,type=Path)
    opts=parser.parse_args()
    package(*(p.resolve() for p in (opts.campaign,opts.reference,opts.virtual,opts.zip)))

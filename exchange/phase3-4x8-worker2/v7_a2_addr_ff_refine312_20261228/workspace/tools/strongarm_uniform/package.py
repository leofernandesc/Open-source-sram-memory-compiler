#!/usr/bin/env python3
"""Package the current experiment and just the historical input files needed to rebuild it."""
import argparse
import hashlib
from pathlib import Path
import zipfile

from build_variant import CLOSURE, ISOLATED, TRIPLE, load, sha

REPORT = 'docs/phase3_oito_strongarm_virtual_20261127.md'


def dependencies(source, campaign):
    result = dict(load(campaign/'observer_sources.json'))
    for corner in ('TT', 'SS', 'FF'):
        data = load(campaign/corner/'changes.json')
        for file in data['raw_sources'].values():
            result['build/phase3/'+file['path']] = file
        base = TRIPLE+'/physical_qualification/FF' if corner == 'FF' else CLOSURE+'/c250/'+corner
        for name in ('analysis.json','simulation.json'):
            rel = 'build/phase3/'+base+'/'+name
            result[rel] = {'sha256': sha(source/rel)}
    supporting = (
        'specs/technical_specification.md', 'specs/sram_4x8_timing_contract.md',
        'docs/phase3_controle_ff_e_layout_strongarm_20261122.md',
        'docs/phase3_triple_strongarm_20261122.md',
        'docs/phase3_fechamento_funcional_strongarm_20261122.md',
        'build/phase3/'+ISOLATED+'/ff_paired.json',
        'build/phase3/'+ISOLATED+'/physical/signoff/strongarm_tt_v0.gds',
        'build/phase3/'+ISOLATED+'/physical/signoff/route.log',
        'build/phase3/'+TRIPLE+'/physical/macro_v6/gds_check/magic.log',
        'build/phase3/'+TRIPLE+'/physical/macro_v6/gds_check/lvs_verified.log',
    )
    result.update({rel:{'sha256': sha(source/rel)} for rel in supporting})
    for rel, evidence in result.items():
        assert sha(source/rel) == evidence['sha256'], rel
    return {f'referencias/{rel}': source/rel for rel in result}


def package(project, source, campaign, archive):
    project_files = sorted((project/'tools/strongarm_uniform').glob('*.py'))
    project_files.append(project/REPORT)
    project_files.extend(p for p in sorted(campaign.rglob('*'))
                         if p.is_file() and not p.name.startswith('.'))
    members = {str(p.relative_to(project)): p for p in project_files}
    members.update(dependencies(source, campaign))
    hashes = {name: sha(path) for name, path in sorted(members.items())}
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as out:
        for name, path in sorted(members.items()):
            out.write(path, name)
        out.writestr('SHA256SUMS', ''.join(f'{checksum}  {name}\n' for name, checksum in hashes.items()))
    with zipfile.ZipFile(archive) as zipped:
        assert zipped.testzip() is None
        for name, expected in hashes.items():
            digest = hashlib.sha256()
            with zipped.open(name) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(chunk)
            assert digest.hexdigest() == expected, name
    digest = sha(archive)
    with archive.with_suffix('.zip.sha256').open('x') as receipt:
        receipt.write(f'{digest}  {archive.name}\n')
    print(f'{archive}  {archive.stat().st_size} bytes  {len(hashes)} verified files  {digest}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='root of read-only historical project')
    parser.add_argument('campaign', type=Path)
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    package(Path(__file__).resolve().parents[2], args.source.resolve(), args.campaign.resolve(),
            args.archive.resolve())

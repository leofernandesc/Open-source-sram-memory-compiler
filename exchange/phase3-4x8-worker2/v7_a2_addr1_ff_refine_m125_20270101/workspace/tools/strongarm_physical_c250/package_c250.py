"""Package the new TT/FF waves, SS replay metrics and provenance."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from prepare_c250 import CORNERS, ROOT, load, save, sha, source_runs
from report_c250 import REPORT, cases

ARCHIVED_WAVES = ('waveform.dat','currents.dat','ngspice.log')


def package(campaign, source, output):
    files = {str(REPORT):ROOT/REPORT}
    ss = campaign/'SS_replay/SS'
    for f in sorted(campaign.rglob('*')):
        if not f.is_file() or f.name.startswith('.') or f == campaign/'manifest.json':
            continue
        if f.parent == ss and f.name in ARCHIVED_WAVES:
            continue
        files[str(f.relative_to(ROOT))]=f
    for folder in ('strongarm_physical_c250','strongarm_physical_ss'):
        for path in sorted((ROOT/'tools'/folder).iterdir()):
            if path.suffix in ('.py','.sh'):
                files[str(path.relative_to(ROOT))]=path
    libs = ('strongarm_uniform/analyze_variant.py','strongarm_uniform/build_variant.py',
            'strongarm_uniform/run_once.py','strongarm_uniform_physical/audit_pex.py',
            'strongarm_uniform_physical/prepare_uniform.py')
    for rel in libs:
        files['tools/'+rel]=ROOT/'tools'/rel
    for entry in (campaign/'observer_sources.sha256').read_text().splitlines():
        digest,name=entry.split('  ',1)
        ref=source.parent.parent/name
        assert sha(ref)==digest, name
        files['referencias/'+name]=ref
    for corner,case in cases(campaign).items():
        p=load(case/'preflight.json')
        assert p['corner']==corner.lower()
        for name,digest in p['outputs'].items():
            assert sha(case/name)==digest,name
        if corner!='SS' and (case/'attempt.json').is_file():
            assert load(case/'attempt.json')['preflight_sha256']==sha(case/'preflight.json')
        if (case/'simulation.json').is_file():
            sim=load(case/'simulation.json')
            for name,key in zip(ARCHIVED_WAVES,('waveform_sha256','currents_sha256','log_sha256')):
                if sim.get(key):
                    assert sha(case/name)==sim[key],name
        for tag,ref in source_runs(source,campaign.parent,corner).items():
            provenance=p['references'][tag]
            if provenance['status']!='VERIFIED':
                continue
            for name,digest in provenance['files'].items():
                item=ref/name
                if not item.is_file():
                    continue
                assert sha(item)==digest,item
                exported=(str(item.relative_to(ROOT)) if tag=='virtual'
                          else 'referencias/'+str(item.relative_to(source.parent.parent)))
                files[exported]=item
    consolidated=load(campaign/'consolidated.json')
    proof=load(campaign/'ss_replay_gate.json')
    assert proof['status']=='PASS_SS_OFFLINE_REPLAY'
    hashes={name:sha(path) for name,path in sorted(files.items())}
    final=campaign/'manifest.json'
    files[str(final.relative_to(ROOT))]=final
    save(final,dict(status=consolidated['verdict'],identity=consolidated['identity'],
                    branch='feature/phase3-infra-leonardo',
                    head=(campaign/'git_start.txt').read_text().splitlines()[1], sha256=hashes))
    hashes[str(final.relative_to(ROOT))]=sha(final)
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=6) as archive:
        for name,path in sorted(files.items()):
            archive.write(path,name)
        archive.writestr('SHA256SUMS',''.join(f'{v}  {k}\n' for k,v in sorted(hashes.items())))
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist())==set(files)|{'SHA256SUMS'}
        for name,digest in hashes.items():
            actual=hashlib.sha256()
            with archive.open(name) as content:
                for chunk in iter(lambda:content.read(1024*1024),b''):
                    actual.update(chunk)
            assert actual.hexdigest()==digest,name
    checksum=sha(output)
    with output.with_suffix('.zip.sha256').open('x') as receipt:
        receipt.write(f'{checksum}  {output.name}\n')
    print(f'{len(files)} archived files verified, {output.stat().st_size} bytes, {checksum}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('campaign','source_phase3','zip'):
        p.add_argument(key,type=Path)
    a=p.parse_args()
    package(a.campaign.resolve(),a.source_phase3.resolve(),a.zip.resolve())

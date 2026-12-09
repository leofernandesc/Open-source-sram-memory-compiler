#!/usr/bin/env python3
"""Create or verify a bounded SRAM transfer ZIP without expanding it."""
import argparse
import hashlib
import json
import stat
import zipfile
from pathlib import Path

INDEX = 'TRANSFER-MANIFEST.json'


def digest(f):
    checksum = hashlib.sha256()
    for chunk in iter(lambda: f.read(1024 * 1024), b''):
        checksum.update(chunk)
    return checksum.hexdigest()


def folders(root, names):
    for n in names:
        p = root / n
        assert p.is_relative_to(root) and p.resolve().is_relative_to(root), p
        assert p.exists(), p
        yield from p.rglob('*') if p.is_dir() else (p,)


def pack(root, archive, names):
    paths = {p.relative_to(root).as_posix():p for p in folders(root,names)
             if p.is_file() and not p.is_symlink() and '.git' not in p.parts
             and '__pycache__' not in p.parts and p.suffix not in {'.lock','.pyc','.tmp'}}
    assert paths
    index = {}
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for name,p in sorted(paths.items()):
            with p.open('rb') as f:
                index[name] = dict(sha256=digest(f),size=p.stat().st_size)
            z.write(p,name)
        z.writestr(INDEX,json.dumps(dict(format=1,files=index),indent=2)+'\n')
    verify(archive,root)
    with archive.open('rb') as f:
        archive.with_suffix('.zip.sha256').write_text(f'{digest(f)}  {archive.name}\n')


def verify(archive, root=None, restore=None):
    with zipfile.ZipFile(archive) as z:
        index = json.loads(z.read(INDEX))['files']
        assert len(z.namelist())==len(index)+1 and set(z.namelist())=={INDEX,*index}
        for name,item in index.items():
            member = Path(name)
            assert not member.is_absolute() and '..' not in member.parts and '.git' not in member.parts
            info=z.getinfo(name)
            assert not stat.S_ISLNK(info.external_attr >> 16)
            assert info.file_size==item['size']
            with z.open(name) as f:
                assert digest(f)==item['sha256'],name
            if root:
                with (root/member).open('rb') as f:
                    assert digest(f)==item['sha256'],name
            if restore:
                p=restore/member
                assert p.resolve().is_relative_to(restore),p
                if p.exists():
                    with p.open('rb') as f:
                        assert digest(f)==item['sha256'],f'Arquivo local divergente: {p}'
        if restore:
            for name in index:
                if not (restore/name).exists():
                    z.extract(name,restore)
    return index


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--pack',nargs='+')
    group.add_argument('--verify',action='store_true')
    group.add_argument('--restore',type=Path)
    parser.add_argument('--root',type=Path)
    opt=parser.parse_args()
    if opt.pack:
        assert opt.root is not None
        pack(opt.root.resolve(),opt.archive,opt.pack)
    else:
        files=verify(opt.archive,opt.root.resolve() if opt.root else None,
                     opt.restore.resolve() if opt.restore else None)
        print(len(files),'members verified')


if __name__=='__main__':
    main()

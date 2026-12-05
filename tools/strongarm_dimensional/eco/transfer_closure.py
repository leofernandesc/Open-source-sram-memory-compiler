"""Assemble offline 8x8 transfer lots and a reversible path map."""
import argparse
import csv
import json
import shutil
import sys
from pathlib import Path

from close_regression import OUT, PH, PHYS, ROOT, RUN, load, require, sha

sys.path.insert(0,str(ROOT/'tools/phase3_transfer'))
from archive import pack, verify


def subset(folder, names):
    return [folder/n for n in names]


def groups():
    p2=PH/'sram8x8_p2/try3'
    pex=PH/'sram8x8_pex_try3'
    eco=Path(__file__).parent
    physical=[*subset(PHYS, ('preparation.json','dimensionamento.json','baseline_electrical.json',
                             'stage_receipts.json','spec.spice','status.json')),
              *[p for p in (PHYS/'physical').glob('*') if p.is_file() and p.suffix!='.ext'],
              *subset(PHYS/'physical/routed',('binding.v','final.def')),
              *[p for p in (PHYS/'pex').glob('*') if p.is_file() and p.suffix not in ('.ext','.mag')],
              *[p for p in (PH/'sram8x8_pilot/structure_dec_alias').glob('*') if p.is_file()],
              *[p for p in eco.parent.rglob('*') if p.is_file() and
                '__pycache__' not in p.parts and p.suffix not in {'.pyc','.tmp','.lock'}],
              *[n for n in (ROOT/'docs').glob('sram8x8*.md')],
              *[RUN/c/n for c in ('SS','TT','FF') for n in ('core.spice','ngspice')]]
    history=[*subset(PHYS/'pex',('phase3_rc_flat.ext','phase3_rc_flat.mag','phase3_rc_flat.res.ext')),
             PHYS/'physical/verified_flat.ext',pex/'manifest.json']
    for c in ('TT','SS','FF'):
        case=PHYS/'corners'/c
        history.extend(p for p in case.glob('*') if p.is_file() and 'checkpoint' not in p.name
                       and p.name not in ('ngspice','core.spice'))
        if (case/'receipt.json').is_file():
            for n in load(case/'receipt.json')['files']:
                if n in ('core.spice','ngspice'):
                    history.append(case/n)
    # Include historical preparation dependencies, excluding 4x8 release dependencies and tool installations.
    for n,h in load(PHYS/'preparation.json')['sources'].items():
        p=ROOT/n
        if p.is_relative_to(PH) and p.is_file() and 'sram8x8' in n and '/install/' not in n:
            require(sha(p)==h,n)
            history.append(p)
    for folder in [PH/'sram8x8_clock_eco_pclk',PH/'sram8x8_clock_eco_sclk24',
                   PH/'sram8x8_try3_danilo_fixture',*PH.glob(RUN.name+'_FF_interrompido_*')]:
        for case in (folder,folder/'tt'):
            if case.is_dir():
                history.extend(p for p in case.iterdir() if p.is_file() and
                               p.name in {'receipt.json','result.json','verdict.json','ngspice.log',
                                          'telemetry.jsonl','launch.json','dimensionamento.json'})
    return physical,history


def assemble(dest, regression):
    dest.mkdir(parents=True,exist_ok=False)
    file_hash=sha(regression)
    require(regression.with_suffix('.zip.sha256').read_text().split()[0]==file_hash,'historical ZIP checksum')
    old=verify(regression)
    for c in ('SS','FF','TT'):
        p=RUN/c/'waveform.dat'
        require(old[str(p.relative_to(ROOT))]['sha256']==sha(p),p)
    canonical={}
    for n,info in old.items():
        canonical.setdefault(info['sha256'],n)
    seen=set(old)
    aliases={}
    inventory=[dict(role='02-regressao-690ns',name=regression.name,size_bytes=regression.stat().st_size,
                    sha256=file_hash,path=str(regression))]
    removable=[]
    for role, group in zip(('01-fisico-gerador','03-historico'),groups(),strict=True):
        names=[]
        for p in sorted(set(group)):
            n=str(p.relative_to(ROOT))
            if n in seen:
                require(n not in old or old[n]['sha256']==sha(p),n)
                continue
            seen.add(n)
            h=sha(p)
            if h in canonical:
                aliases[n]=dict(source=canonical[h],sha256=h,mode=p.stat().st_mode & 0o777)
            else:
                canonical[h]=n
                names.append(n)
            if role.startswith('03') and (p.suffix in ('.dat','.ext','.mag') or p.name=='telemetry.jsonl') and p.stat().st_size>=1024**2:
                removable.append([n,p.stat().st_size,h,role])
        out=dest/f'sram8x8_coordinated_{role}.zip'
        pack(ROOT,out,names)
        inventory.append(dict(role=role,name=out.name,size_bytes=out.stat().st_size,sha256=sha(out),path=str(out)))
    for c in ('SS','FF','TT'):
        p=RUN/c/'waveform.dat'
        removable.append([str(p.relative_to(ROOT)),p.stat().st_size,sha(p),'02-regressao-690ns'])
    (OUT/'transfer_lots.json').write_text(json.dumps(inventory,indent=2)+'\n')
    (OUT/'restore_aliases.json').write_text(json.dumps(aliases,indent=2)+'\n')
    with (OUT/'cleanup_candidates.csv').open('w',newline='') as f:
        csv.writer(f).writerows([['path','logical_bytes','sha256','backup_lot'],*removable])
    print(json.dumps(inventory,indent=2),flush=True)


def aliases(map_file,root):
    for n,item in load(map_file).items():
        target,source=root/n,root/item['source']
        require(all(p.resolve().is_relative_to(root) for p in (target,source)),n)
        require(sha(source)==item['sha256'],source)
        if target.exists():
            require(sha(target)==item['sha256'],target)
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target)
            target.chmod(item['mode'])
        require(sha(target)==item['sha256'],target)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    subs=p.add_subparsers(dest='action',required=True)
    a=subs.add_parser('assemble')
    a.add_argument('dest',type=Path)
    a.add_argument('regression',type=Path)
    a=subs.add_parser('restore-aliases')
    a.add_argument('map',type=Path)
    a.add_argument('target',type=Path)
    args=p.parse_args()
    if args.action=='assemble':
        assemble(args.dest,args.regression)
    else:
        aliases(args.map,args.target.resolve())

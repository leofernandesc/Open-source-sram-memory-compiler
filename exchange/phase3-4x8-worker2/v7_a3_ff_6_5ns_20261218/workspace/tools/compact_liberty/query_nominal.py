"""Select measured points for one explicit measurement condition."""
import argparse
import json
from pathlib import Path


def select(database, **filters):
    if not filters.get('condition'):
        raise ValueError('Select an explicit measurement condition.')
    return [r for r in database['measurements'] if r['status']=='PASS' and r['value'] is not None
            and all(v is None or r.get(k)==v for k,v in filters.items())]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database',type=Path)
    parser.add_argument('--condition',required=True)
    parser.add_argument('--corner',choices=('tt','ss','ff'))
    for key in ('metric','pin','transition','control','basis'):
        parser.add_argument('--'+key)
    for key in ('bit','address'):
        parser.add_argument('--'+key,type=int)
    for key in ('vdd_v','temp_c','period_ns','duty_cycle','load_ff','slew_ps'):
        parser.add_argument('--'+key.replace('_','-'),type=float)
    args=vars(parser.parse_args())
    db=json.loads(args.pop('database').read_text())
    print(json.dumps(dict(liberty_review_required=True,physical_pex_sha256=db['physical_pex_sha256'],
                          measurements=select(db,**args)),indent=2,allow_nan=False))


if __name__=='__main__':
    main()

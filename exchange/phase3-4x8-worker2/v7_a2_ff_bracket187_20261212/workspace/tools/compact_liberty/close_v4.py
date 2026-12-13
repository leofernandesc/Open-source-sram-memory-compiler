"""Close v4 electrical coverage offline without modifying the sealed results."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from analyze_diag import load_waveform, measure
from build import CORNERS, PEX, dump, require
from diagnostics import digest, load
from prepare import PORTS, PWL, pwl_points
from prepare_v4 import RECOVERY, checked_archive, recover, recovery_values

SELECTED = (255, 265)
WINDOWS = ((250,260), (252,262), (254,264), SELECTED, (256,266))


def close_v4(root, v4_zip, v3_case, v3_zip, out):
    require(not out.exists(),f'Output already exists: {out}')
    archive_hash, manifest = checked_archive(v4_zip)
    recovered, _ = recover(v3_case,v3_zip)
    require(load(root/RECOVERY)==recovered and digest(root/RECOVERY)==manifest[RECOVERY],
            'TT v3 derived recovery differs')
    report = dict(status='PASS', pex_sha256=PEX, window_ns=SELECTED, host_guard_ns=1,
                  source_archive=v4_zip.name, source_archive_sha256=archive_hash,
                  archive_entries_verified=len(manifest), recovery_v3=recovered['source'], corners={})
    rows, windows = [], []
    for c in CORNERS:
        case = root/c
        receipt_hash = digest(case/'receipt.json')
        receipt = load(case/'receipt.json')
        require(receipt_hash==manifest[f'{c}/receipt.json'] and receipt['corner']==c and
                receipt['physical_pex_sha256']==PEX,'receipt identity')
        for name, checksum in receipt['files'].items():
            require(digest(case/name)==checksum==manifest[f'{c}/{name}'],f'{c}/{name}')
        plan = load(case/'plan.json')
        sim = load(case/'simulation.json')
        require(sim['status']=='COMPLETED','transient receipt')
        t, data = load_waveform(case,plan,sim)
        sealed = measure(t,data,plan,partial=True)
        require(sealed==load(case/'analysis.json'),'original analysis differs')
        host = [pwl_points(m[3]) for m in PWL.finditer((case/'bench.spice').read_text())
                if m[2]=='HOST_EN']
        first_on = next(a for (a,v),(b,w) in zip(host[0],host[0][1:]) if a>108.5 and v==0 and w==1.8)
        require(first_on==266,'host onset differs')
        for start,end in WINDOWS:
            derived = measure(t,data,plan|{'static_ns':(start,end)},partial=True)
            require(derived['pins']==sealed['pins'] and derived['readbacks']==sealed['readbacks']
                    and derived['functional_status']=='PASS','non-static results changed')
            static = derived['static']
            a,b = static['halves_w']
            windows.append(dict(corner=c,start_ns=start,end_ns=end,host_margin_ns=first_on-end,
                               first_half_w=a,second_half_w=b,delta_pct=100*abs(a-b)/max(abs(a),abs(b)),
                               excursion_w=static['excursion_w'],isolated=static['isolated'],
                               status='PASS' if static['power_w'] is not None else 'NOT_CHARACTERIZED',
                               value_w=static['power_w']))
            if (start,end)==SELECTED:
                require(static['power_w'] is not None,'selected static window failed')
                rows.append((c,'P_STATIC','',static['power_w'],'W','v4:offline_255_265',sim['waveform_sha256']))
        for pin in PORTS:
            for edge in ('rise','fall'):
                if c=='TT' and pin!='CLK':
                    value = recovered['pins'][pin][edge]['effective_f']
                    source, waveform = 'v3:TT:offline_reanalysis', recovered['source']['waveform_sha256']
                else:
                    value = sealed['pins'][pin][edge]['effective_f']
                    source, waveform = f'v4:{c}:sealed',sim['waveform_sha256']
                require(value is not None,'capacitance coverage')
                rows.append((c,pin,edge,value,'F',source,waveform))
        report['corners'][c] = dict(raw_status=sealed['status'],receipt_sha256=receipt_hash,
                                    receipt_entries_verified=len(receipt['files']),
                                    plan_sha256=receipt['files']['plan.json'],
                                    analysis_sha256=receipt['files']['analysis.json'],
                                    readbacks_passed=len(sealed['readbacks']), waveform_sha256=sim['waveform_sha256'],
                                    static=next(w for w in windows if w['corner']==c and
                                                (w['start_ns'],w['end_ns'])==SELECTED))
    require(len(rows)==87,'electrical coverage')
    out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as work:
        stage=Path(work)/'derived'
        stage.mkdir()
        dump(stage/'provenance.json',report)
        with (stage/'measurements.csv').open('w',newline='') as f:
            csv.writer(f).writerows([('corner','metric_or_pin','edge','value','unit','source','waveform_sha256'),*rows])
        with (stage/'window_sensitivity.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=tuple(windows[0]))
            writer.writeheader()
            writer.writerows(windows)
        (stage/'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.name}\n' for p in sorted(stage.iterdir())))
        stage.rename(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('root','v4_zip','v3_case','v3_zip','out'):
        p.add_argument(arg,type=Path)
    close_v4(**vars(p.parse_args()))

"""Reanalyse sealed TT v3 evidence and stage the three v4 transients offline."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np

from analyze_diag import analyze, load_waveform, integral
from build import CORNERS, PEX, archive, dump, require, sha
from prepare import INPUT_FILES, PORTS, V4_SHIFT, V4_STATIC, modify

RECOVERY = 'tt_v3_recovery.json'


def recovery_values(report):
    return {(pin, edge): sample['effective_f']
            for pin, edges in report['pins'].items() for edge, sample in edges.items()
            if sample['effective_f'] is not None}


def write_recovery_csv(report, path):
    with path.open('w',newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['corner','pin','edge','effective_f','unit','source','waveform_sha256'])
        for (pin,edge),value in recovery_values(report).items():
            writer.writerow(['TT',pin,edge,value,'F','v3:TT:offline_reanalysis',report['source']['waveform_sha256']])


def estimate_settling(t, data):
    power = -data['v(vdd)']*data['i(vdd_src)']
    x = np.linspace(116, 139.8, 240)
    y = np.interp(x, t, power)
    # Extrapolate an empirical tail to size the next hold, never to publish power.
    def design(z, offset):
        return np.column_stack((np.ones(len(z)), 1/(z-108.5+offset)))
    candidates = []
    for offset in np.arange(.5, 25, .1):
        a = design(x, offset)
        coeff = np.linalg.lstsq(a,y,rcond=None)[0]
        if min(coeff)>0:
            candidates.append((float(np.sqrt(np.mean((a@coeff-y)**2))), float(offset), coeff))
    rms, offset, coeff = min(candidates, key=lambda row:row[0])
    a,b = V4_STATIC
    z = np.linspace(a,b,201)
    prediction = design(z,offset)@coeff
    mid = len(z)//2
    halves = [float(integral(prediction[s],z[s])/(b-a)*2)
              for s in (slice(None,mid+1), slice(mid,None))]
    clk = -data['i(v_clk)']
    u = np.r_[155.9,t[(t>155.9)&(t<157)],157]
    post = np.interp(u,t,clk)
    return dict(fit_ns=[116,139.8], inverse_offset_ns=offset, rms_w=rms,
                planned_window_ns=list(V4_STATIC), projected_halves_w=halves,
                projected_delta_pct=100*abs(halves[0]-halves[1])/max(halves),
                projected_excursion_pct=100*float(np.ptp(prediction))/max(halves),
                clk_return_witness_ns=[155.9,157],
                clk_return_peak_deviation_a=float(max(abs(post-integral(post,u)/(u[-1]-u[0])))),
                clk_return_witness_condition='after CSb changed, CLK low only', native_samples=len(t))


def checked_archive(sealed_zip):
    z, zip_digest = archive(sealed_zip.parent,sealed_zip.name)
    with z:
        lines = z.read('SHA256SUMS').decode().splitlines()
        manifest = dict(line.split('  ',1)[::-1] for line in lines)
        members = [f.filename for f in z.infolist() if not f.is_dir()]
        require(len(members)==len(lines)+1==len(manifest)+1
                and set(members)=={'SHA256SUMS',*manifest}, 'archive members')
        for name, digest in manifest.items():
            with z.open(name) as stream:
                require(hashlib.file_digest(stream,'sha256').hexdigest()==digest, name)
    return zip_digest, manifest


def recover(case, sealed_zip):
    zip_digest, manifest = checked_archive(sealed_zip)
    receipt_bytes = (case/'receipt.json').read_bytes()
    require(sha(receipt_bytes)==manifest['TT/receipt.json'],'v3 TT receipt hash')
    receipt = json.loads(receipt_bytes)
    require(receipt['status']=='INCONCLUSIVE' and receipt['corner']=='TT'
            and receipt['physical_pex_sha256']==PEX, 'v3 TT receipt identity')
    required = {'plan.json','analysis.json','simulation.json','ngspice.log','waveform.dat','currents.dat',*INPUT_FILES}
    require(required<=receipt['files'].keys(), 'v3 TT receipt members')
    for name, digest in receipt['files'].items():
        with (case/name).open('rb') as stream:
            require(hashlib.file_digest(stream,'sha256').hexdigest()==digest==manifest[f'TT/{name}'],name)
    raw = json.loads((case/'analysis.json').read_text())
    require(analyze(case)==raw,'v3 original analysis could not be reproduced')
    report = analyze(case,reanalyze_v3=True)
    expected = {(pin,edge) for pin in PORTS[1:] for edge in ('rise','fall')}
    require(report['functional_status']=='PASS' and set(recovery_values(report))==expected
            and report['static']['power_w'] is None, 'TT complement scope differs')
    plan = json.loads((case/'plan.json').read_text())
    sim = json.loads((case/'simulation.json').read_text())
    t,data = load_waveform(case,plan,sim)
    report.update(source=dict(zip_name=sealed_zip.name, zip_sha256=zip_digest,
                  archive_entries_verified=len(manifest), receipt_entries_verified=len(receipt['files']),
                  receipt_sha256=sha(receipt_bytes), waveform_sha256=sim['waveform_sha256'],
                  raw_analysis_sha256=receipt['files']['analysis.json'], raw_status=raw['status']),
                  sizing=estimate_settling(t,data))
    return report, plan


def prepare(archives, out, previous, sealed_zip, *, dry_run=False):
    if not dry_run:
        require(not out.exists(),f'Output already exists: {out}')
    report, previous_plan = recover(previous,sealed_zip)
    cases = {}
    z, archive_digest = archive(archives,'*nominal_acesso_io_potencia.zip')
    require(archive_digest==previous_plan['input_archive_sha256'],'nominal archive drift')
    with z, tempfile.TemporaryDirectory() as work:
        recovery = Path(work)/RECOVERY
        dump(recovery,report)
        for corner in CORNERS:
            kind = 'complement' if corner=='TT' else 'full'
            receipt = json.loads(z.read(f'{corner}/receipt.json'))
            require(receipt['physical_pex_sha256']==PEX,corner)
            data = {name:z.read(f'{corner}/{name}') for name in (*INPUT_FILES,'schedule.json')}
            require(all(sha(raw)==receipt['files'][n] for n,raw in data.items()), corner)
            require(all(sha(data[n])==previous_plan['files'][n] for n in INPUT_FILES[1:]),'binding/model drift')
            schedule = json.loads(data.pop('schedule.json'))
            shift = V4_SHIFT[kind]
            reads = [dict(cycle=c['cycle'],word=c['expected'],address=c['row'],
                          start_ns=c['fall_ns']+shift+3,end_ns=c['fall_ns']+shift+5)
                     for c in schedule['cycles'][11:15]]
            require([(r['address'],r['word']) for r in reads]==list(enumerate((255,0,255,0))),corner)
            deck, plan = modify(data['bench.spice'].decode(),reads,v4_kind=kind)
            require(f'sky130.lib.spice" {corner.lower()}' in deck and deck.count('\ntran ')==1, corner)
            data['bench.spice'] = deck.encode()
            plan.update(input_archive_sha256=archive_digest, physical_pex_sha256=PEX,
                        nominal_deck_sha256=receipt['files']['bench.spice'],
                        files={n:sha(raw) for n,raw in data.items()})
            if kind=='complement':
                plan['recovery_sha256'] = sha(recovery.read_bytes())
            cases[corner] = data, plan
            print(corner,kind,plan['horizon_ns'],'ns',plan['files']['bench.spice'])
        print('TT v3:',len(recovery_values(report)),'bordas recuperadas')
        if dry_run:
            return
        out.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as stage:
            root = Path(stage)/'prepared'
            root.mkdir()
            for corner,(data,plan) in cases.items():
                case = root/corner
                case.mkdir()
                for name,raw in data.items():
                    (case/name).write_bytes(raw)
                dump(case/'plan.json',plan)
            (root/RECOVERY).write_bytes(recovery.read_bytes())
            write_recovery_csv(report,root/'tt_v3_recovered.csv')
            root.rename(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--v3-case',type=Path,required=True)
    parser.add_argument('--v3-zip',type=Path,required=True)
    parser.add_argument('--dry-run',action='store_true')
    args = parser.parse_args()
    prepare(args.archives,args.out,args.v3_case,args.v3_zip,dry_run=args.dry_run)


if __name__=='__main__':
    main()

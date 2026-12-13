"""Recover internal timing from existing integrated and conditioned SS evidence."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compact_sweep import CORNERS, DIGEST, INPUTS, internal_metrics, require, save, sha, stage
from phase3_transfer.archive import digest, verify


INTEGRATED_SHA = 'a77855c60e80c98944ae292feba9c3eccf99af234695632875f0dfdff882a8d4'
SS_SHA = 'c497010d57c69ebdba509dc94073147ed114e2b7afeba7b1d3305a37160806d5'


def verified_digest(archive, expected):
    require(sha(archive) == expected, f'Pin mismatch: {archive.name}')
    sidecar = archive.with_suffix('.zip.sha256')
    require(not sidecar.exists() or sidecar.read_text().split()[0] == expected,
            f'Sidecar mismatch: {archive.name}')


def integrated(archive):
    verified_digest(archive, INTEGRATED_SHA)
    index = verify(archive)
    rows = []
    with ZipFile(archive) as z:
        for corner in CORNERS:
            prefix, = (name.removesuffix('receipt.json') for name in index
                       if name.endswith(f'/integrated/{corner}/receipt.json'))
            receipt = json.loads(z.read(prefix+'receipt.json'))
            require(receipt['physical_pex_sha256'] == DIGEST, corner)
            for name in ('analysis.json', 'vs_macro_r05.json', 'simulation.json', 'waveform.dat'):
                require(index[prefix+name]['sha256'] == receipt['files'][name], name)
            diagnostic = json.loads(z.read(prefix+'vs_macro_r05.json'))['candidate']
            analysis = json.loads(z.read(prefix+'analysis.json'))
            simulation = json.loads(z.read(prefix+'simulation.json'))
            require(simulation['status'] == 'COMPLETED' and simulation['simulation_ns'] == 370
                    and diagnostic['waveform_sha256'] == simulation['waveform_sha256']
                    == analysis['waveform_sha256'] == receipt['files']['waveform.dat'], corner)
            for cycle, record in analysis['cycles'].items():
                if record['operation'] != 'read':
                    continue
                witness = diagnostic['cycles'].get(cycle)
                if witness is not None:
                    require(witness['row'] == record['row'] and len(witness['sclk50_ns']) == 8, cycle)
                for bit in range(8):
                    wl = witness['wl50_ns'] if witness else None
                    sclk = witness['sclk50_ns'][bit] if witness else None
                    value = ((sclk-wl)*1e-9 if record['verdict'] == 'PASS'
                             and wl is not None and sclk is not None and wl < sclk else None)
                    rows.append(dict(metric='tWL_TO_SCLK', unit='s', value=value, corner=corner,
                        status='PASS' if value is not None else 'NOT_CHARACTERIZED', cycle=cycle,
                        row=record['row'], bit=bit, stored=(record['expected'] >> bit) & 1,
                        transition='rise', wl50_ns=wl, sclk50_ns=sclk,
                        waveform_sha256=simulation['waveform_sha256'],
                        condition='archived_integrated_370ns'))
    return dict(archive_sha256=INTEGRATED_SHA, measurements=rows)


def conditioned_ss(archive, scratch, reference):
    verified_digest(archive, SS_SHA)
    with ZipFile(archive) as z:
        index = {n: h for h, n in (line.split('  ', 1)
                 for line in z.read('SHA256SUMS').decode().splitlines())}
        require(set(z.namelist()) == {*index, 'SHA256SUMS'} and len(z.namelist()) == len(index)+1,
                'SS ZIP manifest entries')
        for name, h in index.items():
            with z.open(name) as member:
                require(digest(member) == h, name)
        for name in (*INPUTS, 'observations.json', 'simulation.json', 'receipt.json', 'waveform.dat'):
            stage(z, 'SS/'+name, scratch/'SS'/name, index)
        receipt = json.loads(z.read('SS/receipt.json'))
        require(receipt['physical_pex_sha256'] == DIGEST, 'SS PEX identity')
    rows = internal_metrics(scratch/'SS', reference)
    return dict(archive_sha256=SS_SHA, condition='conditioned_history_nominal_edges',
                waveform_sha256=index['SS/waveform.dat'], measurements=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch', type=lambda p: Path(p).resolve())
    parser.add_argument('integrated', type=lambda p: Path(p).resolve())
    parser.add_argument('ss', type=lambda p: Path(p).resolve())
    args = parser.parse_args()
    save(args.batch/'internal-integrated.json', integrated(args.integrated))
    save(args.batch/'internal-conditioned-SS.json',
         conditioned_ss(args.ss, args.batch/'history', args.batch/'source/integrated/reference'))


if __name__ == '__main__':
    main()

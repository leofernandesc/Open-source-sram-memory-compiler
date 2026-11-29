#!/usr/bin/env python3
"""Provisional clamped-terminal SNM from stream-verified array cells."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
from pathlib import Path
import subprocess

from phase3_p5_extracted_snm import run_case
from run_phase3_snm import ROOT, model_config, pinned, sha256, statistics
from validate_direct_abutment import cards, inspect_array


def extract(source):
    receipt = json.loads((source/'results.json').read_text())
    if receipt['status'] != 'PASS_STREAM_AND_INDEPENDENT_STRUCTURE':
        raise ValueError('Expected verified array')
    rows, cols = receipt['rows'], receipt['cols']
    for stage in ('native', 'stream'):
        path = source/stage/'results.json'
        pinned(path, receipt[stage+'_receipt_sha256'])
        for name, digest in json.loads(path.read_text())['artifacts'].items():
            pinned(source/stage/name, digest)
    spice = source/'stream/stream_extracted.spice'
    states = inspect_array(spice.read_text(), rows, cols)
    # Select a central cell using a rule fixed before simulation.
    row, bit = rows//2, cols//2
    nodes = dict(q=states[f'Q_{row}_{bit}'], qb=states[f'QB_{row}_{bit}'],
                 wl=f'WL{row}', bl=f'BL{bit}', blb=f'BLB{bit}', vdd='VDD', vss='VSS')
    names = {value: key for key, value in nodes.items()}
    devices = []
    for card in cards(spice.read_text()):
        if not {nodes['q'], nodes['qb']}.intersection(card[1:5]):
            continue
        d, g, s, b = (names[node] for node in card[1:5])
        if set(x.split('=')[0] for x in card[6:]) != {'ad','pd','as','ps','w','l'}:
            raise ValueError('Unexpected MOS parameters')
        devices.append(dict(original=card, terminals=[d,g,s,b]))
    if len(devices) != 6:
        raise ValueError('Expected six verified devices')
    return dict(rows=rows, cols=cols, row=row, bit=bit, nodes=nodes, devices=devices,
                source_receipt_sha256=sha256(source/'results.json'),
                stream_receipt_sha256=receipt['stream_receipt_sha256'],
                gds_sha256=receipt['gds_sha256'], spice_sha256=sha256(spice))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--workers', type=int, default=2, choices=range(1,5))
    parser.add_argument('--mismatch', action='store_true')
    args = parser.parse_args()
    source, output = (path.resolve() for path in (args.source,args.output))
    if not output.is_relative_to(ROOT/'build'):
        parser.error('Output under build required')
    cell = extract(source)
    conditions = [('tt_mm', seed) for seed in range(20001,20241)] if args.mismatch else [('tt',1001),('ss',1002),('ff',1003)]
    cases = [dict(mode=mode,corner=corner,seed=seed) for mode in ('hold','read') for corner,seed in conditions]
    manifest = dict(scope='BARE_ARRAY_EXTRACTED_MOS_CLAMPED_TERMINALS', status='PROVISIONAL',
                    vdd_v=1.8,temp_c=27,step_v=.001,cell=cell,cases=cases,
                    selection='row=rows//2, bit=cols//2; center cell selected before simulation',
                    model_config=model_config(dict(cases=cases)),
                    source_sha256=sha256(Path(__file__)),
                    runner_sha256=sha256(Path(__file__).with_name('phase3_p5_extracted_snm.py')),
                    measurement_sha256=sha256(Path(__file__).with_name('phase3_snm_measure.py')),
                    template_sha256=sha256(ROOT/'sims/run_bitcell_snm_mismatch.py'),
                    ngspice_version=subprocess.run(['ngspice','--version'],text=True,capture_output=True,check=True).stdout,
                    limitation='Local ideal clamps; bare array geometry, no distributed RC or peripheral qualification; mismatch only, no yield claim.')
    output.mkdir(parents=True,exist_ok=True)
    path = output/'manifest.json'
    with (output/'.run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if path.exists():
            if json.loads(path.read_text()) != manifest:
                raise ValueError('Campaign manifest changed')
        else:
            path.write_text(json.dumps(manifest,indent=2)+'\n')
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(lambda case: run_case(output,cell,case),cases))
        groups = {}
        for mode in ('hold','read'):
            for corner in sorted({c['corner'] for c in cases}):
                selected = [r for r in results if r['mode']==mode and r['corner']==corner]
                values = [r['snm_v'] for r in selected if r['status']=='MEASURED']
                groups[f'{mode}/{corner}'] = dict(attempted=len(selected),valid=len(values),invalid=len(selected)-len(values),
                                                 statistics=statistics(values) if values else None)
        summary = dict(status='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',manifest_sha256=sha256(path),groups=groups)
        (output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
        print(json.dumps(summary,indent=2),flush=True)
    return int(any(group['invalid'] for group in groups.values()))


if __name__ == '__main__':
    raise SystemExit(main())

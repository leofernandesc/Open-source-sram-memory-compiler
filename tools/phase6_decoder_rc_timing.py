#!/usr/bin/env python3
"""Run the isolated decoder one-hot and timing fixture against a verified GDS extraction."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase6_array_pex import verify
from phase6_decoder_check import audit
from phase6_decoder_electrical import bench
from run_phase3_snm import model_config


def run(source, corner, output, timeout=1800):
    manifest = source/'manifest.json'
    pex = json.loads(manifest.read_text())
    if pex['status'] != 'PASS_DECODER_RC_STRUCTURE':
        raise ValueError('Expected an audited decoder extraction')
    name = 'rc_restored.spice' if 'rc_restored.spice' in pex['artifacts'] else 'extracted_rc.spice'
    rc = source/name
    verify(rc, pex['artifacts'][name])
    depth = pex['rows']
    header = next(c.split() for c in logical_cards(rc.read_text()) if c.startswith('.subckt '))
    lines = []
    for line in bench(depth, corner).splitlines():
        if line.startswith('*'):
            line = '* Isolated row decoder with distributed RC'
        elif line == '.include "row_decoder.spice"':
            continue
        elif line == '.include "candidate.spice"':
            line = '.include "extracted.spice"'
        elif line.startswith('XDUT '):
            if sorted(header[2:]) != sorted(line.split()[1:-1]):
                raise ValueError('RC/fixture pin mismatch')
            line = 'XDUT ' + ' '.join(header[2:] + header[1:2])
        elif line == '.control':
            lines.append('.save v(PCLK) ' + ' '.join(f'v(DEC{i})' for i in range(depth)))
        lines.append(line)
        if line == '.control':
            # Preserve distinct adaptive timesteps in the exported waveform.
            lines.append('set numdgt=17')
    output.mkdir(parents=True, exist_ok=False)
    (output/'extracted.spice').write_bytes(rc.read_bytes())
    (output/'bench.spice').write_text('\n'.join(lines)+'\n')
    inputs = {n:sha256(output/n) for n in ('extracted.spice','bench.spice')}
    command = ['ngspice', '-n', '-b', 'bench.spice']
    record = dict(command=command, model_config=model_config({'cases':[{'corner':corner.lower()}]}),
                  runner_sha256=sha256(Path(__file__)), status='EXPERIMENTAL_PREPARED', physical_layout=True, depth=depth, corner=corner,
                  inputs=inputs, pex_manifest_sha256=sha256(manifest), gds_sha256=pex['gds_sha256'])
    (output/'manifest.json').write_text(json.dumps(record, indent=2)+'\n')
    try:
        with (output/'ngspice.log').open('wb') as log:
            subprocess.run(command, cwd=output, stdout=log,
                           stderr=subprocess.STDOUT, timeout=timeout, check=True)
        result = audit(output)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        result = dict(status='FAIL', error=str(exc), depth=depth, corner=corner,
                      qualification='NOT_CHARACTERIZED', input_manifest_sha256=sha256(output/'manifest.json'))
        for name in ['ngspice.log', 'waveform.dat']:
            if (output/name).is_file():
                result[name+'_sha256'] = sha256(output/name)
    result['physical_layout'] = True
    result['scope'] = 'isolated row decoder with 10 fF on each output'
    (output/'audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['status'], result.get('error',''), flush=True)
    return int(result['status'] != 'PASS_EXPLORATORY')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('corner', choices=('TT','SS','FF'))
    parser.add_argument('output', type=Path)
    parser.add_argument('--timeout', type=int, default=1800)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(run(args.source.resolve(), args.corner, output, args.timeout))

#!/usr/bin/env python3
"""Export and exercise the fixed-depth public behavioral SRAM Verilog view."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DEPTHS = (4, 8, 16, 32)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def specialize(source: str, depth: int) -> str:
    if depth not in DEPTHS:
        raise ValueError(f'Unsupported depth: {depth}')
    header = 'module sram_model #(parameter integer DEPTH = 4) ('
    body = '    reg [7:0] mem [0:DEPTH-1];'
    if source.count(header) != 1 or source.count(body) != 1:
        raise ValueError('Behavioral source contract changed')
    if source.count('[$clog2(DEPTH)-1:0]') != 2:
        raise ValueError('Address width contract changed')
    return (source.replace(header, f'module sram_{depth}x8_wrapper (')
            .replace('[$clog2(DEPTH)-1:0]', f'[{depth.bit_length() - 2}:0]')
            .replace(body, f'    localparam integer DEPTH = {depth};\n{body}'))


def export(depth: int, output: Path) -> dict:
    source = ROOT / 'rtl/sram_model.v'
    tb = ROOT / 'tb/tb_sram_4x8.sv'
    reference = ROOT / 'tb/sram_ref_model.sv'
    inputs = {str(p.relative_to(ROOT)): sha(p) for p in (source, tb, reference, Path(__file__))}
    output.mkdir(parents=True, exist_ok=False)
    module = f'sram_{depth}x8_wrapper'
    model = output / f'sram_{depth}x8.v'
    model.write_text(specialize(source.read_text(), depth))
    binary = output / 'regression.vvp'
    compile_cmd = ['iverilog', '-g2012', f'-DTEST_EXPORTED_MODEL={module}',
                   '-s', 'tb_sram_4x8', f'-Ptb_sram_4x8.DEPTH={depth}',
                   '-o', str(binary), str(model), str(reference), str(tb)]
    run_cmd = ['vvp', str(binary), '+seed=23063', '+random_ops=2048']
    for command, log in ((compile_cmd, 'compile.log'), (run_cmd, 'regression.log')):
        result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, timeout=180)
        (output / log).write_text(result.stdout)
        result.check_returncode()
    records = re.findall(r'^RESULT (\{.*\})$', (output / 'regression.log').read_text(), re.M)
    if len(records) != 1:
        raise ValueError('Missing unique functional result')
    result = json.loads(records[0])
    if result['depth'] != depth or result['seed'] != 23063 or result['random_ops'] != 2048:
        raise ValueError('Unexpected regression configuration')
    if any(sha(ROOT / name) != expected for name, expected in inputs.items()):
        raise ValueError('Source changed during export')
    receipt = {'status': 'PASS_BEHAVIORAL_VIEW', 'depth': depth, 'module': module,
               'physical_identity': None, 'qualification': 'NOT_CHARACTERIZED',
               'inputs': inputs, 'commands': [compile_cmd, run_cmd],
               'outputs': {p.name: sha(p) for p in (model, output/'compile.log', output/'regression.log')},
               'regression': result}
    (output / 'manifest.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=DEPTHS)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = export(args.depth, args.output)
    print(json.dumps({key: result[key] for key in ('status', 'depth', 'module', 'regression')}))

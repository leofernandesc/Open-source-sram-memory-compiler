#!/usr/bin/env python3
"""Prepare a versioned diagnostic replay of the nominal v6 sense-tail currents."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from phase3_replay_integrated_idle import check_models, execute, sha
from phase3_replay_v6_integrated import INPUT, ROOT, validate as validate_nominal

OUTPUT = ROOT / 'build/phase3/p5_b_nominal_sense_current_probe_20261205'
NATIVE_TAILS = {
    0: ('X1318', 'pnode6038', 'pnode8801', 'pnode6706', 'pnode6036'),
    1: ('X63', 'pnode6040', 'pnode8768', 'pnode6863', 'pnode6039'),
    2: ('X1614', 'pnode6042', 'pnode8771', 'pnode7133', 'pnode6041'),
    4: ('X105', 'pnode6046', 'pnode8780', 'pnode7501', 'pnode6045'),
    5: ('X658', 'pnode6049', 'pnode8783', 'pnode7653', 'pnode6047'),
}
MODEL = 'sky130_fd_pr__nfet_01v8'
ATTEMPT_FILES = ('attempt.json', 'ngspice.log', 'simulation.json', 'waveform.dat', 'currents.dat')


def current_vectors(source: Path) -> dict[str, str]:
    cards = {line.split()[0]: line.split()[:6]
             for line in (source / 'binding.spice').read_text().splitlines()
             if line.startswith('X')}
    vectors = {}
    for bit, terminals in NATIVE_TAILS.items():
        assert cards[terminals[0]] == [*terminals, MODEL], f'changed tail card, bit {bit}'
        vectors[str(bit)] = f'@m.xdut.{terminals[0].lower()}.m{MODEL}[id]'
    return vectors


def expected_deck(source: Path, vectors: dict[str, str]) -> str:
    deck = (source / 'bench.spice').read_text()
    assert all(vector not in deck for vector in vectors.values())
    suffix = ' ' + ' '.join(vectors.values())
    lines = deck.splitlines(keepends=True)
    for prefix in ('.save ', 'wrdata currents.dat '):
        matches = [index for index, line in enumerate(lines) if line.startswith(prefix)]
        assert len(matches) == 1, f'expected exactly one {prefix} line'
        index = matches[0]
        lines[index] = lines[index].rstrip('\n') + suffix + '\n'
    return ''.join(lines)


def source_info(corner: str) -> tuple[Path, dict, dict[str, str], dict]:
    source = INPUT / corner
    preflight = validate_nominal(source, corner)
    receipt_path = source / 'simulation.json'
    receipt = json.loads(receipt_path.read_text())
    assert receipt['status'] == 'COMPLETED' and receipt['returncode'] == 0
    assert receipt['simulation_ns'] == 370
    assert receipt['preflight_sha256'] == sha(source / 'preflight.json')
    assert receipt['preflight_outputs_verified']
    vectors = current_vectors(source)
    diagnostic = {
        'status': 'DIAGNOSTIC_ONLY',
        'source_preflight_sha256': sha(source / 'preflight.json'),
        'source_receipt_sha256': sha(receipt_path),
        'source_bench_sha256': preflight['outputs']['bench.spice'],
        'native_tail_current_vectors': vectors,
        'tool_sha256': sha(Path(__file__)),
        'electrical_qualification': 'NOT_CHARACTERIZED',
        'signoff_achieved': False,
    }
    return source, preflight, vectors, diagnostic


def validate(folder: Path, corner: str) -> dict:
    source, original, vectors, diagnostic = source_info(corner)
    preflight = validate_nominal(folder, corner)
    assert preflight['sense_current_diagnostic'] == diagnostic
    assert (folder / 'bench.spice').read_text() == expected_deck(source, vectors)
    expected = {**original, 'outputs': {**original['outputs'],
                                       'bench.spice': sha(folder / 'bench.spice')},
                'sense_current_diagnostic': diagnostic}
    assert preflight == expected, 'unexpected preflight change'
    return preflight


def prepare(folder: Path, corner: str) -> None:
    source, original, vectors, diagnostic = source_info(corner)
    deck = expected_deck(source, vectors)
    folder.mkdir(parents=True, exist_ok=False)
    for name in original['outputs']:
        if name != 'bench.spice':
            shutil.copyfile(source / name, folder / name)
    (folder / 'bench.spice').write_text(deck)
    original['outputs']['bench.spice'] = sha(folder / 'bench.spice')
    original['sense_current_diagnostic'] = diagnostic
    (folder / 'preflight.json').write_text(json.dumps(original, indent=2) + '\n')
    validate(folder, corner)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'check', 'run'))
    parser.add_argument('corner', choices=('TT', 'SS', 'FF', 'all'))
    parser.add_argument('--timeout', type=int, default=14400)
    args = parser.parse_args()
    for corner in ('TT', 'SS', 'FF') if args.corner == 'all' else (args.corner,):
        folder = OUTPUT / corner
        if args.action == 'prepare':
            prepare(folder, corner)
        preflight = validate(folder, corner)
        models = check_models(folder)
        print(json.dumps({'corner': corner, 'status': 'DIAGNOSTIC_ONLY',
                          'preflight_sha256': sha(folder / 'preflight.json'),
                          'bench_sha256': preflight['outputs']['bench.spice'],
                          'models_verified': models['sha256_matches'],
                          'native_tail_current_vectors': preflight['sense_current_diagnostic']['native_tail_current_vectors']},
                         sort_keys=True), flush=True)
        if args.action == 'run':
            assert not any((folder / name).exists() for name in ATTEMPT_FILES), 'preserve prior attempt'
            receipt = execute(folder, corner, args.timeout, validator=validate)
            if receipt['status'] != 'COMPLETED':
                raise SystemExit(f'Diagnostic replay incomplete: {corner}')


if __name__ == '__main__':
    main()

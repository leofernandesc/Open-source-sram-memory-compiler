"""Offline structural, pilot-analysis and digital regressions. No EDA analog."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from generate import BASE, BASE_SHA, DEPTHS, KEEPER, KEEPER_SHA, ROOT, blocks, compose, emit, read_pinned, save, validate
from pilot import IMAGE, analyze, load, prepare, vectors, verify


def check_structure():
    reference = read_pinned(BASE, BASE_SHA)
    keeper = read_pinned(KEEPER, KEEPER_SHA)
    compositions = {d: compose(reference, keeper, d) for d in DEPTHS}
    assert compositions[4] == reference
    structural = {d: validate(netlist, d, reference) for d, netlist in compositions.items()}
    base = compositions[8]
    for good, bad in [
        ('Xbit_r7_b7 VDD BL7 BLB7 VSS WL7', 'Xbit_r7_b7 VDD BL7 BLB7 VSS WL3'),
        ('Xaddr2 n75 ADDR2', 'Xaddr2 n75 ADDR1'),
        ('Xqual7 DEC_EXT7 n94', 'Xqual7 DEC_EXT6 n94'),
        ('Xsense7 BL7 BLB7', 'Xsense7 BLB7 BL7'),
    ]:
        assert good in base
        try:
            validate(base.replace(good, bad, 1), 8, reference)
        except (AssertionError, ValueError):
            continue
        raise AssertionError(f'Mutação não detectada: {bad}')
    return structural


def check_decks(output):
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        structure, pilot = temp / 'structure', temp / 'pilots'
        emit(structure, 8, BASE)
        prepare(structure, pilot)
        for folder in (structure, pilot):
            verify(output / folder.name, load(folder / 'manifest.json')['files'])
        text = (pilot / 'loaded.spice').read_text()
        strip = lambda s: '\n'.join(line for line in s.splitlines() if not line.startswith('C_PILOT_'))
        assert blocks(strip(text)) == blocks((structure / 'macro.spice').read_text())
        # Exercise offline rejection with a complete, all-low fixture; missing public CLK
        # must never be allowed to turn a broken or corrupted transient into PASS.
        mapping = load(pilot / 'probes.json')
        (temp / 'waveform.dat').write_text('time ' + ' '.join(vectors(mapping)) + '\n' +
            '\n'.join(t + ' 0' * len(vectors(mapping)) for t in ('0', '1.70e-7')) + '\n')
        try:
            analyze(pilot, temp, 'SS')
        except ValueError as error:
            assert 'CLK' in str(error)
        else:
            raise AssertionError('Onda sem CLK não foi rejeitada.')


def digital(output):
    # Reuse the historical full regression, then reuse its TB against the emitted models.
    # No changes to the original RTL, the published 4×8 wrapper or the regression TB.
    proof = output / 'digital'
    if proof.exists():
        raise FileExistsError(proof)
    proof.mkdir()
    for depth in DEPTHS:
        case = proof / f'{depth}x8'
        emit(case, depth, BASE)
        tb = (ROOT / 'tb/tb_sram_4x8.sv').read_text()
        (case / 'tb.sv').write_text(tb.replace('sram_4x8_wrapper dut', f'sram_{depth}x8_wrapper dut'))
    relative = proof.relative_to(ROOT)
    git_common = Path(subprocess.check_output(
        ['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=ROOT, text=True).strip())
    # A linked worktree's .git points to an absolute admin path; make only
    # that metadata visible, read-only, for the historical revision receipt.
    admin_mount = [] if git_common.is_relative_to(ROOT) else [
        '--mount', f'type=bind,src={git_common},dst={git_common},readonly']
    reports = ROOT / 'reports/digital'
    reports.mkdir(parents=True, exist_ok=True)
    command = r"""
set -eu
export PATH=/opt/iverilog/iverilog-12.0/bin:$PATH
for d in /opt/iverilog/*/bin; do export PATH="$d:$PATH"; done
python3 -B tools/run_digital_regression.py --output "$2"
for depth in 4 8 16 32; do
    case_dir="$1/${depth}x8"
    iverilog -g2012 -DTEST_WRAPPER -Ptb_sram_4x8.DEPTH=$depth -s tb_sram_4x8 \
        -o /tmp/sram8_tb.vvp rtl/sram_model.v "$case_dir/model.v" tb/sram_ref_model.sv "$case_dir/tb.sv"
    vvp /tmp/sram8_tb.vvp > "$case_dir/digital.log"
    cat "$case_dir/digital.log"
done
"""
    with tempfile.TemporaryDirectory(prefix='sram8-p0-', dir=reports) as work:
        historical = Path(work)
        subprocess.run(['docker', 'run', '--pull=never', '--rm', '--network', 'none',
                        '--user', f'{ROOT.stat().st_uid}:{ROOT.stat().st_gid}', '--memory', '1g',
                        '--mount', f'type=bind,src={ROOT},dst=/work', *admin_mount, '-w', '/work',
                        '--entrypoint', 'bash', IMAGE, '-c', command, 'digital-regression',
                        str(relative), str(historical.relative_to(ROOT))], check=True)
        for name in ('results.json', 'summary.md'):
            shutil.copyfile(historical / name, proof / name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    output = parser.parse_args().output.resolve()
    structural = check_structure()
    check_decks(output)
    save(output / 'verification.json', {'structural': structural, '4x8_sha256': BASE_SHA,
         'mutations_rejected': 4, 'pilot_inputs_reproduced': True, 'invalid_wave_rejected': True})
    digital(output)

"""Bind new fixtures to the immutable macro v6 and verify the historical FF evidence."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import sys

RUN = Path(__file__).resolve().parent
TRIPLE = RUN.parent / 'strongarm_triple_20261122'
MACRO = TRIPLE / 'physical/macro_v6'
PEX = TRIPLE / 'physical/pex_verified'
FF = TRIPLE / 'physical_qualification/FF'
BITS = (3, 6, 7)
sys.path.insert(0, str(TRIPLE))
from analyze_triple import conclude


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load(file):
    return json.loads(file.read_text())


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def check_artifacts(directory, hashes):
    for name, expected in hashes.items():
        assert sha(directory / name) == expected, directory / name


def verify():
    package = load(TRIPLE / 'manifest.json')['files']
    paths = [MACRO / 'sram_4x8.gds', MACRO / 'sram_4x8.lef', MACRO / 'lef_delta.json',
             MACRO / 'gds_check/results.json', PEX / 'manifest.json', PEX / 'extracted_rc.spice',
             PEX / 'dc_lvs.log', FF / 'simulation.json', FF / 'preflight.json', FF / 'currents.dat']
    for path in paths:
        assert sha(path) == package[str(path.relative_to(RUN.parents[2]))]['sha256'], path
    geom = load(MACRO / 'gds_check/results.json')
    lef = load(MACRO / 'lef_delta.json')
    pex = load(PEX / 'manifest.json')
    prior = load(FF / 'preflight.json')
    gds = sha(MACRO / 'sram_4x8.gds')
    pex_sha = sha(PEX / 'extracted_rc.spice')
    assert gds == geom['artifacts']['sram_4x8.gds'] == lef['gds_sha256'] == pex['gds_sha256'] == prior['gds_sha256']
    assert pex_sha == pex['artifacts']['extracted_rc.spice'] == prior['physical_pex_sha256']
    assert sha(MACRO / 'sram_4x8.lef') == lef['lef_sha256']
    assert geom['status'] == 'PASS_GEOMETRY_LVS' and geom['drc'] == 0 and geom['lvs'] == 'UNIQUE_MATCH'
    assert pex['status'] == 'PASS_RC_STRUCTURE' and pex['extraction_stats']['mos'] == 1785
    assert pex['capacitance_audit']['different'] == 0 and not pex['power_connectivity']['rails_short_through_resistors']
    check_artifacts(MACRO / 'gds_check', geom['artifacts'])
    check_artifacts(PEX, pex['artifacts'])
    check_artifacts(FF, prior['outputs'])
    binding = (FF / 'binding.spice').read_text()
    pins = re.search(r'^\.subckt sram_4x8_wrapper (.+)$', binding, re.M)[1].split()
    expected = ['ADDR0', 'ADDR1', 'CLK', 'CSb', *(f'DATA{x}' for x in range(8)), 'OEb', 'VDD', 'VSS', 'WEb']
    assert pins == expected
    probe = load(FF / 'map.json')
    assert sorted(int(b) for b, v in probe['probes']['columns'].items() if 'tail' in v['currents']) == list(BITS)
    # This connectivity-only audit reruns the frozen v6 graph traversal, not an EDA extraction.
    sys.path.insert(0, str(TRIPLE / 'physical'))
    from prepare_physical_ff import PhysicalMap, circuit
    pm = PhysicalMap((PEX / 'extracted_rc.spice').read_text(), (PEX / 'phase3_rc_flat.ext').read_text())
    ps, aliases = circuit(pm)
    assert len(pm.mos) == 1785 and binding == pm.binding
    assert json.loads(json.dumps(ps)) == probe['probes'] and aliases == probe['analysis_aliases']
    witness = conclude(FF)
    assert witness['verdict'] == 'TRIPLE_STRONGARM_FF_PASS'
    save(RUN / 'identity.json', dict(gate='PASS', gds_sha256=gds, lef_sha256=lef['lef_sha256'],
         pex_sha256=pex_sha, binding_sha256=sha(FF / 'binding.spice'), strongarm_bits=BITS, mos=len(pm.mos),
         pins=pins, drc=geom['drc'], lvs=geom['lvs'], archived_ff_replay=witness['verdict'],
         evidence={str(p.relative_to(RUN.parents[2])):sha(p) for p in paths}))
    d = RUN / 'c250/FF'
    d.mkdir(parents=True, exist_ok=True)
    save(d / 'analysis.json', witness)


def c250(corner):
    assert load(RUN / 'identity.json')['gate'] == 'PASS'
    target = RUN / 'c250' / corner.upper()
    target.mkdir(parents=True)
    frozen = load(FF / 'preflight.json')
    check_artifacts(FF, frozen['outputs'])
    old = (FF / 'bench.spice').read_text()
    line = '.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" '
    assert old.count(line+'ff\n') == 1
    new = old.replace(line+'ff\n', line+corner.lower()+'\n')
    assert new.replace(line+corner.lower()+'\n', line+'ff\n') == old
    (target / 'bench.spice').write_text(new)
    for name in ['binding.spice', 'fabric.spice', 'model_hashes.json', 'map.json']:
        shutil.copyfile(FF / name, target / name)
    saved = frozen | dict(corner=corner.lower(), archived_bench_sha256=frozen['outputs']['bench.spice'],
                          outputs={name:sha(target / name) for name in frozen['outputs']})
    save(target / 'preflight.json', saved)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('task', choices=('identity', 'TT', 'SS'))
    args = p.parse_args()
    if args.task == 'identity':
        verify()
    else:
        c250(args.task)

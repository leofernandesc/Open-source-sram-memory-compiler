"""Prepare a short FF c8 convergence experiment from the sealed integrated deck."""
from pathlib import Path
import re
import shutil
import sys
import tempfile

from compact_prepare import Circuit, DIGEST, OUT, PEX, ROOT, cards, load, save, sha
from prepare_integrated import BRANCH, IMAGE, git

SOURCE = OUT/'integrated/FF'
REFERENCE = SOURCE.parent/'reference'
TARGET = OUT.with_name('strongarm_compact_ff_c8_20261203_v2')
STOP = 205.6
BITS = (3, 5, 6)
CASES = {'original_grid': None, 'grid_8fs': (8, 250, 0),
         'grid_4fs': (4, 125, 0), 'grid_4fs_shift': (4, 125, 2)}
FILES = ('binding.spice', 'fabric.spice', 'fixture.json', 'probes.json',
         'internals.json', 'model_hashes.json')
# Times in integer femtoseconds. Extra breakpoints are isolated from the DUT.
FINE = (168_527_400, 168_528_200)
WIDE = (168_520_000, 168_620_000)
TOOLS = Path(__file__).resolve().parent


def probes(binding):
    circuit = Circuit(cards(binding))
    ports = next(line.split()[2:] for line in binding.splitlines()
                 if line.startswith('.subckt sram_4x8_wrapper '))
    top_nodes = ['ADDR0', 'ADDR1', 'CLK', 'CSb', *(f'DUT_DATA{i}' for i in range(8)),
                 'OEb', 'VDD', 'VSS', 'WEb']
    assert len(ports) == len(top_nodes)
    top_by_port = dict(zip((p.lower() for p in ports), (n.lower() for n in top_nodes)))

    def voltage(node):
        label = node.lower()
        if label == '0':
            return '0'
        return f'v({top_by_port[label]})' if label in top_by_port else f'v(xdut.{label})'

    result, vectors = {}, set()
    for bit in BITS:
        pad = f'DATA{bit}'
        group = circuit.group(pad)
        devices, caps = {}, {}
        for name, card in circuit.channels(group).items():
            terminal, = (k for k, i in [('d', 0), ('s', 2)] if card[i] in group)
            mos = f'@m.xdut.{name}.m{card[4]}'
            keys = ['id', 'ibd', 'ibs', 'igidl', 'igisl', 'igd', 'igs', 'igcd', 'igcs', 'vgs', 'vds',
                    'q'+terminal]
            devices[name] = dict(pins=card[:4], model=card[4], output_terminal=terminal,
                                 vectors={key: f'{mos}[{key}]' for key in keys})
            vectors.update(devices[name]['vectors'].values())
        assert len(devices) == 16 and sum('pfet' in d['model'] for d in devices.values()) == 8
        for name, card in circuit.body.items():
            if not name.startswith('c') or len(group.intersection(card[:2])) != 1:
                continue
            a, b = card[:2]
            a, b = (a, b) if a in group else (b, a)
            if float(card[2].rstrip('f')) == 0:
                continue
            assert card[2].endswith('f'), card
            cap_vectors = [voltage(n) for n in (a,b)]
            caps[name] = dict(ff=float(card[2][:-1]), vectors=cap_vectors)
            vectors.update(v for v in cap_vectors if v != '0')
        result[str(bit)] = dict(devices=devices, crossing_caps=caps)
    return dict(bits=result, vectors=sorted(vectors))


def timer(grid):
    if grid is None:
        return []
    fs, wide_fs, shift = grid
    f0, f1 = FINE
    w0, w1 = WIDE
    times = sorted(set(range(w0+shift, w1, wide_fs)) - set(range(f0-8, f1+9))
                   | set(range(f0+shift, f1+1, fs)))
    pairs = [f'{t}f {i%2}' for i,t in enumerate(times, 1)]
    return ['V_FF_C8_GRID ff_c8_grid 0 PWL(0 0',
            *['+ '+' '.join(pairs[i:i+12]) for i in range(0,len(pairs),12)], '+ )']


def bench(original, vectors, grid):
    changes = []
    for line in original.splitlines():
        if line == '.control':
            changes.extend(timer(grid))
        if line.startswith('.save '):
            extra = [v for v in vectors if v.lower() not in line.lower().split()]
            changes.extend('.save '+' '.join(extra[i:i+70]) for i in range(0,len(extra),70))
        elif line == 'set wr_vecnames':
            changes.append(line)
            line = 'set numdgt=15'
        elif line == 'tran 10p 370n 0 25p':
            line = f'tran 10p {STOP}n 0 25p'
        elif line.startswith('wrdata currents.dat '):
            # Independent tables avoid long control lines. The monitor checks the first table.
            tables = [('currents.dat' if i==0 else f'mos_part_{i//70:02}.dat', vectors[i:i+70])
                      for i in range(0,len(vectors),70)]
            changes.extend(f'wrdata {name} '+' '.join(batch) for name,batch in tables)
            continue
        changes.append(line)
    assert sum(s.startswith('tran ') for s in changes)==1
    assert [s for s in changes if re.match(r'^(?!V_FF_C8_GRID)[VSXC]',s)] == [
        s for s in original.splitlines() if re.match(r'^[VSXC]',s)]
    return '\n'.join(changes)+'\n'


def original_inputs():
    assert git('branch','--show-current') == BRANCH
    receipt = load(SOURCE/'receipt.json')
    assert receipt['physical_pex_sha256'] == sha(PEX/'extracted_rc.spice') == DIGEST
    for name in (*FILES, 'bench.spice', 'revised_ownership.json', 'simulation.json'):
        assert sha(SOURCE/name)==receipt['files'][name], name
    assert receipt['result']['gate']=='INCONCLUSIVE'
    return receipt


def prepare():
    assert not TARGET.exists(), TARGET
    receipt = original_inputs()
    source_text = (SOURCE/'bench.spice').read_text()
    assert 'XDUT ADDR0 ADDR1 CLK CSb DUT_DATA0 DUT_DATA1 DUT_DATA2 DUT_DATA3 DUT_DATA4 DUT_DATA5 DUT_DATA6 DUT_DATA7 OEb VDD VSS WEb sram_4x8_wrapper' in source_text.splitlines()
    instrumentation = probes((SOURCE/'binding.spice').read_text())
    fixture = load(SOURCE/'fixture.json')['cycles']
    assert fixture[8]['operation']=='write' and fixture[9]['operation']=='read'
    assert fixture[8]['expected']==fixture[9]['expected']==0x55
    assert fixture[9]['fall_ns']+5.55 < STOP < fixture[10]['control_start_ns']
    work = Path(tempfile.mkdtemp(prefix='.ff_c8_prepare_',dir=TARGET.parent))
    try:
        save(work/'instrumentation.json', instrumentation)
        historical = load(OUT/'manifest.json')
        assert len(load(SOURCE/'model_hashes.json'))==319
        save(work/'original_c8.json',next(r for r in load(SOURCE/'revised_ownership.json') if r['cycle']==8))
        for name, grid in CASES.items():
            run = work/name
            run.mkdir()
            for item in FILES:
                shutil.copyfile(SOURCE/item,run/item)
            (run/'bench.spice').write_text(bench(source_text,instrumentation['vectors'],grid))
            save(run/'preflight.json',dict(gate='READY',active_strongarm=8,stop_ns=STOP,
                                          physical_pex_sha256=DIGEST, profile=name,
                                          outputs={p.name:sha(p) for p in run.iterdir()}))
        scripts = [TOOLS/f'ff_c8_{name}.py' for name in ('prepare','run','analyze')]
        scripts += [ROOT/'tools/strongarm_uniform'/n for n in ('run_once.py','build_variant.py')]
        scripts += [ROOT/'tools/strongarm_integrated'/n for n in
                    ('campaign.py','prepare_integrated.py','integrated_analyzer.py')]
        save(work/'manifest.json',dict(physical_pex_sha256=DIGEST, image=IMAGE, branch=BRANCH,
             profiles=list(CASES), original_receipt_sha256=sha(SOURCE/'receipt.json'),
             original_waveform_sha256=receipt['files']['waveform.dat'],
             references={k:h for k,h in historical['files'].items() if k.startswith('integrated/reference/')},
             runtime={str(p.relative_to(ROOT)):sha(p) for p in scripts},
             files={str(p.relative_to(work)):sha(p) for p in work.rglob('*') if p.is_file()}))
        work.rename(TARGET)
    finally:
        if work.exists():
            shutil.rmtree(work)
    print(TARGET.relative_to(ROOT))


if __name__ == '__main__':
    assert len(sys.argv)==1
    prepare()

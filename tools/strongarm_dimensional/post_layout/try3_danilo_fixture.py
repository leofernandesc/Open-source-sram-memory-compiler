"""Single TT diagnostic of the official try3 binding in the Danilo fixture."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import subprocess
import threading
import time

from campaign import PEX, GDS_SHA, identity, observation_map, node
from danilo_control import OUT as CONTROL, EXPECTED, LIMIT, git_file
from startup_trace import BUILD, HERE, ROOT, pilot, resource_check, save, sha, stage, telemetry
from archive import pack, verify

OUT = BUILD / 'sram8x8_try3_danilo_fixture'
CONTAINER = 'sram8-try3-danilo-fixture'
ZIP = Path.home() / 'Downloads' / 'sram8x8_try3_bancada_danilo.zip'


def probes(physical):
    mapped = observation_map(physical)
    public = ['v(HOST_EN)', 'v(WEAK_EN)', *(f'v(DATA{i})' for i in range(8)),
              'v(CLK)', 'v(CSb)', 'v(OEb)', 'v(WEb)', 'v(VDD)', 'i(VDD_SRC)']
    main = [*public, *(f'v({p})' for p in mapped['wl']),
            *(f'v({c["te_b"]})' for c in mapped['columns'])]
    internal = {
        k: v for k, v in mapped.items() if isinstance(v, str) and v.startswith('xdut.')
    }
    internal.update({f'dec{i}': v for i, v in enumerate(mapped['dec'])})
    internal.update({f'addr_q{i}': node(p) for i, p in enumerate(physical['registered_address'])})
    for bit, c in enumerate(mapped['columns']):
        internal.update({f'{key}{bit}': v for key, v in c.items() if v.startswith('xdut.')})
        for key, p in physical['cells'][7][bit].items():
            internal[f'r7_{key}{bit}'] = node(p)
    return main, list(dict.fromkeys(f'v({v})' for v in internal.values())), internal


def adapt(source, binding, main, internal):
    card = binding.splitlines()[0].split()
    instance = re.search(r'(?m)^XDUT .+$', source).group().split()
    assert card[:2] == ['.subckt', 'sram_8x8_wrapper']
    assert len(card[2:]) == len(set(card[2:])) == 17 and set(card[2:]) == set(instance[1:-1])
    allowed = {n.lower() for line in binding.splitlines() if line.startswith(('X', 'R', 'C'))
               for n in line.split()[1:(5 if line.startswith('X') else 3)]}
    assert all(v[7:-1] in allowed for v in main + internal if v.startswith('v(xdut.'))
    saved = list(dict.fromkeys(main + internal))
    deck, changes = [], []
    for line in source.splitlines(keepends=True):
        new = line
        if line.startswith('XDUT '):
            new = 'XDUT ' + ' '.join(card[2:] + [card[1]]) + '\n'
        elif line.startswith('.save '):
            new = '.save ' + ' '.join(saved) + '\n'
        elif line.startswith('wrdata '):
            _, output, _ = line.split(maxsplit=2)
            new = f'wrdata {output} ' + ' '.join(internal if output.startswith('internal') else main) + '\n'
        if new != line:
            changes.append(line.split()[:2])
        deck.append(new)
    assert len(changes) == 12
    return ''.join(deck), changes


def prepare():
    approved = identity()
    previous = pilot.load(CONTROL / 'receipt.json')
    historical = json.loads(git_file('receipt.json'))
    if historical != pilot.load(CONTROL / 'reference/receipt.json'):
        raise ValueError('Recibo local da referência diverge do Git.')
    pilot.verify(CONTROL, {name: previous['files'][name] for name in (
        'bench.spice', 'entry.sh', 'ngspice', 'sky130_models.json', 'waveform.dat',
        'reference/plan.json', 'launch.json', 'result.json')})
    if (previous['status'] != 'CONTROL_COMPLETED'
            or previous['files']['waveform.dat'] != historical['waveform_sha256']
            or sha(CONTROL / 'ngspice') != EXPECTED):
        raise ValueError('Controle anterior divergente.')
    source = (CONTROL / 'bench.spice').read_text()
    binding = (PEX / 'binding.spice').read_text()
    main, internal, labels = probes(approved['probes'])
    deck, changes = adapt(source, binding, main, internal)
    OUT.mkdir()
    for name in ('ngspice', 'entry.sh', 'sky130_models.json'):
        shutil.copy2(CONTROL / name, OUT / name)
    shutil.copyfile(PEX / 'binding.spice', OUT / 'core.spice')
    (OUT / 'bench.spice').write_text(deck)
    (OUT / 'bench_control.spice').write_text(source)
    plan = pilot.load(CONTROL / 'reference/plan.json')
    save(OUT / 'observations.json', dict(main=main, internal=internal, labels=labels,
                                         cycles=plan['cycles'], changed_cards=changes))
    paths = [Path(__file__), HERE/'campaign.py', HERE/'danilo_control.py',
             HERE/'startup_diagnostic.py', HERE/'startup_trace.py', HERE/'alternate_ngspice.py',
             Path(pilot.__file__), HERE.parent/'generate.py', HERE.parent/'decoder.py',
             HERE.parent/'review_read_q.py', ROOT/'tools/phase3_transfer/archive.py']
    save(OUT / 'manifest.json', dict(files={f.name: sha(f) for f in OUT.iterdir()},
         scripts={str(f.relative_to(ROOT)): sha(f) for f in paths},
         runner_sha256=sha(Path(pilot.__file__)), image=pilot.IMAGE,
         resource_defaults=pilot.DEFAULT_RESOURCES, actual_resources=pilot.load(CONTROL/'launch.json')['profile'],
         simulator_sha256=EXPECTED, binding_sha256=approved['binding_sha256'],
         gds_sha256=GDS_SHA, pex_sha256=approved['pex_sha256'],
         control_receipt_sha256=sha(CONTROL/'receipt.json'), timeout_s=LIMIT))


def preflight():
    m = pilot.load(OUT/'manifest.json')
    pilot.verify(ROOT, m['scripts'])
    if (m['binding_sha256'] != identity()['binding_sha256'] or sha(OUT/'core.spice') != m['binding_sha256']
            or sha(OUT/'ngspice') != EXPECTED):
        raise ValueError('Binding ou executável divergente.')
    pilot.preflight(OUT)
    subprocess.run(['docker', 'run', '--rm', '--pull=never', *pilot.docker_args(OUT),
                    '--entrypoint', '/lib64/ld-linux-x86-64.so.2', pilot.IMAGE,
                    '--list', '/pilot/ngspice'], check=True, stdout=subprocess.DEVNULL)
    resource_check(OUT, m['actual_resources'], int(not (OUT/'launch.json').exists()))
    return m['actual_resources']


def evidence():
    import numpy as np

    cfg = pilot.load(OUT/'observations.json')
    waves = {}
    windows = {}
    for path in sorted(OUT.glob('*.dat')):
        full = path.name.startswith('internal')
        expected = ['time', *cfg['internal' if full else 'main']]
        with path.open() as f:
            header = f.readline().lower().split()
            data = np.loadtxt(f, ndmin=2)
        if header != [x.lower() for x in expected] or not len(data) or data.shape[1] != len(header):
            raise ValueError(f'Formato inesperado em {path.name}.')
        if not np.isfinite(data).all() or np.any(np.diff(data[:, 0]) <= 0):
            raise ValueError(f'Amostras inválidas em {path.name}.')
        t = data[:, 0]*1e9
        waves[path.name] = dict(last_ns=float(t[-1]), samples=len(t), columns=len(header))
        if path.name not in ('waveform.dat', 'internal.dat'):
            continue
        labels = ({k: f'v({v})' for k, v in cfg['labels'].items()} if full
                  else {f'DATA{i}': f'v(DATA{i})' for i in range(8)})
        for cycle in cfg['cycles']:
            lo, hi = cycle['sample_start_ns'], cycle['sample_end_ns']
            if t[0] > lo or t[-1] < hi:
                continue
            observed = windows.setdefault(str(lo), dict(cycle=cycle, signals={}))
            inside = (t > lo) & (t < hi)
            for name, vector in labels.items():
                col = data[:, header.index(vector.lower())]
                values = np.r_[col[inside], np.interp([lo, hi], t, col)]
                low, high = float(values.min()), float(values.max())
                observed['signals'][name] = dict(min_v=low, max_v=high,
                                                 logic=1 if low >= 1.44 else 0 if high <= .36 else None)
    read = windows.get('62', {}).get('signals', {})
    storage = windows.get('42', {}).get('signals', {})
    summary = {}
    for name, signals, prefix in (('readback', read, 'DATA'), ('storage_q', storage, 'r7_q'),
                                  ('storage_qb', storage, 'r7_qb')):
        bits = [signals.get(f'{prefix}{i}', {}).get('logic') for i in range(8)]
        observed = None if None in bits else sum(bit << i for i, bit in enumerate(bits))
        summary[name] = dict(bits_lsb_first=bits, observed=observed,
                             expected=0x5B if name == 'storage_qb' else 0xA4)
    return dict(outputs=waves, windows=windows, summary=summary)


def execute(limits):
    if (OUT/'receipt.json').exists():
        pilot.verify(OUT, pilot.load(OUT/'receipt.json')['files'])
        return
    if (OUT/'launch.json').exists():
        raise RuntimeError('Tentativa já iniciada. Artefatos preservados.')
    save(OUT/'launch.json', dict(container=CONTAINER, timeout_s=LIMIT, profile=limits,
                                manifest_sha256=sha(OUT/'manifest.json')))
    cmd = ['timeout', '--foreground', '-k', '10s', str(LIMIT), 'docker', 'run', '--pull=never',
           '--rm', '--tty', '--name', CONTAINER, '--cpus', '1', '--env', 'OMP_NUM_THREADS=1',
           '--memory', f'{limits["memory_mib"]}m',
           '--memory-swap', f'{limits["memory_mib"]+limits["swap_mib"]}m',
           '--ulimit', f'fsize={limits["output_mib"]*pilot.MIB}', '--log-driver', 'local',
           '--log-opt', 'max-size=5m', '--log-opt', 'max-file=2', *pilot.docker_args(OUT),
           '--entrypoint', '/bin/sh', pilot.IMAGE, 'entry.sh']
    start = time.monotonic()
    done = threading.Event()
    worker = threading.Thread(target=telemetry, args=(OUT, CONTAINER, done, start))
    code = guard = error = None
    with (OUT/'ngspice.log').open('x') as log:
        worker.start()
        try:
            code, guard = pilot.monitor(cmd, log, OUT, OUT, CONTAINER, limits)
        except (OSError, RuntimeError) as exc:
            error = str(exc)
        finally:
            done.set()
            worker.join()
            active = subprocess.check_output(['docker', 'ps', '-q', '--filter', f'name=^{CONTAINER}$'])
            if active.strip():
                subprocess.run(['docker', 'stop', '-t', '3', CONTAINER], timeout=20, check=True)
    wall = time.monotonic() - start
    report = stage(OUT/'ngspice.log')
    first = {}
    for line in (OUT/'telemetry.jsonl').read_text().splitlines():
        row = json.loads(line)
        for key, reached in row.get('markers', {}).items():
            if reached:
                first.setdefault(key, row['elapsed_s'])
    try:
        diagnostics = evidence()
    except ValueError as exc:
        diagnostics = {'waveform_error': str(exc)}
    wave = diagnostics.get('outputs', {}).get('waveform.dat', {})
    complete = (code == 0 and wave.get('last_ns', 0) >= 89.999
                and report.get('markers', {}).get('export_returned')
                and not report.get('convergence_messages', {}).get('error'))
    status = ('TRANSIENT_COMPLETED' if complete else 'TIMEOUT'
              if code == 124 or (code == 137 and wall >= LIMIT) else 'INCOMPLETE')
    result = dict(report, status=status, wall_s=wall, returncode=code, resource_stop=guard,
                  monitor_error=error, first_seen_wall_s=first, **diagnostics)
    save(OUT/'result.json', result)
    save(OUT/'receipt.json', dict(status=status, files={f.name: sha(f) for f in OUT.iterdir()
         if f.is_file() and f.name not in ('campaign.log', '.run.lock')}))
    print(status, flush=True)


def package(preparation=False):
    archive = ZIP.with_name(ZIP.stem + '_preparo.zip') if preparation else ZIP
    if archive.exists():
        verify(archive)
        return
    m = pilot.load(OUT/'manifest.json')
    files = [OUT, HERE/'README_try3_danilo_fixture.md', PEX/'physical_probes.json', PEX/'manifest.json',
             CONTROL/'receipt.json', CONTROL/'result.json', CONTROL/'reference/receipt.json']
    pack(ROOT, archive, [str(f.relative_to(ROOT)) for f in files] + list(m['scripts']))
    print(archive, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'check', 'run', 'status', 'prep-zip'))
    action = parser.parse_args().action
    if action == 'prepare':
        prepare()
    elif action == 'check':
        preflight()
    elif action == 'status':
        result = OUT/'result.json'
        if result.exists():
            r = pilot.load(result)
            print(json.dumps({k: r[k] for k in ('status', 'wall_s', 'markers', 'summary') if k in r}, indent=2))
        else:
            t = OUT/'telemetry.jsonl'
            lines = t.read_text().splitlines() if t.exists() else []
            print(lines[-1] if lines else 'Aguardando início.')
    elif action == 'prep-zip':
        package(True)
    else:
        with (BUILD/'.eco_simulator.lock').open('a') as shared, (OUT/'.run.lock').open('a') as local:
            for lock in (shared, local):
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            limits = preflight()
            import numpy  # required for analysis
            try:
                execute(limits)
            finally:
                if (OUT/'launch.json').exists():
                    package()


if __name__ == '__main__':
    main()

"""Prepare, validate and run the 8×8 schematic pilot in a pinned EDA image."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from generate import HERE, ROOT, blocks, save, sha

IMAGE = 'isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8'
NGSPICE = '/opt/ngspice/ngspice-44.2/bin/ngspice'
LIB = '/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice'
MODELS = HERE / 'inputs/sky130_models.json'
CORNERS = ('TT', 'SS', 'FF')
STOP_NS = 170
MIB = 2**20
DEFAULT_RESOURCES = {
    'memory_mib': 3072,
    'swap_mib': 512,
    'host_margin_mib': 768,
    'swap_margin_mib': 512,
    'disk_margin_mib': 1024,
    'output_mib': 384,
}
RESOURCE_BOUNDS = {
    'memory_mib': (1024, 3072), 'swap_mib': (0, 512),
    'host_margin_mib': (768, 8192), 'swap_margin_mib': (512, 4096),
    'disk_margin_mib': (1024, 16384), 'output_mib': (384, 1024),
}
POLL_SECONDS = 5
LOADS_FF = {'BL': 80, 'BLB': 80, 'WL': 15, 'PCLK': 20, 'READ_SELECT': 15, 'SCLK': 180, 'DATA': 10}
CASES = [('idle', 0, 0), ('idle', 0, 0), ('write', 0, 0xA5), ('write', 7, 0xFF),
         ('read', 7, 0xFF), ('write', 7, 0), ('read', 7, 0), ('read', 0, 0xA5)]


def load(path):
    return json.loads(path.read_text())


def verify(path, files):
    for name, digest in files.items():
        if sha(path / name) != digest:
            raise ValueError(f'SHA-256 divergente: {path / name}')


def schedule():
    return [{'operation': op, 'row': row, 'word': word, 'clock_ns': 10 + 20 * cycle}
            for cycle, (op, row, word) in enumerate(CASES)]


def pwl(signal, events, initial=0):
    last = initial
    points = [(0, initial)]
    for ns, new in events:
        if new != last:
            points.extend([(ns, last), (ns + .05, new)])
            last = new
    return f"V_{signal} {signal} 0 PWL(" + ' '.join(f'{ns:g}n {v:g}' for ns, v in points) + ')'


def vectors(mapping):
    result = [v for v in mapping.values() if isinstance(v, str)] + mapping['wl'] + mapping['dec']
    result += [node for col in mapping['columns'] for node in col.values()]
    for row in (0, 7):
        result += [node for bit in mapping['storage'][row] for node in bit.values()]
    return [f'v({n.lower()})' for n in dict.fromkeys(result)]


def loaded_macro(base):
    definitions = blocks(base)
    fabric = definitions['leaf_fabric']
    top = definitions['sram_8x8_wrapper']
    # Wire capacitance proxies supplement the unchanged MOS terminal capacitances.
    def add(block, terms):
        lines = block.splitlines()
        caps = [f'C_PILOT_{name} {node} VSS {LOADS_FF[group]}f'
                for name, node, group in terms]
        return '\n'.join([*lines[:-1], *caps, lines[-1]])

    terms = [(f'{kind}{i}', f'{kind}{i}', kind) for kind in ('WL', 'BL', 'BLB') for i in range(8)]
    top_terms = [(kind, node, kind) for kind, node in
                 [('PCLK', 'n94'), ('READ_SELECT', 'n17'), ('SCLK', 'n100')]]
    return base.replace(fabric, add(fabric, terms), 1).replace(top, add(top, top_terms), 1)


def deck(corner, contract, mapping):
    lines = ['* 8x8 StrongARM schematic load pilot', f'.lib "{LIB}" {corner.lower()}',
             '.include "loaded.spice"', '.temp 27',
             '.options klu method=gear reltol=1e-4 vabstol=1e-8 iabstol=1e-12',
             'V_VSS VSS 0 0', 'V_VDD VDD 0 PWL(0n 0 1n 1.8)',
             '.model HOST_SWITCH sw ron=1 roff=1e12 vt=.9 vh=.1']
    events = schedule()
    lines.append(pwl('CLK', [(e['clock_ns'] + offset, v) for e in events for offset, v in [(0, 1.8), (10, 0)]]))
    modes = {'idle': (1, 1, 1), 'write': (0, 1, 0), 'read': (0, 0, 1)}
    for i, control in enumerate(('CSb', 'OEb', 'WEb')):
        lines.append(pwl(control, [(e['clock_ns'] - 5, 1.8 * modes[e['operation']][i]) for e in events], 1.8))
    for bit in range(3):
        lines.append(pwl(f'ADDR{bit}', [(e['clock_ns'] - 5, 1.8 * ((e['row'] >> bit) & 1)) for e in events]))
    writes = [e for e in events if e['operation'] == 'write']
    lines.append(pwl('HOST_EN', [(e['clock_ns'] + offset, v) for e in writes for offset, v in [(-4, 1.8), (11, 0)]]))
    for bit in range(8):
        lines.append(pwl(f'HOST{bit}', [(e['clock_ns'] - 4.5, 1.8 * ((e['word'] >> bit) & 1)) for e in writes]))
        lines.extend([f'S_HOST{bit} HOST{bit} DATA{bit} HOST_EN 0 HOST_SWITCH',
                      f'C_DATA{bit} DATA{bit} VSS {LOADS_FF["DATA"]}f'])
    lines.append('XDUT ' + ' '.join(contract['spice_order']) + ' ' + contract['module'])
    probes = vectors(mapping)
    for i in range(0, len(probes), 12):
        lines.append('.save ' + ' '.join(probes[i:i + 12]))
    lines.extend(['.control', 'set num_threads=1', 'set noaskquit', 'set wr_singlescale',
                  'set wr_vecnames', 'set numdgt=15', f'tran 10p {STOP_NS}n 0 25p',
                  'wrdata waveform.dat ' + ' '.join(probes),
                  'echo PILOT_TRANSIENT_RETURNED', 'quit', '.endc', '.end'])
    return '\n'.join(lines) + '\n'


def check_probes(text, mapping):
    nodes_by_cell = {}
    definitions = blocks(text)
    for name, block in definitions.items():
        node_set = set(block.splitlines()[0].lower().split()[2:])
        children = {}
        for line in block.splitlines():
            if line.startswith(('X', 'C')):
                tokens = line.lower().split()
                param = next((i for i, tok in enumerate(tokens) if '=' in tok), len(tokens))
                node_set.update(tokens[1:param - 1])
                children[tokens[0]] = tokens[param - 1]
        nodes_by_cell[name.lower()] = (node_set, children)
    lower_definitions = {name.lower(): block for name, block in definitions.items()}
    for vector in vectors(mapping):
        parts = vector[2:-1].split('.')
        cell = 'sram_8x8_wrapper'
        if parts[0] == 'xdut':
            parts.pop(0)
            for instance in parts[:-1]:
                cell = nodes_by_cell[cell][1][instance]
            formals = lower_definitions[cell].splitlines()[0].lower().split()[2:]
            if len(parts) > 1 and parts[-1] in formals:
                raise ValueError(f'Sonda em pino hierárquico: use o nó ligado no pai: {vector}')
        if parts[-1] not in nodes_by_cell[cell][0]:
            raise ValueError(f'Sonda sem nó: {vector}')


def prepare(structure, output):
    manifest = load(structure / 'manifest.json')
    verify(structure, manifest['files'])
    if manifest['inventory']['depth'] != 8:
        raise ValueError('Piloto disponível para 8×8')
    source = (structure / 'macro.spice').read_text()
    contract, mapping = (load(structure / p) for p in ('pins.json', 'probes.json'))
    loaded = loaded_macro(source)
    check_probes(loaded, mapping)
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(MODELS, output / 'sky130_models.json')
    shutil.copyfile(structure / 'probes.json', output / 'probes.json')
    save(output / 'schedule.json', schedule())
    (output / 'loaded.spice').write_text(loaded)
    for corner in CORNERS:
        (output / f'{corner}.spice').write_text(deck(corner, contract, mapping))
    save(output / 'manifest.json', {'state': 'PREPARED', 'stop_ns': STOP_NS, 'loads_ff': LOADS_FF,
         'image': IMAGE, 'ngspice': NGSPICE, 'macro_sha256': sha(structure / 'macro.spice'),
         'runner_sha256': sha(Path(__file__)), 'resource_defaults': DEFAULT_RESOURCES,
         'files': {p.name: sha(p) for p in output.iterdir()}})


def docker_args(path, directory="/pilot"):
    return ['--network', 'none', '--user', f'{os.getuid()}:{os.getgid()}',
            '--mount', f'type=bind,src={path},dst=/pilot', '-w', directory]


def preflight(path):
    m = load(path / 'manifest.json')
    verify(path, m['files'])
    if m['runner_sha256'] != sha(Path(__file__)) or m['image'] != IMAGE or m['resource_defaults'] != DEFAULT_RESOURCES:
        raise ValueError('Identidade da bancada/runner divergente.')
    code = f"""import hashlib, json, pathlib
m = json.loads(pathlib.Path('sky130_models.json').read_text())
assert len(m) == 319
assert str(pathlib.Path({LIB!r}).resolve()) in m
assert pathlib.Path({NGSPICE!r}).is_file()
assert all(hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() == h for p, h in m.items())
print('READY: 319 modelos SHA-256 verificados; nenhum transiente executado.')
"""
    subprocess.run(['docker', 'run', '--pull=never', '--rm', *docker_args(path),
                    '--entrypoint', 'python3', IMAGE, '-B', '-c', code], check=True)


def analyze(path, working, corner):
    import numpy as np

    def crossing(signal, lo, hi, direction=1):
        y = direction * (wave[f'v({signal.lower()})'] - .9)
        samples = np.flatnonzero((y[:-1] < 0) & (y[1:] >= 0))
        edges = t[samples] + (t[samples + 1] - t[samples]) * (-y[samples]) / (y[samples + 1] - y[samples])
        return [float(x) for x in edges if lo <= x <= hi]

    def value(signal, instant):
        return float(np.interp(instant, t, wave[f'v({signal.lower()})']))

    def level(voltage, bit):
        return voltage >= 1.44 if bit else voltage <= .36

    def stable(signal, bit, lo, hi):
        y = wave[f'v({signal.lower()})'][(lo < t) & (t < hi)]
        edges = [value(signal, lo), value(signal, hi)]
        if y.size:
            edges.extend([float(y.min()), float(y.max())])
        return level(min(edges) if bit else max(edges), bit)

    m = load(path / 'probes.json')
    waveform = working / 'waveform.dat'
    with waveform.open() as handle:
        header = handle.readline().lower().split()
        raw = np.loadtxt(handle, ndmin=2)
    if header != ['time', *vectors(m)] or raw.shape[1] != len(header):
        raise ValueError('Ondas incompatíveis com as sondas.')
    wave = dict(zip(header, raw.T, strict=True))
    t = wave['time'] * 1e9
    if len(t) < 2 or t[-1] < STOP_NS - .005 or not np.isfinite(raw).all() or np.any(np.diff(t) <= 0):
        raise ValueError('Onda incompleta, inválida ou sem escala monotônica.')
    trials = []
    for case in load(path / 'schedule.json'):
        op, row, word, start = (case[key] for key in ('operation', 'row', 'word', 'clock_ns'))
        rising = crossing(m['clock'], start, start + .1)
        falling = crossing(m['clock'], start + 10, start + 10.1, -1)
        if len(rising) != 1 or len(falling) != 1:
            raise ValueError(f'Bordas públicas CLK inválidas em {start} ns.')
        rise, fall = rising[0], falling[0]
        active = op in ('read', 'write')
        pclk = crossing(m['pclk'], rise, fall)
        wl = crossing(m['wl'][row], rise, fall)
        sclk = crossing(m['sclk'], rise, fall)
        we = crossing(m['we'], rise, fall)
        capture = crossing(m['read_capture_clk'], rise, rise + 2)
        selected = value(m['read_select'], capture[0]) if capture else None
        read_setup = crossing(m['read_select'], rise - 5, capture[0]) if capture else []
        other_edges = {str(i): crossing(n, rise, fall) for i, n in enumerate(m['wl'])
                       if not active or i != row}
        unexpected = {i: edges for i, edges in other_edges.items() if edges}
        quiet = all(stable(n, 0, rise + 1, fall - .5) for i, n in enumerate(m['wl'])
                    if not active or i != row)
        checks = {'read_capture_clk': bool(capture),
                  'read_select_at_capture': selected is not None and level(selected, op == 'read'),
                  'read_q': level(value(m['read_q'], rise + 1), op == 'read'),
                  'write_q': level(value(m['write_q'], rise + 1), op == 'write'),
                  'pclk': bool(pclk) == active, 'wl': bool(wl) == active,
                  'wl_one_hot': not unexpected and quiet, 'sense': bool(sclk) == (op == 'read'),
                  'write_enable': bool(we) == (op == 'write')}
        if active:
            checks['decode_one_hot'] = bool(wl) and all(
                level(value(net, (wl[0] + fall) / 2), i == row) for i, net in enumerate(m['dec']))
        if op == 'read':
            checks['read_sequence'] = bool(pclk and wl and sclk and pclk[0] <= wl[0] < sclk[0] < fall)
        bits = []
        if active:
            for bit, col in enumerate(m['columns']):
                expected = (word >> bit) & 1
                cell = m['storage'][row][bit]
                q = value(cell['q'], fall - .5)
                qb = value(cell['qb'], fall - .5)
                result = {'bit': bit, 'expected': expected, 'q_v': q, 'qb_v': qb,
                          'cell_ok': level(q, expected) and level(qb, not expected)}
                if op == 'read':
                    sample = value(col['data'], fall + 2)
                    sense_t = sclk[0] if sclk else None
                    diff = (value(col['bl'], sense_t) - value(col['blb'], sense_t)) if sclk else None
                    result.update(data_v=sample, bl_minus_blb_at_sclk50_v=diff,
                                  dout_before_fall_v=value(col['dout'], fall - .1),
                                  data_ok=level(sample, expected),
                                  differential_ok=diff is not None and (2 * expected - 1) * diff >= .005)
                else:
                    dclock = crossing(col['write_clk'], rise, rise + 2)
                    d_edges = crossing(col['write_d'], rise - 5, dclock[0],
                                       1 if expected else -1) if dclock else []
                    din = value(col['din'], we[0]) if we else None
                    result.update(din_at_we50_v=din, d_clock50_ns=dclock[0] if dclock else None,
                                  d50_to_clk50_ps=1000 * (dclock[0] - d_edges[-1]) if d_edges else None,
                                  d_at_capture_v=value(col['write_d'], dclock[0]) if dclock else None,
                                  d_setup_window_ok=bool(dclock) and stable(
                                      col['write_d'], expected, dclock[0] - 1, dclock[0]),
                                  din_ok=din is not None and level(din, expected))
                bits.append(result)
        passed = all(checks.values()) and all(v for bit in bits for k, v in bit.items() if k.endswith('_ok'))
        trials.append(dict(case, status='PASS' if passed else 'FAIL', checks=checks, lanes=bits,
            public_clk50_ns=rise, capture_clk50_ns=capture, read_select_at_capture_v=selected,
            read_select_margin_ps=1000 * (capture[0] - read_setup[-1]) if read_setup else None,
            pclk50_ns=pclk, wl50_ns=wl, sclk50_ns=sclk, we50_ns=we, other_wl=unexpected))
    return {'corner': corner, 'scope': 'schematic lumped-load pilot',
            'status': 'PASS_PILOT' if all(r['status'] == 'PASS' for r in trials) else 'FAIL_PILOT',
            'samples': len(t), 'last_ns': float(t[-1]), 'cases': trials}


def policy(path):
    overrides = load(path) if path else {}
    if not isinstance(overrides, dict) or overrides.keys() - RESOURCE_BOUNDS.keys():
        raise ValueError('Política JSON com campos desconhecidos.')
    result = DEFAULT_RESOURCES | overrides
    for key, (minimum, maximum) in RESOURCE_BOUNDS.items():
        if type(result[key]) is not int or not minimum <= result[key] <= maximum:
            raise ValueError(f'{key}: use inteiro entre {minimum} e {maximum} MiB.')
    return result


def available(path):
    meminfo = Path('/proc/meminfo').read_text()
    as_mib = lambda name: int(re.search(rf'^{name}:\s+(\d+)', meminfo, re.M)[1]) // 1024
    return {'ram_mib': as_mib('MemAvailable'), 'swap_mib': as_mib('SwapFree'),
            'disk_mib': shutil.disk_usage(path).free // MIB}


def resource_check(path, limits, pending):
    observed = available(path)
    required = {'ram_mib': limits['memory_mib'] - limits['swap_mib'] + limits['host_margin_mib'],
                'swap_mib': limits['swap_mib'] + limits['swap_margin_mib'] if limits['swap_mib'] else 0,
                'disk_mib': limits['disk_margin_mib'] + pending * limits['output_mib']}
    blockers = []
    for key, label in [('ram_mib', 'RAM'), ('swap_mib', 'Swap'), ('disk_mib', 'Disco')]:
        ok = observed[key] >= required[key]
        print(f'{label}: {observed[key]} MiB disponíveis / {required[key]} MiB exigidos '
              f'{"OK" if ok else "BLOQUEADO"}', flush=True)
        if not ok:
            blockers.append(label)
    if blockers:
        raise RuntimeError('Recursos insuficientes: ' + ', '.join(blockers))
    capabilities = subprocess.check_output(
        ['docker', 'info', '--format', '{{.MemoryLimit}} {{.SwapLimit}}'], text=True).strip()
    if capabilities != 'true true':
        raise RuntimeError('O Docker precisa aplicar os limites de memória e swap.')


def pending_runs(path, start=0):
    return sum(not (path / c).exists() for c in CORNERS[start:])


def monitor(command, log, path, working, container, limits):
    started = time.monotonic()
    pressure = 0
    with subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT) as process:
        try:
            while True:
                try:
                    return process.wait(timeout=POLL_SECONDS), None
                except subprocess.TimeoutExpired:
                    pass
                free = available(path)
                data_mib = sum(p.stat().st_size for p in working.iterdir() if p.is_file()) // MIB
                try:
                    stats = subprocess.run(['docker', 'stats', '--no-stream', '--format', '{{.MemUsage}}',
                                            container], capture_output=True, text=True, timeout=4)
                    usage = stats.stdout.strip() or 'n/d'
                except subprocess.TimeoutExpired:
                    usage = 'n/d'
                elapsed = time.monotonic() - started
                print(f'{working.name}: {elapsed:.0f}s | contêiner {usage} | '
                      f'RAM {free["ram_mib"]} MiB | swap {free["swap_mib"]} MiB | '
                      f'disco {free["disk_mib"]} MiB | saída {data_mib} MiB', flush=True)
                low_ram = free['ram_mib'] < limits['host_margin_mib'] // 2
                low_swap = free['swap_mib'] < limits['swap_margin_mib']
                pressure = pressure + 1 if low_ram and (low_swap or not limits['swap_mib']) else 0
                reason = None
                if free['disk_mib'] <= limits['disk_margin_mib'] or data_mib >= limits['output_mib']:
                    reason = 'DISK_GUARD'
                elif free['ram_mib'] < 256 or pressure >= 2:
                    reason = 'HOST_MEMORY_GUARD'
                elif elapsed >= 3600:
                    reason = 'TIMEOUT'
                if reason:
                    return 124 if reason == 'TIMEOUT' else 125, reason
        finally:
            if process.poll() is None:
                try:
                    subprocess.run(['docker', 'stop', '-t', '5', container], timeout=20, check=True,
                                   stdout=subprocess.DEVNULL)
                    process.wait(timeout=10)
                except (subprocess.SubprocessError, OSError):
                    process.kill()
                    process.wait()
                    raise RuntimeError(f'Não foi possível confirmar parada do contêiner {container}.')


def run(path, limits):
    import numpy  # validate host analyzer before starting any transients

    with (path / '.run.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        preflight(path)
        run_cases(path, limits)


def run_cases(path, limits):
    for index, corner in enumerate(CORNERS):
        working = path / corner
        signed = working / 'receipt.json'
        sim = working / 'simulation.json'
        waveform = working / 'waveform.dat'
        log_path = working / 'ngspice.log'
        results = working / 'result.json'
        deck_path = path / f'{corner}.spice'
        if signed.exists():
            receipt = load(signed)
            verify(working, receipt['files'])
            if receipt['deck_sha256'] != sha(deck_path):
                raise ValueError(f'{corner}: recibo com outra bancada.')
        else:
            if working.exists() and not sim.exists():
                raise RuntimeError(f'{corner}: tentativa interrompida em {working}. Inspecione o log e o container; não houve retry.')
            if not working.exists():
                resource_check(path, limits, pending_runs(path, index))
                working.mkdir()
                container = f'sram8-pilot-{corner.lower()}-' + hashlib.sha256(os.fsencode(path)).hexdigest()[:12]
                save(working / 'launch.json', {'container': container, 'image': IMAGE, 'deck_sha256': sha(deck_path),
                                                'resources_mib': limits})
                print(f'{corner}: RUNNING | {log_path} | docker stats {container}', flush=True)
                started = time.monotonic()
                command = ['docker', 'run', '--pull=never', '--name', container, '--rm',
                           '--memory', f'{limits["memory_mib"]}m',
                           '--memory-swap', f'{limits["memory_mib"] + limits["swap_mib"]}m',
                           '--ulimit', f'fsize={limits["output_mib"] * MIB}',
                           '--log-driver', 'local', '--log-opt', 'max-size=5m', '--log-opt', 'max-file=2',
                           '--cpus', '1',
                           '--env', 'OMP_NUM_THREADS=1', *docker_args(path, f'/pilot/{corner}'),
                           '--entrypoint', NGSPICE, IMAGE, '-b', f'../{corner}.spice']
                # Explicit local include so batch resolution depends only on cwd.
                shutil.copyfile(path / 'loaded.spice', working / 'loaded.spice')
                with log_path.open('x') as log:
                    code, reason = monitor(command, log, path, working, container, limits)
                save(sim, {'returncode': code, 'wall_s': time.monotonic() - started, 'resource_stop': reason,
                           'deck_sha256': sha(deck_path), 'files': {p.name: sha(p)
                           for p in (waveform, log_path, working / 'loaded.spice') if p.exists()}})
            prior = load(sim)
            verify(working, prior['files'])
            log = log_path.read_text(errors='replace')
            if prior['deck_sha256'] != sha(deck_path) or prior['files'].get('loaded.spice') != sha(path / 'loaded.spice'):
                raise ValueError(f'{corner}: tentativa com entrada diferente.')
            if (prior['returncode'] or not waveform.is_file() or 'PILOT_TRANSIENT_RETURNED' not in log
                    or re.search(r'(?im)^\s*(error[: ]|fatal\b)|timestep too small|simulation.*abort', log)):
                report = {'status': 'FAILED_SIMULATION', 'resource_stop': prior.get('resource_stop')}
            else:
                try:
                    report = analyze(path, working, corner)
                except (OSError, ValueError) as exc:
                    report = {'status': 'INVALID_WAVEFORM', 'error': str(exc)}
            save(results, report)
            receipt = {'corner': corner, 'status': report['status'], 'deck_sha256': sha(deck_path),
                       'files': {p.name: sha(p) for p in (sim, results, working / 'launch.json')} | prior['files']}
            save(signed, receipt)
        print(f'{corner}: {receipt["status"]}', flush=True)
        if receipt['status'] != 'PASS_PILOT':
            raise SystemExit(f'{corner}: progressão interrompida; ver {signed}.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    prep = sub.add_parser('prepare')
    prep.add_argument('structure', type=Path)
    prep.add_argument('pilot', type=Path)
    for action in ('check', 'run'):
        cmd = sub.add_parser(action)
        cmd.add_argument('pilot', type=Path)
        cmd.add_argument('--resources', type=Path, help='JSON com sobrescritas da política em MiB')
    args = parser.parse_args()
    path = args.pilot.resolve()
    if args.action == 'prepare':
        prepare(args.structure.resolve(), path)
    elif args.action == 'check':
        preflight(path)
        resource_check(path, policy(args.resources), pending_runs(path))
    else:
        run(path, policy(args.resources))


if __name__ == '__main__':
    main()

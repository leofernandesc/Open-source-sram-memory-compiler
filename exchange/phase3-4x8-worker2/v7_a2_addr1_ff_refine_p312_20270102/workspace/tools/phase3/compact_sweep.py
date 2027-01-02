"""Prepare joint slew/load benches and review them offline on candidate_480_v7."""
import argparse
from bisect import bisect_left, bisect_right
import csv
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/strongarm_nominal'))
from nominal_prepare import CORNERS, DIGEST, IMAGE, MODEL, render, schedule, sha
from phase3.contract import FIELDS
from phase3_transfer.archive import pack

INPUTS = ('bench.spice', 'binding.spice', 'fabric.spice', 'model_hashes.json',
          'probes.json', 'internals.json', 'schedule.json', 'voltage_nodes.json')
NOMINAL_SHA = '59db329aa26207754e2a2fed1174e1375f276ff8045ac50bcff24f04f15931d6'
SLEWS = (25, 50, 100)
LOADS = (5, 10, 20)
_spec = spec_from_file_location('compact_nominal_observer', ROOT / 'tools/strongarm_nominal/analyze.py')
nominal = module_from_spec(_spec)
_spec.loader.exec_module(nominal)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def save(path, data):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    temp.replace(path)


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def grid():
    return [(c, s, f) for c in CORNERS for s in SLEWS for f in LOADS
            if (s, f) != (50, 10)]


def identify(corner, slew, load_ff):
    return f'{corner}-{slew}ps-{load_ff}ff'


def plan_for(slew, load_ff):
    plan = schedule()
    plan['conditions'] = dict(plan['conditions'], slew_ps=slew, load_ff=load_ff)
    plan['clock_slew_ps'] = slew
    plan['energy_window'] = '[rise−5.5 ns, next rise−5.5 ns]; same initial memory and clock'
    for cycle in plan['cycles']:
        rise = cycle['rise_ns']
        cycle.update(start_ns=rise-5.5, end_ns=rise+14.5)
        if cycle['kind'] == 'write':
            cycle.update(control_start_ns=rise-5, host_enable_ns=rise-3.5,
                         host_payload_ns=rise-4.9)
    plan['stop_ns'] = plan['cycles'][-1]['end_ns']
    return plan


def stage(z, name, target, checksums):
    member = PurePosixPath(name)
    require(not member.is_absolute() and '..' not in member.parts and '\\' not in name, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        with z.open(name) as src, target.open('xb') as dst:
            shutil.copyfileobj(src, dst)
    require(sha(target) == checksums[name], f'Archived member checksum: {name}')


def archive_source(archive, root):
    expected = archive.with_suffix('.zip.sha256').read_text().split()[0]
    require(sha(archive) == expected == NOMINAL_SHA, 'Nominal ZIP SHA-256')
    with ZipFile(archive) as z:
        checksums = dict((name, h) for h, name in (
            line.split('  ', 1) for line in z.read('SHA256SUMS').decode().splitlines()))
        require(len(set(z.namelist())) == len(z.namelist()), 'Duplicate ZIP members')
        prefix = 'source/integrated/reference/'
        names = [name for name in checksums if name.startswith(prefix)]
        require(bool(names), 'Frozen observer sources missing')
        for corner in CORNERS:
            names.extend(f'{corner}/{name}' for name in
                         (*INPUTS, 'receipt.json', 'simulation.json', 'observations.json', 'waveform.dat'))
        for name in names:
            stage(z, name, root / name.removeprefix('source/'), checksums)
        for corner in CORNERS:
            path = root / corner
            receipt = load(path / 'receipt.json')
            require(receipt['physical_pex_sha256'] == DIGEST, 'PEX identity')
            for name in (*INPUTS, 'simulation.json', 'observations.json', 'waveform.dat'):
                require(sha(path / name) == receipt['files'][name], f'{corner}/{name}')
    return root / 'integrated/reference'


def internal_nodes(run):
    return load(run / 'internals.json')['probes']['columns']


def vectors(run):
    selected = set(load(run / 'voltage_nodes.json'))
    for col in internal_nodes(run).values():
        for key in ('sclk', 'mux_sa'):
            match = re.fullmatch(r'v\(xdut\.(.+)\)', col['voltages'][key])
            require(match is not None, key)
            selected.add(match[1])
    return sorted(selected)


def validate_deck(text, plan, load_ff, selected):
    from phase3_rc_characterization import PUBLIC
    from run_phase3_integrated_ss import EXTRA

    lines = text.splitlines()
    exported, = [line.split()[2:] for line in lines if line.startswith('wrdata waveform.dat ')]
    saved = [v for line in lines if line.startswith('.save ') for v in line.split()[1:]]
    expected = [*PUBLIC, *EXTRA, *(f'v(xdut.{name})' for name in selected)]
    require(expected == exported == saved and len(set(v.lower() for v in expected)) == len(expected),
            'Export/save vector order or duplicate')
    require(f'tran 10p {plan["stop_ns"]}n 0 25p' in lines, 'Horizon')
    require('wrdata currents.dat v(vdd) i(vdd_src)' in lines, 'Supply export')
    for bit in range(8):
        require(lines.count(f'C_PHASE3_LOAD{bit} DATA{bit} 0 {load_ff}f') == 1, 'DATA load')
    reads = [item for item in plan['cycles'] if item['kind'] == 'read']
    require(len(reads) == 8 and {(row['row'], row['expected']) for row in reads}
            == {(a, v) for a in range(4) for v in (0, 255)}, 'Read coverage')


def prepare(out, archive, pex):
    require(sha(pex) == DIGEST, 'Frozen reference PEX SHA-256')
    require(out.resolve().is_relative_to(ROOT / 'build/phase3'), 'Use build/phase3')
    require(not (out / 'manifest.json').exists(), 'Batch already sealed')
    out.mkdir(parents=True, exist_ok=True)
    source = out / 'source'
    reference = archive_source(archive, source)
    from integrated_analyzer import observers
    observers(reference)
    entries = {}
    for corner, slew, load_ff in grid():
        case_id = identify(corner, slew, load_ff)
        case = out / case_id / corner
        case.mkdir(parents=True, exist_ok=True)
        archived = source / corner
        selected = vectors(archived)
        plan = plan_for(slew, load_ff)
        for name in INPUTS:
            if name not in ('bench.spice', 'schedule.json', 'voltage_nodes.json'):
                shutil.copyfile(archived / name, case / name)
        source_deck = (archived / 'bench.spice').read_text()
        require(f'.lib "{MODEL}" {corner.lower()}' in source_deck.splitlines(), 'Model section')
        for b in range(8):
            card = f'C_PHASE3_LOAD{b} DATA{b} 0 10f'
            require(source_deck.splitlines().count(card) == 1, card)
            source_deck = source_deck.replace(card, f'C_PHASE3_LOAD{b} DATA{b} 0 {load_ff}f')
        text = render(source_deck, selected, plan)
        validate_deck(text, plan, load_ff, selected)
        (case / 'bench.spice').write_text(text, encoding='ascii')
        save(case / 'schedule.json', plan)
        save(case / 'voltage_nodes.json', selected)
        save(case / 'config.json', dict(**plan['conditions'], timeout_s=9000, memory_mb=3072))
        save(case / 'preflight.json', dict(gate='READY', active_strongarm=8,
             stop_ns=plan['stop_ns'], physical_pex_sha256=DIGEST,
             outputs={name: sha(case / name) for name in (*INPUTS, 'config.json')}))
        entries[case_id] = dict(corner=corner, slew_ps=slew, load_ff=load_ff,
                                preflight_sha256=sha(case / 'preflight.json'))
    runtime = ('tools/phase3/compact_sweep.py', 'tools/phase3/compact_sweep.ps1',
               'tools/phase3_transfer/archive.py',
               'tools/strongarm_nominal/analyze.py', 'tools/strongarm_nominal/nominal_prepare.py',
               'tools/strongarm_nominal/monitor.py', 'tools/strongarm_uniform/run_once.py',
               'tools/strongarm_uniform/build_variant.py',
               'tools/strongarm_integrated/integrated_analyzer.py',
               'tools/strongarm_integrated/prepare_integrated.py')
    save(out / 'manifest.json', dict(physical_pex_sha256=DIGEST, image=IMAGE,
         nominal_zip_sha256=NOMINAL_SHA, reused_nominal=dict(slew_ps=50, load_ff=10),
         cases=entries, runtime={name: sha(ROOT / name) for name in runtime},
         observers={p.relative_to(reference).as_posix(): sha(p)
                    for p in reference.rglob('*.py')}))


def checked_case(out, case_id):
    manifest = load(out / 'manifest.json')
    entry = manifest['cases'][case_id]
    run = out / case_id / entry['corner']
    require(manifest['physical_pex_sha256'] == DIGEST and manifest['image'] == IMAGE, 'Identity')
    for name, expected in manifest['runtime'].items():
        require(sha(ROOT / name) == expected, name)
    reference = out / 'source/integrated/reference'
    for name, expected in manifest['observers'].items():
        require(sha(reference / name) == expected, name)
    require(sha(run / 'preflight.json') == entry['preflight_sha256'], 'Case plan drift')
    for name, expected in load(run / 'preflight.json')['outputs'].items():
        require(sha(run / name) == expected, name)
    return run, reference


def model_check(run):
    hashes = load(run / 'model_hashes.json')
    require(len(hashes) == 319, 'Expected 319 pinned model paths')
    require(str(Path(MODEL).resolve()) in hashes, 'PDK alias mismatch')
    for name, expected in hashes.items():
        require(sha(Path(name)) == expected, name)


def internal_metrics(run, reference, trace=None):
    from integrated_analyzer import observers
    observers(reference)
    from phase3_rc_characterization import crossing, valid_suffix_start
    from phase3_rc_read_path import WORDLINES

    if trace is None:
        trace, _, _ = nominal.observations(run)
    rows, cols = trace.rows, trace.cols
    source = load(run / 'observations.json')
    internals = internal_nodes(run)
    result = nominal.Results(run)
    for c in load(run / 'schedule.json')['cycles']:
        if c['kind'] != 'read':
            continue
        good, detail = nominal.read_metrics(trace, c, nominal.Results(run))
        retained = source.get('retention', {}).get(str(c['write_cycle']), [])
        good = good and len(retained) == 8 and all(r['verdict'] == 'PASS' for r in retained)
        rise, fall = detail['clk_rise50_s'], detail['clk_fall50_s']
        for b in range(8):
            expected = (c['expected'] >> b) & 1
            capture = detail['bits'][b]['local_capture_s']
            nodes = internals[str(b)]['voltages']
            raw = cols.get(nodes['mux_sa'][7:-1], cols.get(f'_{43-b}_.A1'))
            sense = cols.get(nodes['sclk'][7:-1], cols.get(f'SCLK_SENSE_{b}'))
            points = dict.fromkeys(('tREAD_INTERNAL', 'tWL_TO_SCLK', 'tOUT_SETUP', 'tOUT_HOLD'))
            bounds = {}
            if good and rise is not None and fall is not None and capture is not None and rise < capture:
                if raw is not None:
                    valid = valid_suffix_start(rows, raw, rise, capture, expected)
                    if valid is not None:
                        if valid > rise + 1e-15:
                            points['tREAD_INTERNAL'] = valid - rise
                        else:
                            bounds['tOUT_SETUP'] = 'lower'
                        points['tOUT_SETUP'] = capture - valid
                        lower_bound, end = hold_window(rows, raw, capture, detail['observation_end_s'], expected)
                        points['tOUT_HOLD'] = end
                        if lower_bound:
                            bounds['tOUT_HOLD'] = 'lower'
                if sense is not None:
                    wl = crossing(rows, cols[WORDLINES[c['row']]], rise, fall, .9, 'rise')
                    clk = crossing(rows, sense, rise, fall, .9, 'rise')
                    if len(wl) == len(clk) == 1 and wl[0] < clk[0]:
                        points['tWL_TO_SCLK'] = clk[0] - wl[0]
            for metric, value in points.items():
                result.point(c, 'read', metric, 's', value, bit=b,
                             transition='rise' if metric == 'tWL_TO_SCLK' else 'na',
                             definition=DEFINITIONS[metric],
                             reason='Missing waveform witness, verified source write, or resolved edge')
                result.items[-1].update(logic_state=expected, bound=bounds.get(metric))
    return result.items


DEFINITIONS = dict(tREAD_INTERNAL='CLK rise50 to DOUT_RAW at mux input, valid through local capture',
    tWL_TO_SCLK='Selected WL rise50 to local SCLK rise50',
    tOUT_SETUP='DOUT_RAW sustained setup margin before local FF capture',
    tOUT_HOLD='DOUT_RAW sustained hold margin after local FF capture')


def hold_window(rows, col, start, stop, high):
    if not rows[0][0] <= start < stop <= rows[-1][0]:
        return False, None
    first = bisect_right(rows, start, key=lambda row: row[0])
    last = bisect_left(rows, stop, key=lambda row: row[0])
    if last - first < 3:
        return False, None

    def interpolate(left, right, t):
        return left[col] + (right[col]-left[col])*(t-left[0])/(right[0]-left[0])

    threshold = 1.44 if high else .36
    direction = 1 if high else -1
    last_t, last_v = start, interpolate(rows[first-1], rows[first], start)
    if direction * (last_v - threshold) < 0:
        return False, None
    native = [(row[0], row[col]) for row in rows[first:last]]
    for now, value in [*native, (stop, interpolate(rows[last-1], rows[last], stop))]:
        if direction * (value - threshold) < 0:
            edge = last_t + (now-last_t)*(threshold-last_v)/(value-last_v)
            return False, edge-start
        last_t, last_v = now, value
    return True, stop-start


def analyze(out, case_id):
    run, reference = checked_case(out, case_id)
    bundle = run.parent / 'audit.zip'
    if bundle.exists():
        from phase3_transfer.archive import verify
        require(sha(bundle) == bundle.with_suffix('.zip.sha256').read_text().split()[0], 'ZIP sidecar')
        verify(bundle, ROOT)
        return
    simulation = load(run / 'simulation.json')
    if simulation['status'] == 'COMPLETED':
        from integrated_analyzer import observers
        observers(reference)
        for name, key in (('waveform.dat', 'waveform_sha256'), ('currents.dat', 'currents_sha256')):
            require(sha(run / name) == simulation[key], name)
        results = nominal.Results(run)
        observed = nominal.observations(run)
        evidence = nominal.audit(run, results, reference, observed=observed)
        save(run / 'observations.json', evidence)
        internal = internal_metrics(run, reference, trace=observed[0])
        status = 'OBSERVED' if results.gates and all(x['pass_'] for x in results.gates) else 'PARTIAL'
        save(run / 'analysis.json', dict(conditions=load(run / 'config.json'), functional_checks=results.gates,
             measurements=[*results.items, *internal], status=status, liberty_eligible=False))
    else:
        save(run / 'analysis.json', dict(status='INCOMPLETE', measurements=[], liberty_eligible=False))
    report = load(run / 'analysis.json')
    for filename, extension in (('metrics.csv', False), ('metrics_extensions.csv', True)):
        with (run / filename).open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, FIELDS, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(row for row in report['measurements']
                             if (row['metric'] == nominal.SLEW_METRIC) == extension)
    names = [p for p in run.iterdir() if p.is_file() and p.suffix not in ('.tmp', '.lock')]
    save(run / 'receipt.json', dict(files={p.name: sha(p) for p in names if p.name != 'receipt.json'},
         candidate=DIGEST, status=report['status']))
    include = [p.relative_to(ROOT).as_posix() for p in (*names, run / 'receipt.json')
               if p.name not in ('waveform.dat', 'currents.dat')]
    include.append((out / 'manifest.json').relative_to(ROOT).as_posix())
    include.extend(load(out / 'manifest.json').get('runtime', ()))
    pack(ROOT, bundle, include)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'check', 'analyze', 'replay'))
    parser.add_argument('out', type=lambda path: Path(path).resolve())
    parser.add_argument('--archive', type=lambda path: Path(path).resolve())
    parser.add_argument('--pex', type=lambda path: Path(path).resolve())
    parser.add_argument('--case')
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.out, args.archive, args.pex)
    elif args.action == 'replay':
        reference = args.out / 'source/integrated/reference'
        for corner in CORNERS:
            run = args.out / 'source' / corner
            receipt = load(run / 'receipt.json')
            require(receipt['physical_pex_sha256'] == DIGEST, 'PEX identity')
            for name in (*INPUTS, 'observations.json', 'simulation.json', 'waveform.dat'):
                require(sha(run / name) == receipt['files'][name], f'{corner}/{name}')
            save(args.out / f'internal-{corner}.json',
                 dict(measurements=internal_metrics(run, reference), mode='offline_replay'))
    elif args.action == 'check':
        case, _ = checked_case(args.out, args.case)
        model_check(case)
        print('319 pinned SKY130A models and sealed case inputs verified')
    else:
        analyze(args.out, args.case)


if __name__ == '__main__':
    main()

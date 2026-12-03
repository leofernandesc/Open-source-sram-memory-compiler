#!/usr/bin/env python3
"""Emit a hash-bound, explicitly provisional Liberty pilot for measured 4x8 reads.

Only observed CLK-fall to DATA-50 transitions are emitted. This is a nominal
single-point pilot and is not a characterized or signoff library.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EXPORT = ROOT / 'build/phase3/p5_metrics_export_20261130_clk50'
DEFAULT_CANDIDATE = ROOT / 'build/phase6_candidate_package_20261129/4x8/manifest.json'
CORNERS = ('TT', 'SS', 'FF')
PEX = 'a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f'
BINDING = '3b6f7205476b79d02754ba081a7d2eb2ef9d372670daf26067d3d0cb5745e76d'
GDS = '315c2ebceb2bc4cf258fa63be2279843805db3010637d0c273aea9db12813e37'
READ_REPORT = 'build/phase3/p5_read_arcs_v6_20261130.json'
READ_SCOPE = 'public_CLK50_fall_to_DATA50'


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_inputs(export: Path, candidate_manifest: Path):
    export = export.resolve()
    manifest_path = export / 'manifest.json'
    csv_path = export / 'metrics.csv'
    manifest = json.loads(manifest_path.read_text())
    require(manifest['status'] == 'PROVISIONAL'
            and manifest['electrical_qualification'] == 'NOT_CHARACTERIZED'
            and manifest['signoff_achieved'] is False,
            'Export is not explicitly provisional')
    require(sha(csv_path) == manifest['metrics_sha256'], 'CLK50 CSV hash mismatch')
    require(manifest['physical_pex_sha256'] == PEX
            and manifest['binding_sha256'] == BINDING,
            'Unexpected PEX or binding identity')

    read_report_path = ROOT / READ_REPORT
    require(manifest['sources'].get(READ_REPORT) == sha(read_report_path),
            'Read timing report is not hash-bound by this CSV manifest')
    read_report = json.loads(read_report_path.read_text())
    require(read_report['status'] == 'PROVISIONAL'
            and read_report['electrical_qualification'] == 'NOT_CHARACTERIZED'
            and read_report['signoff_achieved'] is False,
            'Read timing report is not explicitly provisional')
    require(read_report['physical_pex_sha256'] == PEX
            and read_report['binding_sha256'] == BINDING
            and read_report['gds_sha256'] == GDS,
            'Read timing report physical identity mismatch')
    candidate = json.loads(candidate_manifest.resolve().read_text())
    require(candidate['depth'] == 4 and candidate['status'] == 'PASS_CANDIDATE_VIEW_INTERFACE'
            and candidate['artifacts']['sram_4x8_wrapper.gds'] == GDS,
            'Candidate package does not match measured GDS identity')
    for corner in CORNERS:
        c = read_report['corners'][corner]
        require(c['conditions']['vdd_v'] == manifest['conditions']['vdd_v']
                and c['conditions']['temp_c'] == manifest['conditions']['temp_c']
                and c['conditions']['slew_ps'] == manifest['conditions']['nominal_slew_ps']
                and c['conditions']['load_ff_per_bit'] == manifest['conditions']['nominal_load_ff'],
                f'CLK50 conditions mismatch in {corner}')
        for name, digest in c['inputs'].items():
            path = ROOT / name
            require(path.is_file() and sha(path) == digest,
                    f'Read report input hash mismatch: {name}')

    delays = {corner: defaultdict(dict) for corner in CORNERS}
    slews = {corner: defaultdict(dict) for corner in CORNERS}
    with csv_path.open(newline='') as stream:
        reader = csv.DictReader(stream)
        for row in reader:
            if row['metric'] not in ('tCLK_TO_DATA', 'DATA_slew'):
                continue
            if row['metric'] == 'tCLK_TO_DATA' and row['scope'] != READ_SCOPE:
                continue
            if row['metric'] == 'DATA_slew' and row['scope'] != 'public_read_20_80_pct':
                continue
            require(row['source'] == READ_REPORT, 'Unexpected source for public read arc')
            require(row['source_sha256'] == manifest['sources'][READ_REPORT],
                    'CSV row source hash mismatch')
            if not row['value']:
                require(row['status'] == 'NOT_CHARACTERIZED',
                        'Missing measurement has an invalid status')
                continue
            require(row['status'] == 'PROVISIONAL', 'Measured read arc must be provisional')
            corner = row['corner']
            bit, polarity = int(row['bit']), int(row['polarity'])
            value = float(row['value'])
            require(corner in CORNERS and 0 <= bit < 8 and polarity in (0, 1)
                    and value > 0,
                    'Invalid measured arc key or value')
            cycle = row['cycle']
            require(cycle, 'Measured CLK50 row lacks its cycle identity')
            if row['metric'] == 'tCLK_TO_DATA':
                require(row['unit'] == 'ns', 'tCLK_TO_DATA must be in ns')
                delays[corner][(bit, polarity)][cycle] = value
            else:
                require(row['unit'] == 'ps', 'DATA_slew must be in ps')
                slews[corner][(bit, polarity)][cycle] = value / 1000.0
    grouped = {corner: defaultdict(list) for corner in CORNERS}
    for corner in CORNERS:
        for key, per_cycle in delays[corner].items():
            for cycle, delay in per_cycle.items():
                require(cycle in slews[corner][key],
                        f'Missing matched DATA_slew for {corner}/{key}/cycle {cycle}')
                grouped[corner][key].append((cycle, delay, slews[corner][key][cycle]))
        for key, per_cycle in slews[corner].items():
            require(set(per_cycle) == set(delays[corner].get(key, {})),
                    f'DATA_slew rows do not match tCLK_TO_DATA for {corner}/{key}')
        for event in read_report['corners'][corner]['events']:
            slew = event['clocks']['fall']['slew_ps']
            require(abs(slew - 30.0) <= 0.1,
                    f'Unexpected measured CLK 20-80 slew in {corner}: {slew} ps')
    require(any(grouped[c] for c in CORNERS), 'No measured public CLK50 DATA transitions found')
    return manifest, grouped, sha(csv_path), sha(read_report_path)


def liberty_text(corner: str, groups: dict, csv_sha: str, report_sha: str,
                 manifest: dict) -> tuple[str, list[dict]]:
    conditions = manifest['conditions']
    # Temperature is sealed per corner in the source timing report.
    source_report = json.loads((ROOT / READ_REPORT).read_text())
    corner_conditions = source_report['corners'][corner]['conditions']
    lines = [
        '/* EXPERIMENTAL PILOT ONLY: not characterized, not qualified, not for signoff. */',
        f'/* CSV_SHA256={csv_sha} READ_REPORT_SHA256={report_sha} PEX_SHA256={PEX} BINDING_SHA256={BINDING} GDS_SHA256={GDS} */',
        f'library (sram_4x8_read_pilot_{corner.lower()}) {{',
        '  delay_model : table_lookup;',
        '  time_unit : "1ns";',
        '  voltage_unit : "1V";',
        '  current_unit : "1mA";',
        '  leakage_power_unit : "1nW";',
        '  capacitive_load_unit (1,pf);',
        '  input_threshold_pct_rise : 50;',
        '  input_threshold_pct_fall : 50;',
        '  output_threshold_pct_rise : 50;',
        '  output_threshold_pct_fall : 50;',
        '  slew_lower_threshold_pct_rise : 20;',
        '  slew_lower_threshold_pct_fall : 20;',
        '  slew_upper_threshold_pct_rise : 80;',
        '  slew_upper_threshold_pct_fall : 80;',
        '  nom_process : 1;',
        f'  nom_voltage : {conditions["vdd_v"]};',
        f'  nom_temperature : {corner_conditions["temp_c"]};',
        '  lu_table_template (p5_nominal_1x1) {',
        '    variable_1 : input_net_transition;',
        '    variable_2 : total_output_net_capacitance;',
        '    index_1 ("0.03");',
        '    index_2 ("0.01");',
        '  }',
        '  cell (sram_4x8_wrapper) {',
    ]
    for bit in range(2):
        lines.append(f'    pin ("ADDR[{bit}]") {{ direction : input; }}')
    for pin in ('CLK', 'CSb', 'OEb', 'WEb'):
        lines.append(f'    pin ({pin}) {{ direction : input; }}')
    lines.extend(['    pin (VDD) { direction : inout; }',
                  '    pin (VSS) { direction : inout; }'])

    emitted = []
    for bit in range(8):
        keys = [(bit, polarity) for polarity in (0, 1) if groups.get((bit, polarity))]
        if not keys:
            continue
        lines.append(f'    pin ("DATA[{bit}]") {{')
        lines.append('      direction : inout;')
        lines.append('      timing () {')
        lines.append('        related_pin : "CLK";')
        lines.append('        timing_type : falling_edge;')
        lines.append('        timing_sense : non_unate;')
        lines.append('        when : "!CSb & !OEb & WEb";')
        for polarity in (1, 0):
            samples = groups.get((bit, polarity), [])
            if not samples:
                continue
            delays = [sample[1] for sample in samples]
            slews = [sample[2] for sample in samples]
            mean_ns = sum(delays) / len(delays)
            mean_slew_ns = sum(slews) / len(slews)
            name = 'cell_rise' if polarity == 1 else 'cell_fall'
            lines.extend([f'        {name} (p5_nominal_1x1) {{',
                          '          index_1 ("0.03");',
                          '          index_2 ("0.01");',
                          f'          values ("{mean_ns:.12g}");',
                          '        }'])
            transition_name = 'rise_transition' if polarity == 1 else 'fall_transition'
            lines.extend([f'        {transition_name} (p5_nominal_1x1) {{',
                          '          index_1 ("0.03");',
                          '          index_2 ("0.01");',
                          f'          values ("{mean_slew_ns:.12g}");',
                          '        }'])
            emitted.append(dict(bit=bit, polarity=polarity,
                                transition='rise' if polarity else 'fall',
                                sample_count=len(samples), mean_delay_ns=mean_ns,
                                min_delay_ns=min(delays), max_delay_ns=max(delays),
                                mean_data_slew_ns=mean_slew_ns,
                                min_data_slew_ns=min(slews), max_data_slew_ns=max(slews)))
        lines.extend(['      }', '    }'])
    lines.extend(['  }', '}'])
    return '\n'.join(lines) + '\n', emitted


def emit(export: Path, output: Path, candidate_manifest: Path = DEFAULT_CANDIDATE) -> dict:
    manifest, groups, csv_sha, report_sha = load_inputs(export, candidate_manifest)
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    files, omissions = {}, {}
    for corner in CORNERS:
        text, arcs = liberty_text(corner, groups[corner], csv_sha, report_sha, manifest)
        path = output / f'sram_4x8_read_pilot_{corner.lower()}.lib'
        path.write_text(text)
        files[path.name] = dict(sha256=sha(path), emitted_arcs=arcs)
        omissions[corner] = [dict(bit=bit, polarity=polarity,
                                  reason='No measured tCLK_TO_DATA transition in the hash-verified CSV')
                             for bit in range(8) for polarity in (0, 1)
                             if not groups[corner].get((bit, polarity))]
    result = dict(status='EXPERIMENTAL_PILOT_NOT_QUALIFIED', electrical_qualification='NOT_CHARACTERIZED',
                  signoff_achieved=False, scope='4x8 v6 public CLK50 fall-to-DATA50 nominal point only',
                  identity=dict(physical_pex_sha256=PEX, binding_sha256=BINDING, gds_sha256=GDS),
                  conditions=manifest['conditions'],
                  source_csv=str((Path(export).resolve()/'metrics.csv').relative_to(ROOT))
                  if (Path(export).resolve()/'metrics.csv').is_relative_to(ROOT)
                  else str(Path(export).resolve()/'metrics.csv'),
                  source_csv_sha256=csv_sha, source_manifest_sha256=sha(Path(export).resolve()/'manifest.json'),
                  source_read_report=READ_REPORT, source_read_report_sha256=report_sha,
                  generator_sha256=sha(Path(__file__)),
                  thresholds_pct=dict(input=50, output=50, slew_lower=20, slew_upper=80),
                  input_slew_ps=30,
                  output_load_ff=manifest['conditions']['nominal_load_ff'],
                  mapping='The sealed read observer measures directed 20/50/80 percent crossings: polarity 1 maps to rise and polarity 0 to fall. Per-cycle DATA_slew is paired by corner/cycle/bit/polarity. Liberty timing sense is non_unate for the falling CLK read arc.',
                  model_limits=['One nominal point only; no slew/load interpolation is characterized.',
                                'No values emitted for missing or stable transitions.',
                                'No setup/hold, output enable, power, or 8x8/32x8 arcs included.',
                                'Arc means are exploratory summaries, not signoff limits.'],
                  files=files, omitted_arcs=omissions)
    (output/'manifest.json').write_text(json.dumps(result, indent=2)+'\n')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export', type=Path, default=DEFAULT_EXPORT)
    parser.add_argument('--candidate-manifest', type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(emit(args.export, args.output, args.candidate_manifest), indent=2))


if __name__ == '__main__':
    main()

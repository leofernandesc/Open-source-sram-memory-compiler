"""Generate nominal preliminary Liberty and provenance from transfer archives."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import zipfile

from danilo_math import crossing, supply_energy

CORNERS = ('TT', 'SS', 'FF')
PEX = 'ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9'
METRIC_TABLE = {'tCLK_TO_DATA': 'cell', 'tOUTPUT_SLEW': 'transition'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def archive(root, pattern):
    paths = list(root.glob(pattern))
    require(len(paths) == 1, pattern)
    path, = paths
    digest = path.with_suffix('.zip.sha256').read_text().split()[0]
    with path.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == digest, path)
    return zipfile.ZipFile(path), digest


def member(z, suffix):
    names = [n for n in z.namelist() if n.endswith('/' + suffix)]
    require(len(names) == 1, suffix)
    return z.read(names[0])


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def observations(rows, depth, corner):
    nominal = [r for r in rows if r['source'] == 'nominal_' + corner
               and r['status'] == 'PASS' and r['value'] is not None]
    delays = {}
    missing = {}
    for bit in range(8):
        values = {}
        gaps = {}
        for metric, table in METRIC_TABLE.items():
            for edge in ('rise', 'fall'):
                key = f'{table}_{edge}' if table == 'cell' else f'{edge}_{table}'
                group = [r for r in nominal if r['metric'] == metric
                         and r['bit'] == bit and r['transition'] == edge]
                require(all(r['unit'] == 's' and math.isfinite(r['value']) and r['value'] > 0
                            for r in group), key)
                absent = sorted(set(range(depth)) - {r['address'] for r in group})
                if absent:
                    gaps[key] = absent
                else:
                    values[key] = max(group, key=lambda r: r['value'])
        if gaps:
            missing[str(bit)] = gaps
        else:
            delays[bit] = values
    return delays, missing


def liberty(depth, corner, cell, area_um2, delays):
    """Emit one-point NLDM using fully covered observed arcs only."""
    aw = depth.bit_length() - 1
    s = [f'library (sram{depth}x8_{corner.lower()}_preliminary) {{',
         ' delay_model : table_lookup;', ' time_unit : "1ns";',
         ' voltage_unit : "1V";', ' current_unit : "1mA";',
         ' capacitive_load_unit (1, pf);', ' nom_voltage : 1.8;', ' nom_temperature : 27;']
    for port in ('input', 'output'):
        for edge in ('rise', 'fall'):
            s.append(f' {port}_threshold_pct_{edge} : 50;')
    for edge in ('rise', 'fall'):
        s.extend([f' slew_lower_threshold_pct_{edge} : 20;',
                  f' slew_upper_threshold_pct_{edge} : 80;'])
    s.extend([' lu_table_template (nominal) { variable_1 : input_net_transition;',
              '  variable_2 : total_output_net_capacitance; index_1 ("0.03"); index_2 ("0.01"); }'])
    for name, width in (('address', aw), ('data', 8)):
        s.append(f' type ({name}) {{ base_type : array; data_type : bit; bit_width : {width};'
                 f' bit_from : {width-1}; bit_to : 0; downto : true; }}')
    s.extend([f' cell ({cell}) {{', f'  area : {area_um2};', '  dont_use : true;',
              '  pg_pin (VDD) { pg_type : primary_power; voltage_name : VDD; }',
              '  pg_pin (VSS) { pg_type : primary_ground; voltage_name : VSS; }'])
    for pin in ('CLK', 'CSb', 'OEb', 'WEb'):
        clock = ' clock : true;' if pin == 'CLK' else ''
        s.append(f'  pin ({pin}) {{ direction : input;{clock} }}')
    s.extend(['  bus (ADDR) { bus_type : address; direction : input; }',
              '  bus (DATA) { bus_type : data; direction : inout;'])
    for bit in reversed(range(8)):
        s.append(f'   pin ("DATA[{bit}]") {{ direction : inout;')
        if bit in delays:
            s.extend(['    timing () { related_pin : "CLK"; timing_type : falling_edge;',
                      '     timing_sense : non_unate; when : "!CSb & !OEb & WEb";'])
            for table, row in delays[bit].items():
                s.append(f'     {table} (nominal) {{ values ("{row["value"] * 1e9:.12g}"); }}')
            s.append('    }')
        s.append('   }')
    s.extend(['  }', ' }', '}'])
    return '\n'.join(s) + '\n'


def projections(z, corner, valid):
    receipt = json.loads(z.read(f'{corner}/receipt.json'))
    require(receipt['physical_pex_sha256'] == PEX, corner)
    def verified(name):
        data = z.read(f'{corner}/{name}')
        require(sha(data) == receipt['files'][name], name)
        return data
    schedule = json.loads(verified('schedule.json'))
    require(schedule['conditions'] == dict(vdd_v=1.8, temp_c=27, period_ns=20,
                                            duty_cycle=.5, load_ff=10, slew_ps=50), corner)
    waveform = hashlib.sha256()
    rows = []
    with z.open(f'{corner}/waveform.dat') as f:
        header = f.readline()
        waveform.update(header)
        require(header.split()[:12] == [b'time', b'v(CLK)', *[f'v(DATA{i})'.encode()
                   for i in range(8)], b'v(VDD)', b'i(VDD_SRC)'], 'waveform column order')
        for line in f:
            waveform.update(line)
            rows.append(tuple(map(float, line.split(None, 12)[:12])))
    require(waveform.hexdigest() == receipt['files']['waveform.dat'], corner)
    require(abs(rows[-1][0]*1e9 - schedule['stop_ns']) < 1e-5, 'incomplete waveform')
    results = []
    for r in valid:
        cycle = schedule['cycles'][r['cycle']]
        a, b = (cycle[k]*1e-9 for k in ('start_ns', 'end_ns'))
        result = dict(corner=corner, cycle=r['cycle'], address=r['address'],
                      waveform_sha256=waveform.hexdigest())
        if r['metric'] == 'tACCESS':
            lo = (cycle['fall_ns']-.01)*1e-9
            ref, = crossing(rows, 1, lo, lo+.1e-9, .9, 'fall')
            # tACCESS has already passed the full-word and stability gates.
            value = r['value'] + r['reference_edge_s'] - ref
            require(value > 0, 'invalid access decomposition')
            results.append(result | dict(metric='CLK_fall_to_valid_word', value=value, unit='s',
                                         fall50_s=ref, original_measure=r['measure']))
        elif r['metric'] in ('E_READ', 'E_WRITE', 'P_IDLE') and r['basis'] == 'gross':
            e = supply_energy(rows, a, b)
            expected = r['value'] * (b-a) if r['metric']=='P_IDLE' else r['value']
            require(math.isclose(e, expected, rel_tol=1e-6, abs_tol=1e-20), r['measure'])
            results.append(result | dict(metric='supply_energy_reintegration', value=e, unit='J',
                                         original_j=expected, original_measure=r['measure']))
    return results, verified('binding.spice')


def snm(z, out):
    result = {}
    for mode in ('hold', 'read'):
        prefix = f'build/phase3/snm_campaign_results_20261120/{mode}/'
        inputs = {}
        for name in ('samples.csv', 'attempts.csv', 'summary.json', 'vtc_audit.json'):
            inputs[name] = z.read(prefix+name)
            (out/f'snm_{mode}_{name}').write_bytes(inputs[name])
        rows = list(csv.DictReader(inputs['samples.csv'].decode().splitlines()))
        summary = json.loads(inputs['summary.json'])
        require({r['corner'] for r in rows} == {'tt_mm'}
                and summary['vdd_v']==1.8 and summary['temp_c']==27, mode)
        measured = [r for r in rows if r['status']=='MEASURED']
        values = [float(r['snm_v']) for r in measured]
        require(len({r['seed'] for r in measured}) == len(values) == summary['count_measured']
                and min(values) == summary['statistics']['min_v'], mode)
        result[mode] = dict(scope='isolated schematic bitcell, tt_mm, 1.8 V / 27 C',
                            status=summary['status'], valid=len(values), min_v=min(values),
                            mean_v=statistics.mean(values), sample_std_v=statistics.stdev(values),
                            invalid=summary['count_invalid'], unrun=summary['count_unrun'])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    out = args.output
    with archive(args.archives, '*nominal_consolidado.zip')[0] as consolidated:
        metrics = member(consolidated, 'consolidado.json')
        d = json.loads(metrics)
        require(d['pex_sha256'] == PEX, 'wrong PEX')
        rows = d['measurements']
        require(sum(r['value'] is not None and r['status']=='PASS' for r in rows)==928
                and all((r['value'] is not None)==(r['status']=='PASS') for r in rows), 'valid count')
        for source in d['source_conditions']:
            receipt_name = source['path'] + '/receipt.json'
            receipt = consolidated.read(receipt_name)
            require(sha(receipt)==source['receipt_sha256'], receipt_name)
            r = json.loads(receipt)
            require(r.get('physical_pex_sha256', r.get('pex')) == PEX
                    and r['files']['waveform.dat']==source['waveform_sha256'], receipt_name)
            (out/f"{source['id']}_receipt.json").write_bytes(receipt)
        for name in ('medicoes.csv', 'cobertura.csv', 'lacunas.csv'):
            (out/name).write_bytes(member(consolidated, name))
        (out/'consolidado.json').write_bytes(metrics)
        report = {}
        w, whash = archive(args.archives, '*nominal_acesso_io_potencia.zip')
        with w:
            wave_results = []
            for c in CORNERS:
                meta = next(m for m in d['source_conditions'] if m['id']=='nominal_'+c)
                receipt = w.read(f'{c}/receipt.json')
                require(sha(receipt)==meta['receipt_sha256'], c)
                (out/f'{c}_receipt.json').write_bytes(receipt)
                nominal = [r for r in rows if r['source']=='nominal_'+c and r['status']=='PASS']
                results, binding = projections(w, c, nominal)
                wave_results.extend(results)
                cap = parasitic_caps(binding)
                emitted, missing = observations(rows, 4, c)
                report[c] = dict(emitted=emitted, missing_address_coverage=missing,
                                 original_verdict=meta['verdict'], physical_caps_ff=cap)
                (out/f'sram4x8_{c.lower()}.lib').write_text(
                    liberty(4, c, 'sram_4x8_wrapper', 480*270, emitted))
            dump(out/'waveform_metrics.json', wave_results)
        z, snm_hash = archive(args.archives, '07b-*.zip')
        with z:
            dump(out/'snm.json', snm(z, out))
        dump(out/'audit.json', dict(pex_sha256=PEX, nominal_archive_sha256=whash,
             snm_archive_sha256=snm_hash, consolidated_json_sha256=sha(metrics), corners=report,
             missing_all=['setup/hold', 'three_state_enable/disable mapped to Liberty',
                          'effective input capacitance', 'static leakage', 'conditional internal power',
                          'slew/load sweeps and minimum period'],
             note='Input cap diagnostics count physical R-connected islands; no effective pin capacitance.'))


def parasitic_caps(binding):
    """Boundary C to nodes outside each resistive net, summed once per card."""
    graph = defaultdict(set)
    caps = []
    lines = binding.decode().splitlines()
    pins = next(l.split()[2:] for l in lines if l.startswith('.subckt '))
    for line in lines:
        if line.startswith(('R', 'C')):
            name, a, b, value = line.split(';', 1)[0].split()
            if name.startswith('R'):
                graph[a].add(b)
                graph[b].add(a)
            else:
                scale = {'f': 1, 'p': 1e3, 'a': 1e-3}.get(value[-1].lower())
                ff = float(value[:-1])*scale if scale is not None else float(value)*1e15
                require(math.isfinite(ff) and ff >= 0, value)
                caps.append((a, b, ff))
    result = {}
    for pin in pins:
        if pin in ('VDD', 'VSS'):
            continue
        comp, stack = set(), [pin]
        while stack:
            node = stack.pop()
            if node not in comp:
                comp.add(node)
                stack.extend(graph[node]-comp)
        require(not (comp & (set(pins)-{pin})), pin)
        result[pin] = dict(nodes=len(comp), boundary_ff=math.fsum(
            v for a,b,v in caps if (a in comp) != (b in comp)))
    return result


if __name__ == '__main__':
    main()

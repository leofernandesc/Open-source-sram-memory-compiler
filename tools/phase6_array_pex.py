#!/usr/bin/env python3
"""Extract and audit distributed RC of independently verified storage arrays."""
import argparse
import csv
from collections import Counter
from decimal import Decimal
import fcntl
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

from phase3_rc_extraction import (
    ROOT, MAGIC_RC, sha256, magic_script, run_magic, inspect_netlist,
    inspect_dc_supply_paths, logical_cards,
)
from phase3_rc_probe import reference_node_map
from phase3_rc_cap_audit import capacitances_ff, FF_TOLERANCE, REL_TOLERANCE
from run_phase3_eco_pex import restore_subatto
from validate_direct_abutment import inspect_array


def verify(path, digest):
    if sha256(path) != digest:
        raise ValueError(f'Input hash differs: {path}')


def audit(rc, cap, pins, mos):
    mapping = reference_node_map(rc, cap, expected_mos=mos)
    if any(mapping.get(pin) != pin for pin in pins):
        raise ValueError('RC port does not map to the same C-only port')
    actual = capacitances_ff(rc, mapping)
    reference = capacitances_ff(cap, {})
    pairs = []
    for a, b in sorted(actual.keys() | reference.keys()):
        x = actual.get((a, b), 0.)
        y = reference.get((a, b), 0.)
        pairs.append(dict(net_a=a, net_b=b, rc_ff=x, c_only_ff=y,
                          match=math.isclose(x, y, rel_tol=REL_TOLERANCE,
                                             abs_tol=FF_TOLERANCE)))
    return pairs


def restore_rounded_c_only(cap, ext, pairs):
    """Recover a rounded substrate card from its original Magic node value."""
    if 'scale 1000 1 500000' not in ext.splitlines()[:5]:
        raise ValueError('Unknown Magic node capacitance scale')
    native_nodes = re.findall(r'(?m)^node "([^"]+)" \S+ (\S+)', ext)
    counts = Counter(name for name, _ in native_nodes)
    nodes = {name: value for name, value in native_nodes if counts[name] == 1}
    coupled = {frozenset((a, b)) for a,b in re.findall(r'(?m)^cap "([^"]+)" "([^"]+)"', ext)}
    mismatched = {next(n for n in (p['net_a'], p['net_b']) if n != 'VSS')
                  for p in pairs if not p['match'] and p['c_only_ff'] > 0
                  and 'VSS' in (p['net_a'], p['net_b'])}
    repairs = []
    units = {'a': Decimal('1e-18'), 'f': Decimal('1e-15'), 'p': Decimal('1e-12'),
             'n': Decimal('1e-9'), 'u': Decimal('1e-6')}
    for node in sorted(mismatched):
        if node not in nodes or frozenset((node, 'VSS')) in coupled:
            continue
        pattern = rf'(?m)^(C\d+ {re.escape(node)} VSS )(\S+)(?=[ \t]*(?:;[^\r\n]*)?$)'
        matches = list(re.finditer(pattern, cap))
        if len(matches) != 1:
            continue
        match = matches[0]
        literal = match[2]
        if literal[-1] not in units:
            continue
        mantissa = Decimal(literal[:-1])
        unit = units[literal[-1]]
        original = Decimal(nodes[node])*Decimal('1e-18')
        printed = mantissa*unit
        half_step = Decimal(1).scaleb(mantissa.as_tuple().exponent)*unit/2
        if original <= 0 or original == printed or abs(original-printed) > half_step:
            continue
        # The original .ext precision, not a fitted value from the RC output.
        repaired = str(original)
        cap = cap[:match.start(2)] + repaired + cap[match.end(2):]
        repairs.append(dict(node=node, original_spice_literal=literal,
                            source_capacitance_af=nodes[node], restored_spice_literal=repaired))
    return cap, repairs


def extract(source, out, timeout, magic):
    summary = json.loads((source/'results.json').read_text())
    if summary['status'] != 'PASS_STREAM_AND_INDEPENDENT_STRUCTURE':
        raise ValueError('Expected independently verified GDS')
    for name in ('native', 'stream'):
        receipt_path = source/name/'results.json'
        verify(receipt_path, summary[name+'_receipt_sha256'])
        receipt = json.loads(receipt_path.read_text())
        for artifact, digest in receipt['artifacts'].items():
            verify(source/name/artifact, digest)
    native = json.loads((source/'native/results.json').read_text())
    rows, cols = summary['rows'], summary['cols']
    pins, mos = native['ports'], rows*cols*6
    top = f'array_{rows}x{cols}_abut'
    gds = source/'native'/f'{top}.gds'
    verify(gds, summary['gds_sha256'])
    out.mkdir(parents=True, exist_ok=False)
    result = dict(status='ERROR', scope='storage array only',
                  electrical_qualification='NOT_CHARACTERIZED', rows=rows, cols=cols,
                  source_receipt_sha256=sha256(source/'results.json'),
                  gds_sha256=sha256(gds), magic_rc_sha256=sha256(MAGIC_RC))
    return extract_block(gds, out, timeout, magic, top, pins, mos, result,
                         (rows*cols*4, rows*cols*6), 'PASS_ARRAY_RC_STRUCTURE', (rows, cols))


def audit_block(out, pins, mos, result, rail_counts, array_shape=None):
    """Audit existing RC and C-only exports and recover source-supported rounding."""
    rc_path, cap_path = out/'extracted_rc.spice', out/'c_only.spice'
    result['raw_extraction'] = inspect_netlist(rc_path, expected_mos=mos,
                                              expected_pins=pins)
    rc, cap = rc_path.read_text(), cap_path.read_text()
    cap_cards = logical_cards(cap)
    if set(cap_cards[0].split()[2:]) != set(pins):
        raise ValueError('C-only port mismatch')
    if any(card[0].upper() not in 'XC' for card in cap_cards[1:-1]):
        raise ValueError('Unexpected C-only device')
    if array_shape is not None:
        result['storage_nodes'] = len(inspect_array('\n'.join(cap_cards), *array_shape))
    rails = inspect_dc_supply_paths(rc)
    result['power_connectivity'] = rails
    if (rails['rails_short_through_resistors'] or
            rails['VDD']['mos_terminals_reachable'] != rail_counts[0] or
            rails['VSS']['mos_terminals_reachable'] != rail_counts[1]):
        raise ValueError('RC supply terminal connectivity differs from schematic')
    pairs = audit(rc, cap, pins, mos)
    result['raw_cap_mismatches'] = sum(not pair['match'] for pair in pairs)
    if result['raw_cap_mismatches']:
        rc, repairs = restore_subatto(rc, (out/'phase3_rc_flat.res.ext').read_text())
        pairs = audit(rc, cap, pins, mos)
        omitted = {next(n for n in (pair['net_a'], pair['net_b']) if n != 'VSS')
                   for pair in pairs if not pair['match'] and pair['c_only_ff'] == 0
                   and 0 < pair['rc_ff'] < .001
                   and 'VSS' in (pair['net_a'], pair['net_b'])}
        cap, cap_repairs = restore_subatto(
            cap, (out/'phase3_rc_flat.ext').read_text(), flat_nodes=True,
            selected_nodes=omitted)
        pairs = audit(rc, cap, pins, mos)
        cap, precision_repairs = restore_rounded_c_only(
            cap, (out/'phase3_rc_flat.ext').read_text(), pairs)
        pairs = audit(rc, cap, pins, mos)
        (out/'subatto_repairs.json').write_text(json.dumps(
            dict(rc=repairs, c_only=cap_repairs), indent=2)+'\n')
        (out/'c_only_precision_repairs.json').write_text(json.dumps(
            precision_repairs, indent=2)+'\n')
        (out/'rc_restored.spice').write_text(rc)
        (out/'c_only_restored.spice').write_text(cap)
        result['restored_extraction'] = inspect_netlist(
            out/'rc_restored.spice', expected_mos=mos, expected_pins=pins)
    with (out/'capacitance_audit.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(pairs[0]))
        writer.writeheader()
        writer.writerows(pairs)
    result['capacitance_pairs'] = len(pairs)
    result['capacitance_mismatches'] = sum(not pair['match'] for pair in pairs)
    if result['capacitance_mismatches']:
        raise ValueError('RC and C-only capacitance pair totals differ')


def extract_block(gds, out, timeout, magic, top, pins, mos, result, rail_counts, pass_status,
                  array_shape=None):
    try:
        executable = shutil.which(magic)
        if not executable:
            raise ValueError(f'Magic executable unavailable: {magic}')
        version = subprocess.run([executable, '--version'], check=True,
                                 capture_output=True, text=True).stdout.strip()
        result.update(magic_version=version, magic_executable=executable,
                      magic_executable_sha256=sha256(Path(executable)))
        library = Path(executable).resolve().parents[1]/'lib/magic/tcl/tclmagic.so'
        if library.is_file():
            result['magic_library_sha256'] = sha256(library)
        if version != '8.3.703':
            raise ValueError('Use the previously audited Magic 8.3.703 RC extractor')
        rc_path, cap_path = out/'extracted_rc.spice', out/'c_only.spice'
        script = magic_script(gds, rc_path, top=top).replace(
            'puts "PHASE3_EXTRACTION_COMPLETE=1"',
            f'ext2spice extresist off\next2spice -o "{cap_path}"\n'
            'puts "PHASE3_EXTRACTION_COMPLETE=1"')
        (out/'extract.tcl').write_text(script)
        result['command'] = run_magic(out, executable, MAGIC_RC, timeout, 'all')
        audit_block(out, pins, mos, result, rail_counts, array_shape)
        result['status'] = pass_status
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    finally:
        result['artifacts'] = {p.name: sha256(p) for p in sorted(out.iterdir())
                               if p.is_file() and p.name != 'manifest.json'}
        (out/'manifest.json').write_text(json.dumps(result, indent=2)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k != 'artifacts'}, indent=2),
              flush=True)
    return int(result['status'] != pass_status)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--timeout', type=int, default=1800)
    parser.add_argument('--magic', default=str(ROOT/'build/phase3/read_path_20261117/magic-8.3.703/bin/magic'))
    args = parser.parse_args()
    source, out = ((ROOT/p).resolve() for p in (args.source, args.output))
    if not out.is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return extract(source, out, args.timeout, args.magic)


if __name__ == '__main__':
    raise SystemExit(main())

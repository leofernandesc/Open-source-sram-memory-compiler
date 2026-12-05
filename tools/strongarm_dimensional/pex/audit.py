"""Seal try3 device-only LVS, rail checks and capacitance conservation."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import re
import sys

TOOLS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(TOOLS), str(TOOLS/'strongarm_dimensional')]
from generate import save, sha
from extraction_helpers import (FF_TOLERANCE, REL_TOLERANCE, capacitances_ff,
                                inspect_dc_supply_paths, logical_cards, reference_node_map,
                                restore_rounded_c_only, restore_subatto)
from run_phase2_physical_pilot import normal_mos
from run_direct_abutment import SETUP, run

TOP = 'sram_8x8_wrapper'
PORTS = ['VDD', 'VSS', *[f'ADDR[{b}]' for b in range(3)], 'CLK', 'CSb',
         *[f'DATA[{b}]' for b in range(8)], 'OEb', 'WEb']
GDS_SHA = 'f1451a4d99297340da3d04da4449d47a499796819fe807626a97f982bcbe1004'


def canon(text, ext, p2, kind, vss_count=1915):
    lines = logical_cards(text)
    start, *element, end = lines
    header = start.split()
    if header[:2] != ['.subckt', 'phase3_rc_flat'] or not end.lower().startswith('.ends'):
        raise ValueError('Esperada uma macro plana Magic.')
    found = header[2:]
    if len(found) != len(set(found)) or set(found)-set(PORTS):
        raise ValueError(f'Portas duplicadas ou inesperadas: {found}')
    missing = set(PORTS)-set(found)
    rails = inspect_dc_supply_paths(text)
    record = {'original': found, 'canonical': PORTS, 'omitted_header_pins': sorted(missing),
              'rails_before_normalization': rails}
    if missing:
        if missing != {'VSS'}:
            raise ValueError(f'Portas ausentes: {sorted(missing)}.')
        declarations = re.findall(r'(?m)^port "VSS" (\d+) .* m5$', ext)
        if not declarations or len(set(declarations)) != 1 or not (p2/'vss_export.json').is_file():
            raise ValueError('VSS omitido sem recibo P2 e portas físicas na extração.')
        # The same named node must already exist on the proper rail, never
        # synthesize a resistor, tie substrate nodes, or edit devices.
        if rails['VSS']['mos_terminals_reachable'] != vss_count or rails['rails_short_through_resistors']:
            raise ValueError('VSS omitido e conectividade distribuída não comprovada.')
        record['physical_vss_port_declarations'] = len(declarations)
    expect = 'XRC' if kind == 'rc' else 'XC'
    if any(line[0].upper() not in expect for line in element):
        raise ValueError('Carta inesperada no netlist.')
    # Keep raw line order and literals, including all device and passive cards.
    match = re.search(r'(?m)^\.subckt [^\n]+(?:\n\+[^\n]*)*', text)
    revised = text[:match.start()] + '.subckt phase3_rc_flat ' + ' '.join(PORTS) + text[match.end():]
    assert logical_cards(revised)[1:] == lines[1:]
    return revised, record


def cap_pairs(rc, cap, mos_count=2239):
    mapping = reference_node_map(rc, cap, expected_mos=mos_count)
    if any(mapping.get(pin, pin) != pin for pin in PORTS):
        raise ValueError('Correspondência de portas RC/C-only divergente.')
    actual = capacitances_ff(rc, mapping)
    ref = capacitances_ff(cap, {})
    return [dict(net_a=a, net_b=b, rc_ff=actual.get((a,b),0.), c_only_ff=ref.get((a,b),0.),
                 match=math.isclose(actual.get((a,b),0.),ref.get((a,b),0.),
                                    rel_tol=REL_TOLERANCE,abs_tol=FF_TOLERANCE))
            for a,b in sorted(actual.keys() | ref.keys())]


def restore_caps(rc, cap, ext, res, initial, mos_count=2239):
    if all(p['match'] for p in initial):
        return rc,cap,dict()
    rc, a = restore_subatto(rc, res)
    pairs = cap_pairs(rc,cap,mos_count)
    omitted = {p['net_a'] if p['net_b']=='VSS' else p['net_b']
               for p in pairs if not p['match'] and p['c_only_ff']==0
               and 0 < p['rc_ff'] < .001 and 'VSS' in (p['net_a'],p['net_b'])}
    cap, b = restore_subatto(cap, ext, flat_nodes=True,selected_nodes=omitted)
    cap, c = restore_rounded_c_only(cap, ext, cap_pairs(rc,cap,mos_count))
    return rc,cap,dict(rc_subatto=a,c_only_subatto=b,c_only_rounding=c)


def dc_cards(rc, cap, mos_count=2239):
    mapping = reference_node_map(rc,cap,expected_mos=mos_count)
    result = ['.subckt '+TOP+' '+' '.join(ports_plain(PORTS))]
    for line in logical_cards(rc)[1:-1]:
        card = line.split()
        if line.startswith('X'):
            nodes = ports_plain([mapping.get(n,n) for n in card[1:5]])
            result.append(' '.join([card[0],*nodes,*card[5:]]))
    result.append('.ends '+TOP)
    return normal_mos('\n'.join(result),TOP)


def ports_plain(pins):
    return [re.sub(r'^(ADDR|DATA)\[(\d+)\]$',r'\1\2',p) for p in pins]


def check_hashfile(directory, name):
    for line in (directory/name).read_text().splitlines():
        digest, member = line.split(maxsplit=1)
        if sha(directory/member) != digest:
            raise ValueError(f'Hash divergente: {member}')


def audit(out,p2, derived=False):
    for name in ('PHYSICAL_SHA256SUMS','CONVERSION_SHA256SUMS'):
        check_hashfile(out,name)
    gds = p2/f'{TOP}.gds'
    receipt = json.loads((p2/'results.json').read_text())
    reference = p2/'reference_mos.spice'
    expected = receipt['artifacts']
    gds_hash = sha(gds)
    if (receipt['status'] != 'PASS_PHYSICAL_PILOT'
            or gds_hash != (expected[gds.name] if derived else GDS_SHA)
            or sha(reference) != expected[reference.name]
            or ('vss_export.json' in expected and sha(p2/'vss_export.json') != expected['vss_export.json'])):
        raise ValueError('Identidade do candidato ou recibo P2 divergente.')
    mos_count, rail_counts = 2239, (1948,1915)
    if derived:
        cards = [line.split()[1:5] for line in reference.read_text().splitlines() if line.startswith('M')]
        mos_count = len(cards)
        if mos_count != receipt['verification']['mos_expected']:
            raise ValueError('Contagem MOS divergente do LVS.')
        rail_counts = tuple(sum(card.count(rail) for card in cards) for rail in ('VDD','VSS'))
    ext, res = ((out/name).read_text() for name in ('phase3_rc_flat.ext','phase3_rc_flat.res.ext'))
    rc, rr = canon((out/'rc_raw.spice').read_text(),ext,p2,'rc',rail_counts[1])
    cap, cr = canon((out/'c_only_raw.spice').read_text(),ext,p2,'cap',rail_counts[1])
    save(out/'port_audit.json',dict(rc=rr,c_only=cr))
    rails = inspect_dc_supply_paths(rc)
    if (rails['rails_short_through_resistors'] or
        (rails['VDD']['mos_terminals_reachable'],rails['VSS']['mos_terminals_reachable']) != rail_counts):
        raise ValueError(f'Quantidade de terminais de alimentação divergente: {rails}')
    counts = Counter(l[0] for l in logical_cards(rc)[1:-1])
    if counts['X']!=mos_count or not counts['R'] or not counts['C']:
        raise ValueError(f'Contagens inesperadas: {counts}')
    for line in logical_cards(rc)[1:-1]:
        if line.startswith(('C','R')):
            _, a,b,lit,*_ = line.split()
            if a == b or (line.startswith('R') and float(lit) <= 0):
                raise ValueError(f'Passivo inválido: {line}')
    raw = cap_pairs(rc,cap,mos_count)
    rc, cap, repairs = restore_caps(rc,cap,ext,res,raw,mos_count)
    final = cap_pairs(rc,cap,mos_count)
    save(out/'repairs.json',repairs)
    for filename, pairs in [('capacitance_raw.csv',raw),('capacitance_audit.csv',final)]:
        with (out/filename).open('w', newline='') as handle:
            writer=csv.DictWriter(handle,fieldnames=list(pairs[0]))
            writer.writeheader()
            writer.writerows(pairs)
    dc, count = dc_cards(rc,cap,mos_count)
    assert count == mos_count
    (out/'dc_mos.spice').write_text(dc)
    lvs = out/'dc_lvs.txt'
    run(['netgen','-batch','lvs',f'{out}/dc_mos.spice {TOP}',f'{reference} {TOP}',SETUP,lvs],
        out,out/'dc_netgen.log',timeout=300)
    report = lvs.read_text()
    unique = 'Final result: Circuits match uniquely.' in report and not re.search(
             r'property errors|black.box|failed to open|do not match',report,re.I)
    mismatches = sum(not p['match'] for p in final)
    status = 'PASS_RC_DC_LVS' if unique and not mismatches else 'FAIL_RC_AUDIT'
    (out/'extracted_rc.spice').write_text(rc)
    (out/'c_only.spice').write_text(cap)
    save(out/'audit.json',{'status':status,'scope':'full distributed RC, no transient',
        'gds_sha256':gds_hash,'geometry_receipt_sha256':sha(p2/'results.json'),'reference_sha256':sha(reference),
        'counts':dict(counts),'ports':PORTS,'rail_connectivity':rails,
        'dc_lvs_unique':unique,'raw_mismatches':sum(not p['match'] for p in raw),
        'capacitance_pairs': len(final),'final_mismatches':mismatches,
        'absolute_tolerance_ff':FF_TOLERANCE,'relative_tolerance':REL_TOLERANCE,
        'extracted_sha256':sha(out/'extracted_rc.spice')})
    return 0 if status.startswith('PASS') else 1


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('p2',type=Path)
    parser.add_argument('--derived',action='store_true')
    args=parser.parse_args()
    raise SystemExit(audit(args.out.resolve(),args.p2.resolve(),args.derived))

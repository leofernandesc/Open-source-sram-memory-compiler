#!/usr/bin/env python3
"""Evaluate read-select drive on the public 8x8 control ECO RC."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase6_public_capture_terminals import bounds, cell_boxes, extract_devices, mos_key
from phase6_public_capture_analysis import edges
from phase6_public_fixture import run, validate
from phase6_public_internal_probe import audit_internal, check, load, read_wave
from phase6_public_rc_fixture import bind


def prepare(pex, stream, parent, output, drive):
    info, plan = validate(parent)
    proof, layout = load(pex/'manifest.json'), load(stream/'results.json')
    receipt, audit = load(parent/'receipt.json'), load(parent/'internal_audit.json')
    check(info['depth'] == proof['rows'] == 8 and info['corner'] == 'TT' and
          info['coverage'] == plan['coverage'] == 'DIAGNOSTIC' and
          info['internal_diagnostic'] and receipt['returncode'] == 0 and
          audit['status'] == 'DIAGNOSTIC_ONLY' and audit['public_status'] == 'FAIL_PUBLIC_RC',
          'Need failed audited baseline capture')
    check(proof['status'] == 'PASS_PUBLIC_RC_STRUCTURE' and proof['capacitance_mismatches'] == 0 and
          layout['status'] == 'PASS_PUBLIC_STREAM_DRC_LVS' and
          sha256(pex/'manifest.json') == info['physical_identity']['pex_receipt_sha256'] and
          sha256(stream/'results.json') == proof['source_receipt_sha256'] and
          proof['gds_sha256'] == layout['public_gds_sha256'] == info['physical_identity']['gds_sha256'],
          'Physical source chain mismatch')
    check(receipt['manifest_sha256'] == audit['manifest_sha256'] == sha256(parent/'manifest.json') and
          audit['public_audit_sha256'] == sha256(parent/'audit.json') and
          load(parent/'audit.json')['receipt_sha256'] == sha256(parent/'receipt.json'),
          'Baseline receipt mismatch')
    for base, artifacts in ((pex, proof['artifacts']), (stream, layout['artifacts']),
                            (parent, audit['artifacts']), (parent, receipt['checkpoint_sha256'])):
        for name, digest in artifacts.items():
            check(sha256(base/name) == digest, f'Changed source {name}')
    check(sha256(parent/'waveform.dat') == receipt['waveform_sha256'] and
          sha256(parent/'ngspice.log') == receipt['log_sha256'], 'Changed baseline wave/log')
    cap = [c.split() for c in logical_cards((pex/'c_only_restored.spice').read_text()) if c.startswith('X')]
    rc = (pex/'rc_restored.spice').read_text()
    original, node_map, _ = bind(rc, 8)
    check(original == (parent/'core.spice').read_text() and
          node_map == load(parent/'probe_map.json')['nodes'], 'Baseline RC binding mismatch')
    ext = extract_devices((pex/'phase3_rc_flat.ext').read_text())
    boxes = cell_boxes(stream)
    counts = Counter(mos_key(c) for c in cap)

    def devices(instance):
        x0, y0, x1, y1 = boxes[instance]
        result = []
        for c in cap:
            k = mos_key(c)
            positions = [p for p in ext[k[:-2]] if p[2:] == k[-2:]]
            inside = [p for p in positions if x0 <= p[0]*.005 < x1 and y0 <= p[1]*.005 < y1]
            if inside:
                check(len(inside) == len(positions) == counts[k], f'Ambiguous cell membership {c[0]}')
                result.append(c)
        return result

    probes = load(parent/'internal_probes.json')
    check(probes.get('control_eco8') and len(probes['bits']) == 1 and
          probes['bits'][0]['bit'] == -1, 'Need 8x8 control ECO probes')
    groups = probes['bits'][0]['groups']
    read_net = groups['READ_SELECT']['c_only_net']
    driver = devices('Xmapped12675')
    read_ff = devices('Xmapped12725')
    check(len(driver) == 8 and len(read_ff) == 24 and
          {c[2] for c in driver} >= {'OEb', 'CSb', 'WEb'} and
          sum(read_net in (c[1], c[3]) for c in driver) == 4 and
          sum(c[2] == read_net for c in read_ff) == 2,
          'Unexpected read-select driver or DFF topology')
    wave = read_wave(parent/'internal.dat', probes['vectors'])
    columns = {v:i for i,v in enumerate(probes['vectors'],1)}
    rc_cards = {c.split()[0]:c.split() for c in logical_cards(rc) if c.startswith('X')}
    read_cycle, = [c for c in plan['cycles'] if c['operation'] == 'read']
    rise_ns = read_cycle['rise_ns']
    terminals = {}
    for group_name in ('READ_SELECT', 'CAPTURE_CLK', 'READ_Q'):
        group = groups[group_name]
        matches = []
        for c in read_ff:
            indices = (1, 3) if group_name == 'READ_Q' else (2,)
            for i in indices:
                if c[i] != group['c_only_net']:
                    continue
                n = rc_cards[c[0]][i]
                check(n in group['rc_nodes'], f'Missing RC terminal {n}')
                vector = group['vectors'][group['rc_nodes'].index(n)]
                check(node_map[n] in vector, f'Wrong vector {n}')
                matches.append(dict(mos=c[0], terminal=i, rc_node=n, vector=vector,
                                    crossings=edges(wave, columns[vector], rise_ns-4, rise_ns+9)))
        check(len(matches) == 2, f'Unexpected terminal count {group_name}')
        terminals[group_name] = matches
    clk = [e['time_ns'] for m in terminals['CAPTURE_CLK'] for e in m['crossings'] if e['upward']]
    data = [e['time_ns'] for m in terminals['READ_SELECT'] for e in m['crossings'] if e['upward']]
    check(len(clk) == len(data) == 2 and min(data) > max(clk), 'Expected late D at capture')
    diagnostic = dict(read_ff='Xmapped12725', terminals=terminals,
                      clock_rise_envelope_ns=[min(clk),max(clk)],
                      data_rise_envelope_ns=[min(data),max(data)],
                      data_after_clock_ps=[1000*(min(data)-max(clk)),1000*(max(data)-min(clk))],
                      data_at_clock=bounds(wave,columns,dict(vectors=[m['vector'] for m in terminals['READ_SELECT']]),min(clk),max(clk)),
                      q_after_capture=bounds(wave,columns,dict(vectors=[m['vector'] for m in terminals['READ_Q']]),rise_ns+1,rise_ns+9))
    cards = logical_cards(original)
    by_name = {c.split()[0]:c.split() for c in cards}
    copies = [f'Xread_drive_{c[0]}_{i} '+ ' '.join(by_name[c[0]][1:])
              for c in driver for i in range(1, drive)]
    check(cards[-1].startswith('.ends') and len({c.split()[0] for c in copies}) == len(copies) and
          not ({c.split()[0] for c in copies} & by_name.keys()), 'Added card collision')
    changed = cards[:-1] + copies + [cards[-1]]
    modified = '\n'.join(changed)+'\n'
    check(logical_cards(modified) == changed and changed[:-len(copies)-1] == cards[:-1],
          'Unexpected core card change')
    output.mkdir(parents=True, exist_ok=False)
    for name in info['inputs']:
        if name != 'core.spice':
            shutil.copyfile(parent/name, output/name)
    (output/'core.spice').write_text(modified)
    report = dict(status='DIAGNOSTIC_ONLY', qualification='NOT_CHARACTERIZED',
                  parent_manifest_sha256=sha256(parent/'manifest.json'),
                  parent_internal_audit_sha256=sha256(parent/'internal_audit.json'),
                  original_core_sha256=sha256(parent/'core.spice'),
                  modified_core_sha256=sha256(output/'core.spice'),
                  generator_sha256=sha256(Path(__file__)), drive_factor=drive,
                  read_driver_instance='Xmapped12675', read_driver_mos=[c[0] for c in driver],
                  added_mos=len(copies), added_cards=copies, baseline_capture=diagnostic,
                  pex_manifest_sha256=sha256(pex/'manifest.json'),
                  stream_receipt_sha256=sha256(stream/'results.json'),
                  scope='Unchanged public stimulus and baseline RC with parallel read-select MOS; no physical equivalence')
    (output/'sensitivity.json').write_text(json.dumps(report,indent=2)+'\n')
    info['inputs']['core.spice'] = report['modified_core_sha256']
    info['inputs']['sensitivity.json'] = sha256(output/'sensitivity.json')
    info['diagnostic_sensitivity'] = dict(report_sha256=info['inputs']['sensitivity.json'],
                                        parent_manifest_sha256=report['parent_manifest_sha256'])
    (output/'manifest.json').write_text(json.dumps(info,indent=2)+'\n')
    validate(output)
    print(f"{output}: {len(copies)} MOS clones, baseline D after CLK {diagnostic['data_after_clock_ps']} ps",flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action',required=True)
    p = actions.add_parser('prepare')
    for name in ('pex','stream','parent','output'):
        p.add_argument(name,type=Path)
    p.add_argument('--drive',type=int,choices=(2,4),default=4)
    p = actions.add_parser('run')
    p.add_argument('folder',type=Path)
    p.add_argument('--timeout',type=int,default=14400)
    args = parser.parse_args()
    if args.action == 'prepare':
        check(args.output.resolve().is_relative_to(ROOT/'build'), 'Fresh build directory required')
        prepare(args.pex.resolve(),args.stream.resolve(),args.parent.resolve(),args.output.resolve(),args.drive)
    else:
        folder = args.folder.resolve()
        info, _ = validate(folder)
        proof = load(folder/'sensitivity.json')
        check(info['diagnostic_sensitivity'] and proof['generator_sha256'] == sha256(Path(__file__)),
              'Sensitivity generator identity mismatch')
        try:
            run(folder,args.timeout,wait_for_lock=True)
        except RuntimeError:
            if not (folder/'audit.json').is_file():
                raise
        audit_internal(folder)

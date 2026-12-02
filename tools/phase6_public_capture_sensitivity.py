#!/usr/bin/env python3
"""Evaluate write-select drive and isolated sense-enable delay on public RC."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase6_public_capture_terminals import cell_boxes, extract_devices, mos_key
from phase6_public_fixture import run, validate
from phase6_public_internal_probe import audit_internal, check, load
from phase6_public_rc_fixture import bind


def prepare(pex, stream, parent, output, drive, delay_r, delay_c):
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

    driver = devices('Xmapped12685')
    sense = devices('Xmapped12837')
    check(len(driver) == 8 and len(sense) == 12 and
          {c[2] for c in driver} >= {'WEb', 'CSb', 'OEb'} and
          sum('Xmapped12724.D' in (c[1], c[3]) for c in driver) == 4,
          'Unexpected write-select or sense cell topology')
    sense_gates = [c for c in sense if c[2] == 'Xmapped12826.Y']
    check(len(sense_gates) == 2 and len({c[5] for c in sense_gates}) == 2,
          'Unexpected sense-enable input topology')
    cards = logical_cards(original)
    by_name = {c.split()[0]:c.split() for c in cards}
    copies = [f'Xwrite_drive_{c[0]}_{i} '+ ' '.join(by_name[c[0]][1:])
              for c in driver for i in range(1, drive)]
    changes = {}
    added = list(copies)
    if delay_r:
        for i, c in enumerate(sense_gates):
            tokens = by_name[c[0]].copy()
            old_gate = tokens[2]
            new_gate = f'sense_delay_{i}'
            check(new_gate not in node_map.values(), 'New node collision')
            tokens[2] = new_gate
            changes[c[0]] = ' '.join(tokens)
            added.extend([f'Rsense_delay_{i} {old_gate} {new_gate} {delay_r:g}',
                          f'Csense_delay_{i} {new_gate} VSS {delay_c:g}f'])
    check(cards[-1].startswith('.ends') and len({c.split()[0] for c in added}) == len(added) and
          not ({c.split()[0] for c in added} & by_name.keys()), 'Added card collision')
    changed = [changes.get(c.split()[0], c) for c in cards[:-1]] + added + [cards[-1]]
    modified = '\n'.join(changed)+'\n'
    check(logical_cards(modified) == changed and
          [c for c in changed[:-len(added)-1] if c.split()[0] not in changes] ==
          [c for c in cards[:-1] if c.split()[0] not in changes], 'Unexpected core card change')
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
                  write_driver_mos=[c[0] for c in driver], added_mos=len(copies),
                  sense_gate_rc_ohm=delay_r, sense_gate_c_ff=delay_c,
                  changed_gate_cards=changes, added_cards=added,
                  scope='Unchanged public stimulus and baseline RC with parallel write-select MOS and optional local sense gate RC delay; no physical equivalence')
    (output/'sensitivity.json').write_text(json.dumps(report,indent=2)+'\n')
    info['inputs']['core.spice'] = report['modified_core_sha256']
    info['inputs']['sensitivity.json'] = sha256(output/'sensitivity.json')
    info['diagnostic_sensitivity'] = dict(report_sha256=info['inputs']['sensitivity.json'],
                                        parent_manifest_sha256=report['parent_manifest_sha256'])
    (output/'manifest.json').write_text(json.dumps(info,indent=2)+'\n')
    validate(output)
    print(f'{output}: {len(copies)} MOS clones, {len(changes)} delayed sense gates',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action',required=True)
    p = actions.add_parser('prepare')
    for name in ('pex','stream','parent','output'):
        p.add_argument(name,type=Path)
    p.add_argument('--drive',type=int,choices=(1,2,4),default=4)
    p.add_argument('--delay-r',type=float,default=0)
    p.add_argument('--delay-c',type=float,default=0)
    p = actions.add_parser('run')
    p.add_argument('folder',type=Path)
    p.add_argument('--timeout',type=int,default=14400)
    args = parser.parse_args()
    if args.action == 'prepare':
        check(args.output.resolve().is_relative_to(ROOT/'build'), 'Fresh build directory required')
        check(0 <= args.delay_r <= 1e6 and 0 <= args.delay_c <= 100 and
              bool(args.delay_r) == bool(args.delay_c) and (args.drive > 1 or args.delay_r > 0),
              'Specify a bounded nonzero sensitivity')
        prepare(args.pex.resolve(),args.stream.resolve(),args.parent.resolve(),args.output.resolve(),
                args.drive,args.delay_r,args.delay_c)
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

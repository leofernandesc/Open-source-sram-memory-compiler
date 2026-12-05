#!/usr/bin/env python3
"""Audit the wordline/sense ordering and test a delayed sense-enable on public RC."""
import argparse
import json
from pathlib import Path
import shutil

import numpy as np

from phase3_rc_extraction import ROOT, logical_cards, sha256
from phase6_public_capture_analysis import edges
from phase6_public_capture_diagnostic_queue import check_pex, verify_attempt
from phase6_public_capture_terminals import cell_boxes, extract_devices, mos_key
from phase6_public_fixture import run, validate
from phase6_public_internal_probe import audit_internal, check, load, read_wave
from phase6_public_rc_fixture import bind


def envelope(wave, indices, start, stop):
    times = [e['time_ns'] for i in indices for e in edges(wave, i, start, stop) if e['upward']]
    check(len(times) == len(indices), 'Expected one rising crossing per terminal')
    return [min(times), max(times)]


def timing(folder):
    info, plan = validate(folder)
    probes = load(folder/'internal_probes.json')
    receipt = load(folder/'receipt.json')
    internal = load(folder/'internal_audit.json')
    check(receipt['returncode']==0 and receipt['manifest_sha256']==internal['manifest_sha256']==sha256(folder/'manifest.json') and
          internal['public_audit_sha256']==sha256(folder/'audit.json') and
          receipt['waveform_sha256']==sha256(folder/'waveform.dat'), 'Waveform provenance mismatch')
    for name, digest in internal['artifacts'].items():
        check(sha256(folder/name)==digest, f'Changed waveform artifact {name}')
    w = read_wave(folder/'internal.dat',probes['vectors'])
    pub = read_wave(folder/'waveform.dat',plan['vectors'])
    check(np.array_equal(w[:,0],pub[:,0]), 'Waveform timebase mismatch')
    cols = {v:i for i,v in enumerate(probes['vectors'],1)}
    read, = [c for c in plan['cycles'] if c['operation']=='read']
    start, stop = read['rise_ns'], read['sample_end_ns']
    wl = envelope(pub,plan['row_groups'][read['address']],start,stop)
    sclk = envelope(w,[cols[v] for v in probes['controls']['SCLK']['vectors']],start,stop)
    def values(wave,indices,t):
        return [float(np.interp(t*1e-9,wave[:,0],wave[:,i])) for i in indices]
    ts = sorted(set([*sclk,*wl,start+7.5,start+8,start+9]))
    results = []
    for b in probes['bits']:
        expected = (read['expected']>>b['bit'])&1
        samples = []
        for t in ts:
            groups = {n:values(w,[cols[v] for v in b['groups'][n]['vectors']],t) for n in
                      ('BL_access','BLB_access','BL_peripheral','BLB_peripheral','SENSE_OUTPUT')}
            diff = float(np.mean(groups['BL_peripheral'])-np.mean(groups['BLB_peripheral']))
            samples.append(dict(time_ns=t, groups_v=groups, expected_signed_differential_v=diff if expected else -diff,
                                wl_v=values(pub,plan['row_groups'][read['address']],t)))
        results.append(dict(bit=b['bit'],expected=expected,samples=samples))
    return dict(status='DIAGNOSTIC_ONLY',qualification='NOT_CHARACTERIZED',row=read['address'],
                wl_rise_ns=wl,sclk_rise_ns=sclk,wl_to_sclk_ns=[sclk[0]-wl[1],sclk[1]-wl[0]],
                manifest_sha256=sha256(folder/'manifest.json'),receipt_sha256=sha256(folder/'receipt.json'),
                internal_audit_sha256=sha256(folder/'internal_audit.json'),bits=results)


def prepare(pex, stream, parent, output, resistance, capacitance):
    info, plan = validate(parent)
    proof = check_pex(pex,stream)
    verified = verify_attempt(parent,pex,info['corner'],7)
    check(info['depth']==8 and info['corner']=='TT' and verified['state']=='FAIL_PUBLIC_RC', 'Expected baseline TT failure')
    diagnostic = timing(parent)
    check(diagnostic['wl_to_sclk_ns'][1]<0, 'Expected early sense activation')
    check(all(next(s for s in b['samples'] if s['time_ns']==58)['expected_signed_differential_v']>.5 for b in diagnostic['bits']), 'Expected valid differential after wordline')
    rc = (pex/'rc_restored.spice').read_text()
    original, node_map, _ = bind(rc,8)
    check(original==(parent/'core.spice').read_text() and node_map==load(parent/'probe_map.json')['nodes'], 'RC binding mismatch')
    net = load(parent/'internal_probes.json')['controls']['SENSE_DELAY']['c_only_net']
    cap = [c.split() for c in logical_cards((pex/'c_only_restored.spice').read_text()) if c.startswith('X')]
    gates = [c for c in cap if c[2]==net]
    check(len(gates)==2 and len({c[5] for c in gates})==2, 'Expected complementary sense-enable gate pair')
    box = cell_boxes(stream)['Xmapped12837']
    ext = extract_devices((pex/'phase3_rc_flat.ext').read_text())
    for c in gates:
        k = mos_key(c)
        positions = [p for p in ext[k[:-2]] if p[2:]==k[-2:]]
        check(len(positions)==1 and box[0]<=positions[0][0]*.005<box[2] and box[1]<=positions[0][1]*.005<box[3], 'Gate outside sense-enable cell')
    cards = logical_cards(original)
    by_name = {c.split()[0]:c.split() for c in cards}
    rc_cards = {c.split()[0]:c.split() for c in logical_cards(rc) if c.startswith('X')}
    changes, added = {}, []
    for i,c in enumerate(gates):
        tokens = by_name[c[0]].copy()
        check(tokens[2]==node_map[rc_cards[c[0]][2]], 'Gate terminal mismatch')
        old = tokens[2]
        new = f'sense_timing_delay_{i}'
        check(new not in node_map.values(), 'New node collision')
        tokens[2] = new
        changes[c[0]] = ' '.join(tokens)
        added.extend([f'Rsense_timing_{i} {old} {new} {resistance:g}',f'Csense_timing_{i} {new} VSS {capacitance:g}f'])
    check(cards[-1].startswith('.ends') and not ({c.split()[0] for c in added}&by_name.keys()), 'Added card collision')
    changed = [changes.get(c.split()[0],c) for c in cards[:-1]]+added+[cards[-1]]
    modified = '\n'.join(changed)+'\n'
    check(logical_cards(modified)==changed, 'Invalid modified cards')
    output.mkdir(parents=True,exist_ok=False)
    for name in info['inputs']:
        if name!='core.spice':
            shutil.copyfile(parent/name,output/name)
    (output/'core.spice').write_text(modified)
    report = dict(status='DIAGNOSTIC_ONLY',qualification='NOT_CHARACTERIZED',parent_manifest_sha256=sha256(parent/'manifest.json'),
                  original_core_sha256=sha256(parent/'core.spice'),modified_core_sha256=sha256(output/'core.spice'),
                  generator_sha256=sha256(Path(__file__)),pex_manifest_sha256=sha256(pex/'manifest.json'),
                  stream_receipt_sha256=sha256(stream/'results.json'),sense_gate_rc_ohm=resistance,sense_gate_c_ff=capacitance,
                  changed_gate_cards=changes,added_cards=added,baseline_timing=diagnostic,
                  scope='Local diagnostic RC delay on the two sense-enable AND inputs; unchanged public stimulus and all baseline extracted RC elements; no physical equivalence')
    (output/'sensitivity.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    info['inputs']['core.spice']=report['modified_core_sha256']
    info['inputs']['sensitivity.json']=sha256(output/'sensitivity.json')
    info['diagnostic_sensitivity']=dict(report_sha256=info['inputs']['sensitivity.json'],parent_manifest_sha256=report['parent_manifest_sha256'])
    (output/'manifest.json').write_text(json.dumps(info,indent=2)+'\n')
    validate(output)
    print('Prepared',output,'baseline WL/SCLK',diagnostic['wl_rise_ns'],diagnostic['sclk_rise_ns'],'manifest',sha256(output/'manifest.json'),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    a=sub.add_parser('prepare')
    for n in ('pex','stream','parent','output'):
        a.add_argument(n,type=Path)
    a.add_argument('--resistance',type=float,default=60000)
    a.add_argument('--capacitance',type=float,default=30)
    b=sub.add_parser('run')
    b.add_argument('output',type=Path)
    args=p.parse_args()
    out=args.output.resolve()
    check(out.is_relative_to(ROOT/'build'),'Fresh build destination required')
    if args.action=='prepare':
        check(0<args.resistance<=1e6 and 0<args.capacitance<=100,'Bounded delay required')
        prepare(args.pex.resolve(),args.stream.resolve(),args.parent.resolve(),out,args.resistance,args.capacitance)
    else:
        info,_=validate(out)
        check(info['diagnostic_sensitivity'] and load(out/'sensitivity.json')['generator_sha256']==sha256(Path(__file__)),'Generator identity mismatch')
        try:
            run(out,14400,wait_for_lock=True)
        except RuntimeError:
            if not (out/'audit.json').is_file():
                raise
        audit_internal(out)
        result=timing(out)
        with (out/'sense_timing_audit.json').open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
            f.write('\n')
        print('WL to SCLK',result['wl_to_sclk_ns'],'report',sha256(out/'sense_timing_audit.json'),flush=True)
        raise SystemExit(0 if load(out/'audit.json')['status']=='PASS_PUBLIC_RC_SENSITIVITY_DIAGNOSTIC' else 1)

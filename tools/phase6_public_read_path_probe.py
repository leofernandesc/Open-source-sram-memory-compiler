#!/usr/bin/env python3
"""Instrument the real read-select ECO RC fixture before its first simulation."""
import argparse
import json
from pathlib import Path
import re

import numpy as np

from phase3_rc_extraction import ROOT, sha256
from phase6_public_capture_analysis import capture, crossing_group
from phase6_public_capture_diagnostic_queue import check_pex, verify_attempt
from phase6_public_capture_terminals import bounds
from phase6_public_fixture import run, validate
from phase6_public_internal_analysis import state, window, clock_edges, samples_at
from phase6_public_internal_probe import audit_internal, check, load, read_wave, resolve_probes
from phase6_public_rc_fixture import prepare as prepare_rc


def prepare(pex, stream, output, corner, row):
    proof = check_pex(pex, stream)
    check(proof['rows'] == 8 and 0 <= row < 8, 'Expected 8-row capture ECO')
    rc_name = 'rc_restored.spice' if 'rc_restored.spice' in proof['artifacts'] else 'extracted_rc.spice'
    cap_name = 'c_only_restored.spice' if 'c_only_restored.spice' in proof['artifacts'] else 'c_only.spice'
    rc = (pex/rc_name).read_text()
    cap = (pex/cap_name).read_text()
    ext = (pex/'phase3_rc_flat.ext').read_text()
    prepare_rc(pex, output, corner, [row], 'klu', True, True, True)
    info, plan = validate(output)
    nodes = load(output/'probe_map.json')['nodes']
    args = (rc, cap, ext, 8, row, proof['raw_extraction']['mos'], nodes)
    bits = resolve_probes(*args, capture=True)
    controls, = resolve_probes(*args, control_eco8=True)
    vectors = sorted({v for b in [*bits, controls] for g in b['groups'].values()
                      for v in g['vectors']})
    deck = (output/'bench.spice').read_text()
    deck = re.sub(r'(?m)^\.save .*$', lambda m: ' '.join(dict.fromkeys(m[0].split()+vectors)), deck)
    for name in [c['file'] for c in plan['checkpoints']]+['waveform.dat']:
        target = 'internal.dat' if name == 'waveform.dat' else 'internal_'+name
        deck, count = re.subn(r'(?m)^wrdata '+re.escape(name)+r' .*$',
                              lambda m: m[0]+'\nwrdata '+target+' '+' '.join(vectors), deck)
        check(count == 1, f'Missing waveform command {name}')
    (output/'bench.spice').write_text(deck)
    probes = dict(status='DIAGNOSTIC_ONLY', row=row, bits=bits, vectors=vectors,
                  controls=controls['groups'], control_eco8=False,
                  source_pex_sha256=sha256(pex/'manifest.json'),
                  source_stream_sha256=sha256(stream/'results.json'))
    (output/'internal_probes.json').write_text(json.dumps(probes,indent=2)+'\n')
    info.update(inputs={n:sha256(output/n) for n in [*info['inputs'],'internal_probes.json']},
                internal_diagnostic=True, internal_generator_sha256=sha256(Path(__file__)))
    (output/'manifest.json').write_text(json.dumps(info,indent=2)+'\n')
    validate(output)
    print(f'{output}: {len(bits)} bit paths and {len(vectors)} internal vectors',flush=True)


def report(pex, stream, folder):
    info, plan = validate(folder)
    probes = load(folder/'internal_probes.json')
    check_pex(pex, stream)
    check(probes['source_pex_sha256']==sha256(pex/'manifest.json') and
          probes['source_stream_sha256']==sha256(stream/'results.json') and
          info['internal_generator_sha256']==sha256(Path(__file__)), 'Source identity mismatch')
    verified = verify_attempt(folder, pex, info['corner'], probes['row'])
    check(verified['simulator_exit']==0, 'Simulation did not complete')
    internal = load(folder/'internal_audit.json')
    check(internal['manifest_sha256']==sha256(folder/'manifest.json') and
          internal['public_audit_sha256']==sha256(folder/'audit.json'), 'Internal audit mismatch')
    for name, digest in internal['artifacts'].items():
        check(sha256(folder/name)==digest, f'Internal artifact mismatch: {name}')
    wave = read_wave(folder/'internal.dat', probes['vectors'])
    public = read_wave(folder/'waveform.dat', plan['vectors'])
    check(np.array_equal(wave[:,0],public[:,0]), 'Internal/public timebase mismatch')
    columns = {v:i for i,v in enumerate(probes['vectors'],1)}
    write, = [c for c in plan['cycles'] if c['operation']=='write']
    read, = [c for c in plan['cycles'] if c['operation']=='read']
    check(write['address']==read['address']==probes['row'] and write['expected']==read['expected'],
          'Unexpected diagnostic sequence')
    intervals = dict(after_write=(write['sample_start_ns'],write['sample_end_ns']),
                     before_read=(read['rise_ns']-1,read['rise_ns']-.25),
                     after_read=(read['sample_start_ns'],read['sample_end_ns']))
    windows = {name:window(wave,*interval) for name,interval in intervals.items()}
    results = []
    for bit in probes['bits']:
        b = bit['bit']
        groups = bit['groups']
        expected = (read['expected']>>b)&1
        states = {name:state(wave,columns,bit,indices) for name,indices in windows.items()}
        data = public[windows['after_read'],3+b]
        output = 1 if data.min()>=1.44 else 0 if data.max()<=.36 else None
        if states['after_write']['value'] != expected:
            stage = 'WRITE_STATE_NOT_PROVEN'
        elif states['before_read']['value'] != expected:
            stage = 'RETENTION_BEFORE_READ_NOT_PROVEN'
        elif states['after_read']['value'] != expected:
            stage = 'READ_STATE_NOT_PROVEN'
        elif output != expected:
            stage = 'READ_OUTPUT_MISMATCH_WITH_STORED_STATE'
        else:
            stage = 'OBSERVED_CORRECT'
        wc = capture(wave,columns,groups,'WRITE_CAPTURE_CLK',
                     ('INPUT_PORT','WRITE_CAPTURE_D','WRITE_CAPTURE_SELECT','WRITE_DATA'),
                     write['rise_ns']-2,write['rise_ns']+8)
        rc = capture(wave,columns,groups,'READ_CAPTURE_CLK',
                     ('SENSE_OUTPUT','READ_CAPTURE_D','READ_CAPTURE_SELECT','READ_CAPTURE_Q','OUTPUT_ENABLE_B'),
                     read['rise_ns']+2,read['rise_ns']+15)
        sense = [dict(time_ns=t,signals=samples_at(wave,columns,bit,t))
                 for t in clock_edges(wave,columns,bit,read['rise_ns'],read['sample_start_ns'])]
        results.append(dict(bit=b,expected=expected,states=states,public_output=output,
                            public_output_v=[float(data.min()),float(data.max())],stage=stage,
                            write_capture=wc,read_capture=rc,sense_edges=sense,
                            read_q_after=bounds(wave,columns,groups['READ_CAPTURE_Q'],*intervals['after_read'])))
        print(b,expected,output,stage,flush=True)
    controls = {name:dict(crossings=crossing_group(wave,columns,g,read['rise_ns']-3,read['sample_end_ns']),
                          after_clock=bounds(wave,columns,g,read['rise_ns']+1,read['rise_ns']+9))
                for name,g in probes['controls'].items()}
    proof = dict(status='DIAGNOSTIC_ONLY',qualification='NOT_CHARACTERIZED',verified=verified,
                 intervals_ns=intervals,row=probes['row'],bits=results,controls=controls,
                 manifest_sha256=sha256(folder/'manifest.json'),
                 internal_audit_sha256=sha256(folder/'internal_audit.json'),
                 runner_sha256=sha256(Path(__file__)))
    with (folder/'read_path_audit.json').open('x') as out:
        json.dump(proof,out,indent=2,allow_nan=False)
        out.write('\n')
    return verified['state']=='PASS_PUBLIC_RC' and all(b['stage']=='OBSERVED_CORRECT' for b in results)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    actions=parser.add_subparsers(dest='action',required=True)
    for action in ('prepare','run'):
        p=actions.add_parser(action)
        for name in ('pex','stream','folder'):
            p.add_argument(name,type=Path)
        if action=='prepare':
            p.add_argument('corner',choices=('TT','SS','FF'))
            p.add_argument('row',type=int)
        else:
            p.add_argument('--timeout',type=int,default=14400)
    args=parser.parse_args()
    pex,stream,folder=(getattr(args,k).resolve() for k in ('pex','stream','folder'))
    check(folder.is_relative_to(ROOT/'build'), 'Fresh build path required')
    if args.action=='prepare':
        prepare(pex,stream,folder,args.corner,args.row)
    else:
        try:
            run(folder,args.timeout,wait_for_lock=True)
        except RuntimeError:
            if not (folder/'audit.json').is_file():
                raise
        audit_internal(folder)
        raise SystemExit(0 if report(pex,stream,folder) else 1)

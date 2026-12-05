#!/usr/bin/env python3
"""Audit observed capture margins on an instrumented public read-path waveform."""
import argparse
import json
from pathlib import Path

from phase3_p5_internal_timing import Signal
from phase3_rc_extraction import sha256
from phase6_public_capture_analysis import edges
from phase6_public_fixture import validate
from phase6_public_internal_probe import check, load, read_wave
from phase6_public_sense_timing_sensitivity import timing


def report(folder):
    sense = timing(folder)
    info, plan = validate(folder)
    probes = load(folder/'internal_probes.json')
    wave = read_wave(folder/'internal.dat', probes['vectors'])
    columns = {v:i for i,v in enumerate(probes['vectors'], 1)}
    times = wave[:,0]*1e9
    read, = [c for c in plan['cycles'] if c['operation']=='read']
    start, stop = read['rise_ns'], read['sample_end_ns']
    results = []
    for bit in probes['bits']:
        expected = (read['expected'] >> bit['bit']) & 1
        groups = bit['groups']
        clocks = {v:[e['time_ns'] for e in edges(wave,columns[v],start+2,stop) if e['upward']]
                  for v in groups['READ_CAPTURE_CLK']['vectors']}
        if any(len(t)!=1 for t in clocks.values()):
            results.append(dict(bit=bit['bit'],expected=expected,status='CLOCK_UNRESOLVED',clock_crossings_ns=clocks))
            continue
        first = min(t[0] for t in clocks.values())
        last = max(t[0] for t in clocks.values())
        observations = {}
        for name in ('SENSE_OUTPUT','READ_CAPTURE_D'):
            terminals = {}
            for v in groups[name]['vectors']:
                trace = Signal(times,wave[:,columns[v]])
                threshold = 1.44 if expected else .36
                valid = trace.at(first) >= threshold if expected else trace.at(first) <= threshold
                if not valid:
                    terminals[v] = dict(status='INVALID_AT_FIRST_CAPTURE',voltage_v=float(trace.at(first)))
                    continue
                envelope = trace.envelope(start,first,stop,expected)
                if envelope['valid_through_ns'] < last:
                    terminals[v] = dict(status='INVALID_DURING_CAPTURE',**envelope)
                    continue
                terminals[v] = dict(status='OBSERVED_VALID',**envelope,
                                    hold_from_last_capture_ns=envelope['valid_through_ns']-last)
            complete = all(t['status']=='OBSERVED_VALID' for t in terminals.values())
            observations[name] = dict(status='OBSERVED_VALID' if complete else 'INVALID_OR_UNRESOLVED',
                min_setup_ns=min(t['setup_envelope_ns'] for t in terminals.values()) if complete else None,
                min_hold_ns=min(t['hold_from_last_capture_ns'] for t in terminals.values()) if complete else None,
                endpoints=terminals)
        results.append(dict(bit=bit['bit'],expected=expected,clock_envelope_ns=[first,last],
                            status=observations['READ_CAPTURE_D']['status'],groups=observations))
    check(len(results)==8, 'Missing read lanes')
    return dict(status='DIAGNOSTIC_ONLY',qualification='NOT_CHARACTERIZED',signoff_achieved=False,
                method='Conservative all-MOS-terminal validity envelope around local capture clock 50% crossings, using 20/80% levels. Censored endpoints are observation bounds; observed margins are not swept setup/hold constraints.',
                corner=info['corner'],row=read['address'],manifest_sha256=sha256(folder/'manifest.json'),
                receipt_sha256=sha256(folder/'receipt.json'),internal_audit_sha256=sha256(folder/'internal_audit.json'),
                generator_sha256=sha256(Path(__file__)),sense_order_ns=sense['wl_to_sclk_ns'],
                valid_read_bits=sum(b['status']=='OBSERVED_VALID' for b in results),bits=results)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    result=report(args.folder)
    with args.output.open('x') as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write('\n')
    print(result['corner'],result['row'],result['valid_read_bits'],'/8 valid at capture',sha256(args.output),flush=True)

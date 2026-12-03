#!/usr/bin/env python3
"""Screen physical HD write drivers and delay chains with schematic fanout."""
from __future__ import annotations

import argparse
import fcntl
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

from phase6_public_candidate import ROOT, make_core, sha
from phase6_public_capture_candidate import definition, pdk_definition, DELAYS, DRIVERS, HD_SHA, PREFIX
from run_phase3_snm import model_config


def fixture(corner, selection=None, load_mode="real"):
    core = make_core(8)
    native = ['inv_1', 'and2_4', 'or2_1', 'mux2_1', 'dfxtp_1', 'buf_1']
    definitions = [definition(core, PREFIX + cell) for cell in native]
    definitions += [definition(core, cell) for cell in ('sense_amp', 'strongarm_tt_v0')]
    definitions += [pdk_definition(cell) for cell in (*DRIVERS, *DELAYS)]
    lines = ['* Isolated HD capture cell pilot with eight-column gate fanout',
             f'.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" {corner.lower()}',
             '.temp 27', '.options method=gear reltol=1e-4 vabstol=1e-8 iabstol=1e-12',
             'VVDD VDD 0 1.8', 'VWE WEb 0 PULSE(1.8 0 2n 50p 50p 6n 20n)',
             'VCLK CLK 0 PULSE(0 1.8 4n 50p 50p 2n 20n)',
             'VIN n178 0 PULSE(1.8 0 2n 50p 50p 6n 20n)',
             'VBL BL 0 1.8', 'VBLB BLB 0 1.65', *definitions]
    if load_mode not in ('real', 'gate-only'):
        raise ValueError('Unsupported pilot loading')
    measurements = []
    headers = {}
    for definition_text in definitions:
        header = definition_text.splitlines()[0].split()
        headers[header[1]] = header[2:]
    def cell(name, pins, kind):
        if len(pins) != len(headers[PREFIX + kind]):
            raise ValueError(f'Unexpected {kind} terminal count')
        lines.append('X' + name + ' ' + ' '.join(pins) + ' ' + PREFIX + kind)
    def measure(tag, source, node):
        for direction, edge in [('rise', 'fall'), ('fall', 'rise')]:
            name = f'{tag}_{direction}'
            lines.append(f'.meas tran {name} TRIG v({source}) VAL=0.9 {edge}=1 TARG v({node}) VAL=0.9 {direction}=1')
            measurements.append(name)
    for i, driver in enumerate(DRIVERS):
        tag = f'w{i}'
        if selection is not None and selection != tag:
            continue
        node = tag + '_out'
        cell(tag, ['WEb', '0', 'VDD', '0', '0', 'VDD', 'VDD', node], driver)
        for bit in range(8):
            cell(f'{tag}_mux{bit}', ['0', 'VDD', node, '0', '0', 'VDD', 'VDD', f'{tag}_m{bit}'], 'mux2_1')
        cell(tag+'_ff', ['CLK', node, '0', '0', 'VDD', 'VDD', tag+'_q'], 'dfxtp_1')
        measure(tag, 'WEb', node)
    chains = [('baseline', 0)] + [(delay, stages) for delay in DELAYS for stages in (1,2,3)]
    for i, (delay, stages) in enumerate(chains):
        tag = f's{i}'
        if selection is not None and selection != tag:
            continue
        previous = tag+'_inv'
        cell(tag+'_inv', ['n178', '0', '0', 'VDD', 'VDD', previous], 'inv_1')
        cell(tag+'_pre', ['0', previous, '0', '0', 'VDD', 'VDD', tag+'_pre'], 'or2_1')
        for stage in range(stages):
            node = f'{tag}_d{stage}'
            cell(node, [previous, '0', '0', 'VDD', 'VDD', node], delay)
            previous = node
        out = tag+'_out'
        cell(tag+'_and', ['VDD', previous, '0', '0', 'VDD', 'VDD', out], 'and2_4')
        for bit in range(8):
            a, b = f'{tag}_sa{bit}', f'{tag}_sb{bit}'
            if load_mode == 'gate-only':
                # Retain the actual SCLK MOS devices as a static gate-load screen.
                # Source/drain at the bulk rail excludes sense regeneration/Miller effects.
                kind = 'strongarm_tt_v0' if bit in (3,6,7) else 'sense_amp'
                source = definition(core,kind)
                devices = [line.split() for line in source.splitlines()
                           if line.startswith('X') and line.split()[2] == 'SCLK']
                if len(devices) != (5 if bit in (3,6,7) else 3):
                    raise ValueError(f'Unexpected {kind} SCLK load')
                for j, card in enumerate(devices):
                    rail = 'VDD' if '__pfet_' in card[5] else '0'
                    lines.append(' '.join([f'X{a}_gate{j}',rail,out,rail,rail,*card[5:]]))
            elif bit in (3,6,7):
                lines.append(f'X{a} BL BLB {out} VDD 0 {a} {b} strongarm_tt_v0')
                for n in (a,b):
                    cell(n+'_buf', [n, '0', '0', 'VDD', 'VDD', n+'_q'], 'buf_1')
            else:
                lines.append(f'X{a} VDD 0 BL BLB {out} {a} {b} sense_amp')
        measure(tag, 'n178', out)
        measure(tag+'_pre', 'n178', tag+'_pre')
    if not measurements:
        raise ValueError(f'Unknown selection {selection}')
    lines += ['.tran 10p 12n 0 25p', '.end']
    return '\n'.join(lines)+'\n', measurements, chains


def run(output):
    output.mkdir(parents=True, exist_ok=False)
    binary = Path(shutil.which('ngspice'))
    record = dict(status='RUNNING', scope='SCHEMATIC_FANOUT_PILOT', qualification='NOT_CHARACTERIZED',
                  generator_sha256=sha(Path(__file__)), hd_spice_sha256=HD_SHA,
                  ngspice_sha256=sha(binary), models=model_config({'cases':[{'corner':c} for c in ('tt','ss','ff')]}),
                  drivers=DRIVERS, cases={})
    manifest = output/'manifest.json'
    manifest.write_text(json.dumps(record, indent=2)+'\n')
    for corner in ('TT','SS','FF'):
        case = output/corner
        case.mkdir()
        bench, expected, chains = fixture(corner)
        (case/'bench.spice').write_text(bench)
        command = [str(binary), '-n', '-b', 'bench.spice']
        with (case/'ngspice.log').open('wb') as log:
            result = subprocess.run(command, cwd=case, stdout=log, stderr=subprocess.STDOUT, timeout=1800)
        (case/'exitcode.txt').write_text(f'{result.returncode}\n')
        text = (case/'ngspice.log').read_text(errors='replace')
        measurements = {}
        for name in expected:
            found = re.findall(rf'(?mi)^\s*{name}\s*=\s*([-+\d.eE]+)\s', text)
            if len(found)==1:
                value = float(found[0])*1e12
                if math.isfinite(value) and value > 0:
                    measurements[name] = value
        passed = result.returncode==0 and set(measurements)==set(expected)
        audit = dict(status='PASS_PILOT_MEASUREMENTS' if passed else 'FAIL', corner=corner,
                     exitcode=result.returncode, command=command, expected_measurements=len(expected),
                     missing=sorted(set(expected)-set(measurements)), measurements_ps=measurements,
                     chains=chains, qualification='NOT_CHARACTERIZED',
                     hashes={name:sha(case/name) for name in ('bench.spice','ngspice.log','exitcode.txt')})
        (case/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
        record['cases'][corner] = dict(status=audit['status'], audit_sha256=sha(case/'audit.json'))
        manifest.write_text(json.dumps(record, indent=2)+'\n')
        print(corner, audit['status'], len(measurements), '/', len(expected), flush=True)
    record['status'] = 'PASS_PILOT_MEASUREMENTS' if all(c['status']=='PASS_PILOT_MEASUREMENTS' for c in record['cases'].values()) else 'FAIL'
    manifest.write_text(json.dumps(record, indent=2)+'\n')
    return int(record['status']=='FAIL')


def atomic_json(path, data):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
    temporary.replace(path)


def case_measurements(case, expected, returncode, error):
    text = (case/'ngspice.log').read_text(errors='replace')
    measurements = {}
    for name in expected:
        found = re.findall(rf'(?mi)^\s*{name}\s*=\s*([-+\d.eE]+)\s', text)
        if len(found) == 1:
            value = float(found[0])*1e12
            if math.isfinite(value) and value > 0:
                measurements[name] = value
    rows = re.findall(r'(?m)^No\. of Data Rows\s*:\s*([1-9]\d*)\s*$', text)
    totals = [re.findall(r'(?m)^Total ' + label + r' time \(seconds\)\s*=\s*([-+\d.eE]+)\s*$', text)
              for label in ('analysis', 'elapsed')]
    complete = (len(rows) == 1 and int(rows[0]) > 1
                and 'Measurements for Transient Analysis' in text
                and all(len(values) == 1 and math.isfinite(float(values[0]))
                        and float(values[0]) >= 0 for values in totals)
                and not re.search(r'(?mi)^\s*(?:Error:|Fatal:|.*analysis aborted)', text))
    passed = returncode == 0 and error is None and complete and set(measurements) == set(expected)
    return dict(status='PASS_PILOT_MEASUREMENTS' if passed else 'FAIL',
                exitcode=returncode,error=error,expected_measurements=len(expected),
                missing=sorted(set(expected)-set(measurements)),measurements_ps=measurements,
                qualification='NOT_CHARACTERIZED')


def run_split(output, corners, selections, timeout, prepare_only=False):
    output.mkdir(parents=True,exist_ok=True)
    binary = Path(shutil.which('ngspice'))
    identity = dict(scope='ISOLATED_SCHEMATIC_FANOUT_PILOT', qualification='NOT_CHARACTERIZED',
                    signoff_achieved=False, generator_sha256=sha(Path(__file__)),
                    hd_spice_sha256=HD_SHA, ngspice_sha256=sha(binary),
                    models=model_config({'cases':[{'corner':c.lower()} for c in corners]}),
                    corners=corners, selections=selections, timeout_seconds=timeout)
    manifest = output/'manifest.json'
    with (output/'.queue.lock').open('a') as queue_lock:
        fcntl.flock(queue_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if manifest.exists():
            record = json.loads(manifest.read_text())
            if any(record.get(k) != v for k,v in identity.items()):
                raise ValueError('Pilot campaign identity changed')
        else:
            record = dict(**identity,status='PREPARED',cases={})
        atomic_json(manifest,record)
        for corner in corners:
            for selection in selections:
                name = f'{corner}_{selection}'
                for mode in ('real','gate-only'):
                    if mode == 'gate-only':
                        previous = record['cases'].get(name+'_real',{})
                        if not selection.startswith('s') or previous.get('status') != 'FAIL':
                            break
                    key = name+'_'+mode
                    case = output/key
                    bench, expected, _ = fixture(corner,selection,mode)
                    if not case.exists():
                        case.mkdir()
                        (case/'bench.spice').write_text(bench)
                    if (case/'bench.spice').read_text() != bench:
                        raise ValueError(f'Pilot deck changed: {case}')
                    preflight = dict(corner=corner,selection=selection,load_mode=mode,
                                     bench_sha256=sha(case/'bench.spice'), expected=expected,
                                     command=[str(binary),'-n','-b','bench.spice'])
                    pre = case/'preflight.json'
                    if not pre.exists():
                        atomic_json(pre,preflight)
                    if json.loads(pre.read_text()) != preflight:
                        raise ValueError(f'Pilot preflight changed: {case}')
                    audit_path = case/'audit.json'
                    if audit_path.exists():
                        prior = json.loads(audit_path.read_text())
                        replay = case_measurements(case,expected,prior['exitcode'],prior['error'])
                        if (any(prior.get(k) != v for k,v in replay.items())
                                or prior['preflight_sha256'] != sha(pre)
                                or any(sha(case/n)!=digest for n,digest in prior['hashes'].items())):
                            raise ValueError(f'Pilot audit changed: {case}')
                    elif prepare_only:
                        record['cases'][key] = dict(status='PREPARED',preflight_sha256=sha(pre))
                        atomic_json(manifest,record)
                        continue
                    elif (case/'ngspice.log').exists():
                        record['cases'][key] = dict(status='UNSETTLED_ATTEMPT',preflight_sha256=sha(pre))
                        atomic_json(manifest,record)
                        continue
                    else:
                        with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
                            fcntl.flock(lock,fcntl.LOCK_EX)
                            with (case/'ngspice.log').open('xb') as log:
                                try:
                                    result = subprocess.run(preflight['command'],cwd=case,
                                                            stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
                                    code,error = result.returncode,None
                                except subprocess.TimeoutExpired:
                                    code,error = None,'TimeoutExpired'
                            prior = case_measurements(case,expected,code,error)
                            prior.update(preflight_sha256=sha(pre),load_mode=mode,
                                         hashes={n:sha(case/n) for n in ('bench.spice','ngspice.log')})
                            atomic_json(audit_path,prior)
                    record['cases'][key] = dict(status=prior['status'],audit_sha256=sha(audit_path),
                                                load_mode=mode,exitcode=prior['exitcode'])
                    atomic_json(manifest,record)
                    print(key,prior['status'],len(prior['measurements_ps']),'/',len(expected),flush=True)
                    if prior['status'] == 'PASS_PILOT_MEASUREMENTS':
                        break
        record['status'] = 'PREPARED' if prepare_only else (
            'PASS_PILOT_MEASUREMENTS' if all(
                record['cases'].get(f'{c}_{s}_real',{}).get('status') == 'PASS_PILOT_MEASUREMENTS'
                for c in corners for s in selections) else 'PILOT_INCOMPLETE')
        atomic_json(manifest,record)
        return int(record['status'] == 'PILOT_INCOMPLETE')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--split', action='store_true')
    parser.add_argument('--corners', nargs='+', choices=('TT','SS','FF'), default=['TT','SS','FF'])
    parser.add_argument('--cases', nargs='+', default=[*(f'w{i}' for i in range(3)),
                                                         *(f's{i}' for i in range(22))])
    parser.add_argument('--timeout', type=int, default=180)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to(ROOT/'build'):
        parser.error('Fresh output under build required')
    if args.split:
        if len(set(args.cases)) != len(args.cases) or len(set(args.corners)) != len(args.corners):
            parser.error('Duplicate split cases/corners')
        raise SystemExit(run_split(args.output.resolve(),args.corners,args.cases,args.timeout,args.prepare_only))
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raise SystemExit(run(args.output.resolve()))

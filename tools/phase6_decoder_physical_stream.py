#!/usr/bin/env python3
"""Reimport dimensioned decoder and verify hierarchy, full DRC and LVS."""
from __future__ import annotations

import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

import gdstk
from phase6_array_physical import receipt
from phase6_decoder_electrical import circuit
from run_direct_abutment import ROOT, RC, SETUP, WIDTH, HEIGHT, normal_mos, run, sha


def check(source, output):
    native = json.loads((source/'results.json').read_text())
    if native['status'] != 'PASS_NATIVE_DECODER':
        raise ValueError('Native decoder verification required')
    for name, digest in native['artifacts'].items():
        if sha(source/name) != digest:
            raise ValueError(f'Native artifact changed: {name}')
    rows = native['depth']
    top = f'decoder_{rows}'
    gds = source/(top+'.gds')
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status='FAIL',rows=rows,scope=native['scope'],source_receipt_sha256=sha(source/'results.json'),gds_sha256=sha(gds))
    build = Path(tempfile.mkdtemp(prefix='decoder-stream-',dir=ROOT/'build/direct_abutment'))
    try:
        lib = gdstk.read_gds(gds)
        tops = lib.top_level()
        if len(tops) != 1 or tops[0].name != top:
            raise ValueError('Unexpected stream top')
        cell = tops[0]
        points = [('row_decoder',0,0)]
        for index,line in enumerate(line for line in circuit(rows).splitlines()[2:] if line.startswith('X')):
            fields=line.split()
            kind='p' if '__pfet_' in fields[5] else 'n'
            width=int(float(re.search(r'\bW=([\d.]+)',line,re.I)[1]))
            x, y = 24000 + index*2400, 0
            if native.get('placement') == 'row_slices':
                bits = rows.bit_length() - 3
                function, number, polarity, ordinal = re.fullmatch(
                    r'X([HGR])(\d+)([PN])(\d*)', fields[0]).groups()
                number = int(number)
                if function == 'H':
                    band, fanin = number - 2, 0
                elif function == 'G':
                    band, fanin = bits + number, bits + 1
                else:
                    band, fanin = bits + rows//4 + number, 2
                column = (int(ordinal) + (fanin if polarity == 'N' else 0)
                          if ordinal else 2*fanin + (polarity == 'N'))
                x, y = 1400*column, 12000 + 5000*band
            points.append((f'decoder_mos_{kind}{width}',x,y))
        expected = Counter((name,round(x*.005,6),round(y*.005,6)) for name,x,y in points)
        actual = Counter()
        for ref in cell.references:
            if ref.rotation or ref.x_reflection or ref.magnification != 1:
                raise ValueError('Unexpected stream transform')
            actual[(ref.cell_name,*[round(x,6) for x in ref.origin])] += 1
        if expected != actual:
            raise ValueError(f'Instance placement differs: missing {expected-actual}; extra {actual-expected}')
        result.update(bbox_um=cell.bounding_box(),instances=dict(Counter(ref.cell_name for ref in cell.references)))
        commands = f'''gds read {gds}
load {top}
select top cell
expand
flatten stream_flat
load stream_flat
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "STREAM_DRC=[llength [drc listall why]]"
puts "STREAM_DETAILS=[drc listall why]"
save stream_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o {output}/stream_extracted.spice
quit -noprompt
'''
        (output/'stream.tcl').write_text(commands)
        log = run(['magic','-dnull','-noconsole','-rcfile',RC],build,output/'magic.txt',commands)
        if re.findall(r'^STREAM_DRC=(\d+)$',log,re.M) != ['0']:
            raise ValueError('Full stream DRC failed')
        extracted = (output/'stream_extracted.spice').read_text()
        normalized,count = normal_mos(extracted,top)
        if count != native['expanded_mos']:
            raise ValueError('Stream MOS count differs')
        ports = re.search(r'(?m)^\.subckt \S+ (.*)$',normalized)[1].split()
        if len(ports) != len(native['ports']) or set(ports) != set(native['ports']):
            raise ValueError('Stream ports differ')
        (output/'layout_mos.spice').write_text(normalized)
        shutil.copyfile(source/'reference.spice',output/'reference.spice')
        run(['netgen','-batch','lvs',f'{output}/layout_mos.spice {top}',f'{output}/reference.spice {top}',SETUP,output/'lvs.txt'],build,output/'netgen.txt')
        report=(output/'lvs.txt').read_text()
        if 'Final result: Circuits match uniquely.' not in report or re.search(r'(?i)property errors|do not match|black.box|placeholder|failed to open',report):
            raise ValueError('Full stream LVS failed')
        result.update(status='PASS_STREAM_DECODER',drc_groups=0,lvs='UNIQUE_MATCH_W_L_TERMINALS',expanded_mos=count)
    except Exception as exc:
        result['error']=f'{type(exc).__name__}: {exc}'
    receipt(output,result)
    print(result['status'],result.get('error',''),output)
    return 0 if result['status'].startswith('PASS') else 1


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    source,output=(ROOT/args.source).resolve(),(ROOT/args.output).resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        raise SystemExit(check(source,output))

#!/usr/bin/env python3
"""Assemble routed public GDS and verify stream DRC and flattened transistor LVS."""
import argparse
import fcntl
import json
from pathlib import Path
import re

import gdstk
from finish_phase2_layout import selected_hd_lef
from phase3_rc_extraction import logical_cards
from phase6_array_physical import receipt
from phase6_public_candidate import make_core, ports
from run_direct_abutment import ROOT, RC, SETUP, sha, run
from run_phase2_physical_pilot import normal_mos
from run_phase2_place import HD


def public_reference(core, top):
    definitions = {}
    for line in logical_cards(core):
        words = line.split()
        if words[0] == '.subckt':
            formals = words[2:]
            instances = []
            definitions[words[1]] = formals, instances
        elif words[0].startswith('X'):
            instances.append(words)
    cards = []
    def expand(master, nets, prefix):
        formals, instances = definitions[master]
        bindings = dict(zip(formals, nets, strict=True))
        for name, *args in instances:
            target = next(i for i, token in enumerate(args) if '=' in token)-1 if any('=' in t for t in args) else len(args)-1
            child = args[target]
            nodes = [bindings.get(net, prefix+'_'+net) for net in args[:target]]
            path = prefix+'_'+name
            if child.startswith('sky130_fd_pr__'):
                if len(nodes) != 4:
                    raise ValueError(f'Invalid MOS terminal list {path}')
                cards.append(' '.join([path,*nodes,*args[target:]]))
            else:
                expand(child,nodes,path)
    pins = definitions[top][0]
    expand(top,pins,'Xpublic')
    return normal_mos('\n'.join(['.subckt '+top+' '+' '.join(pins),*cards,'.ends '+top]),top)


def verify(source, expected):
    record = json.loads((source/'results.json').read_text())
    if record['status'] != expected:
        raise ValueError(f'Unexpected status in {source}')
    for name, digest in record['artifacts'].items():
        if sha(source/name) != digest:
            raise ValueError(f'Changed artifact {source/name}')
    return record


def check(route, placed, blocks, output):
    result = dict(status='FAIL', electrical_qualification='NOT_CHARACTERIZED')
    output.mkdir(parents=True, exist_ok=False)
    try:
        routed = verify(route,'ROUTED_GDS_VERIFICATION_PENDING')
        placement = verify(placed,'PLACED_PUBLIC_CANDIDATE')
        if (routed['placed_receipt_sha256'] != sha(placed/'results.json')
                or 'PUBLIC_PG_DONE' not in (route/'openroad.log').read_text()):
            raise ValueError('Routing must identify this placement and pass both PG connectivity checks')
        depth = routed['rows']
        top = f'sram_{depth}x8_wrapper'
        result.update(rows=depth, route_receipt_sha256=sha(route/'results.json'))
        core = ROOT/f'build/phase6_public_20261129/{depth}x8/core.spice'
        if sha(core) != placement['inputs'][str(core)] or core.read_text() != make_core(depth):
            raise ValueError('Changed structural specification')
        ref, count = public_reference(core.read_text(),top)
        (output/'reference.spice').write_text(ref)
        result.update(expected_mos=count, core_sha256=sha(core))
        finalize = output/'finish.tcl'
        finalize.write_text(f'''set_thread_count 2
read_db {route}/routed.odb
filler_placement {{sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1}}
global_connect
check_placement -verbose
write_def {output}/final.def
exit
''')
        run(['openroad','-exit',finalize],output,output/'finish.log')
        definition = (output/'final.def').read_text()
        components = re.search(r'(?ms)^COMPONENTS .*?^END COMPONENTS',definition)[0]
        names = set(re.findall(r'(?m)^\s*-\s+\S+\s+(\S+)',components))
        commands = [f'path search +{HD}/mag',f'lef read {HD}/techlef/sky130_fd_sc_hd__nom.tlef']
        for native, abstract in blocks:
            a = verify(abstract,'PASS_BLOCK_ROUTING_ABSTRACT')
            master = a['master']
            if sha(abstract/'results.json') != placement['inputs'][str(abstract/'results.json')]:
                raise ValueError('Abstract differs from placement')
            gds = native/(master+'.gds')
            if sha(gds) != a['gds_sha256']:
                raise ValueError('Physical GDS differs from the routing abstract')
            lib = gdstk.read_gds(gds)
            source, = lib.top_level()
            # Avoid aliasing identically named child masters across the blocks
            # and HD library. Only the block origin and cell names change.
            for index, cell in enumerate(lib.cells):
                if cell.name != master:
                    lib.rename_cell(cell, master+'_c'+str(index))
            positive = source.copy(master, translation=a['gds_to_lef_translation_um'])
            lib.replace(positive)
            if any(abs(x)>1e-6 for x in positive.bounding_box()[0]):
                raise ValueError('Normalized macro origin differs from the LEF')
            lib.write_gds(output/(master+'.gds'))
            commands += [f'gds read {output}/{master}.gds',f'load {master}',
                         f'lef read {abstract}/{master}.lef -annotate']
            names.remove(master)
        (output/'used.lef').write_text(selected_hd_lef(names))
        commands += ['load '+name for name in sorted(names)]
        commands += [f'lef read {output}/used.lef -annotate',f'def read {output}/final.def',
                     f'load {top}','select top cell','expand',f'gds write {output}/{top}.gds','quit -noprompt']
        tcl = '\n'.join(commands)+'\n'
        (output/'import.tcl').write_text(tcl)
        log = run(['magic','-dnull','-noconsole','-rcfile',RC],output,output/'import.log',tcl,600)
        if re.search(r'(?i)encountered [1-9]\d* errors|I/O error|abstract view;|\(Error\):',log):
            raise ValueError('Incomplete DEF/GDS import')
        gds = output/(top+'.gds')
        result.update(public_gds_sha256=sha(gds))
        stream = output/'stream'
        stream.mkdir()
        tcl = f'''gds read {gds}
load {top}
select top cell
expand
flatten verified_flat
load verified_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "STREAM_DRC=[llength [drc listall why]]"
puts "STREAM_DETAILS=[drc listall why]"
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o {output}/layout.spice
quit -noprompt
'''
        (output/'stream.tcl').write_text(tcl)
        log = run(['magic','-dnull','-noconsole','-rcfile',RC],stream,output/'stream.log',tcl,600)
        marker, = re.findall(r'(?m)^STREAM_DRC=(\d+)$',log)
        result['stream_drc_groups'] = int(marker)
        spice = re.sub(r'(?<![A-Za-z0-9_])\\?(ADDR|DATA)\[(\d+)\]',r'\1\2',(output/'layout.spice').read_text())
        layout, actual = normal_mos(spice,top)
        (output/'layout_mos.spice').write_text(layout)
        result['expanded_mos'] = actual
        native_ports = next(c.split()[2:] for c in logical_cards(layout) if c.startswith('.subckt '))
        result['ports'] = native_ports
        run(['netgen','-batch','lvs',f'{output}/layout_mos.spice {top}',
             f'{output}/reference.spice {top}',SETUP,output/'lvs.txt'],stream,output/'netgen.log',timeout=600)
        report = (output/'lvs.txt').read_text()
        unique = ('Final result: Circuits match uniquely.' in report and
                  not re.search(r'(?i)property errors|do not match|black.box|placeholder|failed to open',report))
        result['lvs_unique'] = unique
        if int(marker) or not unique or actual != count or sorted(native_ports) != sorted(ports(depth)):
            raise ValueError('Public stream DRC, LVS, pin or MOS count check failed')
        result['status'] = 'PASS_PUBLIC_STREAM_DRC_LVS'
    except Exception as exc:
        result['error'] = str(exc)
    receipt(output,result)
    print(output,result['status'],result.get('error',''),flush=True)
    return int(result['status'] != 'PASS_PUBLIC_STREAM_DRC_LVS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ['route','placement','decoder','decoder_abstract','fabric','fabric_abstract','output']:
        parser.add_argument(key,type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output under build required')
    blocks = [(args.decoder.resolve(),args.decoder_abstract.absolute()),
              (args.fabric.resolve(),args.fabric_abstract.absolute())]
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        raise SystemExit(check(args.route.resolve(),args.placement.resolve(),blocks,output))

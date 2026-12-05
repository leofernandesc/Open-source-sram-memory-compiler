#!/usr/bin/env python3
"""Isolated placement and stream verification of the sense-delay capture ECO.

Placement and stream steps follow the sealed public flow, with explicit
candidate inputs and LEF-derived row alignment. All baseline artifacts stay intact.
"""
import argparse
import fcntl
import json
import math
from pathlib import Path
import re

import gdstk
from finish_phase2_layout import selected_hd_lef
from phase2_lef_check import verify as verify_hd
from phase3_rc_extraction import logical_cards
from phase6_array_physical import receipt
from phase6_public_candidate import audit_core, make_core, ports
from phase6_public_capture_candidate import HD_SHA, HD_SPICE, make_capture_core
from phase6_public_read_select_candidate import make_read_select_core
from phase6_public_sense_delay_candidate import (BASE_GENERATOR_SHA, BASE_READ_GENERATOR_SHA,
                                                 BASE_DELAY_STAGES, make_sense_core)
import hashlib
from phase6_public_place import binding
from phase6_public_stream import public_reference, verify
from phase6_public_route import route
from run_direct_abutment import ROOT, RC, SETUP, sha, run
from run_phase2_physical_pilot import normal_mos
from run_phase2_place import HD, macro_interface

BASELINE_TOOLS = {
    'phase6_public_place.py': '3011d5be4ae19460e8e9d998f33f980379cc239625177a4267a8dec7aa1a1ab5',
    'phase6_public_stream.py': '0520aff15d175975de88229406930870ec7e393a870a5ea4fdb9b8bdca47c5e9',
    'phase6_public_route.py': '9a45e2aa63df90f766e00c4927da8ba3edc7b79c238024824e37344c522f6774',
}


def verify_context(depth, core_dir, blocks):
    manifest = json.loads((core_dir/'manifest.json').read_text())
    public = ROOT/f'build/phase6_public_20261129/{depth}x8/core.spice'
    generator = ROOT/'tools/phase6_public_sense_delay_candidate.py'
    read_generator = ROOT/'tools/phase6_public_read_select_candidate.py'
    baseline_generator = ROOT/'tools/phase6_public_capture_candidate.py'
    inputs = {}
    for name, digest in BASELINE_TOOLS.items():
        path = ROOT/'tools'/name
        if sha(path) != digest:
            raise ValueError(f'Baseline flow changed: {name}')
        inputs[str(path)] = digest
    if (manifest['status'] != 'STRUCTURAL_PASS_SENSE_DELAY_ECO'
            or manifest['baseline_delay_stages'] != BASE_DELAY_STAGES
            or manifest['baseline_read_generator_sha256'] != BASE_READ_GENERATOR_SHA
            or sha(read_generator) != BASE_READ_GENERATOR_SHA
            or manifest['depth'] != depth
            or manifest['qualification'] != 'NOT_CHARACTERIZED'
            or manifest['ports'] != ports(depth)
            or sha(public) != manifest['baseline_core_sha256']
            or public.read_text() != make_core(depth)
            or sha(generator) != manifest['generator_sha256']
            or sha(baseline_generator) != BASE_GENERATOR_SHA
            or manifest['baseline_capture_generator_sha256'] != BASE_GENERATOR_SHA
            or sha(HD_SPICE) != HD_SHA
            or manifest['hd_spice_sha256'] != HD_SHA
            or sha(core_dir/'core.spice') != manifest['core_sha256']):
        raise ValueError('Unverified capture schematic')
    decoder_native = blocks[0][0]
    decoder = decoder_native if manifest['decoder_receipt_sha256'] else None
    if decoder and sha(decoder/'results.json') != manifest['decoder_receipt_sha256']:
        raise ValueError('Decoder receipt does not identify ECO')
    core = (core_dir/'core.spice').read_text()
    baseline_core = make_capture_core(depth, manifest['driver'], manifest['delay_cell'],
                                      manifest['baseline_delay_stages'], decoder)
    if hashlib.sha256(baseline_core.encode()).hexdigest() != manifest['baseline_capture_core_sha256']:
        raise ValueError('Original capture schematic regeneration differs')
    parent = make_read_select_core(depth, manifest['driver'], manifest['delay_cell'],
                                   manifest['baseline_delay_stages'], decoder, manifest['read_driver'])
    if hashlib.sha256(parent.encode()).hexdigest() != manifest['baseline_read_core_sha256']:
        raise ValueError('Original read-select schematic regeneration differs')
    if core != make_sense_core(depth, manifest['driver'], manifest['delay_cell'],
                              manifest['delay_stages'], decoder, manifest['read_driver']):
        raise ValueError('Capture schematic regeneration differs')
    audit_core(core, depth)
    for path in (public, generator, read_generator, baseline_generator, core_dir/'manifest.json', core_dir/'core.spice',
                 Path(__file__).resolve()):
        inputs[str(path)] = sha(path)
    for index, (native, abstract) in enumerate(blocks):
        kind = ('DECODER', 'COLUMN_FABRIC')[index]
        n = verify(native, 'PASS_NATIVE_'+kind)
        a = verify(abstract, 'PASS_BLOCK_ROUTING_ABSTRACT')
        master = f'decoder_{depth}' if index == 0 else f'fabric_{depth}x8_external_rows'
        if (a['master'] != master or n['ports'] != a['pins']
                or n.get('depth', n.get('rows')) != depth
                or n['drc_groups'] != 0 or n['lvs'] != 'UNIQUE_MATCH_W_L_TERMINALS'
                or sha(native/(master+'.gds')) != a['gds_sha256']):
            raise ValueError(f'Incompatible physical block {master}')
        if index == 0 and not decoder:
            from phase6_public_capture_candidate import definition
            from phase6_decoder_electrical import circuit
            if (definition(core, master) != definition(circuit(depth), master)
                    or n['expanded_mos'] != {8:95,16:165,32:311}[depth]):
                raise ValueError('Unexpected baseline decoder')
        for path in (native/'results.json', abstract/'results.json'):
            inputs[str(path)] = sha(path)
    return core, inputs


def pin_center(folder, block, pin, right):
    lef = (folder/(block['master']+'.lef')).read_text()
    body = re.search(r'(?ms)^  PIN '+pin+r'\n(.*?)^  END '+pin+r'$', lef)
    if body is None:
        raise ValueError(f'Missing alignment pin {pin}')
    rects = [tuple(map(float, r)) for r in re.findall(
        r'(?m)^\s+RECT ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ;$', body[1])]
    if not rects:
        raise ValueError(f'No rectangular access for {pin}')
    rect = max(rects,key=lambda r:r[2]) if right else min(rects,key=lambda r:r[0])
    return (rect[1]+rect[3])/2


def place(rows, core_dir, blocks_sources, output):
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status='FAIL', rows=rows, electrical_qualification='NOT_CHARACTERIZED')
    try:
        blocks = []
        read_blocks = []
        core, inputs = verify_context(rows, core_dir, blocks_sources)
        for native, folder in blocks_sources:
            block = verify(folder, 'PASS_BLOCK_ROUTING_ABSTRACT')
            lef = folder/(block['master']+'.lef')
            if block['status'] != 'PASS_BLOCK_ROUTING_ABSTRACT' or sha(lef) != block['artifacts'][lef.name]:
                raise ValueError(f"Unverified {block['master']} abstract")
            inputs[str(folder/'results.json')] = sha(folder/'results.json')
            lib = output/(block['master']+'.lib')
            lib.write_text(macro_interface(block).replace('cell (leaf_fabric)',f"cell ({block['master']})")
                           .replace('phase2_uncharacterized_interface',block['master']+'_interface'))
            blocks.append(block)
            read_blocks.extend([f'read_lef {lef}',f'read_liberty {lib}'])
        design, cells = binding(core,rows,blocks)
        (output/'binding.v').write_text(design)
        hd_lef, hd_proof = verify_hd(cells | {'sky130_fd_sc_hd__tapvpwrvgnd_1'},output)
        result.update(inputs=inputs, routing_library=hd_proof)
        decoder,fabric = blocks
        # With positive-origin LEFs, the first decoded output and the first
        # driver input are aligned across a placement channel for qualifiers.
        decoder_y = pin_center(blocks_sources[0][1], decoder, 'DEC0', True)
        fabric_y = pin_center(blocks_sources[1][1], fabric, 'ROW0', False)
        result.update(capture_eco=True, alignment_um=[decoder_y, fabric_y])
        dy = max(0, fabric_y - decoder_y) + 65
        fy = max(0, decoder_y - fabric_y) + 65
        fx = math.ceil(65+decoder['size_um'][0]+60)
        width = math.ceil(fx+fabric['size_um'][0]+65)
        height = math.ceil(max(dy+decoder['size_um'][1],fy+fabric['size_um'][1])+65)
        top = f'sram_{rows}x8_wrapper'
        flow = [f'set_thread_count 2',f'read_lef {HD}/techlef/sky130_fd_sc_hd__nom.tlef',
                f'read_lef {hd_lef}',f'read_liberty {HD}/lib/sky130_fd_sc_hd__tt_025C_1v80.lib',
                *read_blocks,f'read_verilog {output}/binding.v',f'link_design {top}',
                f'initialize_floorplan -die_area {{0 0 {width} {height}}} -core_area {{10 10 {width-10} {height-10}}} -site unithd',
                'source /opt/OpenROAD-flow-scripts/flow/platforms/sky130hd/make_tracks.tcl']
        for block,x,y in [(decoder,65,dy),(fabric,fx,fy)]:
            flow.append(f"place_inst -name {block['master']}_inst -origin {{{x:.3f} {y:.3f}}} -orient R0 -status FIRM")
        flow.extend(['tapcell -distance 14 -tapcell_master sky130_fd_sc_hd__tapvpwrvgnd_1',
                     'add_global_connection -net VDD -pin_pattern {^(VPWR|VPB|VDD)$} -power',
                     'add_global_connection -net VSS -pin_pattern {^(VGND|VNB|VSS)$} -ground',
                     'global_connect',f'read_sdc {ROOT}/physical/phase2/experimental.sdc',
                     'set_wire_rc -signal -layer met2','set_wire_rc -clock -layer met2',
                     'place_pins -hor_layers met3 -ver_layers met2','global_placement -density 0.20',
                     'detailed_placement','check_placement -verbose','write_db placed.odb',
                     'write_def placed.def','puts PUBLIC_PLACEMENT_DONE','exit'])
        script = output/'place.tcl'
        script.write_text('\n'.join(flow)+'\n')
        log = run(['openroad','-exit',script],output,output/'openroad.log',timeout=600)
        if 'PUBLIC_PLACEMENT_DONE' not in log:
            raise ValueError('Placement incomplete')
        result.update(status='PLACED_PUBLIC_CANDIDATE',die_um=[width,height])
    except Exception as exc:
        result['error'] = str(exc)
    receipt(output,result)
    print(output,result['status'],result.get('error',''),flush=True)
    return int(result['status'] != 'PLACED_PUBLIC_CANDIDATE')


def check(route, placed, core_dir, blocks, output):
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
        core, inputs = verify_context(depth, core_dir, blocks)
        if not placement.get('capture_eco') or placement['inputs'] != inputs:
            raise ValueError('Placement does not identify the verified capture ECO')
        ref, count = public_reference(core,top)
        (output/'reference.spice').write_text(ref)
        result.update(expected_mos=count, core_sha256=sha(core_dir/'core.spice'),
                      capture_eco=True, inputs=inputs)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('core','decoder','decoder_abstract','fabric','fabric_abstract','output'):
        parser.add_argument(key,type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build') or output.exists():
        parser.error('Fresh output under build required')
    core = args.core.resolve()
    blocks = [(args.decoder.resolve(),args.decoder_abstract.resolve()),
              (args.fabric.resolve(),args.fabric_abstract.resolve())]
    depth = json.loads((core/'manifest.json').read_text())['depth']
    verify_context(depth,core,blocks)
    output.mkdir(parents=True,exist_ok=False)
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        code = place(depth,core,blocks,output/'placed')
        if code == 0:
            code = route(output/'placed',output/'routed')
        if code == 0:
            code = check(output/'routed',output/'placed',core,blocks,output/'stream')
        result = {'status': 'PASS_CAPTURE_PHYSICAL_FLOW' if code == 0 else 'FAIL_CAPTURE_PHYSICAL_FLOW',
                  'exit_code': code, 'depth': depth, 'qualification':'NOT_CHARACTERIZED',
                  'receipts': {str(p.relative_to(output)):sha(p)
                               for p in output.glob('*/results.json')}}
        (output/'flow.json').write_text(json.dumps(result,indent=2)+'\n')
        return code


if __name__ == '__main__':
    raise SystemExit(main())

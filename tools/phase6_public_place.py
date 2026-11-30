#!/usr/bin/env python3
"""Place the mapped public SRAM around a verified decoder and column fabric."""
import argparse
import fcntl
import json
import math
from pathlib import Path
import re

from phase2_lef_check import verify as verify_hd
from phase6_array_physical import receipt
from phase6_public_candidate import make_core, audit_core
from run_direct_abutment import ROOT, run, sha
from run_phase2_place import HD, macro_interface


def binding(core, depth, blocks):
    top = f'sram_{depth}x8_wrapper'
    subs = {name:(pins.split(), body.splitlines()) for name,pins,body in re.findall(
        r'(?ms)^\.subckt (\S+) ([^\n]*)\n(.*?)^\.ends[^\n]*', core)}
    public, cells = subs[top]
    wires = set()
    instances = []
    hd = set()

    def instance(master, name, pins, nodes):
        connections = []
        for pin, net in zip(pins, nodes, strict=True):
            if pin in ('VPWR','VPB','VGND','VNB'):
                if net != ('VDD' if pin in ('VPWR','VPB') else 'VSS'):
                    raise ValueError('Unexpected standard cell supply')
                continue
            if net not in public:
                wires.add(net)
            signal = re.sub(r'^(ADDR|DATA)(\d+)$',r'\1[\2]',net)
            connections.append(f'.{pin}({signal})')
        instances.append(f'  {master} {name} ('+', '.join(connections)+');')

    for line in cells:
        if not line.startswith('X'):
            continue
        name, *nodes, master = line.split()
        if master == 'leaf_fabric':
            connected = dict(zip(subs[master][0],nodes,strict=True))
            for block in blocks:
                instance(block['master'], block['master']+'_inst', block['pins'],
                         [connected[pin] for pin in block['pins']])
        else:
            if not master.startswith('sky130_fd_sc_hd__'):
                raise ValueError(f'Unexpected public control cell {master}')
            instance(master, name, subs[master][0], nodes)
            hd.add(master)
    header = [f'module {top}(CLK, CSb, OEb, WEb, ADDR, DATA, VDD, VSS);',
              '  input CLK, CSb, OEb, WEb;',f'  input [{depth.bit_length()-2}:0] ADDR;',
              '  inout [7:0] DATA;', '  inout VDD, VSS;', '  wire '+', '.join(sorted(wires))+';']
    return '\n'.join(header+instances+['endmodule'])+'\n', hd


def place(rows, source, output):
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status='FAIL', rows=rows, electrical_qualification='NOT_CHARACTERIZED')
    try:
        blocks = []
        read_blocks = []
        inputs = {}
        for kind in ('decoder','fabric'):
            folder = source/f'{kind}_{rows}'
            block = json.loads((folder/'results.json').read_text())
            lef = folder/(block['master']+'.lef')
            if block['status'] != 'PASS_BLOCK_ROUTING_ABSTRACT' or sha(lef) != block['artifacts'][lef.name]:
                raise ValueError(f'Unverified {kind} abstract')
            inputs[str(folder/'results.json')] = sha(folder/'results.json')
            lib = output/(block['master']+'.lib')
            lib.write_text(macro_interface(block).replace('cell (leaf_fabric)',f"cell ({block['master']})")
                           .replace('phase2_uncharacterized_interface',block['master']+'_interface'))
            blocks.append(block)
            read_blocks.extend([f'read_lef {lef}',f'read_liberty {lib}'])
        public = ROOT/f'build/phase6_public_20261129/{rows}x8/core.spice'
        core = public.read_text()
        if core != make_core(rows):
            raise ValueError('Published core differs from the v6 schematic expansion')
        audit_core(core,rows)
        inputs[str(public)] = sha(public)
        design, cells = binding(core,rows,blocks)
        (output/'binding.v').write_text(design)
        hd_lef, hd_proof = verify_hd(cells | {'sky130_fd_sc_hd__tapvpwrvgnd_1'},output)
        result.update(inputs=inputs, routing_library=hd_proof)
        decoder,fabric = blocks
        # With positive-origin LEFs, the first decoded output and the first
        # driver input are aligned across a placement channel for qualifiers.
        decoder_y = decoder['gds_to_lef_translation_um'][1] + (13300 + 5000*(rows.bit_length()-3 + rows//4))*.005
        fabric_y = fabric['gds_to_lef_translation_um'][1] + 35100*.005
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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rows',type=int,choices=(8,16,32))
    parser.add_argument('abstracts',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        raise SystemExit(place(args.rows,args.abstracts.resolve(),output))

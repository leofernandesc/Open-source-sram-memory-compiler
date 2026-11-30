#!/usr/bin/env python3
"""Route a placed public candidate while preserving its mapped logic."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess

from phase6_array_physical import receipt
from run_direct_abutment import ROOT, sha
from run_phase2_place import HD


def route(source, output):
    placed = json.loads((source/'results.json').read_text())
    if placed['status'] != 'PLACED_PUBLIC_CANDIDATE':
        raise ValueError('Verified placement required')
    for name, digest in placed['artifacts'].items():
        if sha(source/name) != digest:
            raise ValueError(f'Placement artifact changed: {name}')
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status='FAIL', rows=placed['rows'], electrical_qualification='NOT_CHARACTERIZED',
                  placed_receipt_sha256=sha(source/'results.json'))
    try:
        flow = ['set_thread_count 2',f'read_db {source}/placed.odb',
                f'read_liberty {HD}/lib/sky130_fd_sc_hd__tt_025C_1v80.lib']
        flow.extend(f'read_liberty {lib}' for lib in sorted(source.glob('*.lib')))
        flow += [f'read_sdc {ROOT}/physical/phase2/experimental.sdc',
                 'source /opt/OpenROAD-flow-scripts/flow/platforms/sky130hd/pdn.tcl','pdngen',
                 'write_db pdn.odb',
                 'foreach net {VDD VSS} {check_power_grid -net $net -error_file pg_$net.rpt}',
                 'puts PUBLIC_PG_DONE','set_routing_layers -signal met1-met5 -clock met3-met5',
                 'set_global_routing_layer_adjustment met1-met5 0.2','pin_access','puts PUBLIC_ACCESS_DONE',
                 'global_route','write_db global.odb','puts PUBLIC_GLOBAL_DONE',
                 'detailed_route -output_drc route_drc.rpt -droute_end_iter 30 -verbose 0',
                 'write_db routed.odb','write_def routed.def','write_verilog routed.v',
                 'if {![design_is_routed]} {error "Some signal nets are unrouted"}',
                 'if {[detailed_route_num_drvs] != 0} {error "Detailed router violations remain"}',
                 'puts PUBLIC_ROUTE_DONE','exit']
        script = output/'route.tcl'
        script.write_text('\n'.join(flow)+'\n')
        with (output/'openroad.log').open('w') as log:
            subprocess.run(['openroad','-exit',script],cwd=output,stdout=log,stderr=subprocess.STDOUT,
                           timeout=1800,check=True)
        if 'PUBLIC_ROUTE_DONE' not in (output/'openroad.log').read_text():
            raise ValueError('Missing completion marker')
        result['status'] = 'ROUTED_GDS_VERIFICATION_PENDING'
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        result['error'] = str(exc)
    receipt(output,result)
    print(output,result['status'],result.get('error',''),flush=True)
    return int(result['status'] != 'ROUTED_GDS_VERIFICATION_PENDING')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT/'build'):
        parser.error('New output under build required')
    with (ROOT/'build/phase3/.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        raise SystemExit(route(args.source.resolve(),output))

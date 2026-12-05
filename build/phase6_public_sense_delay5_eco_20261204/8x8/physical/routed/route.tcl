set_thread_count 2
read_db /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/placed/placed.odb
read_liberty /opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/placed/decoder_8.lib
read_liberty /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/placed/fabric_8x8_external_rows.lib
read_sdc /work/physical/phase2/experimental.sdc
source /opt/OpenROAD-flow-scripts/flow/platforms/sky130hd/pdn.tcl
pdngen
write_db pdn.odb
foreach net {VDD VSS} {check_power_grid -net $net -error_file pg_$net.rpt}
puts PUBLIC_PG_DONE
set_routing_layers -signal met1-met5 -clock met3-met5
set_global_routing_layer_adjustment met1-met5 0.2
pin_access
puts PUBLIC_ACCESS_DONE
global_route
write_db global.odb
puts PUBLIC_GLOBAL_DONE
detailed_route -output_drc route_drc.rpt -droute_end_iter 30 -verbose 0
write_db routed.odb
write_def routed.def
write_verilog routed.v
if {![design_is_routed]} {error "Some signal nets are unrouted"}
if {[detailed_route_num_drvs] != 0} {error "Detailed router violations remain"}
puts PUBLIC_ROUTE_DONE
exit

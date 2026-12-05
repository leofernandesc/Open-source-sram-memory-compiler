set_thread_count 2
read_lef /opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef
read_lef /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/placed/routing_cells.lef
read_liberty /opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_lef /work/build/phase6_decoder_pullup2_abstract_20261203/decoder_8/decoder_8.lef
read_liberty /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/placed/decoder_8.lib
read_lef /work/build/phase6_decoder_abstract_20261129_v3/fabric_8/fabric_8x8_external_rows.lef
read_liberty /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/placed/fabric_8x8_external_rows.lib
read_verilog /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/placed/binding.v
link_design sram_8x8_wrapper
initialize_floorplan -die_area {0 0 725 590} -core_area {10 10 715 580} -site unithd
source /opt/OpenROAD-flow-scripts/flow/platforms/sky130hd/make_tracks.tcl
place_inst -name decoder_8_inst -origin {65.000 65.000} -orient R0 -status FIRM
place_inst -name fabric_8x8_external_rows_inst -origin {292.000 184.740} -orient R0 -status FIRM
tapcell -distance 14 -tapcell_master sky130_fd_sc_hd__tapvpwrvgnd_1
add_global_connection -net VDD -pin_pattern {^(VPWR|VPB|VDD)$} -power
add_global_connection -net VSS -pin_pattern {^(VGND|VNB|VSS)$} -ground
global_connect
read_sdc /work/physical/phase2/experimental.sdc
set_wire_rc -signal -layer met2
set_wire_rc -clock -layer met2
place_pins -hor_layers met3 -ver_layers met2
global_placement -density 0.20
detailed_placement
check_placement -verbose
write_db placed.odb
write_def placed.def
puts PUBLIC_PLACEMENT_DONE
exit

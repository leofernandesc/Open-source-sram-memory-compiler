read_liberty $::env(SRAM_LIB)
read_verilog $::env(SRAM_HARNESS)
link_design harness
create_clock -name ref -period 20 [get_ports CLK]
set_clock_transition 0.03 [get_clocks ref]
set_case_analysis 0 [get_ports {CSb OEb}]
set_case_analysis 1 [get_ports WEb]
set_load 0.01 [get_ports DATA*]
set_output_delay 0 -clock ref [get_ports DATA*]
foreach port {CLK CSb OEb WEb {ADDR[0]} {ADDR[1]} {DATA[0]} {DATA[1]} {DATA[2]} {DATA[3]} {DATA[4]} {DATA[5]} {DATA[6]} {DATA[7]}} {
  if {[llength [get_pins -quiet [format {U/%s} $port]]] != 1} { error "Missing pin $port" }
  puts "INTERFACE_OK $port"
}
report_edges -from [get_pins U/CLK]
report_checks -from [get_clocks ref] -to [get_ports DATA*] -path_delay max -group_path_count 8 -digits 5
exit

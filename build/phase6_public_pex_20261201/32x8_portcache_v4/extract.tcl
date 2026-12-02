puts "LOADED=[info loaded]"
load phase3_rc_flat
ext2spice default
ext2spice hierarchy off
ext2spice format ngspice
ext2spice subcircuits top on
ext2spice cthresh 0
ext2spice rthresh 0
ext2spice extresist on
ext2spice -o extracted_rc.spice
ext2spice extresist off
ext2spice -o c_only.spice
puts "PHASE3_EXTRACTION_COMPLETE=1"
quit -noprompt

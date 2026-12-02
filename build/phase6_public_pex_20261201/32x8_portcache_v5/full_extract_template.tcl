gds read "/work/build/phase6_public_stream_20261129/32x8_v1/sram_32x8_wrapper.gds"
load sram_32x8_wrapper
select top cell
expand
flatten phase3_rc_flat
load phase3_rc_flat
select top cell
save phase3_rc_flat
puts "PHASE3_IMPORT_COMPLETE=1"
extract do local
extresist threshold 0
extresist tolerance 1
extresist simplify on
extresist extout on
extresist silent on
extract do resistance
extract all
puts "PHASE3_CONNECTIVITY_EXTRACTED=1"
puts "PHASE3_RESISTANCE_INTEGRATED=1"
puts "PHASE3_PROFILE=all"
puts "PHASE3_THRESHOLD=[extresist threshold]"
puts "PHASE3_TOLERANCE=[extresist tolerance]"
puts "PHASE3_SIMPLIFY=[extresist simplify]"
puts "PHASE3_EXTRESIST_COMPLETE=1"

ext2spice default
ext2spice hierarchy off
ext2spice format ngspice
ext2spice subcircuits top on
ext2spice cthresh 0
ext2spice rthresh 0
ext2spice extresist on
ext2spice -o "/work/build/phase6_public_pex_20261201/32x8_portcache_v4/extracted_rc.spice"
ext2spice extresist off
ext2spice -o "/work/build/phase6_public_pex_20261201/32x8_portcache_v4/c_only.spice"
puts "PHASE3_EXTRACTION_COMPLETE=1"
quit -noprompt

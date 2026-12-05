gds read /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/stream/sram_8x8_wrapper.gds
load sram_8x8_wrapper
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
ext2spice -o /work/build/phase6_public_sense_delay5_eco_20261204/8x8/physical/stream/layout.spice
quit -noprompt

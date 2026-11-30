gds read /work/build/phase6_public_stream_20261129/32x8_v1/sram_32x8_wrapper.gds
load sram_32x8_wrapper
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
ext2spice -o /work/build/phase6_public_stream_20261129/32x8_v1/layout.spice
quit -noprompt

gds read /work/build/phase6_array_physical_20261129/8x8_v2/native/array_8x8_abut.gds
load array_8x8_abut
select top cell
expand
flatten stream_flat
load stream_flat
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "STREAM_DRC=[llength [drc listall why]]"
puts "STREAM_DETAILS=[drc listall why]"
save stream_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o /work/build/phase6_array_physical_20261129/8x8_v2/stream/stream_extracted.spice
quit -noprompt

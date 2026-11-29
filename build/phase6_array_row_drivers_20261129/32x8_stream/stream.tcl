gds read /work/build/phase6_array_row_drivers_20261129/32x8/array_32x8_wl_drivers.gds
load array_32x8_wl_drivers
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
ext2spice -o /work/build/phase6_array_row_drivers_20261129/32x8_stream/stream_extracted.spice
quit -noprompt

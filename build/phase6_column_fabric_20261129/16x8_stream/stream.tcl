gds read /work/build/phase6_column_fabric_20261129/16x8/fabric_16x8_external_rows.gds
load fabric_16x8_external_rows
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
ext2spice -o /work/build/phase6_column_fabric_20261129/16x8_stream/stream_extracted.spice
quit -noprompt

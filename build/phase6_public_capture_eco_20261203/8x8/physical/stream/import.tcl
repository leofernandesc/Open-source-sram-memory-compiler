path search +/opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/mag
lef read /opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef
gds read /work/build/phase6_public_capture_eco_20261203/8x8/physical/stream/decoder_8.gds
load decoder_8
lef read /work/build/phase6_decoder_pullup2_abstract_20261203/decoder_8/decoder_8.lef -annotate
gds read /work/build/phase6_public_capture_eco_20261203/8x8/physical/stream/fabric_8x8_external_rows.gds
load fabric_8x8_external_rows
lef read /work/build/phase6_decoder_abstract_20261129_v3/fabric_8/fabric_8x8_external_rows.lef -annotate
load sky130_fd_sc_hd__and2_1
load sky130_fd_sc_hd__and2_4
load sky130_fd_sc_hd__and3_2
load sky130_fd_sc_hd__and3_4
load sky130_fd_sc_hd__clkbuf_2
load sky130_fd_sc_hd__clkinv_1
load sky130_fd_sc_hd__dfxtp_1
load sky130_fd_sc_hd__dfxtp_2
load sky130_fd_sc_hd__dlygate4sd3_1
load sky130_fd_sc_hd__ebufn_8
load sky130_fd_sc_hd__fill_1
load sky130_fd_sc_hd__fill_2
load sky130_fd_sc_hd__fill_4
load sky130_fd_sc_hd__fill_8
load sky130_fd_sc_hd__inv_1
load sky130_fd_sc_hd__mux2_1
load sky130_fd_sc_hd__nand2_1
load sky130_fd_sc_hd__nor3b_1
load sky130_fd_sc_hd__nor3b_4
load sky130_fd_sc_hd__or2_1
load sky130_fd_sc_hd__tapvpwrvgnd_1
lef read /work/build/phase6_public_capture_eco_20261203/8x8/physical/stream/used.lef -annotate
def read /work/build/phase6_public_capture_eco_20261203/8x8/physical/stream/final.def
load sram_8x8_wrapper
select top cell
expand
gds write /work/build/phase6_public_capture_eco_20261203/8x8/physical/stream/sram_8x8_wrapper.gds
quit -noprompt

path search +/opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/mag
lef read /opt/pdks/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef
gds read /work/build/phase6_public_stream_20261129/16x8_v1/decoder_16.gds
load decoder_16
lef read /work/build/phase6_decoder_pdn_abstract_20261129/decoder_16/decoder_16.lef -annotate
gds read /work/build/phase6_public_stream_20261129/16x8_v1/fabric_16x8_external_rows.gds
load fabric_16x8_external_rows
lef read /work/build/phase6_decoder_pdn_abstract_20261129/fabric_16/fabric_16x8_external_rows.lef -annotate
load sky130_fd_sc_hd__and2_1
load sky130_fd_sc_hd__and2_4
load sky130_fd_sc_hd__and3_2
load sky130_fd_sc_hd__and3_4
load sky130_fd_sc_hd__clkbuf_2
load sky130_fd_sc_hd__clkinv_1
load sky130_fd_sc_hd__dfxtp_1
load sky130_fd_sc_hd__dfxtp_2
load sky130_fd_sc_hd__ebufn_8
load sky130_fd_sc_hd__fill_1
load sky130_fd_sc_hd__fill_2
load sky130_fd_sc_hd__fill_4
load sky130_fd_sc_hd__fill_8
load sky130_fd_sc_hd__inv_1
load sky130_fd_sc_hd__mux2_1
load sky130_fd_sc_hd__nand2_1
load sky130_fd_sc_hd__nor3b_1
load sky130_fd_sc_hd__or2_1
load sky130_fd_sc_hd__tapvpwrvgnd_1
lef read /work/build/phase6_public_stream_20261129/16x8_v1/used.lef -annotate
def read /work/build/phase6_public_stream_20261129/16x8_v1/final.def
load sram_16x8_wrapper
select top cell
expand
gds write /work/build/phase6_public_stream_20261129/16x8_v1/sram_16x8_wrapper.gds
quit -noprompt

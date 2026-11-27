run_id:      pd_20261125_235019
design_name: sram_4x8_phase6_peripheral_area_candidate
pdk:         sky130A
tool:        Magic, Netgen, ngspice, gdstk
start_time:  2026-11-25T23:50:19-04:00
last_stage:  baseline_capture
status:      IN_PROGRESS
active_stage: dimensional_decoder_and_harness_exploration
baseline:    physical v6 snapshot from phase3_evidence_20261124, GDS SHA-256 315c2ebceb2bc4cf258fa63be2279843805db3010637d0c273aea9db12813e37
scope:       exploratory peripheral placement/area study; preserve v6 and Fase 1/2 selections
qualification: NOT_CHARACTERIZED
signoff_achieved: false
baseline_artifacts: build/phase6_area_p6_20261125/baseline/manifest.json; 11 hashes verified
status_note: P6/D1 physical 8x8 and 32x8 candidates are absent. Existing evidence is digital-model-only for those depths. Area optimization remains exploratory and has no approved reduction target. The v6 baseline is captured read-only; no candidate geometry has been generated.
decoder_checkpoint_20261127: rtl/row_decoder_hier.v is a logical hierarchical candidate for 8 and 32 rows. Exhaustive iverilog/vvp test passed for all addresses with evaluation on/off. Later same-day isolated transistor-level proof is recorded below. See docs/phase6_decoder_checkpoint_20261127.md.
decoder_electrical_exploration_20261127: Initial isolated transistor-level candidate under build/phase6_decoder_20261127 passed sampled precharge and onehot checks for 8 and 32 addresses in TT/SS/FF; later full-wave audit found a v2 overlap defect, so the earlier sampled PASS is not an architecture acceptance. Hash-bound auditor rejected missing-selected-row and changed-input controls. See v3 status below. No layout, DRC/LVS/PEX or macro qualification; signoff_achieved=false.
decoder_electrical_v3_20261127: Full native-wave audit found overlapping DEC3/DEC7 on v2 8x8 SS at 32.220693ns; v2 sampling PASS is superseded. v3 masks upper group select with PCLK, and isolated transistor-level TT/SS/FF runs for 8 and 32 rows pass all-address plateaus, 50-percent rise/fall crossing and no simultaneous rows >=0.9V in any native sample. Evidence build/phase6_decoder_20261127_v3 and docs/phase6_decoder_checkpoint_20261127.md. Still no layout/PEX or full macro qualification; signoff_achieved=false.
phase6_harness_20261127: Isolated 8x8 and 32x8 phase-port harness netlists emitted with 64/256 bitcells, 8/32 WL drivers and qualifiers, and eight precharge/write/sense columns. Frozen selected-leaf hashes and output hashes checked, structural audit PASS, bitline-alias negative controls rejected. No public control, v6 StrongARM ECO, layout, DRC/LVS/PEX, or integrated electrical qualification; see docs/phase6_decoder_checkpoint_20261127.md.
phase6_functional_fixtures_20261127: Ideal-phase 8x8 and 32x8 TT write/read decks initially PREPARED under build/phase6_functional_20261127; 8/32 writes, two reads per row, two idle cycles. Inputs hash-bound. Later execution status follows below. This does not qualify the public macro or dimensions.
phase6_functional_8x8_tt_20261127: Ideal-phase pre-layout 8x8 harness completed ngspice 44.2 and independent readback audit PASS_PHASE_FIXTURE 128/128 bits, zero failures. Waveform SHA256 730e3daeb6276ac9f9ddd9fd54daf8c4215ffaf197e8a6b0ce834d1e72e5ca22; log SHA256 ce40e041511f79237b85cd0e95bcc753a241487f80f811be9cee2c54ee937b3c. 32x8 TT run started serially. No public control, v6 sense ECO, layout/PEX, or dimensional qualification; signoff_achieved=false.
phase6_functional_32x8_tt_20261127: Ideal-phase pre-layout 32x8 harness transient stopped at 214ns of 1970ns; no waveform.dat, no audit.json, no active ngspice at later check. Status INCONCLUSIVE; cause of termination not proven. Do not count as 512-bit readback or dimensional qualification. Preserve build/phase6_functional_20261127/32x8/TT/ngspice.log and prepared input hashes. Next diagnostic should use a bounded fresh fixture, not overwrite the partial run.

## Archived previous run

run_id:      pd_20261007_042130
design_name: sram_6t_column_32_g7_precharge_iteration
pdk:         sky130A
tool:        Magic, Netgen, ngspice
start_time:  2026-10-07T04:21:30Z
last_stage:  g7_integrated_read_write_60of60_engineering_qualification
status:      CLOSED_ENGINEERING_QUALIFICATION
active_stage: cycle4_final_audit_complete
status_note: Phase 1 qualification applies only to the bitcell and physical-leaf scope. Selected leaves, 8-bit WL row and 32-row column have fresh hierarchical/flat Magic DRC=0, unique Netgen LVS and RC PEX. C_BL,PEX,max=519.179340 fF; test limit=597.056240839 fF; WL extra=93.351918068 fF. Integrated read and write pass 60/60 each; 1 ps critical refinements pass. This is not macro sign-off and makes no production-yield, full-noise, DC-SNM-PVT or macro-power-ceiling claim.

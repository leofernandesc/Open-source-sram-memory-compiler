#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
test "$(git branch --show-current)" = feature/phase3-infra-leonardo
out=${SRAM_L1_OUT:-build/phase3/strongarm_area_l1_20261203}
container=${SRAM_L1_CONTAINER:-sram-l1-leonardo}
name=$1
macro="$out/candidate_$name"
run="$out/pex_$name"
mkdir "$run"
eda() { docker exec -e CAD_ROOT=/ref/build/phase3/magic-8.3.703-opt/lib -w "/work/$1" "$container" "${@:2}"; }
script=tools/strongarm_uniform_physical/audit_pex.py
eda . python3 "$script" extract /ref "$macro" "$run/raw" /ref/build/phase3/magic-8.3.703-opt/bin/magic
eda . python3 "$script" canonicalize /ref "$run/raw" "$run/canonical"
eda . python3 "$script" restore /ref "$run/canonical" "$run/conserved"
eda . python3 "$script" contract /ref "$run/conserved" "$macro" "$run/verified"
cp "$macro/reference_mos.spice" "$run/verified/"
eda "$run/verified" /opt/netgen/1.5.293/bin/netgen -batch lvs 'dc_mos.spice sram_4x8_wrapper' 'reference_mos.spice sram_4x8_wrapper' /opt/pdks/sky130A/libs.tech/netgen/sky130A_setup.tcl dc_lvs.log > "$run/verified/dc_netgen.log" 2>&1
eda . python3 tools/strongarm_area_l1/seal.py "$macro" --pex "$run/verified"

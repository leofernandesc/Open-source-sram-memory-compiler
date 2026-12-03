#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
test "$(git branch --show-current)" = feature/phase3-infra-leonardo
out=${SRAM_L1_OUT:-build/phase3/strongarm_area_l1_20261203}
container=${SRAM_L1_CONTAINER:-sram-l1-leonardo}
name=$1
width=$2
height=$3
shift 3
fabric="$out/fabric_$name"
macro="$out/candidate_$name"
eda() { docker exec -e CAD_ROOT=/ref/build/phase3/magic-8.3.703-opt/lib -w "/work/$1" "$container" "${@:2}"; }
magic() { eda "$1" /ref/build/phase3/magic-8.3.703-opt/bin/magic -dnull -noconsole -rcfile /opt/pdks/sky130A/libs.tech/magic/sky130A.magicrc "$2"; }
eda . python3 tools/strongarm_area_l1/compact.py /ref stage "$fabric" --width "$width" "$@"
magic "$fabric" fabric.tcl > "$fabric/magic.log" 2>&1
eda . python3 tools/strongarm_area_l1/compact.py /ref assemble "$macro" "$width" "$height" --fabric "$fabric"
magic "$macro" verify.tcl > "$macro/magic.log" 2>&1
eda . python3 tools/strongarm_uniform_physical/verify.py normalize "$macro" macro
eda "$macro" /opt/netgen/1.5.293/bin/netgen -batch lvs 'layout_mos.spice sram_4x8_wrapper' 'reference_mos.spice sram_4x8_wrapper' /opt/pdks/sky130A/libs.tech/netgen/sky130A_setup.tcl lvs_verified.log > "$macro/netgen.log" 2>&1

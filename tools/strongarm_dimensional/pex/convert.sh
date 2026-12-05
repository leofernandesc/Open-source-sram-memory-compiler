#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
test "$(git branch --show-current)" = feature/sram8x8-strongarm-leonardo
out=${1:?diretório canônico da extração}
magic_install=${MAGIC_INSTALL:-build/phase3/sram8x8_magic_703/install}
image=isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8
exec 9>>build/phase3/.eco_simulator.lock
flock -n 9
(cd "$out"; sha256sum -c PHYSICAL_SHA256SUMS)
test ! -e "$out/rc_raw.spice"
test ! -e "$out/c_only_raw.spice"
test "$(sha256sum "$magic_install/lib/magic/tcl/tclmagic.so" | cut -d ' ' -f1)" = 601359715fe97482aa8388b480e6e3dee71ae1b465ca433debb2b5224bdadf06
cat > "$out/convert.tcl" <<'TCL'
load phase3_rc_flat
ext2spice default
ext2spice hierarchy off
ext2spice format ngspice
ext2spice subcircuits top on
ext2spice cthresh 0
ext2spice rthresh 0
ext2spice extresist on
ext2spice -o rc_raw.spice
puts "RC_EXPORT_DONE"
ext2spice extresist off
ext2spice -o c_only_raw.spice
puts "C_ONLY_EXPORT_DONE"
quit -noprompt
TCL
date -u +%FT%TZ > "$out/conversion_start_utc.txt"
timeout --foreground 2400 docker run --pull=never --rm --network none --user "$(id -u):$(id -g)" \
 --memory 1800m --memory-swap 2200m --cpus 1 -v "$PWD:/work" -v "$(realpath "$magic_install"):/magic:ro" \
 -w "/work/$out" -e CAD_ROOT=/magic/lib -e PDK_ROOT=/opt/pdks -e PDK=sky130A \
 --entrypoint /magic/bin/magic "$image" -dnull -noconsole \
 -rcfile /opt/pdks/sky130A/libs.tech/magic/sky130A.magicrc convert.tcl > "$out/convert.log" 2>&1
grep -x 'RC_EXPORT_DONE' "$out/convert.log"
grep -x 'C_ONLY_EXPORT_DONE' "$out/convert.log"
test -s "$out/rc_raw.spice"
test -s "$out/c_only_raw.spice"
(cd "$out"; sha256sum -c PHYSICAL_SHA256SUMS; sha256sum rc_raw.spice c_only_raw.spice convert.{tcl,log} > CONVERSION_SHA256SUMS)
date -u +%FT%TZ > "$out/conversion_end_utc.txt"

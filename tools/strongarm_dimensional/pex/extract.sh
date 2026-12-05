#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
test "$(git branch --show-current)" = feature/sram8x8-strongarm-leonardo
P2=${2:-build/phase3/sram8x8_p2/try3}
OUT=${1:?novo diretório sob build para PEX}
MAGIC_INSTALL=${MAGIC_INSTALL:-build/phase3/sram8x8_magic_703/install}
IMAGE=isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8
test "${OUT#build/}" != "$OUT"
test "${P2#build/}" != "$P2"
test "$(sha256sum "$MAGIC_INSTALL/bin/magic" | cut -d ' ' -f1)" = 9ab2b2bd9e995e7aa74d63a5539b5e80c389a91a450f421350d5bf686e9f53dd
test "$(sha256sum "$MAGIC_INSTALL/lib/magic/tcl/tclmagic.so" | cut -d ' ' -f1)" = 601359715fe97482aa8388b480e6e3dee71ae1b465ca433debb2b5224bdadf06
exec 9>>build/phase3/.eco_simulator.lock
flock -n 9
python3 -B - "$OUT" "$P2" <<'PY'
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,'tools')
from phase2_resources import preflight
p2 = Path(sys.argv[2])
gds = p2/'sram_8x8_wrapper.gds'
receipt = json.loads((p2/'results.json').read_text())
with gds.open('rb') as handle:
    digest = hashlib.file_digest(handle,'sha256').hexdigest()
assert receipt['status'] == 'PASS_PHYSICAL_PILOT' and receipt['artifacts'][gds.name] == digest
if p2 == Path('build/phase3/sram8x8_p2/try3'):
    assert digest == 'f1451a4d99297340da3d04da4449d47a499796819fe807626a97f982bcbe1004'
state = preflight(Path('build'), minimum_disk_mb=1536, minimum_memory_mb=1536)
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
(out/'resource_preflight.json').write_text(json.dumps(state, indent=2)+'\n')
PY
cat > "$OUT/extract.tcl" <<TCL
gds read {/work/$P2/sram_8x8_wrapper.gds}
load sram_8x8_wrapper
select top cell
expand
flatten phase3_rc_flat
load phase3_rc_flat
select top cell
save phase3_rc_flat
puts "GDS_IMPORTED"
extract do local
extresist threshold 0
extresist tolerance 1
extresist simplify on
extresist extout on
extresist silent on
extract do resistance
extract all
puts "PHYSICAL_RC_DONE"
quit -noprompt
TCL
cad=$(realpath "$MAGIC_INSTALL")
engine=(docker run --pull=never --rm --network none --user "$(id -u):$(id -g)" --memory 1800m --memory-swap 2200m --cpus 1 -v "$PWD:/work" -v "$cad:/magic:ro" -w "/work/$OUT" -e CAD_ROOT=/magic/lib -e PDK_ROOT=/opt/pdks -e PDK=sky130A --entrypoint /magic/bin/magic "$IMAGE")
date -u +%FT%TZ > "$OUT/start_utc.txt"
timeout --foreground 7200 "${engine[@]}" -dnull -noconsole -rcfile /opt/pdks/sky130A/libs.tech/magic/sky130A.magicrc extract.tcl > "$OUT/extract.log" 2>&1
grep -x 'PHYSICAL_RC_DONE' "$OUT/extract.log"
test -s "$OUT/phase3_rc_flat.res.ext"
(cd "$OUT"; sha256sum phase3_rc_flat.{mag,ext,res.ext} extract.{tcl,log} > PHYSICAL_SHA256SUMS)
date -u +%FT%TZ > "$OUT/physical_end_utc.txt"

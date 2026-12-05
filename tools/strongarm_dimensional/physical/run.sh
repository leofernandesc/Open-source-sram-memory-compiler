#!/usr/bin/env bash
# P2 placement, route, stream DRC and device-only LVS.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
test "$(git branch --show-current)" = feature/sram8x8-strongarm-leonardo
depth=$1
out=$2
decoder=$3
structure=$4
tools=tools/strongarm_dimensional/physical
mkdir -p build/phase3
exec 9>build/phase3/.eco_simulator.lock
flock -n 9
python3 -B - "$out" <<'PY'
import json
from pathlib import Path
import sys

sys.path.insert(0, 'tools')
from phase2_resources import preflight

out = Path(sys.argv[1])
state = preflight(Path('build'), minimum_disk_mb=1024, minimum_memory_mb=2048)
out.mkdir(parents=True, exist_ok=False)
(out / 'resource_preflight.json').write_text(json.dumps(state, indent=2)+'\n')
print(state, flush=True)
PY
python3 -B "$tools/fabric.py" "$depth" "$out/fabric"
"$tools/eda.sh" bash -c '
    cd "$1"
    magic -dnull -noconsole -rcfile /opt/pdks/sky130A/libs.tech/magic/sky130A.magicrc fabric.tcl > magic.log 2>&1
    grep -x "Total DRC errors found: 0" magic.log
' p2 "$out/fabric"
"$tools/eda.sh" python3 -B "$tools/flow.py" "$depth" "$structure" "$out/fabric/leaf_fabric.gds" "$decoder" "$out/macro"

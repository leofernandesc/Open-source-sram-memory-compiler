#!/usr/bin/env bash
# Execute the authorized physical corners once, with different run directories.
set -euo pipefail
campaign=$1
container=$2
ref=$3
physical=build/phase3/strongarm_uniform_physical_20261202
code=tools/strongarm_physical_c250
test "$(git branch --show-current)" = feature/phase3-infra-leonardo
jq -e '.status=="PASS_SS_OFFLINE_REPLAY"' "$campaign/ss_replay_gate.json" >/dev/null

for corner in TT FF; do
    case_dir="$campaign/$corner"
    test ! -e "$case_dir/attempt.json"
    if [[ $corner == FF ]]; then
        jq -e '.verdict=="PHYSICAL_UNIFORM_C250_PASS_TT"' "$campaign/TT/qualification.json" >/dev/null
    fi
    expected=$(jq -er --arg c "$corner" '.preflight[$c].preflight_sha256' "$campaign/ss_replay_gate.json")
    test "$expected" = "$(sha256sum "$case_dir/preflight.json" | cut -d' ' -f1)"
    python3 -B "$code/prepare_c250.py" verify "$physical" "$case_dir" > "$case_dir/verified_before.json"
    test -z "$(pgrep -x ngspice || true)"
    printf '%s Starting %s\n' "$(date -Is)" "$corner"
    docker exec -w /work "$container" python3 -B tools/strongarm_uniform/run_once.py \
      "$case_dir" --timeout 7200 --stall 1200 > "$case_dir/launcher.log" 2>&1
    python3 -B "$code/prepare_c250.py" verify "$physical" "$case_dir" > "$case_dir/verified_after.json"
    OPENBLAS_NUM_THREADS=1 python3 -B "$code/analyze_c250.py" "$ref/build/phase3" build/phase3 "$physical" "$case_dir" \
      > "$case_dir/analysis.log" 2>&1
    printf '%s %s %s\n' "$(date -Is)" "$corner" "$(jq -r .verdict "$case_dir/qualification.json")"
done

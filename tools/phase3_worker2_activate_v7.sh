#!/usr/bin/env bash
# Switch M2 to its sealed v7 allocation at a completed v6 boundary.
set -euo pipefail
cd /home/danilo_cunha/projetos/ueletronica/projeto-sram-worker2
export GIT_TERMINAL_PROMPT=0 GCM_INTERACTIVE=never GCM_GUI_PROMPT=0
branch=integration/phase3-4x8-worker2
handoff=6c2397ee1a1d09b4c4cdf3aa82d73ab3f485dfe2
ack_ref=refs/remotes/origin/integration/phase3-4x8-worker2-collected
allocation=exchange/phase3-4x8-worker2/v7_handoff_20261208/handoff.json
image=isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8
[[ $(hostname) == DESKTOP-P4UHIV5 && $(git branch --show-current) == "$branch" ]]
git cat-file -e "$handoff^{commit}"
if ! docker image inspect "$image" >/dev/null 2>&1; then
    docker pull "$image"
fi
systemctl --user stop sram4x8-worker2.timer
printf '%s\n' 'Timer pausado. Aguardando término e publicação da atividade em execução.'
while [[ $(systemctl --user show -p ActiveState --value sram4x8-worker2.service) =~ ^(active|activating|deactivating|reloading)$ ]]; do
    sleep 15
done
[[ $(systemctl --user show -p Result --value sram4x8-worker2.service) == success ]]
mkdir -p build/phase3/supervisor_4x8
exec 9>build/phase3/supervisor_4x8/scheduler.lock
flock -x 9
if pgrep -x 'ngspice|magic|netgen' >/dev/null; then
    echo 'EDA ainda ativo; preservar a atividade e revisar antes de continuar.' >&2
    exit 1
fi
[[ -z $(git status --porcelain) ]]
git pull --ff-only origin "$branch"
if [[ ! -f $allocation ]]; then
    git push origin "HEAD:refs/heads/$branch"
    boundary=$(git rev-parse HEAD)
    printf 'Aguardando reauditoria M1 de %s\n' "$boundary"
    acknowledged=false
    for ((attempt=0; attempt<120; attempt++)); do
        if git fetch --no-tags --no-write-fetch-head origin "refs/heads/integration/phase3-4x8-worker2-collected:$ack_ref"; then
            collected=$(git show "$ack_ref:collection.json" | python3 -c 'import json,sys; print(json.load(sys.stdin)["sha"])')
            if [[ $collected == "$boundary" ]]; then
                acknowledged=true
                break
            fi
        fi
        sleep 30
    done
    [[ $acknowledged == true ]] || { echo 'Recibo de coleta M1 pendente; timer permanece pausado para nova tentativa.' >&2; exit 1; }
    [[ $(git rev-parse HEAD) == "$boundary" && -z $(git status --porcelain) ]]
    git cherry-pick "$handoff"
fi
printf '%s  %s\n' b67c20b59960cab5cc5546a7f61fc36baa5211e9967848602854d001f0a021e9 "$allocation" | sha256sum -c -
python3 tools/phase3_worker2_v7_queue.py check
git push origin "HEAD:refs/heads/$branch"
flock -u 9
systemctl --user enable --now sram4x8-worker2.timer
systemctl --user start --no-block sram4x8-worker2.service
printf '%s\n' 'Alocação v7 validada; supervisor M2 reativado.'

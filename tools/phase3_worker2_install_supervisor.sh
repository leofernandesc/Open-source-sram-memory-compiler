#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(hostname) == DESKTOP-P4UHIV5 ]]
[[ $(git branch --show-current) == integration/phase3-4x8-worker2 ]]
python3 tools/phase3_worker2_supervisor.py check >/dev/null
systemctl --user show-environment >/dev/null
units="$HOME/.config/systemd/user"
mkdir -p "$units"
cat > "$units/sram4x8-worker2.service" <<EOF
[Unit]
Description=SRAM 4x8 worker2 queue supervisor
[Service]
Type=oneshot
WorkingDirectory=$PWD
ExecStart=/usr/bin/python3 -u $PWD/tools/phase3_worker2_supervisor.py tick
TimeoutStartSec=infinity
EOF
cat > "$units/sram4x8-worker2.timer" <<'EOF'
[Unit]
Description=Resume eligible SRAM worker2 jobs
[Timer]
OnStartupSec=30s
OnUnitInactiveSec=60s
AccuracySec=5s
[Install]
WantedBy=timers.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now sram4x8-worker2.timer
loginctl show-user "$USER" -p Linger
systemctl --user list-timers sram4x8-worker2.timer --no-pager

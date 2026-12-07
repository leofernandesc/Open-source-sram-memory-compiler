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
Environment="PATH=$PATH"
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
cat > "$units/sram4x8-worker2-monitor.service" <<EOF
[Unit]
Description=SRAM 4x8 worker2 heartbeat publisher
[Service]
Type=oneshot
WorkingDirectory=$PWD
Environment="PATH=$PATH"
ExecStart=/usr/bin/python3 -u $PWD/tools/phase3_worker2_supervisor.py monitor
TimeoutStartSec=400s
EOF
cat > "$units/sram4x8-worker2-monitor.timer" <<'EOF'
[Unit]
Description=Publish SRAM worker2 status independently of EDA
[Timer]
OnStartupSec=15s
OnUnitInactiveSec=300s
AccuracySec=5s
[Install]
WantedBy=timers.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now sram4x8-worker2.timer sram4x8-worker2-monitor.timer
if ! loginctl enable-linger "$USER"; then
    echo "Linger unavailable; keep the WSL user session active." >&2
fi
loginctl show-user "$USER" -p Linger
systemctl --user list-timers 'sram4x8-worker2*' --no-pager

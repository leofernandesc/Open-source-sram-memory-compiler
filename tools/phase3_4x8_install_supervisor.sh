#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(hostname) == DESKTOP-FQDJ09B ]]
[[ $(git branch --show-current) == integration/phase3-danilo-ss ]]
python3 -m py_compile tools/phase3_4x8_supervisor.py tools/phase3_4x8_gpu_full.py
systemctl --user show-environment >/dev/null
units="$HOME/.config/systemd/user"
mkdir -p "$units"
for action in tick status fetch; do
  case "$action" in
    tick) interval=60s; timeout=infinity ;;
    status) interval=30s; timeout=25s ;;
    fetch) interval=300s; timeout=150s ;;
  esac
  cat > "$units/sram4x8-$action.service" <<EOF
[Unit]
Description=SRAM 4x8 M1 supervisor ($action)
[Service]
Type=oneshot
WorkingDirectory=$PWD
Environment="PATH=$PATH"
ExecStart=/usr/bin/python3 -u $PWD/tools/phase3_4x8_supervisor.py $action
TimeoutStartSec=$timeout
EOF
  cat > "$units/sram4x8-$action.timer" <<EOF
[Unit]
Description=SRAM 4x8 M1 timer ($action)
[Timer]
OnStartupSec=10s
OnUnitInactiveSec=$interval
AccuracySec=5s
[Install]
WantedBy=timers.target
EOF
done
systemctl --user daemon-reload
systemctl --user enable --now sram4x8-fetch.timer sram4x8-status.timer sram4x8-tick.timer
systemctl --user start sram4x8-status.service
systemctl --user list-timers 'sram4x8-*' --no-pager
loginctl show-user "$USER" -p Linger

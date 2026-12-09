#!/usr/bin/env bash
set -eo pipefail
MODE=clavier
if [[ "${1:-}" == "--manette" ]]; then MODE=manette;shift;fi
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=45 IGN_PARTITION=sealug_eau
if command -v gnome-terminal >/dev/null 2>&1; then
  TERMINAL=(gnome-terminal --wait --window --title='SEALUG eau — Pilotage' --)
elif command -v xterm >/dev/null 2>&1; then
  TERMINAL=(xterm -T 'SEALUG eau — Pilotage' -e)
else
  echo 'Installer gnome-terminal ou xterm pour ouvrir le terminal de pilotage.' >&2
  exit 1
fi
mkdir -p "$HERE/log"
PILOTAGE_SESSION="$(mktemp -d)"
setsid ros2 launch "$HERE/simulation.launch.py" "$@" > "$HERE/log/simulation.log" 2>&1 &
SIM_PID=$!
cleanup() {
  trap - EXIT INT TERM
  if [[ -s "$PILOTAGE_SESSION/pid" ]]; then
    python3 "$HERE/../scripts/arreter.py" "$(cat "$PILOTAGE_SESSION/pid")" 2>/dev/null || true
  fi
  python3 "$HERE/../scripts/arreter.py" "$SIM_PID" 2>/dev/null || true
  wait "$SIM_PID" 2>/dev/null || true
  rm -rf -- "$PILOTAGE_SESSION"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
echo 'Démarrage de la simulation eau (journal : simulation_eau/log/simulation.log)...'
READY=0
for _ in {1..30}; do
  if ! kill -0 "$SIM_PID" 2>/dev/null; then cat "$HERE/log/simulation.log";exit 1;fi
  if timeout 4 ros2 topic echo /sealug_eau/odom nav_msgs/msg/Odometry --once --no-daemon > /dev/null 2>&1; then READY=1;break;fi
  sleep 1
done
if [[ "$READY" != 1 ]]; then cat "$HERE/log/simulation.log";exit 1;fi
echo 'Simulation prête : ouverture du deuxième terminal pour le pilotage.'
"${TERMINAL[@]}" bash "$HERE/piloter.sh" "$MODE" "$PILOTAGE_SESSION/pid" &
TERMINAL_PID=$!
echo 'Garder le terminal de pilotage sélectionné. Ctrl+C ici arrête la session.'
while kill -0 "$TERMINAL_PID" 2>/dev/null; do
  if ! kill -0 "$SIM_PID" 2>/dev/null; then
    tail -40 "$HERE/log/simulation.log"
    exit 1
  fi
  sleep 1
done
wait "$TERMINAL_PID"

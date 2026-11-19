#!/usr/bin/env bash
# Simulation et pilotage dans un seul terminal. Ctrl+C arrête les deux.
set -eo pipefail
MODE=clavier
if [[ "${1:-}" == "--manette" ]]; then MODE=manette;shift;fi
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1
# Isole SEALUG de l'ancienne démonstration et de ses télécommandes.
export ROS_DOMAIN_ID=42
export IGN_PARTITION=sealug
cd "$ROOT"
colcon build --symlink-install --packages-select sealug
source "$ROOT/install/setup.bash"
mkdir -p log
setsid ros2 launch sealug simulation.launch.py "$@" > log/simulation.log 2>&1 &
SIM_PID=$!
cleanup() {
  trap - EXIT INT TERM
  python3 "$ROOT/scripts/arreter.py" "$SIM_PID" 2>/dev/null || true
  wait "$SIM_PID" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT TERM
echo 'Démarrage de Gazebo (journal : log/simulation.log)...'
READY=0
for _ in {1..45}; do
  if ! kill -0 "$SIM_PID" 2>/dev/null; then tail -40 log/simulation.log; exit 1; fi
  if timeout 3 ros2 control list_controllers 2>/dev/null | grep -Eq 'propulsion .*active'; then READY=1; break; fi
  sleep 1
done
if [[ "$READY" != 1 ]]; then tail -50 log/simulation.log; echo 'Contrôleur non prêt.'; exit 1; fi
if [[ "$MODE" == manette ]]; then
  ros2 launch "$ROOT/pilotage_manette/launch/manette.launch.py" cmd_topic:=/propulsion/cmd_vel_unstamped \
    "config:=${SEALUG_GAMEPAD_CONFIG:-$ROOT/pilotage_manette/config/manette_xbox.yaml}"
else
  ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args   -r cmd_vel:=/propulsion/cmd_vel_unstamped   -p speed:=0.1 -p turn:=0.8 -p repeat_rate:=10.0 -p key_timeout:=0.6
fi

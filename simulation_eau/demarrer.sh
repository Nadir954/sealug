#!/usr/bin/env bash
set -eo pipefail
MODE=clavier
if [[ "${1:-}" == "--manette" ]]; then MODE=manette;shift;fi
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=45 IGN_PARTITION=sealug_eau
mkdir -p "$HERE/log"
setsid ros2 launch "$HERE/simulation.launch.py" "$@" > "$HERE/log/simulation.log" 2>&1 &
SIM_PID=$!
cleanup() {
  trap - EXIT INT TERM
  python3 "$HERE/../scripts/arreter.py" "$SIM_PID" 2>/dev/null || true
  wait "$SIM_PID" 2>/dev/null || true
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
if [[ "$MODE" == manette ]]; then
  ros2 launch "$HERE/../pilotage_manette/launch/manette.launch.py" cmd_topic:=/sealug_eau/cmd_vel \
    "config:=${SEALUG_GAMEPAD_CONFIG:-$HERE/../pilotage_manette/config/manette_xbox.yaml}"
else
  ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args   -r cmd_vel:=/sealug_eau/cmd_vel -p speed:=0.1 -p turn:=0.5   -p repeat_rate:=10.0 -p key_timeout:=0.4
fi

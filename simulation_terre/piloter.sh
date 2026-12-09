#!/usr/bin/env bash
# Exécuté dans le terminal séparé par demarrer.sh.
set -eo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ -n "${2:-}" ]]; then printf '%s\n' "$$" > "$2"; fi
source /opt/ros/humble/setup.bash
source "$ROOT/install/setup.bash"
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=42 IGN_PARTITION=sealug
cd "$ROOT"
if [[ "${1:-clavier}" == manette ]]; then
  ros2 launch "$ROOT/pilotage_manette/launch/manette.launch.py" cmd_topic:=/propulsion/cmd_vel_unstamped \
    "config:=${SEALUG_GAMEPAD_CONFIG:-$ROOT/pilotage_manette/config/manette_xbox.yaml}"
else
  echo 'SEALUG : i avance, , recule, j/l tournent, k arrête la consigne.'
  ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args \
    -r cmd_vel:=/propulsion/cmd_vel_unstamped \
    -p speed:=0.1 -p turn:=0.8 -p repeat_rate:=10.0 -p key_timeout:=0.6
fi

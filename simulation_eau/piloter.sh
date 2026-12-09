#!/usr/bin/env bash
# Exécuté dans le terminal séparé par demarrer.sh.
set -eo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ -n "${2:-}" ]]; then printf '%s\n' "$$" > "$2"; fi
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=45 IGN_PARTITION=sealug_eau
cd "$HERE/.."
if [[ "${1:-clavier}" == manette ]]; then
  ros2 launch "$HERE/../pilotage_manette/launch/manette.launch.py" cmd_topic:=/sealug_eau/cmd_vel \
    "config:=${SEALUG_GAMEPAD_CONFIG:-$HERE/../pilotage_manette/config/manette_xbox.yaml}"
else
  echo 'SEALUG eau : i avance, , recule, j/l tournent, k coupe les poussées.'
  ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args \
    -r cmd_vel:=/sealug_eau/cmd_vel -p speed:=0.1 -p turn:=0.5 \
    -p repeat_rate:=10.0 -p key_timeout:=0.4
fi

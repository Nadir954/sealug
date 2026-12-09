#!/usr/bin/env bash
# Préparation du poste ; lancer sans sudo (les commandes système le demandent).
set -euo pipefail

usage() {
  cat <<'EOF'
Usage : ./scripts/installer.sh
Installe ROS 2 Humble, Gazebo Fortress et les dépendances SEALUG
sur Ubuntu 22.04 x86-64. Nécessite Internet et un accès sudo.
Ne compile pas le projet et ne lance pas la simulation.
EOF
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  '') ;;
  *) usage >&2; exit 2 ;;
esac
if (( $# > 0 )); then usage >&2; exit 2; fi

source /etc/os-release
if [[ "${ID:-}" != ubuntu || "${VERSION_ID:-}" != 22.04 ]]; then
  echo 'Installation prévue uniquement pour Ubuntu 22.04 (Jammy).' >&2
  exit 1
fi
if [[ "$(dpkg --print-architecture)" != amd64 ]]; then
  echo 'Installation SEALUG validée uniquement sur x86-64 (amd64).' >&2
  exit 1
fi
if (( EUID == 0 )); then
  echo 'Lancer ce script avec votre utilisateur habituel, sans sudo.' >&2
  exit 1
fi
if ! command -v sudo >/dev/null 2>&1; then
  echo 'sudo est nécessaire pour installer les paquets système.' >&2
  exit 1
fi

trap 'echo "Installation interrompue (ligne $LINENO). Corriger l’erreur puis relancer le script." >&2' ERR
sudo -v
sudo apt-get update
sudo apt-get install -y --no-remove ca-certificates curl software-properties-common locales
sudo add-apt-repository --no-update -y universe
sudo locale-gen en_US.UTF-8
export LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8

# Version officielle utilisée dans docs/INSTALLATION.md ; aucun curl | bash.
if ! dpkg-query -W -f='${Status}' ros2-apt-source 2>/dev/null | grep -qx 'install ok installed'; then
  INSTALL_TMP="$(mktemp -d)"
  trap 'rm -rf -- "$INSTALL_TMP"' EXIT
  curl --fail --location --retry 3 --proto '=https' --proto-redir '=https' \
    https://github.com/ros-infrastructure/ros-apt-source/releases/download/1.3.0/ros2-apt-source_1.3.0.jammy_all.deb \
    -o "$INSTALL_TMP/ros2-apt-source.deb"
  sudo dpkg -i "$INSTALL_TMP/ros2-apt-source.deb"
fi

sudo apt-get update
# Humble utilise Fortress via ros-gz (pas Gazebo Classic ni Harmonic).
sudo apt-get install -y --no-remove \
  build-essential cmake git python3-yaml \
  python3-colcon-common-extensions python3-rosdep python3-vcstool \
  ros-humble-desktop ros-dev-tools \
  ros-humble-xacro ros-humble-robot-state-publisher \
  ros-humble-joint-state-publisher-gui liburdfdom-tools \
  ros-humble-ros-gz \
  ros-humble-ros2-control ros-humble-ros2-controllers \
  ros-humble-gz-ros2-control ros-humble-gz-ros2-control-demos \
  ros-humble-teleop-twist-keyboard ros-humble-joy \
  xterm

if [[ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]]; then
  sudo rosdep init
fi
rosdep update --rosdistro humble

# Les scripts ROS ne sont pas tous compatibles avec nounset.
set +u
source /opt/ros/humble/setup.bash
set -u
for package in ros_gz_sim ros_gz_bridge gz_ros2_control joy; do
  ros2 pkg prefix "$package"
done
command -v ign >/dev/null
ign gazebo --versions

cat <<'EOF'

Installation terminée. Depuis la racine du dépôt :
  ./simulation_terre/demarrer.sh
  ./simulation_eau/demarrer.sh
Ajouter --manette pour utiliser une manette Xbox.
Les scripts de démarrage chargent ROS automatiquement.
Pour utiliser ros2 dans un autre terminal :
  source /opt/ros/humble/setup.bash
EOF

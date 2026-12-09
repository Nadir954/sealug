#!/usr/bin/env bash
# Simulation dans ce terminal, pilotage dans une fenêtre séparée.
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
if command -v gnome-terminal >/dev/null 2>&1; then
  TERMINAL=(gnome-terminal --wait --window --title='SEALUG — Pilotage' --)
elif command -v xterm >/dev/null 2>&1; then
  TERMINAL=(xterm -T 'SEALUG — Pilotage' -e)
else
  echo 'Installer gnome-terminal ou xterm pour ouvrir le terminal de pilotage.' >&2
  exit 1
fi
colcon build --symlink-install --packages-select sealug
source "$ROOT/install/setup.bash"
mkdir -p log
PILOTAGE_SESSION="$(mktemp -d)"
setsid ros2 launch sealug simulation.launch.py "$@" > log/simulation.log 2>&1 &
SIM_PID=$!
cleanup() {
  trap - EXIT INT TERM
  if [[ -s "$PILOTAGE_SESSION/pid" ]]; then
    python3 "$ROOT/scripts/arreter.py" "$(cat "$PILOTAGE_SESSION/pid")" 2>/dev/null || true
  fi
  python3 "$ROOT/scripts/arreter.py" "$SIM_PID" 2>/dev/null || true
  wait "$SIM_PID" 2>/dev/null || true
  rm -rf -- "$PILOTAGE_SESSION"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
echo 'Démarrage de Gazebo (journal : log/simulation.log)...'
READY=0
for _ in {1..45}; do
  if ! kill -0 "$SIM_PID" 2>/dev/null; then tail -40 log/simulation.log; exit 1; fi
  if timeout 5 python3 "$ROOT/simulation_terre/controleur_pret.py" 2>> log/controleur.log; then
    READY=1
    break
  fi
  sleep 1
done
if [[ "$READY" != 1 ]]; then
  tail -50 log/simulation.log
  echo 'Contrôleur non prêt. Diagnostic : log/controleur.log'
  tail -20 log/controleur.log
  exit 1
fi
echo 'Contrôleur prêt : ouverture du deuxième terminal pour le pilotage.'
"${TERMINAL[@]}" bash "$ROOT/simulation_terre/piloter.sh" "$MODE" "$PILOTAGE_SESSION/pid" &
TERMINAL_PID=$!
echo 'Garder le terminal de pilotage sélectionné. Ctrl+C ici arrête la session.'
while kill -0 "$TERMINAL_PID" 2>/dev/null; do
  if ! kill -0 "$SIM_PID" 2>/dev/null; then
    tail -40 log/simulation.log
    exit 1
  fi
  sleep 1
done
wait "$TERMINAL_PID"

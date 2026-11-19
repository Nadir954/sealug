#!/usr/bin/env bash
# Compatibilité avec les commandes historiques ; code dans la brique terre.
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
exec bash "$ROOT/simulation_terre/demarrer.sh" "$@"

#!/usr/bin/env bash
# Installe le projet, lance les tests, puis démarre le dashboard.
# Utilisation : ./scripts/run.sh
set -euo pipefail

cd "$(dirname "$0")/.." # racine du projet, quel que soit le dossier de départ

if [ ! -d .venv ]; then
    python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q -r requirements.txt

pytest -q # avec set -e, le script s'arrête ici si un test échoue

python -m src.app.dashboard # http://127.0.0.1:8050, Ctrl+C pour arrêter

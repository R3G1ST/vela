#!/usr/bin/env bash
# Пересборка английского каталога Vela.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

lupdate \
    vela/ui/VelaUI/*.qml \
    vela/ui/VelaUI/components/*.qml \
    vela/ui/VelaUI/pages/*.qml \
    vela/backend/*.py \
    -no-obsolete \
    -ts vela/translations/vela_en.ts

python3 tools/apply_en.py
lrelease vela/translations/vela_en.ts -qm vela/translations/vela_en.qm
echo "Готово: vela/translations/vela_en.qm"

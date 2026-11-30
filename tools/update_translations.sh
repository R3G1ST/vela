#!/usr/bin/env bash
# Пересборка английского каталога Senor.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

lupdate \
    senor/ui/SenorUI/*.qml \
    senor/ui/SenorUI/components/*.qml \
    senor/ui/SenorUI/pages/*.qml \
    senor/backend/*.py \
    -ts senor/translations/senor_en.ts

python3 tools/apply_en.py
lrelease senor/translations/senor_en.ts -qm senor/translations/senor_en.qm
echo "Готово: senor/translations/senor_en.qm"

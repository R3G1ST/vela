#!/usr/bin/env bash
# Сборка macOS-приложения Senor.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python -m PyInstaller --noconfirm --clean packaging/senor.spec

echo "Готово:"
echo "  dist/Senor.app"
echo "  dist/Senor/Senor"

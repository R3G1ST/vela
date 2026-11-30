#!/usr/bin/env bash
# Сборка macOS-приложения Vela.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python -m PyInstaller --noconfirm --clean packaging/vela.spec

echo "Готово:"
echo "  dist/Vela.app"
echo "  dist/Vela/Vela"

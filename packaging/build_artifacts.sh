#!/usr/bin/env bash
# Сборка macOS-артефактов Senor: .app, .dmg и .pkg (без подписи).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

VERSION="${SENOR_VERSION:-0.1.0}"
APP="dist/Senor.app"
DMG="dist/Senor-${VERSION}.dmg"
PKG="dist/Senor-${VERSION}.pkg"

echo "==> PyInstaller"
python -m PyInstaller --noconfirm --clean packaging/senor.spec

if [ ! -d "$APP" ]; then
  echo "Нет $APP — сборка не удалась" >&2
  exit 1
fi

echo "==> DMG"
rm -rf dist/dmg
mkdir -p dist/dmg
cp -R "$APP" dist/dmg/
ln -sfn /Applications dist/dmg/Applications
hdiutil create -volname "Senor" -srcfolder dist/dmg -ov -format UDZO "$DMG" >/dev/null

echo "==> PKG"
pkgbuild \
  --component "$APP" \
  --install-location /Applications \
  --identifier local.senor.app \
  --version "$VERSION" \
  "$PKG" >/dev/null

echo "==> Готово"
ls -lh "$DMG" "$PKG" "$APP"

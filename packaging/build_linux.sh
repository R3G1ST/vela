#!/usr/bin/env bash
# Сборка Vela для Linux: tar.gz + AppImage (если есть appimagetool).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

VERSION="${VELA_VERSION:-1.0.3}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

echo "==> PyInstaller"
"$PYTHON_BIN" -m PyInstaller --noconfirm --clean packaging/vela-linux.spec

DIST="dist/Vela"
ARCHIVE="dist/Vela-${VERSION}-linux-x86_64.tar.gz"

echo "==> tar.gz"
tar -C dist -czf "$ARCHIVE" Vela

echo "==> desktop-файл"
mkdir -p dist/Vela/share/applications
cp packaging/vela.desktop dist/Vela/share/applications/
mkdir -p dist/Vela/share/icons/hicolor/scalable/apps
cp assets/vela.svg dist/Vela/share/icons/hicolor/scalable/apps/vela.svg

echo "==> AppImage"
if command -v appimagetool >/dev/null 2>&1; then
  APPDIR="dist/Vela.AppDir"
  rm -rf "$APPDIR"
  mkdir -p "$APPDIR/usr/bin"
  cp -R dist/Vela/* "$APPDIR/usr/bin/" 2>/dev/null || true
  cp assets/vela.svg "$APPDIR/vela.svg"
  cp packaging/vela.desktop "$APPDIR/vela.desktop"
  cat > "$APPDIR/AppRun" <<'SH'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/Vela" "$@"
SH
  chmod +x "$APPDIR/AppRun"
  ARCH=x86_64 appimagetool "$APPDIR" "dist/Vela-${VERSION}-linux-x86_64.AppImage"
else
  echo "appimagetool не найден — AppImage не собран (см. docs/RELEASE.md)"
fi

echo "==> Готово"
ls -lh dist/Vela-${VERSION}-linux-x86_64.* 2>/dev/null || true

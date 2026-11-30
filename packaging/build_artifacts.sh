#!/usr/bin/env bash
# Сборка macOS-артефактов Vela: .app, .dmg и .pkg (без подписи).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

VERSION="${VELA_VERSION:-0.1.0}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
APP="dist/Vela.app"
DMG="dist/Vela-${VERSION}.dmg"
PKG="dist/Vela-${VERSION}.pkg"

echo "==> PyInstaller"
"$PYTHON_BIN" -m PyInstaller --noconfirm --clean packaging/vela.spec

if [ ! -d "$APP" ]; then
  echo "Нет $APP — сборка не удалась" >&2
  exit 1
fi

# Вшиваем ядро chiaki-ng внутрь Vela.app, чтобы пользователю не нужно было
# устанавливать его отдельно.
CORE_APP="${VELA_CHIAKI_APP:-/Applications/chiaki-ng.app}"
if [ -d "$CORE_APP" ]; then
  echo "==> Встраиваю chiaki-ng"
  mkdir -p "$APP/Contents/Resources"
  rm -rf "$APP/Contents/Resources/chiaki-ng.app"
  ditto "$CORE_APP" "$APP/Contents/Resources/chiaki-ng.app"
  CORE_PLIST="$APP/Contents/Resources/chiaki-ng.app/Contents/Info.plist"
  if [ -f "$CORE_PLIST" ]; then
    /usr/libexec/PlistBuddy -c "Set :CFBundleName Vela" "$CORE_PLIST" 2>/dev/null || true
    /usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName Vela" "$CORE_PLIST" 2>/dev/null || true
    cp packaging/vela.icns "$APP/Contents/Resources/chiaki-ng.app/Contents/Resources/chiaking.icns" 2>/dev/null || true
    codesign --force --deep --sign - "$APP/Contents/Resources/chiaki-ng.app" 2>/dev/null || true
  fi
else
  echo "!! chiaki-ng.app не найден — сборка без встроенного ядра"
fi

# PyInstaller оставляет Helpers симлинком на несуществующий путь;
# создаём корректную ссылку, чтобы xattr/codesign не падали.
FRAMEWORK="$APP/Contents/Frameworks/PySide6/Qt/lib/QtWebEngineCore.framework"
if [ -d "$FRAMEWORK/Versions/Resources/Helpers" ] && [ ! -e "$FRAMEWORK/Versions/A/Helpers" ]; then
  ln -sfn ../Resources/Helpers "$FRAMEWORK/Versions/A/Helpers"
fi

echo "==> DMG"
rm -rf dist/dmg
mkdir -p dist/dmg
cp -R "$APP" dist/dmg/
ln -sfn /Applications dist/dmg/Applications
cp packaging/DMG-README.txt dist/dmg/"ПРОЧТИ МЕНЯ.txt"
cp packaging/install.command dist/dmg/"Vela — установить и открыть.command"
cp packaging/launch.command dist/dmg/"Vela — запустить.command"
chmod +x dist/dmg/"Vela — установить и открыть.command" dist/dmg/"Vela — запустить.command"
hdiutil create -volname "Vela" -srcfolder dist/dmg -ov -format UDZO "$DMG" >/dev/null

echo "==> PKG (postinstall снимает карантин)"
rm -rf dist/pkgroot
mkdir -p dist/pkgroot/Applications
cp -R "$APP" dist/pkgroot/Applications/
pkgbuild \
  --root dist/pkgroot \
  --scripts packaging/pkg-scripts \
  --install-location / \
  --identifier local.vela.app \
  --version "$VERSION" \
  "$PKG" >/dev/null

echo "==> Готово"
ls -lh "$DMG" "$PKG" "$APP"

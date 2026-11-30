#!/bin/bash
# Установка Vela из DMG с обходом Gatekeeper для неподписанной сборки.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)/Vela.app"
DEST="/Applications/Vela.app"

if [ ! -d "$SRC" ]; then
  echo "Vela.app не найден рядом со скриптом."
  read -r -p "Нажмите Enter, чтобы закрыть..."
  exit 1
fi

echo "Копирую Vela в /Applications…"
rm -rf "$DEST"
cp -R "$SRC" "$DEST"

echo "Снимаю карантин…"
xattr -dr com.apple.quarantine "$DEST" 2>/dev/null || true
codesign --force --deep --sign - "$DEST" 2>/dev/null || true

echo "Запускаю Vela…"
open "$DEST"

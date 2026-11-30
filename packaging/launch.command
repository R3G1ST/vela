#!/bin/bash
# Запуск Vela в обход LaunchServices/Gatekeeper (двойной клик или из Терминала).
APP="/Applications/Vela.app"
if [ ! -d "$APP" ]; then
  echo "Vela не найдена в /Applications."
  read -r -p "Нажмите Enter, чтобы закрыть..."
  exit 1
fi

xattr -cr "$APP" 2>/dev/null || true
codesign --force --deep --sign - "$APP" 2>/dev/null || true

exec "$APP/Contents/MacOS/Vela"

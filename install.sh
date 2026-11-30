#!/bin/bash
# Установка Vela на macOS (рекомендуемый способ).
#
#   curl -fsSL -o /tmp/vela-install.sh https://raw.githubusercontent.com/R3G1ST/vela/main/install.sh
#   bash /tmp/vela-install.sh
#
# Скрипт сам находит последний релиз, ставит пакет с -allowUntrusted,
# снимает карантин, подписывает ad-hoc и запускает приложение.
#
# Можно указать версию явно:  bash install.sh 1.0.2
set -euo pipefail

REPO="R3G1ST/vela"
APP="/Applications/Vela.app"
VERSION="${1:-}"

echo "== Vela installer =="

if [ -z "$VERSION" ]; then
  echo "Ищу последний релиз…"
  VERSION=$(curl -fsSL "https://api.github.com/repos/$REPO/releases/latest" \
    | python3 -c 'import sys, json; print(json.load(sys.stdin)["tag_name"].lstrip("v"))')
fi

if [ -z "$VERSION" ]; then
  echo "Не удалось определить версию. Укажите её: bash install.sh 1.0.2" >&2
  exit 1
fi

PKG="/tmp/Vela-${VERSION}.pkg"
URL="https://github.com/$REPO/releases/download/v${VERSION}/Vela-${VERSION}.pkg"

echo "Версия: $VERSION"
if [ "${VELA_DRY_RUN:-0}" = "1" ]; then
  echo "dry-run: $URL"
  exit 0
fi
echo "Скачиваю: $URL"
curl -fL --retry 3 -o "$PKG" "$URL"

echo "Закрываю запущенную Vela, если она открыта…"
osascript -e 'tell application "Vela" to quit' >/dev/null 2>&1 || true

echo "Устанавливаю (потребуется пароль администратора)…"
sudo installer -pkg "$PKG" -target / -allowUntrusted

if [ ! -d "$APP" ]; then
  echo "Установка не удалась: $APP не найден" >&2
  exit 1
fi

echo "Снимаю карантин…"
sudo xattr -cr "$APP" 2>/dev/null || true

echo "Подписываю ad-hoc…"
sudo codesign --force --deep --sign - "$APP" 2>/dev/null || true

echo "Готово. Запускаю Vela…"
if ! open "$APP"; then
  echo "LaunchServices заблокировал запуск — запускаю бинарник напрямую."
  "$APP/Contents/MacOS/Vela" &
fi

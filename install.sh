#!/bin/bash
# Установка Vela на macOS с обходом Gatekeeper.
# Использование:
#   ./install.sh                 # поставить локальный dist/Vela-*.pkg
#   ./install.sh /path/Vela.pkg  # конкретный пакет
set -u

APP="/Applications/Vela.app"
PKG="${1:-}"

if [ -z "$PKG" ]; then
  PKG=$(ls -t dist/Vela-*.pkg 2>/dev/null | head -1)
fi

echo "== Vela installer =="

if [ -n "$PKG" ] && [ -f "$PKG" ]; then
  echo "Пакет: $PKG"
  echo "Устанавливаю (может потребоваться пароль администратора)…"
  sudo installer -pkg "$PKG" -target / -allowUntrusted || {
    echo "installer не смог установить пакет"; exit 1;
  }
else
  echo "Пакет не найден рядом. Если Vela уже установлена — продолжаю."
fi

if [ ! -d "$APP" ]; then
  echo "Не нахожу $APP. Укажите путь к Vela.app вручную." >&2
  exit 1
fi

echo "Снимаю карантин…"
sudo xattr -cr "$APP" 2>/dev/null || true

echo "Подписываю ad-hoc…"
sudo codesign --force --deep --sign - "$APP" 2>/dev/null || true

echo "Проверка подписи:"
codesign --verify --deep --strict "$APP" && echo "  подпись целостна"

echo "Запускаю Vela…"
if ! open "$APP" 2>/dev/null; then
  echo "LaunchServices заблокировал запуск — запускаю бинарник напрямую."
  "$APP/Contents/MacOS/Vela" &
fi

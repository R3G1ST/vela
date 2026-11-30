# Vela __VERSION__ — Remote Play для PlayStation (macOS)

## Установка (рекомендуется)

```bash
curl -fsSL -o /tmp/vela-install.sh https://raw.githubusercontent.com/R3G1ST/vela/main/install.sh
bash /tmp/vela-install.sh
```

Скрипт сам скачает последний релиз (`Vela-__VERSION__.pkg`), установит его
с `-allowUntrusted`, снимет карантин, подпишет ad-hoc и запустит Vela.

Вручную, если нужно:

```bash
curl -L -o /tmp/Vela.pkg https://github.com/R3G1ST/vela/releases/download/v__VERSION__/Vela-__VERSION__.pkg
sudo installer -pkg /tmp/Vela.pkg -target / -allowUntrusted
sudo xattr -cr /Applications/Vela.app
sudo codesign --force --deep --sign - /Applications/Vela.app
open /Applications/Vela.app
```

Если LaunchServices всё равно блокирует запуск:

```bash
/Applications/Vela.app/Contents/MacOS/Vela
```

## Что нового

__CHANGELOG__

## Требования

- macOS 12+ (Apple Silicon или Intel).
- Для стрима — установленный [chiaki-ng](https://github.com/chiaki-ng/chiaki-ng).

## Известные ограничения

- Только macOS.
- Сборка не подписана: установка идёт через `installer -allowUntrusted`.
- Автоустановка обновлений не реализована — только проверка и ссылка.

Licensed under AGPL-3.0-only.

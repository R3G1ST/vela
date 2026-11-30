# Сборка и релиз

## macOS

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]" pyinstaller
packaging/build_macos.sh
# результат: dist/Senor.app
```

Проверка запуска:

```bash
SENOR_CONFIG_DIR=/tmp/senor-check QT_QPA_PLATFORM=offscreen \
  dist/Senor.app/Contents/MacOS/Senor
```

Подпись и нотаризация (нужны сертификаты Apple):

```bash
codesign --deep --force --sign "Developer ID Application: ..." dist/Senor.app
xcrun notarytool submit dist/Senor.dmg --keychain-profile senor --wait
xcrun stapler staple dist/Senor.app
```

## Linux (план)

1. `pyinstaller packaging/senor.spec` в Ubuntu 24.04.
2. Упаковать `dist/Senor` в `tar.gz`.
3. AppImage: `appimagetool` по AppDir из `dist/Senor`.
4. Flatpak: манифест `flatpak/local.senor.Senor.yml` (Python + PySide6 из
   Flatpak SDK) — задача E6-02.

## Windows (план)

`pyinstaller packaging/senor.spec` под Windows 11, затем Inno Setup или zip.

## Версии

Версия берётся из `senor/backend/app.py` (`APP_VERSION`) и дублируется в
`packaging/senor.spec` (`CFBundleShortVersionString`) — синхронизировать при
релизе.

## Чек-лист релиза

- [ ] `make check` зелёный (тесты, покрытие ≥ 80 %, скриншоты).
- [ ] Версия обновлена в `pyproject.toml`, `senor/__init__.py`, spec.
- [ ] `CHANGELOG.md` содержит раздел релиза.
- [ ] Собран и запущен артефакт на чистой машине.
- [ ] Проверены RU и EN, тёмная/светлая/OLED.
- [ ] Тег `vX.Y.Z`, артефакты приложены к GitHub Release.

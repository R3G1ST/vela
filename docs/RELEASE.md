# Сборка и релиз

## macOS (без подписи)

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]" pyinstaller
packaging/build_artifacts.sh
# результат:
#   dist/Senor.app
#   dist/Senor-0.1.0.dmg  — drag & drop в Applications
#   dist/Senor-0.1.0.pkg  — установщик
```

Сборка **не подписывается** (решение продукта). При первом запуске macOS
покажет предупреждение. Обход для пользователя:

1. Правый клик по `Senor.app` → **Открыть** → **Открыть**.
2. Либо: Системные настройки → Конфиденциальность и безопасность →
   «Всё равно открыть».
3. Либо в терминале: `xattr -dr com.apple.quarantine /Applications/Senor.app`.

Без подписи нельзя нотаризовать приложение, поэтому предупреждение будет
всегда — это ожидаемо и описано в релизных заметках.

Проверка запуска:

```bash
SENOR_CONFIG_DIR=/tmp/senor-check QT_QPA_PLATFORM=offscreen \
  dist/Senor.app/Contents/MacOS/Senor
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

## GitHub Release

Тег `v0.1.0` запускает `.github/workflows/release.yml`: тесты, сборка
`.app`, `.dmg`, `.pkg` и прикрепление файлов к релизу.

```bash
git tag v0.1.0
git push origin v0.1.0
```

## Чек-лист релиза

- [ ] `make check` зелёный (тесты, покрытие ≥ 80 %, скриншоты).
- [ ] Версия обновлена в `pyproject.toml`, `senor/__init__.py`, spec.
- [ ] `CHANGELOG.md` содержит раздел релиза.
- [ ] Собран и запущен артефакт на чистой машине.
- [ ] DMG и PKG приложены к релизу, инструкция про Gatekeeper в заметках.
- [ ] Проверены RU и EN, тёмная/светлая/OLED.
- [ ] Тег `vX.Y.Z`, артефакты приложены к GitHub Release.

# Сборка и релиз

## macOS (без подписи)

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]" pyinstaller
packaging/build_artifacts.sh
# результат:
#   dist/Vela.app
#   dist/Vela-0.1.0.dmg  — drag & drop в Applications
#   dist/Vela-0.1.0.pkg  — установщик
```

Сборка **не подписывается** (решение продукта). При первом запуске macOS
покажет предупреждение. Обход для пользователя:

1. Правый клик по `Vela.app` → **Открыть** → **Открыть**.
2. Либо: Системные настройки → Конфиденциальность и безопасность →
   «Всё равно открыть».
3. Либо в терминале: `xattr -dr com.apple.quarantine /Applications/Vela.app`.

Без подписи нельзя нотаризовать приложение, поэтому предупреждение будет
всегда. В DMG кладётся `Vela — установить и открыть.command`, который
копирует приложение, снимает карантин и запускает его. PKG содержит
`postinstall`, снимающий карантин автоматически. Для сложных случаев есть
`install.sh` в корне репозитория: ставит пакет с `-allowUntrusted`, чистит
карантин, подписывает ad-hoc и запускает приложение.

Проверка запуска:

```bash
VELA_CONFIG_DIR=/tmp/vela-check QT_QPA_PLATFORM=offscreen \
  dist/Vela.app/Contents/MacOS/Vela
```

## Linux (план)

1. `pyinstaller packaging/vela.spec` в Ubuntu 24.04.
2. Упаковать `dist/Vela` в `tar.gz`.
3. AppImage: `appimagetool` по AppDir из `dist/Vela`.
4. Flatpak: манифест `flatpak/local.vela.Vela.yml` (Python + PySide6 из
   Flatpak SDK) — задача E6-02.

## Windows (план)

`pyinstaller packaging/vela.spec` под Windows 11, затем Inno Setup или zip.

## Версии

Версия берётся из `vela/backend/app.py` (`APP_VERSION`) и дублируется в
`packaging/vela.spec` (`CFBundleShortVersionString`) — синхронизировать при
релизе.

## Публикация релиза

Тело релиза генерируется из шаблона `docs/RELEASE-NOTES-TEMPLATE.md`
(подставляются версия и раздел CHANGELOG):

```bash
python tools/release_body.py 1.0.3 > /tmp/body.json
```

Затем — тег, push и создание релиза с артефактами. В теле релиза всегда
первым идёт установка через `install.sh` — она не зависит от версии.

## GitHub Release

Тег `v1.0.0` запускает `.github/workflows/release.yml`: тесты, сборка
`.app`, `.dmg`, `.pkg` и прикрепление файлов к релизу.

```bash
git tag v1.0.0
git push origin v1.0.0
```

## Чек-лист релиза

- [ ] `make check` зелёный (тесты, покрытие ≥ 80 %, скриншоты).
- [ ] Версия обновлена в `pyproject.toml`, `vela/__init__.py`, spec.
- [ ] `CHANGELOG.md` содержит раздел релиза.
- [x] Собран и запущен артефакт на чистой машине.
- [x] DMG и PKG собраны, инструкция про Gatekeeper в заметках.
- [ ] Проверены RU и EN, тёмная/светлая/OLED.
- [ ] Тег `vX.Y.Z`, артефакты приложены к GitHub Release.

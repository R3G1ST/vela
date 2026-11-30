# Архитектура

## Слои

```
senor/
  ui/SenorUI/          QML: тема, компоненты, экраны
  backend/             Python: модели, хранение, сервисы
  app.py               сборка QGuiApplication + QQmlApplicationEngine
tools/shots.py         скриншоты и визуальная регрессия
tests/                 unit + QML smoke
```

QML не знает, откуда данные: всё приходит через context property `App`
(`AppController`). Это позволяет заменить Python-backend на C++-биндинги
chiaki-ng без переписывания интерфейса.

## Поток данных

```
QML (bindings)  ⇄  AppController  ⇄  ConsoleListModel / Settings / PSN / Discovery
                                          │
                                          └── JSON в QStandardPaths.AppConfigLocation
```

- `ConsoleListModel` — `QAbstractListModel`; делегаты получают роль `entry`.
- `Settings` — типизированные свойства, запись при каждом изменении.
- `Discovery` — `chiaki-cli discover` в фоне, таймаут 8 с; при отсутствии CLI
  возвращает демо-консоли и помечает режим.
- `Launcher` — ищет `chiaki-ng`/`chiaki` и запускает; иначе UI переходит в
  демонстрационный стрим.
- `PsnAccount` — хранение токена; OAuth выполняет ядро chiaki-ng.

## Почему Python-оболочка

Сейчас это **reference-реализация UX**: она запускается без сборки C++ и
позволяет проверять сценарии, тексты и раскладку. Продакшн-путь:

1. QML переносится в `gui/src/qml/` chiaki-ng без изменений.
2. `AppController` заменяется на C++-объекты (`QmlBackend`), свойства — те же.
3. Python-версия остаётся стендом для дизайна и скриншот-тестов.

См. `adr/0001-python-reference-shell.md`.

## Интеграция с chiaki-ng

- Консоли: `chiaki-cli discover` + `hosts.json` chiaki.
- Стрим: запуск бинарника chiaki-ng с профилем; позже — встроенный рендер.
- PSN: токен и Account ID в формате chiaki.
- Настройки: маппинг 1:1 на ключи chiaki-ng.

## Ограничения

- Демо-режим не воспроизводит видео и ввод — только UX.
- Python-слой не годится для финальной поставки на Switch/Android.
- QML-компоненты используют Qt 6.5+ API (`grabToImage`, `HoverHandler`).

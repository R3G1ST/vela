# <img src="assets/vela.svg" width="56" align="top" alt=""> Vela

Современный интерфейс Remote Play для PlayStation 5/4: русский по умолчанию,
понятные настройки, нормальная работа с геймпада. Ядро протокола — chiaki-ng,
Vela отвечает за опыт.

![Главный экран](screenshots/01-home.png)

## Установка (рекомендуется)

```bash
curl -fsSL -o /tmp/vela-install.sh https://raw.githubusercontent.com/R3G1ST/vela/main/install.sh
bash /tmp/vela-install.sh
```

Скрипт сам находит последний релиз, ставит пакет с `-allowUntrusted`,
снимает карантин, подписывает ad-hoc и запускает Vela. Пароль администратора
нужен только для установки.

Альтернативы: [релизы](https://github.com/R3G1ST/vela/releases/latest) —
`.pkg` (установщик) или `.dmg` (перетащить в Applications). Подробности и
обход Gatekeeper — в [руководстве](docs/USER-GUIDE.md).

Для стрима нужен установленный [chiaki-ng](https://github.com/chiaki-ng/chiaki-ng).

## Статус

**v1.0.10 — рабочий релиз для macOS.** Vela запускает chiaki-ng с вашим
профилем, помнит консоли и последнюю сессию, хранит токен PSN, показывает
логи и раскладки контроллеров. Русский язык по умолчанию, английский —
переключателем. Демо-режим используется только если ядро не найдено и
честно помечен в интерфейсе.

## Запуск

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
vela
# или
python -m vela
```

Требуется Python 3.9+ и PySide6 (Qt 6.8+).

## Разработка

```bash
make check     # тесты + смоук + скриншоты
make test      # только pytest
make shots     # перегенерировать screenshots/
make baseline  # обновить эталоны скриншотов
make shots-check # сравнить с эталоном
make smoke     # проверить запуск и экраны без окна
make layout-check # переполнение текста на 1280×800
make package   # собрать .app через PyInstaller
make artifacts # .app + .dmg + .pkg
make run       # запустить приложение
```

## Что уже работает

- Главный экран: карточки консолей, статусы, выбор, пустое состояние.
- Добавление/удаление консолей, JSON-хранение в `~/.config/vela`.
- Поиск в локальной сети (`chiaki-cli discover`), демо-фолбэк.
- Настройки: пресеты, битрейт, разрешение, FPS, HDR, zero-copy, бэкенд, VSync,
  статистика; валидация и автосохранение.
- PSN: токен, Account ID, маска, статус.
- Диагностика окружения и просмотр логов с фильтрами.
- Поиск по настройкам с переходом в раздел.
- Тёмная, светлая и OLED-темы.
- Навигация стрелками/Enter/Esc без мыши.
- Онбординг из трёх шагов, оверлей стрима (демо).
- 63 автотеста + QML-смоук, экран логов.

## Скриншоты

| | |
|---|---|
| ![](screenshots/01-home.png) | ![](screenshots/02-settings.png) |
| ![](screenshots/03-stream.png) | ![](screenshots/04-psn.png) |
| ![](screenshots/05-onboarding.png) | ![](screenshots/06-onboarding-step2.png) |
| ![](screenshots/07-logs.png) | ![](screenshots/08-light-home.png) |
| ![](screenshots/09-controllers.png) | |

## Документация

- [Руководство пользователя](docs/USER-GUIDE.md) — установка, первый запуск, стрим, настройки.
- [Безопасность](SECURITY.md) — данные, сеть, сообщения об уязвимостях.

## Документы студии

- [`docs/STUDIO.md`](docs/STUDIO.md) — роли, процесс, quality gates
- [`docs/PRODUCT.md`](docs/PRODUCT.md) — видение и границы релиза
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — M0.1 → M1.0
- [`docs/BACKLOG.md`](docs/BACKLOG.md) — задачи и текущая итерация
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — слои и интеграция
- [`docs/QA.md`](docs/QA.md) — тест-план и чек-лист приёмки

## Лицензия

AGPL-3.0-only. Ядро chiaki-ng распространяется на тех же условиях.

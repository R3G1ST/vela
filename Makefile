PYTHON ?= python3
VENV ?= .venv
BIN := $(VENV)/bin

.PHONY: help venv install run smoke test check shots baseline shots-check layout-check lint translations i18n-check package artifacts clean

help:
	@echo "make install  — создать venv и поставить зависимости"
	@echo "make run      — запустить приложение"
	@echo "make test     — прогнать тесты"
	@echo "make shots    — перегенерировать скриншоты"
	@echo "make check    — тесты + смоук + скриншоты"

venv:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --quiet --upgrade pip

install: venv
	$(BIN)/pip install -e ".[dev]"

run:
	$(BIN)/python -m vela

smoke:
	QT_QPA_PLATFORM=offscreen QT_QUICK_CONTROLS_STYLE=Basic $(BIN)/python -m vela --smoke

test:
	QT_QPA_PLATFORM=offscreen QT_QUICK_CONTROLS_STYLE=Basic $(BIN)/python -m pytest -q --cov=vela --cov-report=term-missing:skip-covered

shots:
	$(BIN)/python tools/shots.py

baseline: shots
	rm -rf screenshots/baseline && mkdir -p screenshots/baseline
	cp screenshots/*.png screenshots/baseline/

shots-check:
	$(BIN)/python tools/compare_screenshots.py

layout-check:
	QT_QPA_PLATFORM=offscreen QT_QUICK_CONTROLS_STYLE=Basic $(BIN)/python tools/check_layout.py

translations:
	tools/update_translations.sh

i18n-check:
	$(BIN)/python tools/check_translations.py

check: test shots shots-check

lint:
	$(BIN)/python -m compileall -q vela tests tools

icon:
	$(PYTHON) tools/make_icon.py

package:
	$(BIN)/python -m PyInstaller --noconfirm --clean packaging/vela.spec

artifacts:
	VELA_VERSION=$$( $(BIN)/python -c "from vela.backend.app import APP_VERSION; print(APP_VERSION)" ) packaging/build_artifacts.sh

clean:
	rm -rf $(VENV) .pytest_cache **/__pycache__ build dist .coverage coverage.xml

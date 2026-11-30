import os

from senor.backend.launcher import Launcher, resolve_binary
from senor.backend.settings import Settings


def _make_exe(path):
    path.write_text("#!/bin/sh\nexit 0\n")
    path.chmod(0o755)
    return path


def test_env_wins(tmp_path):
    exe = _make_exe(tmp_path / "chiaki-env")
    assert resolve_binary(str(exe), "", which=lambda _: None, bundles=[]) == str(exe)


def test_custom_setting_used(tmp_path):
    exe = _make_exe(tmp_path / "chiaki-custom")
    assert resolve_binary("", str(exe), which=lambda _: None, bundles=[]) == str(exe)


def test_path_fallback():
    assert resolve_binary("", "", which=lambda name: "/usr/bin/" + name, bundles=[]) == "/usr/bin/chiaki-ng"


def test_bundle_fallback(tmp_path):
    exe = _make_exe(tmp_path / "bundle")
    assert resolve_binary("", "", which=lambda _: None, bundles=[tmp_path / "nope", exe]) == str(exe)


def test_missing_returns_empty(tmp_path):
    assert resolve_binary(str(tmp_path / "nope"), str(tmp_path / "nope2"), which=lambda _: None, bundles=[]) == ""


def test_launcher_uses_settings(config_dir, tmp_path):
    exe = _make_exe(tmp_path / "chiaki-settings")
    settings = Settings()
    settings.binaryPath = str(exe)
    launcher = Launcher(settings)
    assert launcher.available is True
    assert launcher.binary == str(exe)


def test_launcher_unavailable(config_dir, monkeypatch):
    monkeypatch.delenv("SENOR_CHIAKI_BIN", raising=False)
    monkeypatch.setattr("senor.backend.launcher.PATH_CANDIDATES", ())
    monkeypatch.setattr("senor.backend.launcher.bundle_candidates", lambda: [])
    launcher = Launcher(Settings())
    assert launcher.binary == ""
    assert launcher.available is False


def test_launch_reports_fast_failure(config_dir, tmp_path, app):
    script = tmp_path / "chiaki-broken"
    script.write_text("#!/bin/sh\necho 'No configuration found' >&2\nexit 1\n")
    script.chmod(0o755)

    settings = Settings()
    settings.binaryPath = str(script)
    launcher = Launcher(settings)

    errors = []
    launcher.failed.connect(errors.append)
    console = type("C", (), {"name": "PS5", "address": "10.0.0.5"})()

    assert launcher.launch(console) is True
    launcher.wait(4.0)
    from PySide6.QtCore import QCoreApplication

    QCoreApplication.processEvents()
    assert errors and "No configuration found" in errors[0]

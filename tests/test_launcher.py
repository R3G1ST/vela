import os

from vela.backend.launcher import Launcher, resolve_binary
from vela.backend.settings import Settings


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
    monkeypatch.delenv("VELA_CHIAKI_BIN", raising=False)
    monkeypatch.setattr("vela.backend.launcher.PATH_CANDIDATES", ())
    monkeypatch.setattr("vela.backend.launcher.bundle_candidates", lambda: [])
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
    assert errors and "не зарегистрирована" in errors[0]


def test_bundled_core_priority(tmp_path):
    exe = _make_exe(tmp_path / "chiaki-bundled")
    assert resolve_binary("", "", which=lambda _: None, bundles=[], bundled=[exe]) == str(exe)
    assert resolve_binary("", "", which=lambda _: "/usr/bin/chiaki", bundles=[], bundled=[exe]) == str(exe)


def test_bundled_candidates_paths(monkeypatch, tmp_path):
    from vela.backend import launcher

    fake_exe = tmp_path / "Vela.app/Contents/MacOS/Vela"
    fake_exe.parent.mkdir(parents=True)
    fake_exe.write_text("")
    monkeypatch.setattr(launcher.sys, "executable", str(fake_exe))
    monkeypatch.delattr(launcher.sys, "_MEIPASS", raising=False)
    paths = launcher.bundled_core_candidates()
    assert paths[0] == tmp_path / "Vela.app/Contents/Resources/chiaki-ng.app/Contents/MacOS/chiaki"


def test_stream_env_drops_pyinstaller_qt(monkeypatch):
    from vela.backend.launcher import stream_env

    env = stream_env(
        {
            "HOME": "/Users/test",
            "PATH": "/usr/bin",
            "QT_PLUGIN_PATH": "/Vela.app/Frameworks/PySide6/Qt/plugins",
            "QML2_IMPORT_PATH": "/Vela.app/Frameworks/PySide6/Qt/qml",
            "QT_QPA_PLATFORM": "offscreen",
            "DYLD_LIBRARY_PATH": "/tmp/lib",
            "PYTHONHOME": "/tmp/python",
        }
    )
    assert env == {"HOME": "/Users/test", "PATH": "/usr/bin"}


def test_double_launch_is_ignored(config_dir, tmp_path, app):
    script = tmp_path / "chiaki-slow"
    script.write_text("#!/bin/sh\nsleep 5\n")
    script.chmod(0o755)

    settings = Settings()
    settings.binaryPath = str(script)
    launcher = Launcher(settings)
    console = type("C", (), {"name": "PS5", "address": "10.0.0.5"})()

    assert launcher.launch(console) is True
    first = launcher._process
    assert launcher.launch(console) is True
    assert launcher._process is first
    first.kill()
    first.wait()


def test_app_bundle_for(tmp_path):
    from vela.backend.launcher import app_bundle_for

    binary = tmp_path / "Vela.app/Contents/Resources/chiaki-ng.app/Contents/MacOS/chiaki"
    assert app_bundle_for(binary) == tmp_path / "Vela.app/Contents/Resources/chiaki-ng.app"
    assert app_bundle_for(tmp_path / "usr/bin/chiaki") is None


def test_open_launch_command_macos(monkeypatch, tmp_path):
    from vela.backend import launcher

    monkeypatch.setattr(launcher.sys, "platform", "darwin")
    binary = tmp_path / "Vela.app/Contents/Resources/chiaki-ng.app/Contents/MacOS/chiaki"
    cmd = launcher.open_launch_command(str(binary), ["--fullscreen", "stream", "PS5", "1.2.3.4"])
    assert cmd[:5] == ["/usr/bin/open", "-n", "-W", "-a", str(tmp_path / "Vela.app/Contents/Resources/chiaki-ng.app")]
    assert cmd[5] == "--args"


def test_open_launch_command_linux(monkeypatch, tmp_path):
    from vela.backend import launcher

    monkeypatch.setattr(launcher.sys, "platform", "linux")
    binary = tmp_path / "Vela.app/Contents/Resources/chiaki-ng.app/Contents/MacOS/chiaki"
    assert launcher.open_launch_command(str(binary), []) is None

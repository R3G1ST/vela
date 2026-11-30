import plistlib

from senor.backend.launcher import (
    MIN_CORE_VERSION,
    compare_versions,
    parse_version,
    probe_core_version,
    read_bundle_version,
)


def test_parse_version():
    assert parse_version("chiaki-ng 1.10.1") == (1, 10, 1)
    assert parse_version("v1.9") == (1, 9, 0)
    assert parse_version("no version") is None
    assert parse_version("") is None


def test_compare():
    assert compare_versions((1, 10, 0), MIN_CORE_VERSION) == 0
    assert compare_versions((1, 9, 9), MIN_CORE_VERSION) < 0
    assert compare_versions((2, 0, 0), MIN_CORE_VERSION) > 0


def test_bundle_version(tmp_path):
    app = tmp_path / "chiaki-ng.app" / "Contents"
    macos = app / "MacOS"
    macos.mkdir(parents=True)
    binary = macos / "chiaki-ng"
    binary.write_text("")
    (app / "Info.plist").write_bytes(
        plistlib.dumps({"CFBundleShortVersionString": "1.10.1"})
    )
    assert read_bundle_version(binary) == "1.10.1"
    assert probe_core_version(str(binary)) == "1.10.1"


def test_probe_from_cli(tmp_path):
    script = tmp_path / "chiaki-test"
    script.write_text("#!/bin/sh\necho 'chiaki-ng 1.10.1'\n")
    script.chmod(0o755)
    assert "1.10.1" in probe_core_version(str(script))

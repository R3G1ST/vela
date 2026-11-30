from senor.backend.launcher import build_stream_args


def test_minimal_command():
    assert build_stream_args("/usr/bin/chiaki-ng", "PS5", "192.168.1.42") == [
        "/usr/bin/chiaki-ng", "stream", "PS5", "192.168.1.42"
    ]


def test_full_options():
    args = build_stream_args(
        "chiaki", "Гостиная", "10.0.0.5", profile="tv", fullscreen=True, opengl=True
    )
    assert args == [
        "chiaki", "stream", "Гостиная", "10.0.0.5",
        "--profile", "tv", "--fullscreen", "--opengl",
    ]


def test_missing_parts_return_none():
    assert build_stream_args("", "PS5", "10.0.0.1") is None
    assert build_stream_args("chiaki", "", "10.0.0.1") is None
    assert build_stream_args("chiaki", "PS5", "") is None

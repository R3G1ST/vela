from vela.backend.launcher import build_stream_args


def test_minimal_command():
    assert build_stream_args("/usr/bin/chiaki-ng", "PS5", "192.168.1.42") == [
        "/usr/bin/chiaki-ng", "stream", "PS5", "192.168.1.42"
    ]


def test_full_options():
    args = build_stream_args(
        "chiaki", "Гостиная", "10.0.0.5", profile="tv", fullscreen=True, opengl=True
    )
    assert args == [
        "chiaki", "--profile", "tv", "--fullscreen", "--opengl",
        "stream", "Гостиная", "10.0.0.5",
    ]


def test_missing_parts_return_none():
    assert build_stream_args("", "PS5", "10.0.0.1") is None
    assert build_stream_args("chiaki", "", "10.0.0.1") is None
    assert build_stream_args("chiaki", "PS5", "") is None


def test_console_chiaki_name_used(config_dir):
    from vela.backend.consoles import ConsoleListModel

    model = ConsoleListModel()
    item = model.add("Гостиная PS5", "PS5", "192.168.1.42", chiaki_name="PS5-Living")
    assert item.streamName == "PS5-Living"
    other = model.add("Спальня", "PS4", "192.168.1.43")
    assert other.streamName == "Спальня"


def test_exit_on_stream_exit_option():
    from vela.backend.launcher import build_stream_args

    args = build_stream_args("chiaki", "PS5", "10.0.0.5", exit_on_stream_exit=True)
    assert "--exit-app-on-stream-exit" in args
    assert args.index("--exit-app-on-stream-exit") < args.index("stream")


def test_window_modes():
    from vela.backend.launcher import build_stream_args

    assert "--fullscreen" in build_stream_args("c", "n", "1.2.3.4", fullscreen=True)
    assert "--zoom" in build_stream_args("c", "n", "1.2.3.4", zoom=True)
    assert "--stretch" in build_stream_args("c", "n", "1.2.3.4", stretch=True)

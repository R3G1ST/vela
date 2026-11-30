from vela.backend import psn_login


def test_refresh_without_token():
    try:
        psn_login.refresh_access_token("")
    except RuntimeError as exc:
        assert "refresh_token" in str(exc)
    else:
        raise AssertionError("ожидалась ошибка")


def test_refresh_parses_response(monkeypatch):
    class Response:
        def read(self):
            import json

            return json.dumps({"access_token": "new", "refresh_token": "r2", "expires_in": 100}).encode()

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(psn_login.urllib.request, "urlopen", lambda req, timeout=20: Response())
    data = psn_login.refresh_access_token("r1")
    assert data == {"access_token": "new", "refresh_token": "r2", "expires_in": 100}

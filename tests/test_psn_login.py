import base64
import struct

from vela.backend import psn_login


def test_account_id_little_endian():
    user_id = "1234567890123456789"
    expected = base64.b64encode(struct.pack("<q", int(user_id))).decode()
    assert psn_login.account_id_from_user_id(user_id) == expected


def test_code_from_redirect():
    url = psn_login.REDIRECT + "?code=abc123&cid=xyz"
    assert psn_login.code_from_redirect(url) == "abc123"
    assert psn_login.code_from_redirect("https://example.com/?code=x") == "x"
    assert psn_login.code_from_redirect(psn_login.REDIRECT) is None


def test_login_url_has_client_and_redirect():
    assert psn_login.CLIENT_ID in psn_login.LOGIN_URL
    assert "remoteplay" in psn_login.LOGIN_URL


def test_exchange_code_parses_response(monkeypatch):
    class Response:
        def __init__(self, payload):
            self._payload = payload

        def read(self):
            import json

            return json.dumps(self._payload).encode()

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    calls = []

    def fake_urlopen(request, timeout=20):
        calls.append(request)
        if "grant_type" in str(getattr(request, "data", b"")):
            return Response({"access_token": "token-1", "refresh_token": "ref-1", "expires_in": 3600})
        return Response({"user_id": "1234567890123456789"})

    monkeypatch.setattr(psn_login.urllib.request, "urlopen", fake_urlopen)
    data = psn_login.exchange_code("code-1")
    assert data["access_token"] == "token-1"
    assert data["refresh_token"] == "ref-1"
    assert data["account_id"] == psn_login.account_id_from_user_id("1234567890123456789")
    assert len(calls) == 2


def test_code_from_partial_and_bare():
    assert psn_login.code_from_redirect("ode=abc123&cid=1") == "abc123"
    assert psn_login.code_from_redirect("code=abc123") == "abc123"
    assert psn_login.code_from_redirect("abcdefgh") == "abcdefgh"
    assert psn_login.code_from_redirect("не код") is None


def test_describe_error_http(monkeypatch):
    import urllib.error

    err = urllib.error.HTTPError("http://x", 400, "Bad Request", {}, None)
    text = psn_login.describe_error(err)
    assert "HTTP 400" in text

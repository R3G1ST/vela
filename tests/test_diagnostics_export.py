import json
import zipfile

from vela.backend.diagnostics import Diagnostics
from vela.backend.store import config_dir, save_json


def test_export_contains_logs_and_redacted_token(config_dir, app):
    save_json("psn.json", {"token": "secret-token", "refresh_token": "secret-refresh", "account_id": "acc"})
    log_dir = config_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    (log_dir / "vela.log").write_text("hello log\n", encoding="utf-8")

    diagnostics = Diagnostics()
    path = diagnostics.exportArchive()
    assert path.endswith(".zip")

    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        assert "report.txt" in names
        assert "logs/vela.log" in names
        assert "psn.json" in names
        psn = json.loads(archive.read("psn.json"))
        assert psn["token"] == "***"
        assert psn["refresh_token"] == "***"
        assert psn["account_id"] == "acc"
        assert "Приложение" in archive.read("report.txt").decode()

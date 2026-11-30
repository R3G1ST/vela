from vela.app import SMOKE_PAGES, create_engine, run_smoke
from vela.backend.app import AppController


def test_smoke_passes(config_dir, app):
    controller = AppController()
    engine = create_engine(controller)
    assert run_smoke(engine) == 0


def test_smoke_covers_all_pages():
    assert "home" in SMOKE_PAGES
    assert "settings" in SMOKE_PAGES
    assert len(SMOKE_PAGES) == 6

import pytest

from vault import create_app

EDITOR = {"username": "editor", "password": "ledger-editor-2026"}
GULF_WIRE = "gw-7f3k9q2m"


@pytest.fixture
def app(tmp_path):
    # NOW fixes the site's clock (clock.now()): Tuesday 24 November 2026, 10:00 in Bahrain.
    return create_app(
        {"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite"), "NOW": "2026-11-24T10:00"}
    )


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def staff(client):
    """A client logged in as the editor."""
    client.post("/staff/login", data=EDITOR)
    return client

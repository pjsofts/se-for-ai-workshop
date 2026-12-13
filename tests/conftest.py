import pytest

from agent import accounts, config


@pytest.fixture(autouse=True)
def _offline_and_isolated(tmp_path, monkeypatch):
    """Tests always use the fake model, and never touch the real .runtime folder."""
    monkeypatch.setattr(config, "PROVIDER", "fake")
    monkeypatch.setattr(config, "RUNTIME", tmp_path)
    monkeypatch.setattr(accounts, "PHONE", "09120000002")  # Reza

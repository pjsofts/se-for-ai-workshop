import pytest

from agent import config, memory


@pytest.fixture(autouse=True)
def _isolated_runtime(tmp_path, monkeypatch):
    """Tests never touch the real .runtime folder."""
    monkeypatch.setattr(config, "RUNTIME", tmp_path)
    monkeypatch.setattr(memory, "RUNTIME", tmp_path)
    monkeypatch.setattr(memory, "PATH", tmp_path / "memory.json")
    import agent.tools as tools
    monkeypatch.setattr(tools, "RUNTIME", tmp_path)

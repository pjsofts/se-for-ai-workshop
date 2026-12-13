"""The visualizer's steps point at real files, real scenarios and real nodes: pytest tests/viz"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "viz"))
sys.path.insert(0, str(ROOT / "evals"))

import catalog  # noqa: E402
import scenarios  # noqa: E402


def test_every_step_is_listed_once_and_can_run():
    listed = [name for _, names in catalog.MODULES for name in names]
    assert sorted(listed) == sorted(catalog.STEPS)
    for step in catalog.STEPS.values():
        assert step["run"] in scenarios.RUN


def test_files_and_edges_exist():
    for name, step in catalog.STEPS.items():
        for path in step["files"]:
            assert (ROOT / path).is_file(), (name, path)
        ids = {node["id"] for node in step["nodes"]}
        for source, target, decided_by, _ in step["edges"]:
            assert source in ids and target in ids, (name, source, target)
            assert decided_by in ("code", "model")

"""Project 2, the coding agent: pytest tests/coder"""

import json
import shutil
from pathlib import Path

import pytest

from coder import tools
from coder.agent import new_conversation, run_task

EXAMPLE = Path(__file__).resolve().parents[2] / "coder" / "example_project"


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    folder = tmp_path / "workspace"
    shutil.copytree(EXAMPLE, folder)
    monkeypatch.setattr(tools, "WORKSPACE", folder)
    return folder


def call(name, **arguments):
    return {"id": "c1", "type": "function", "function": {"name": name, "arguments": json.dumps(arguments)}}


def test_the_agent_cannot_leave_the_project(workspace):
    assert "outside the project" in tools.execute(call("read_file", path="../../secret.txt"))
    assert "outside the project" in tools.execute(call("write_file", path="/tmp/x.py", content=""))


def test_the_example_project_starts_with_a_failing_test(workspace):
    result = tools.run_tests()
    assert result["passed"] is False and "1 failed" in result["output"]


def test_the_agent_fixes_the_bug(workspace):
    messages = new_conversation()
    answer = run_task(messages, "Fix the failing test.", approve=lambda name, arguments: True, show_tools=False)
    assert tools.run_tests()["passed"]
    assert "pass" in answer


def test_no_change_without_a_yes(workspace):
    before = (workspace / "cart.py").read_text()
    run_task(new_conversation(), "Fix the failing test.", approve=lambda name, arguments: False, show_tools=False)
    assert (workspace / "cart.py").read_text() == before

"""A mini coding agent.

    python -m coder              # works on a fresh copy of coder/example_project/
    python -m coder path/to/dir  # works on your own project (it asks before every change)

The example project is copied to .runtime/workspace/ first, so you can run
the demo again and again.
"""

import shutil
import sys
from pathlib import Path

from agent import config
from coder import tools
from coder.agent import new_conversation, run_task


def prepare_workspace() -> Path:
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).resolve()
    workspace = config.RUNTIME / "workspace"
    shutil.rmtree(workspace, ignore_errors=True)
    shutil.copytree(Path(__file__).parent / "example_project", workspace)
    return workspace


def main() -> None:
    tools.WORKSPACE = prepare_workspace()
    print(f"project: {tools.WORKSPACE}\nmodel: {config.PROVIDER}   (empty task to quit)")
    messages = new_conversation()
    task = input("\ntask [Fix the failing test]> ").strip() or "Fix the failing test."
    while task:
        try:
            print(f"agent> {run_task(messages, task)}")
        except RuntimeError as error:
            print(f"  (error: {error})")
        try:
            task = input("\ntask> ").strip()
        except (EOFError, KeyboardInterrupt):
            break


if __name__ == "__main__":
    main()

"""The coding agent's tools: the same idea as agent/tools.py.

Functions, schemas, a table, and execute(). The only new thing: every path is
checked, so the agent can only touch files inside WORKSPACE.
"""

import json
import subprocess
import sys
from pathlib import Path

WORKSPACE = Path.cwd()  # the project folder; coder/__main__.py sets it
SKIP = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules"}

# ----------------------------------------------------------------------------
# 1. The functions
# ----------------------------------------------------------------------------


def inside_workspace(path: str) -> Path:
    """Turn a relative path into a full one, and refuse anything outside the project."""
    full = (WORKSPACE / path).resolve()
    if not full.is_relative_to(WORKSPACE.resolve()):
        raise ValueError(f"{path} is outside the project folder")
    return full


def project_files() -> list[Path]:
    files = []
    for path in sorted(WORKSPACE.rglob("*")):
        parts = set(path.relative_to(WORKSPACE).parts)
        if path.is_file() and not parts & SKIP:
            files.append(path)
    return files


def list_files() -> dict:
    return {"files": [str(path.relative_to(WORKSPACE)) for path in project_files()][:200]}


def read_file(path: str) -> dict:
    full = inside_workspace(path)
    if not full.is_file():
        return {"error": f"no file {path}"}
    return {"path": path, "content": full.read_text(encoding="utf-8")[:20_000]}


def search_code(text: str) -> dict:
    """Find the lines that contain the text, like grep."""
    matches = []
    for path in project_files():
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:  # an image or another binary file
            continue
        for number, line in enumerate(lines, start=1):
            if text.lower() in line.lower():
                matches.append(f"{path.relative_to(WORKSPACE)}:{number}: {line.strip()}")
    return {"matches": matches[:50]}


def write_file(path: str, content: str) -> dict:
    full = inside_workspace(path)
    full.parent.mkdir(parents=True, exist_ok=True)
    full.write_text(content, encoding="utf-8")
    return {"written": path, "lines": len(content.splitlines())}


def run_tests() -> dict:
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(WORKSPACE)]
    try:
        done = subprocess.run(command, cwd=WORKSPACE, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return {"passed": False, "output": "the tests took longer than 120 seconds"}
    output = (done.stdout + done.stderr)[-3000:]  # the end of the output has the summary
    return {"passed": done.returncode == 0, "output": output}


# ----------------------------------------------------------------------------
# 2. The schemas
# ----------------------------------------------------------------------------


def schema(name: str, description: str, arguments: dict) -> dict:
    """A short way to write a tool schema. Every argument here is a required string."""
    properties = {arg: {"type": "string", "description": text} for arg, text in arguments.items()}
    return {"type": "function", "function": {
        "name": name,
        "description": description,
        "parameters": {"type": "object", "properties": properties, "required": list(arguments)},
    }}


TOOLS = [
    schema("list_files", "List the files in the project.", {}),
    schema("read_file", "Read one file.", {"path": "Path inside the project, like cart.py"}),
    schema("search_code", "Find the lines that contain a text, in all files.", {"text": "The text to find"}),
    schema("write_file", "Replace a file with new content. Send the WHOLE file.",
           {"path": "Path inside the project", "content": "The complete new file content"}),
    schema("run_tests", "Run the project's tests with pytest. Returns passed and the output.", {}),
]

# ----------------------------------------------------------------------------
# 3. The table, and running a tool call
# ----------------------------------------------------------------------------

FUNCTIONS = {
    "list_files": list_files,
    "read_file": read_file,
    "search_code": search_code,
    "write_file": write_file,
    "run_tests": run_tests,
}

NEEDS_APPROVAL = {"write_file"}  # changing your code waits for your yes


def execute(call: dict) -> str:
    name = call["function"]["name"]
    if name not in FUNCTIONS:
        return json.dumps({"error": f"unknown tool {name}"})
    try:
        arguments = json.loads(call["function"]["arguments"] or "{}")
        result = FUNCTIONS[name](**arguments)
    except (TypeError, ValueError) as error:  # bad JSON, wrong arguments, or a path outside the project
        result = {"error": f"{name}: {error}"}
    return json.dumps(result, ensure_ascii=False)

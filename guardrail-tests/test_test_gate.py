import json
import subprocess
import sys

import pytest

from conftest import run_hook

STOP = {"hook_event_name": "Stop", "session_id": "gate", "stop_hook_active": False}


def git(project, *args):
    subprocess.run(["git", *args], cwd=project, check=True, capture_output=True)


@pytest.fixture
def repo(project):
    git(project, "init", "-q")
    git(project, "config", "user.email", "t@t")
    git(project, "config", "user.name", "t")
    (project / "src").mkdir()
    (project / "src" / "app.py").write_text("x = 1\n")
    git(project, "add", ".")
    git(project, "commit", "-qm", "init")
    return project


def configure(repo, command):
    (repo / ".claude" / "eil.json").write_text(json.dumps(
        {"test_commands": [{"paths": ["src/", "tests/"], "command": command}]}))


def test_no_changes_passes(repo):
    assert run_hook("test_gate.py", STOP, repo) == {}


def test_code_without_tests_is_blocked(repo):
    (repo / "src" / "app.py").write_text("x = 2\n")
    out = run_hook("test_gate.py", STOP, repo)
    assert out["decision"] == "block"
    assert "no test was added" in out["reason"]


def test_failing_tests_block_then_escalate_after_two(repo):
    configure(repo, f'"{sys.executable}" -c "import sys; sys.exit(1)"')
    (repo / "src" / "app.py").write_text("x = 2\n")
    (repo / "tests").mkdir()
    (repo / "tests" / "test_app.py").write_text("def test_x(): pass\n")
    first = run_hook("test_gate.py", STOP, repo)
    second = run_hook("test_gate.py", STOP, repo)
    third = run_hook("test_gate.py", STOP, repo)
    assert first["decision"] == "block" and "1/2" in first["reason"]
    assert second["decision"] == "block" and "2/2" in second["reason"]
    assert "decision" not in third and "Human intervention required" in third["systemMessage"]


def test_passing_tests_with_test_changes_pass(repo):
    configure(repo, f'"{sys.executable}" -c "pass"')
    (repo / "src" / "app.py").write_text("x = 2\n")
    (repo / "tests").mkdir()
    (repo / "tests" / "test_app.py").write_text("def test_x(): pass\n")
    assert run_hook("test_gate.py", STOP, repo) == {}

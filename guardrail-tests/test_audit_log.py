import json

from conftest import run_hook


def read_audit(project):
    return [json.loads(l) for f in (project / ".claude" / "audit").glob("*.jsonl") for l in f.read_text().splitlines()]


def test_every_tool_call_is_logged(project):
    run_hook("audit_log.py", {"tool_name": "Edit", "tool_input": {"file_path": "src/a.cs"}, "session_id": "s1"}, project)
    entry = read_audit(project)[-1]
    assert entry["tool"] == "Edit" and entry["input"] == "src/a.cs" and entry["session"] == "s1"


def test_secrets_are_redacted(project):
    cmd = "curl -H 'Authorization: Bearer x' -d password=Hunter2 https://api -H api_key=sk-abcdefghijklmnopqrstu"
    run_hook("audit_log.py", {"tool_name": "Bash", "tool_input": {"command": cmd}, "session_id": "s2"}, project)
    raw = "".join(f.read_text() for f in (project / ".claude" / "audit").glob("*.jsonl"))
    assert "Hunter2" not in raw and "sk-abcdefghijklmnopqrstu" not in raw
    assert "[REDACTED]" in raw

"""Stop hook: Claude may not finish while tests fail or while source code
changed without any test changing. After `max_blocks` blocked attempts
(default 2) the gate lets Claude stop and hands the problem to a human.

Test commands come from <project>/.claude/eil.json, which /analyze-codebase
generates:
  {"test_commands": [{"paths": ["apps/enterprise-assets/"], "command": "dotnet test apps/enterprise-assets"}]}
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import audit, load_config, project_dir, read_payload  # noqa: E402


def git_changed(proj: Path) -> list[str]:
    files: set[str] = set()
    for args in (["git", "diff", "--name-only", "HEAD"],
                 ["git", "ls-files", "--others", "--exclude-standard"]):
        try:
            out = subprocess.run(args, cwd=proj, capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return []
        if out.returncode != 0:
            return []
        files.update(l.strip().replace("\\", "/") for l in out.stdout.splitlines() if l.strip())
    return sorted(f for f in files if not f.startswith(".claude/"))


def is_test(path: str, markers: list[str]) -> bool:
    p = "/" + path.lower()
    return any(m in p for m in markers)


def is_source(path: str, exts: list[str]) -> bool:
    return any(path.lower().endswith(e) for e in exts)


def counter_file(proj: Path, session: str) -> Path:
    d = proj / ".claude" / "state"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"test-gate-{session or 'default'}.json"


def check(proj: Path, cfg: dict) -> list[str]:
    """Return a list of problems; empty list means the gate passes."""
    gate = cfg["test_gate"]
    changed = git_changed(proj)
    if not changed:
        return []
    problems: list[str] = []
    source = [f for f in changed if is_source(f, gate["source_extensions"]) and not is_test(f, gate["test_path_markers"])]
    tests = [f for f in changed if is_test(f, gate["test_path_markers"])]
    if source and not tests:
        problems.append("Source files changed but no test was added or updated: " + ", ".join(source[:10]))

    eil_file = proj / ".claude" / "eil.json"
    commands = json.loads(eil_file.read_text(encoding="utf-8")).get("test_commands", []) if eil_file.exists() else []
    for entry in commands:
        if not any(f.startswith(tuple(entry.get("paths", [""]))) for f in changed):
            continue
        try:
            command = entry.get("command_windows") if os.name == "nt" and entry.get("command_windows") else entry["command"]
            run = subprocess.run(command, cwd=proj, shell=True,
                                 capture_output=True, text=True, timeout=entry.get("timeout", 900))
            if run.returncode != 0:
                tail = (run.stdout + run.stderr)[-1500:]
                problems.append(f"`{command}` failed (exit {run.returncode}):\n{tail}")
        except subprocess.TimeoutExpired:
            problems.append(f"`{command}` timed out.")
    return problems


def main() -> None:
    payload = read_payload()
    proj = project_dir(payload)
    cfg = load_config(proj)
    session = payload.get("session_id", "")
    cfile = counter_file(proj, session)
    count = json.loads(cfile.read_text()).get("blocks", 0) if cfile.exists() else 0

    problems = check(proj, cfg)
    if not problems:
        cfile.unlink(missing_ok=True)
        audit(proj, {"event": "test_gate", "result": "pass", "session": session})
        sys.exit(0)

    max_blocks = int(cfg["test_gate"].get("max_blocks", 2))
    if count >= max_blocks:
        cfile.unlink(missing_ok=True)
        audit(proj, {"event": "test_gate", "result": "escalated", "session": session, "problems": problems})
        print(json.dumps({
            "systemMessage": f"eil test gate: still failing after {max_blocks} retries. Human intervention required.\n" + "\n".join(problems)
        }))
        sys.exit(0)

    cfile.write_text(json.dumps({"blocks": count + 1}))
    audit(proj, {"event": "test_gate", "result": "block", "attempt": count + 1, "session": session, "problems": problems})
    print(json.dumps({
        "decision": "block",
        "reason": f"[eil:test-gate] attempt {count + 1}/{max_blocks}. Fix these before finishing:\n" + "\n".join(problems),
    }))
    sys.exit(0)


if __name__ == "__main__":
    main()

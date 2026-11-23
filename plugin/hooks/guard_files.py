"""PreToolUse hook for file tools: deny secrets, ask before touching
authentication, security, migrations, CI and the guardrails themselves."""
from __future__ import annotations

import fnmatch
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import audit, decide, load_config, project_dir, read_payload  # noqa: E402

FILE_TOOLS = {"Read", "Edit", "Write", "MultiEdit", "NotebookEdit", "Grep", "Glob"}
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def _rel(path: str, proj: Path) -> str:
    p = Path(path)
    if not p.is_absolute():
        p = proj / p
    try:
        rel = os.path.relpath(p, proj)
    except ValueError:  # different drive on Windows
        rel = str(p)
    return rel.replace("\\", "/").lower()


def _any(name: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(name, pat.lower()) for pat in patterns)


def evaluate(tool: str, path: str, proj: Path, cfg: dict) -> tuple[str, str] | None:
    if not path:
        return None
    rules = cfg["files"]
    rel = _rel(path, proj)
    base = rel.rsplit("/", 1)[-1]
    if not _any(base, rules["allow_basenames"]):
        if _any(base, rules["deny_basenames"]) or _any(rel, rules["deny_paths"]):
            return "deny", f"Access to secret file '{rel}' is blocked."
    if tool in WRITE_TOOLS and (
        _any(rel, rules["ask_write_paths"]) or _any(base, rules["ask_write_basenames"])
    ):
        return "ask", f"'{rel}' is a protected area (auth, security, migrations, CI or guardrails). A human must approve this change."
    return None


def main() -> None:
    payload = read_payload()
    tool = payload.get("tool_name", "")
    if tool not in FILE_TOOLS:
        sys.exit(0)
    ti = payload.get("tool_input", {})
    path = ti.get("file_path") or ti.get("notebook_path") or ti.get("path") or ""
    proj = project_dir(payload)
    result = evaluate(tool, path, proj, load_config(proj))
    if result is None:
        sys.exit(0)
    decision, reason = result
    audit(proj, {
        "event": "guardrail", "hook": "guard_files", "decision": decision,
        "tool": tool, "path": path, "session": payload.get("session_id"),
    })
    decide(decision, f"[eil:files] {reason}")


if __name__ == "__main__":
    main()

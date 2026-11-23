"""PostToolUse hook: record every tool call (redacted) to .claude/audit/."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import audit, project_dir, read_payload  # noqa: E402


def summarize(tool: str, ti: dict) -> str:
    if tool == "Bash":
        return ti.get("command", "")[:500]
    for key in ("file_path", "notebook_path", "path", "pattern", "url", "description"):
        if ti.get(key):
            return str(ti[key])[:500]
    return json.dumps(ti, ensure_ascii=False)[:300]


def main() -> None:
    payload = read_payload()
    if not payload:
        sys.exit(0)
    tool = payload.get("tool_name", "")
    response = payload.get("tool_response")
    ok = not (isinstance(response, dict) and (response.get("is_error") or response.get("error")))
    audit(project_dir(payload), {
        "event": "tool", "tool": tool, "ok": ok,
        "session": payload.get("session_id"),
        "agent": payload.get("agent_type") or payload.get("subagent_type"),
        "input": summarize(tool, payload.get("tool_input", {}) or {}),
    })
    sys.exit(0)


if __name__ == "__main__":
    main()

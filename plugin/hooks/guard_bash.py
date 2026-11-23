"""PreToolUse hook for Bash: deny destructive commands, ask for risky ones."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import audit, decide, load_config, project_dir, read_payload  # noqa: E402


def evaluate(command: str, cfg: dict) -> tuple[str, str, str] | None:
    """Return (decision, rule_id, reason) or None when the command is fine."""
    for kind in ("deny", "ask"):
        for rule in cfg["bash"].get(kind, []):
            if re.search(rule["pattern"], command, re.IGNORECASE | re.MULTILINE):
                return kind, rule["id"], rule["reason"]
    return None


def main() -> None:
    payload = read_payload()
    if payload.get("tool_name") != "Bash":
        sys.exit(0)
    command = payload.get("tool_input", {}).get("command", "")
    proj = project_dir(payload)
    result = evaluate(command, load_config(proj))
    if result is None:
        sys.exit(0)
    decision, rule_id, reason = result
    audit(proj, {
        "event": "guardrail", "hook": "guard_bash", "decision": decision,
        "rule": rule_id, "session": payload.get("session_id"), "command": command[:500],
    })
    decide(decision, f"[eil:{rule_id}] {reason}")


if __name__ == "__main__":
    main()

"""Shared helpers for eil-workflows hooks. Standard library only, so the hooks
run on any machine that has Python 3.9+ (Linux, macOS, Windows)."""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import sys
from pathlib import Path

HOOK_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG = HOOK_DIR / "guardrail_config.json"

_SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"(?i)(password|passwd|pwd|secret|token|api[_-]?key)\s*[=:]\s*['\"]?[^\s'\";]+"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
]


def read_payload() -> dict:
    raw = sys.stdin.read()
    if not raw.strip():
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def project_dir(payload: dict | None = None) -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return Path(env)
    if payload and payload.get("cwd"):
        return Path(payload["cwd"])
    return Path.cwd()


def _merge_rules(base: list, extra: list) -> list:
    by_id = {r.get("id", f"_{i}"): r for i, r in enumerate(base)}
    for i, r in enumerate(extra):
        by_id[r.get("id", f"_x{i}")] = r
    return list(by_id.values())


def load_config(proj: Path) -> dict:
    cfg = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    override = proj / ".claude" / "eil-guardrails.json"
    if override.exists():
        extra = json.loads(override.read_text(encoding="utf-8"))
        for section in ("bash",):
            for kind in ("deny", "ask"):
                cfg[section][kind] = _merge_rules(
                    cfg[section].get(kind, []), extra.get(section, {}).get(kind, [])
                )
        for key, val in extra.get("files", {}).items():
            cfg["files"][key] = sorted(set(cfg["files"].get(key, [])) | set(val))
        cfg["test_gate"].update(extra.get("test_gate", {}))
    return cfg


def redact(text: str) -> str:
    for pat in _SECRET_PATTERNS:
        text = pat.sub("[REDACTED]", text)
    return text


def audit(proj: Path, event: dict) -> None:
    """Append one JSON line to .claude/audit/YYYY-MM-DD.jsonl. Never raises."""
    try:
        folder = proj / ".claude" / "audit"
        folder.mkdir(parents=True, exist_ok=True)
        now = _dt.datetime.now(_dt.timezone.utc)
        event = {"ts": now.isoformat(timespec="seconds"), **event}
        line = redact(json.dumps(event, ensure_ascii=False))
        with open(folder / f"{now:%Y-%m-%d}.jsonl", "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except Exception:  # audit must never break the agent
        pass


def decide(decision: str, reason: str) -> None:
    """Emit a PreToolUse permission decision (allow | deny | ask) and exit."""
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    }))
    sys.exit(0)

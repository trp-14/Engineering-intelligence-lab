"""engineering-tools MCP server for eil-workflows.

Works in both Claude Code (via the plugin's .mcp.json) and Claude Desktop
(see docs/claude-desktop-setup.md). Free dependencies only:
    python3 -m pip install "mcp>=1.2,<2"      # MCP Python SDK
    python3 -m pip install semgrep          # optional, for semgrep_scan

Every tool is read-only or runs the project's own test commands.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from collections import Counter
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("engineering-tools")

STACK_MARKERS = {
    "angular": ["angular.json"],
    "java-maven": ["pom.xml"],
    "java-gradle": ["build.gradle", "build.gradle.kts"],
    "dotnet": ["*.csproj", "*.sln"],
    "php-composer": ["composer.json"],
    "node": ["package.json"],
}


def _root(path: str | None) -> Path:
    return Path(path or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()).resolve()


@mcp.tool()
def detect_stacks(path: str | None = None, max_depth: int = 4) -> dict:
    """Detect technology stacks under a folder. Distinguishes .NET Framework 4.x from modern .NET."""
    root = _root(path)
    found: dict[str, list[str]] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        rel = Path(dirpath).relative_to(root)
        if len(rel.parts) > max_depth or any(p in {"node_modules", ".git", "bin", "obj", "vendor", "target"} for p in rel.parts):
            dirnames[:] = []
            continue
        for stack, markers in STACK_MARKERS.items():
            for m in markers:
                hits = list(Path(dirpath).glob(m))
                for h in hits:
                    label = stack
                    if h.suffix == ".csproj":
                        text = h.read_text(encoding="utf-8", errors="ignore")
                        label = "dotnet-framework" if "TargetFrameworkVersion" in text or "packages.config" in os.listdir(dirpath) else "dotnet"
                    found.setdefault(label, []).append(str(h.relative_to(root)))
        if any(f.endswith(".php") for f in filenames) and "composer.json" not in filenames:
            found.setdefault("php-legacy", []).append(str(rel) or ".")
    return {stack: sorted(set(paths))[:20] for stack, paths in found.items()}


@mcp.tool()
def run_tests(changed_path: str = "", path: str | None = None) -> dict:
    """Run the test commands from .claude/eil.json whose paths match changed_path (all if empty)."""
    root = _root(path)
    cfg_file = root / ".claude" / "eil.json"
    if not cfg_file.exists():
        return {"error": "No .claude/eil.json. Run /analyze-codebase first."}
    results = []
    for entry in json.loads(cfg_file.read_text(encoding="utf-8")).get("test_commands", []):
        if changed_path and not changed_path.startswith(tuple(entry.get("paths", [""]))):
            continue
        command = entry.get("command_windows") if os.name == "nt" and entry.get("command_windows") else entry["command"]
        proc = subprocess.run(command, cwd=root, shell=True, capture_output=True,
                              text=True, timeout=entry.get("timeout", 900))
        results.append({"command": command, "exit": proc.returncode,
                        "passed": proc.returncode == 0, "tail": (proc.stdout + proc.stderr)[-2000:]})
    return {"results": results, "all_passed": all(r["passed"] for r in results)}


@mcp.tool()
def semgrep_scan(target: str = ".", path: str | None = None) -> dict:
    """Run Semgrep Community Edition (free) with the auto ruleset on a file or folder."""
    if not shutil.which("semgrep"):
        return {"error": "semgrep not installed. Run: python3 -m pip install semgrep"}
    root = _root(path)
    proc = subprocess.run(["semgrep", "scan", "--config", "auto", "--json", "--quiet", target],
                          cwd=root, capture_output=True, text=True, timeout=900)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"error": proc.stderr[-1500:]}
    findings = [{
        "rule": r["check_id"], "severity": r["extra"].get("severity"),
        "file": r["path"], "line": r["start"]["line"], "message": r["extra"].get("message", "")[:300],
    } for r in data.get("results", [])]
    return {"count": len(findings), "findings": findings[:100]}


@mcp.tool()
def audit_summary(days: int = 7, path: str | None = None) -> dict:
    """Summarize the guardrail audit log: tool calls, denials, approvals asked, test-gate outcomes."""
    folder = _root(path) / ".claude" / "audit"
    if not folder.exists():
        return {"error": "No audit log yet."}
    files = sorted(folder.glob("*.jsonl"))[-days:]
    tools, guard, gate = Counter(), Counter(), Counter()
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            e = json.loads(line)
            if e.get("event") == "tool":
                tools[e.get("tool")] += 1
            elif e.get("event") == "guardrail":
                guard[f'{e.get("decision")}:{e.get("rule") or e.get("hook")}'] += 1
            elif e.get("event") == "test_gate":
                gate[e.get("result")] += 1
    return {"days": [f.stem for f in files], "tool_calls": dict(tools),
            "guardrail_decisions": dict(guard), "test_gate": dict(gate)}


if __name__ == "__main__":
    mcp.run()

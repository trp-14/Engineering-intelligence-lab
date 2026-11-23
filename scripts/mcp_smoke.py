"""Smoke test: the MCP server imports, exposes its tools, and detect_stacks runs."""
import asyncio
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("server", ROOT / "plugin/mcp/engineering-tools/server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)

names = sorted(t.name for t in asyncio.run(server.mcp.list_tools()))
expected = ["audit_summary", "detect_stacks", "run_tests", "semgrep_scan"]
print("tools:", names)
if names != expected:
    sys.exit(f"expected {expected}")
print("detect_stacks:", server.detect_stacks(str(ROOT)))

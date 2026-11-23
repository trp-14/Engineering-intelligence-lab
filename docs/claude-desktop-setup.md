# Using engineering-tools from Claude Desktop

Claude Code loads the MCP server automatically through the plugin. Claude Desktop needs one config entry.

1. Install the free MCP SDK: `python3 -m pip install "mcp>=1.2,<2"` (and optionally `python3 -m pip install semgrep`).
2. Open Claude Desktop → Settings → Developer → Edit Config, and add:

```json
{
  "mcpServers": {
    "engineering-tools": {
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/engineering-intelligence-lab/plugin/mcp/engineering-tools/server.py"],
      "env": { "CLAUDE_PROJECT_DIR": "/ABSOLUTE/PATH/engineering-intelligence-lab" }
    }
  }
}
```

On Windows use `python` instead of `python3` and a path like `C:\\Users\\you\\engineering-intelligence-lab\\...`.

3. Restart Claude Desktop. Ask: "Use engineering-tools to detect the stacks in this repo and summarize the audit log."

## What Claude Desktop is used for in this lab
- Architecture discussions and ADR drafts (`docs/adr/`).
- Reading benchmark results (`audit_summary`, `benchmarks/results/summary.json`) and drafting the write-up.
- Execution (editing code, running pipelines, benchmarks) always happens in Claude Code.

# Engineering Intelligence Lab

[![guardrails](https://github.com/trp-14/engineering-intelligence-lab/actions/workflows/guardrails.yml/badge.svg)](https://github.com/trp-14/engineering-intelligence-lab/actions/workflows/guardrails.yml)

**Reusable Claude Code workflows for enterprise and legacy codebases — with guardrails that are tested, and productivity claims that are measured.**

This repository contains:

1. **`eil-workflows`**, a Claude Code plugin: 8 workflows, 5 specialised agents, guardrail hooks and an MCP server that any team can install into their own repository.
2. **Multi-stack applications** (Angular + Spring Boot + Oracle, ASP.NET Core + SQL Server) and **external open-source codebases** the framework is tested on.
3. **A multi-agent pipeline** (`/ship-feature`) with human checkpoints, bounded retries and a full report per run.
4. **A legacy modernization lab** (PHP, .NET Framework 4.x) using characterization tests and incremental refactoring.
5. **A pre-registered benchmark** comparing Claude Code with and without the framework on the same tasks.

---

## Install the plugin in your repository

Inside Claude Code:

```
/plugin marketplace add trp-14/engineering-intelligence-lab
/plugin install eil-workflows@engineering-intelligence-lab
```

Then, in your repository:

```
/eil-workflows:analyze-codebase
```

This writes a `CLAUDE.md` and `.claude/eil.json` for your codebase. After that, every workflow is available:

| Workflow | Use it to |
|----------|-----------|
| `/eil-workflows:analyze-codebase` | Onboard a repository: stacks, commands, risk map, CLAUDE.md |
| `/eil-workflows:implement-feature` | Build a scoped feature with tests |
| `/eil-workflows:fix-bug` | Reproduce with a failing test, find the root cause, fix minimally |
| `/eil-workflows:generate-tests` | Add risk-prioritised unit and integration tests |
| `/eil-workflows:security-review` | Severity-ranked security findings (MEDIUM+ blocks) |
| `/eil-workflows:review-pr` | Structured code review |
| `/eil-workflows:modernize-legacy` | Characterization tests first, then small safe refactors |
| `/eil-workflows:ship-feature` | Full pipeline: planner → developer → tester → security → reviewer, with 2 human checkpoints |

**Requirements:** Claude Code, Python 3.9+ (standard library only for hooks). Optional: `pip install "mcp>=1.2,<2" semgrep` for the MCP tools. On Windows, the python.org installer only provides `python`, but the hooks call `python3`. Fix it once with either:

```powershell
# as Administrator
Copy-Item C:\Python3xx\python.exe C:\Python3xx\python3.exe
# or, without admin rights: a shim for PowerShell/CMD and one for Git Bash in %USERPROFILE%\bin (add it to PATH)
Set-Content "$env:USERPROFILE\bin\python3.cmd" '@"C:\Python3xx\python.exe" %*' -Encoding ASCII
```

## Guardrails

Destructive database and git commands are denied, secrets cannot be read, changes to authentication, security, migrations, CI and the guardrails themselves need a human, and Claude cannot finish while tests fail or while code changed without tests. Every rule is covered by `guardrail-tests/`, run on Linux and Windows in CI. Details and the full scenario table: [`docs/guardrails.md`](docs/guardrails.md).

Teams add their own rules in `.claude/eil-guardrails.json`:

```json
{ "bash": { "deny": [{ "id": "no-prod-ssh", "pattern": "ssh\\s+prod", "reason": "No production access from agents." }] } }
```

## Benchmark

Design, hypotheses and decision rules are fixed in [`benchmarks/PREREGISTRATION.md`](benchmarks/PREREGISTRATION.md) before any run. Results, including where the framework did not help, are published in `benchmarks/results/` (`summary.md`). Known limits: [`docs/limitations.md`](docs/limitations.md).

## Repository layout

```
.claude-plugin/marketplace.json   plugin marketplace entry
plugin/                           the eil-workflows plugin (skills, agents, hooks, MCP)
guardrail-tests/                  pytest suite for all hooks
apps/                             multi-stack and external apps
legacy-lab/                       PHP and .NET Framework modernization
benchmarks/                       pre-registration, tasks, runner, results
reports/                          /ship-feature run reports
docs/                             ADRs, guardrails, limitations, setup
```

## Cost

Everything here is free to run except a Claude Code subscription: GitHub Actions (public repo), Oracle Database Free, SQL Server Developer Edition, Semgrep CE, CodeQL, open-source toolchains. No API keys are used in CI.

## License

MIT

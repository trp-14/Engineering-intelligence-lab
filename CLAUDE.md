# Engineering Intelligence Lab

Monorepo that builds, tests and measures a reusable Claude Code workflow framework (`plugin/`, published as `eil-workflows`) and uses it on multi-stack and legacy applications.

## Layout
| Path | What |
|------|------|
| `plugin/` | The framework: skills, subagents, guardrail hooks, MCP server. Anything reusable goes here. |
| `guardrail-tests/` | Deterministic pytest suite for every hook. No Claude calls. |
| `apps/` | Multi-stack demo apps and snapshots of external open-source apps. |
| `legacy-lab/` | Legacy PHP and .NET Framework 4.x modernization, with `before/` and `after/` tags. |
| `benchmarks/` | Pre-registration, task bank, runner, raw and aggregated results. |
| `reports/` | Output of `/ship-feature` runs (plans, verdicts, approvals). Commit them. |
| `docs/` | ADRs, guardrails, limitations, setup guides. |

## Commands
| Task | Command |
|------|---------|
| Guardrail tests | `python3 -m pytest guardrail-tests -q` |
| Validate plugin | `python3 scripts/validate_plugin.py` |
| MCP smoke test | `python3 scripts/mcp_smoke.py` (needs `pip install "mcp>=1.2,<2"`) |

App-specific commands live in each app's own `CLAUDE.md` and in `.claude/eil.json`.

## Rules for working in this repo
- The repo dogfoods its own plugin. Build app features with `/eil-workflows:ship-feature`, legacy work with `/eil-workflows:modernize-legacy`.
- Every change to `plugin/hooks/` needs a matching test in `guardrail-tests/`.
- Never edit `benchmarks/results/raw/` by hand. Never change `benchmarks/PREREGISTRATION.md` after the `prereg-v1` tag without a changelog entry.
- Any productivity number quoted anywhere (README, docs, CV) must come from `benchmarks/results/summary.json`.
- Everything must stay free to run except Claude Code itself: no paid services, no API keys in CI, no Claude calls in GitHub Actions.
- Docs are written in English.

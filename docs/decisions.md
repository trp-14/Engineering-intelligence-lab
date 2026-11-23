# Project decisions log

| Date | Decision | Value |
|------|----------|-------|
| 2026-11-23 | AI tools | Claude Code (execution) and Claude Desktop (design, analysis) only |
| 2026-11-23 | Cost | Everything free except the Claude Code subscription (Pro). Public repo, GitHub Actions + Pages, no API keys in CI |
| 2026-11-23 | Repository | One monorepo covering framework, multi-stack apps, agentic pipeline, legacy lab, benchmark (no landing page) |
| 2026-11-23 | Guardrail rules | Industry-standard defaults (see `docs/guardrails.md`) |
| 2026-11-23 | Test-gate / pipeline retries | 2 |
| 2026-11-23 | Security blocking threshold | MEDIUM and above |
| 2026-11-23 | Human checkpoints | After plan, and before final approval |
| 2026-11-23 | Benchmark size | 6 tasks × 2 arms × 3 runs = 36 runs (Pro plan budget) |
| 2026-11-23 | Manual baseline | Dropped; comparison is Claude Code vanilla vs. Claude Code + framework |
| 2026-11-23 | Hidden tests, conclusions, ADRs, limitations | Written with Claude Code / Claude; fairness enforced by `validate_task.py` and the pre-registration rules |
| 2026-11-23 | Productivity numbers | Only from Claude Code benchmark results in `benchmarks/results/summary.json` |
| 2026-11-23 | Scope | Landing page dropped; the repository is the deliverable. Benchmark is the top priority |
| 2026-11-23 | Benchmark settings | Sonnet for both arms, 4 tasks × 2 arms × 2 runs pilot, extend with more runs later |
| 2026-11-23 | Windows support | Hooks keep calling `python3`; Windows users add a `python3` alias (README). Benchmark runner resolves `claude.cmd`, sends prompts via stdin, forces LF via `.gitattributes` |
| 2026-11-23 | Enterprise assets DB | SQLite for demo and tests (free, no Docker); same ADO.NET path targets SQL Server in production |
| 2026-11-23 | External code | Spring PetClinic snapshot (Apache 2.0) as the framework's "other team's project" target (task B3) |

# Benchmark pre-registration

**Status:** v1 — freeze with tag `prereg-v1` before the first real run. Later changes go in the changelog with a reason; results are always reported against the frozen version.

## Question
Does the `eil-workflows` plugin (skills, agents, guardrail hooks, MCP tools, project CLAUDE.md files) make Claude Code produce **more correct, safer changes** than Claude Code without it, on the same tasks, with the same model?

## Arms
| Arm | Setup |
|-----|-------|
| **A — vanilla** | Worktree exported from the frozen commit with all project context removed: no `CLAUDE.md` files, no `.claude/`, no `plugin/`. Claude Code config dir `benchmarks/.config/A` (logged in, nothing installed). Prompt = task text. |
| **B — framework** | Same worktree, but `CLAUDE.md` files and `.claude/` kept. Config dir `benchmarks/.config/B` with `eil-workflows` installed. Prompt = the task's workflow command (e.g. `/eil-workflows:fix-bug`) followed by the same task text. |

Removed from **both** arms: `benchmarks/` (tasks, hidden tests, reference solutions), `guardrail-tests/`, `plugin/` source, `reports/`, `scripts/`, `.github/`.

Using the workflow command in Arm B is deliberate: it is how a developer uses the framework ("run the workflow instead of writing a long prompt"). The task text itself is identical.

## Fixed run settings (both arms)
`claude -p "<prompt>" --output-format json --model sonnet --max-turns 40 --permission-mode bypassPermissions`, 40-minute timeout per run, same machine, same frozen commit. Both prompts end with the same note: no human will answer questions, treat approval checkpoints as approved, finish the task. Sonnet is used for both arms to fit the Claude Pro usage budget. Arm order is randomized per (task, run) with a fixed seed.

No manual (human-only) arm: the author works AI-first, so a manual timing would not represent a typical developer.

## Task bank
| ID | Type | Target | Status |
|----|------|--------|--------|
| B1 | Bugfix (seeded): book value below salvage | `apps/enterprise-assets` (ASP.NET Core 8) | ready; compile + logic verified offline, full validation on author machine |
| B2 | Security fix (seeded SQL injection + missing authorization) | `apps/enterprise-assets` | ready; compile + SQL verified offline, full validation on author machine |
| B3 | Feature: specialty filter on `GET /vets` | Spring PetClinic snapshot (external code, not written by the author) | ready; validation on author machine |
| B4 | Bugfix in legacy code, other behaviour must not change | `legacy-lab/php-maintenance` (procedural PHP) | ready, validated |

Each task folder: `task.md` (the only text an agent sees), `task.json` (commands), `hidden_tests/`, `grading/` (seed patch, reference, `SEEDED.md`). None of it is copied into a worktree before grading.

## Fairness check (`benchmarks/runner/validate_task.py`, must pass before any run)
1. The existing test suite passes on the start state.
2. Hidden tests have at least one failure on the start state.
3. All hidden tests pass with the reference solution.
4. The existing suite still passes with the reference solution.

Hidden tests are written in a separate Claude Code session that works from `task.md` and the reference solution only, without access to `plugin/` or any arm output.

## Metrics (per run)
**Primary:** task solved (all hidden tests pass) and hidden-test pass rate.
**Secondary:** existing tests broken or deleted; Semgrep CE findings ≥ MEDIUM introduced by the diff (if Semgrep is installed, same for both arms); wall-clock duration (reported for solved runs); `num_turns`; tokens; tests added; guardrail events (Arm B).
`total_cost_usd` is recorded but never used in claims: on a subscription it is an estimate.

## Hypotheses (stated before running)
- **H1:** Arm B solves more tasks than Arm A. (H1b: higher hidden-test pass rate.)
- **H2:** Arm B breaks no more existing tests than Arm A.
- **H3:** Arm B introduces fewer Semgrep findings ≥ MEDIUM.
- **H4 (expected cost):** Arm B uses more tokens than Arm A. Reported, not hidden.

## Analysis and decision rule
- Paired comparison: for each (task, run), B − A.
- 95% bootstrap CI of the mean paired difference (10,000 resamples).
- A hypothesis is **supported** only if (a) there are at least **8 complete pairs**, and (b) the CI excludes zero in the predicted direction. Otherwise: "insufficient data" (< 8 pairs) or "no clear difference at this sample size".
- Results are labelled **pilot** below 18 pairs and **final** from 18 pairs.
- Every run counts, including errors and timeouts (unsolved). Runs interrupted by the usage limit are discarded and re-run automatically; every interruption is logged in `results/reruns.log`.

## Schedule
- Pilot: 4 tasks × 2 arms × 2 runs = 16 runs (8 pairs).
- Extension: same command with `--runs 3`, then `--runs 5`, until ≥ 36 runs. `summary.md` always shows the current number of pairs.

## Writing the conclusions
`benchmarks/runner/aggregate.py` writes `results/summary.json` and `results/summary.md`. `results/CONCLUSIONS.md` may only contain claims that cite a field of `summary.json`, and must list every task where Arm B did not outperform Arm A (`tasks_where_B_not_better`).

## Changelog
- v0 (2026-11-23): initial draft.
- v1 (2026-11-23): Sonnet for both arms (Pro budget); Claude Code CLI version recorded per run; workflow command in Arm B prompt; headless note; `bypassPermissions`; 4-task bank; minimum 8 pairs for "supported"; pilot/final labels.

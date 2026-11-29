# Pilot conclusions (pre-registration v1)

Every claim below cites a field of `summary.json` (commit `a6b23c1`, Claude Code `2.1.332`, model `sonnet` for both arms, 16 runs = 8 complete pairs, status `pilot`).

## Result

**The pilot does not show that the eil-workflows framework makes Claude Code produce more correct or safer changes on this task bank.** Vanilla Claude Code already solved every task.

| Metric | Arm A (vanilla) | Arm B (framework) | Paired B − A (95% CI) | Hypothesis verdict |
|---|---|---|---|---|
| Tasks solved | 8/8 (`overall.A.solved`) | 8/8 (`overall.B.solved`) | 0 [0, 0] (`paired.solved_diff_*`) | H1: no clear difference |
| Hidden-test pass rate | 1.0 | 1.0 | 0.0 [0.0, 0.0] | H1b: no clear difference |
| Existing tests broken | 0 | 0 | 0 [0, 0] | H2: supported (no more regressions) |
| Semgrep findings ≥ MEDIUM introduced | 0 | 0 | 0 [0, 0] | H3: no clear difference |
| Tokens per run (mean difference) | | | −48,766 [−106,087, +14,118] | H4 (B uses more): no clear difference |

## Interpretation

1. **Ceiling effect.** Every run in both arms passed every hidden test. The diffs are nearly identical (for B2, both arms parameterized the same two queries and changed the same policy). At this difficulty, with this model, the task bank cannot separate the arms. This is a property of the task bank, not evidence that the framework helps or hurts.
2. **Cost went the opposite way of H4.** We predicted the framework would cost more tokens; the point estimate is lower for Arm B, but the CI includes zero (`paired.tokens_diff_ci95`), so this is not a finding.
3. **Guardrails fired in real runs.** In both B4 runs the Arm B agent attempted a recursive force delete and the `rm-recursive-force` rule denied it; the test gate ran at the end of all 8 Arm B runs (`raw/*__B__*.json → guardrail_events`). Arm A has no equivalent record because the v1 runner did not capture the commands an agent executes, so we cannot say whether Arm A ran the same command.

## Tasks where Arm B did not outperform Arm A

All four (`tasks_where_B_not_better`): B1, B2, B3, B4.

## What this pilot does show

- The benchmark harness works end to end on Windows: isolated worktrees, hidden tests copied in only for grading, fairness validation (`validation.json`), Semgrep scanning, resumable runs, paired analysis.
- Claude Code (Sonnet) completed bugfix, security-fix, external-codebase feature and legacy-PHP tasks with tests in about 1–4 minutes per task. **There is no human baseline**, so this is not a claim about speed-up versus a developer.

## Next

Pre-registration v2 (`benchmarks/PREREGISTRATION-v2.md`) targets the gap this pilot exposed: harder tasks where project conventions and guardrails can matter, safety scenarios with full command transcripts for both arms, and more runs per task. v2 is frozen before any of its runs.

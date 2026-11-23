---
name: ship-feature
description: Run the full multi-agent engineering pipeline for one feature - planner, developer, tester, security reviewer, code reviewer - with two human checkpoints, bounded retries and a full report. Use when the user asks to ship, deliver or build a feature end to end.
---

# Ship feature (multi-agent pipeline)

Input: a task description from the user (`$ARGUMENTS`).

Create a run folder `reports/<YYYYMMDD-HHMM>-<short-slug>/` and write every artifact there.

## Pipeline

1. **Planner** — invoke the `planner` subagent with the task. It writes `plan.md`.
   **HUMAN CHECKPOINT 1:** show the plan summary (acceptance criteria, files, risks) and ask the user to approve, edit or reject. Do not continue without an explicit approval. Record the answer in `approval.md`.

2. **Developer** — invoke the `developer` subagent with `plan.md`. It implements the change.

3. **Tester** — invoke the `tester` subagent. It writes/updates tests, runs the suites from `.claude/eil.json`, and writes `test-results.md` ending with `TESTS: PASS` or `TESTS: FAIL`.
   - On `FAIL`: send the failures back to the developer, then run the tester again. **Maximum 2 retry loops.**
   - Still failing after 2 retries: **stop the pipeline**, write `escalation.md` (what fails, what was tried, hypotheses) and ask the human.

4. **Security reviewer** — invoke the `security-reviewer` subagent. It writes `security.md` ending with `VERDICT: PASS` or `VERDICT: BLOCK`.
   - `BLOCK` (any finding **MEDIUM or higher**): send the findings to the developer, then re-run tester and security reviewer. Same 2-retry limit; after that, escalate as above.

5. **Code reviewer** — invoke the `code-reviewer` subagent. It writes `review.md`. `CHANGES REQUESTED` loops to the developer under the same retry limit.

6. **HUMAN CHECKPOINT 2:** present `git diff --stat`, the test, security and review verdicts, and the retry count. Ask the user to approve the change. Record the decision in `approval.md`. Never commit or push without this approval.

7. **Summary** — write `summary.json`:
   ```json
   {"task": "...", "retries": {"tests": 0, "security": 0, "review": 0},
    "verdicts": {"tests": "PASS", "security": "PASS", "review": "APPROVE"},
    "human": {"plan": "approved", "final": "approved"}, "escalated": false,
    "files_changed": 0}
   ```

## Rules
- Agents never approve their own work; only the human checkpoints approve.
- Each retry is counted and reported, including failures. A run that escalated is still a valid, reportable run.
- The guardrail hooks stay active for every subagent. If a hook denies an action, report it in `summary.json` under `"guardrail_blocks"`.

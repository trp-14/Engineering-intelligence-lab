---
name: review-pr
description: Review a pull request or the current diff for correctness, design, readability, test quality and consistency with repository conventions. Use when the user asks for a code review or as the final review step of /ship-feature.
---

# Review PR

Scope: `git diff <base>...HEAD` (default base `main`) plus untracked files, or the PR the user names (`gh pr diff <n>` if gh is available).

## Review in this order
1. **Correctness**: does the change do what the task says? Edge cases, null/empty handling, concurrency, transactions, time zones, rounding.
2. **Tests**: does each behaviour change have a test that would fail without it? Are assertions meaningful?
3. **Design**: does it follow the layering and patterns in CLAUDE.md? Any logic in the wrong layer?
4. **Readability**: names, function size, comments that explain why.
5. **Consistency**: formatting, error handling, logging, API shape matches neighbours.
6. **Scope**: unrelated changes, leftover debug code, commented-out code.

## Output
Write `review.md` (or print it):
- Summary (2–3 sentences)
- Findings table: `| # | Type (bug/test/design/style) | Blocking? | File:line | Comment | Suggested change |`
- Final line: `REVIEW: APPROVE`, `REVIEW: APPROVE WITH NITS` or `REVIEW: CHANGES REQUESTED`

Be specific. "Consider improving naming" is not a finding; "`proc()` in WorkOrderService.java:42 → `scheduleMaintenance()`" is.

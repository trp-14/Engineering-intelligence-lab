---
name: implement-feature
description: Implement a single, well-scoped feature with tests, following the repository's existing conventions. Use when the user asks to add or change behaviour and does not need the full multi-agent /ship-feature pipeline.
---

# Implement feature

## Steps

1. **Restate** the feature as 3–7 acceptance criteria. If anything is ambiguous and expensive to guess, ask one question; otherwise state your assumption and continue.
2. **Locate** the code that changes: read CLAUDE.md, then the closest existing feature that looks similar. Copy its patterns (layering, naming, validation style, error handling, test style).
3. **Plan** in at most 10 lines: files to touch, new files, migration needed (yes/no), tests to add.
4. **Tests first where practical.** Write failing tests for the acceptance criteria, run them, confirm they fail for the right reason.
5. **Implement** the smallest change that makes them pass. No unrelated refactors, no new dependencies unless the plan said so.
6. **Validate input at the boundary** (API/controller/form): types, ranges, required fields, length limits. Use parameterized queries only.
7. **Run** the relevant test commands from `.claude/eil.json` and the linter. All must pass.
8. **Summarize**: acceptance criteria → test that proves each one, files changed, anything left for a human.

## Rules
- Migrations: forward-only, reversible where the tool supports it, never drop or truncate data.
- If you touch auth, security or migrations, the guardrail hook will ask a human. Explain why the change is needed before the prompt appears.

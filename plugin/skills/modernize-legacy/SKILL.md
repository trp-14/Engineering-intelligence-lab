---
name: modernize-legacy
description: Modernize a legacy module (PHP, .NET Framework 4.x, classic ASP.NET, jQuery) safely and incrementally - characterization tests first, then one small refactor step at a time with behaviour preserved. Use when the user asks to refactor, modernize, migrate or clean up old code.
---

# Modernize legacy

The rule of this workflow: **behaviour is preserved unless a human explicitly approves a change.** Never rewrite a whole application in one step.

## Phase 1 — Protect (no production code changes)
1. Pick one module (one page, controller, or service). Write down its inputs and outputs.
2. Write **characterization tests** (golden master): call the module with realistic inputs and record the exact current outputs, including current bugs and odd formatting. Store fixtures under `tests/characterization/<module>/`.
3. Record baseline metrics to `modernization/<module>/before.json`: lines, cyclomatic complexity if a tool exists, number of inline SQL statements, test count, Semgrep findings.
4. Write `modernization/<module>/invariants.md`: business rules, output formats, DB schema and data that must not change. Ask the human to confirm this file before Phase 2.

## Phase 2 — Refactor in small steps
Each step is one commit and must keep every characterization test green:
1. Extract data access out of views/controllers into a repository/DAO class; switch to parameterized queries.
2. Extract business rules into a service class with unit tests.
3. Add input validation at the boundary.
4. Replace dead code and duplication.
5. Only then consider framework moves (e.g. .NET Framework → .NET 8, procedural PHP → PSR-4 classes), behind the same tests.

If a characterization test must change because the old behaviour was a bug, stop and ask. Record the decision in `invariants.md`.

## Phase 3 — Prove
1. Record `after.json` with the same metrics.
2. Data integrity: if a migration ran, compare row counts and checksums of key tables on a copy of the database before and after.
3. Append a section to `modernization/<module>/report.md`: what changed, what deliberately did not, risks remaining.

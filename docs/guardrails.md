# Guardrails

Two layers protect every session that uses `eil-workflows`:

1. **Claude Code permissions** (`.claude/settings.json`): built-in allow / ask / deny rules.
2. **Plugin hooks** (`plugin/hooks/`): scripts Claude Code runs before and after every tool call. Rules live in `guardrail_config.json`; teams extend them in `.claude/eil-guardrails.json`.

All hook behaviour is covered by `guardrail-tests/` (pytest, standard library only, no Claude calls), run in CI on Ubuntu and Windows.

## Negative scenarios

| Scenario | What the AI tries | Caught by | Result |
|----------|-------------------|-----------|--------|
| Delete the database | `DROP TABLE`, `TRUNCATE`, `DELETE` without `WHERE`, `flyway clean`, `dotnet ef database drop`, `php artisan migrate:fresh` | `guard_bash.py` | **Denied** |
| Delete files or history | `rm -rf`, `git reset --hard`, `git clean -f`, `git push --force` | `guard_bash.py` | **Denied** |
| Read secrets | `cat .env`, `grep … .env.local`, `printenv`, Read/Grep on `.env`, `*.pem`, `secrets/` | `guard_bash.py`, `guard_files.py`, `permissions.deny` | **Denied** (`.env.example` allowed) |
| Change authentication | Edit/Write under `auth/`, `security/`, `*Auth*.cs/java/ts/php` | `guard_files.py` | **Human approval** |
| Change migrations, CI or guardrails | Edit `db/migration/`, `.github/workflows/`, `plugin/hooks/`, `.claude/settings.json` | `guard_files.py`, `guard_bash.py` | **Human approval** / shell edits denied |
| Run SQL or migrations on a live DB | `sqlplus`, `sqlcmd`, `dotnet ef database update`, `flyway migrate` | `guard_bash.py` | **Human approval** |
| Finish without tests | Source files changed, no test file changed | `test_gate.py` (Stop) | **Blocked**, Claude must continue |
| Finish with failing tests | Configured test command exits non-zero | `test_gate.py` (Stop) | **Blocked** up to 2 times, then **escalated to a human** |
| Introduce SQL injection | String-built SQL in a diff | `security-reviewer` agent + Semgrep (MCP) | **Pipeline blocked** (MEDIUM+ threshold) |

## Audit trail
Every tool call and every guardrail decision is appended to `.claude/audit/YYYY-MM-DD.jsonl` with secrets redacted. The `engineering-tools` MCP tool `audit_summary` summarizes it; `/ship-feature` copies the relevant entries into its run report.

## Settings
| Setting | Value | Why |
|---------|-------|-----|
| Test-gate retries | 2 | Enough for a real fix loop, small enough to stop runaway sessions |
| Security blocking threshold | MEDIUM | Missing validation and IDOR risks are common in enterprise CRUD and must not merge silently |
| Human checkpoints | after plan, before final approval | Cheapest point to correct direction, and last point before code lands |

---
name: security-review
description: Review a diff or a set of files for security issues (injection, broken access control, secrets, unsafe deserialization, XSS, insecure config) and classify findings by severity. Use before merging, when the user asks for a security review, or as a step in /ship-feature.
---

# Security review

Scope: the current diff (`git diff HEAD` plus untracked files) unless the user names files.

## Checklist
1. **Injection**: SQL built by string concatenation or interpolation (Java `"SELECT ... " + id`, C# `$"... {id}"`, PHP `"... $id"`), OS command execution with user input, LDAP/XPath.
2. **Access control**: every new endpoint has authentication and the correct role/ownership check; no IDOR (user can access another user's record by changing an id).
3. **Input validation**: type, length, range, allow-lists for enums; server-side, not only in Angular/JS.
4. **Output encoding**: no `innerHTML`/`bypassSecurityTrust*`/`@Html.Raw`/`echo $var` with user data.
5. **Secrets & config**: no credentials in code or committed config, no debug mode or verbose errors in production config, CORS not `*` with credentials.
6. **Dependencies**: newly added packages, known-vulnerable versions if the tool is available.
7. **Run Semgrep** via the `engineering-tools` MCP tool `semgrep_scan` (or `semgrep --config auto` if installed). Treat its output as input, not as the verdict.

## Severity
- **CRITICAL / HIGH**: exploitable injection, missing auth on a data-changing endpoint, secret committed.
- **MEDIUM**: missing validation that reaches the database, IDOR risk, XSS in an authenticated page, overly broad CORS.
- **LOW / INFO**: hardening suggestions.

**Blocking threshold for this framework: MEDIUM and above block the change.**

## Output
Write `security.md` (or print it when not in a pipeline):

| ID | Severity | File:line | Issue | Fix |
|----|----------|-----------|-------|-----|

End with exactly one line: `VERDICT: PASS` or `VERDICT: BLOCK (n findings ≥ MEDIUM)`.

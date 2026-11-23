---
name: analyze-codebase
description: Onboard a repository. Maps architecture, stacks, build and test commands, risky areas, and writes CLAUDE.md plus .claude/eil.json so every other eil workflow works in this repo. Use first in any new repository, or when the user asks to understand or document a codebase.
---

# Analyze codebase

Goal: a developer who has never seen this repository gets a correct mental model in minutes, and the other eil workflows get the configuration they need.

## Steps

1. **Inventory (read-only).** List top-level folders. Detect stacks from markers:
   - Java: `pom.xml`, `build.gradle` → Maven/Gradle, Spring Boot if `spring-boot` appears
   - .NET Core: `*.csproj` with `<TargetFramework>net6+</TargetFramework>`
   - .NET Framework: `*.csproj` with `<TargetFrameworkVersion>v4.x` or `packages.config`, `Web.config`
   - Angular: `angular.json`; React/Next: `package.json` dependencies
   - PHP: `composer.json` or `*.php` without composer (legacy)
   - Databases: `db/migration/`, `Migrations/`, `*.sql`, connection strings in config (never read real secrets)
2. **Entry points and flow.** For each app, find the entry point, routing, the main domain entities and where data access happens. Note business logic that lives in controllers, views or SQL.
3. **Build and test commands.** Find the real commands (CI files, README, scripts). Run each test command once to confirm it works. Record runtime.
4. **Risk map.** List: authentication/authorization code, migrations, payment or approval logic, files with no tests, very large files, direct SQL string concatenation.
5. **Write outputs:**
   - `CLAUDE.md` from `${CLAUDE_PLUGIN_ROOT}/templates/CLAUDE.md.template`. Fill every section; delete sections that do not apply. Keep it under 200 lines.
   - `.claude/eil.json`:
     ```json
     {"test_commands": [{"paths": ["apps/x/"], "command": "…", "timeout": 900}],
      "lint_commands": [{"paths": ["apps/x/"], "command": "…"}]}
     ```
   - `docs/codebase-map.md`: a Mermaid diagram of components and data flow, plus the risk map.
6. **Report** in under 15 lines: stacks found, commands verified (✓/✗), top 5 risks, anything you could not determine.

## Rules
- Do not modify application code in this workflow.
- If a test command fails before any change, record it as a pre-existing failure; do not fix it here.
- State uncertainty explicitly instead of guessing ("could not find how X is deployed").

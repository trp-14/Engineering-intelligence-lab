---
name: generate-tests
description: Add meaningful unit and integration tests to existing code, prioritized by risk, using the repository's existing test framework. Use when the user asks for tests, more coverage, or before refactoring untested code.
---

# Generate tests

## Steps

1. **Pick targets by risk**, not by ease: business rules, money/quantity calculations, approval/state transitions, input validation, data access with hand-written SQL. Skip trivial getters/setters.
2. **Detect the framework** already in use (JUnit 5 + Mockito / Spring Boot Test, xUnit/NUnit/MSTest, Jasmine/Karma or Jest, PHPUnit). Use it. Do not introduce a second framework.
3. **For each target** write tests for: the happy path, each boundary, each error path, and one test per business rule with a name that states the rule (`rejects_work_order_when_machine_is_under_maintenance`).
4. **Integration tests** for data access use Testcontainers or the repo's existing test database setup. Never point tests at a shared or production database.
5. **Run** the suite. Every new test must pass. Mutate one line of the target mentally (or actually, then revert) to confirm at least one new test would fail.
6. **Report** coverage before → after if a coverage tool exists, plus the list of rules now protected.

## Rules
- No snapshot tests of large outputs unless the user asks.
- No tests that assert on implementation details (private methods, call counts) unless that is the behaviour.

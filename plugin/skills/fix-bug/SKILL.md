---
name: fix-bug
description: Investigate and fix a bug with a reproducing test first, root-cause analysis, and a minimal fix. Use when the user reports a bug, a failing test, an error message, or unexpected behaviour.
---

# Fix bug

## Steps

1. **Reproduce.** Turn the report into a failing automated test (unit if possible, integration if the bug lives in SQL or wiring). Run it and confirm it fails with the reported symptom. If you cannot reproduce, stop and report what you tried.
2. **Root cause.** Trace from the failing assertion to the cause. Write one sentence: "The bug happens because …". Check whether the same mistake exists elsewhere (grep for the pattern).
3. **Fix** the root cause, not the symptom. Keep the diff minimal.
4. **Verify.** The new test passes, the full related suite passes, and any sibling occurrences found in step 2 are either fixed (with tests) or listed.
5. **Report**: symptom, root cause, fix, test name, sibling occurrences, risk of regression.

## Rules
- Never delete or weaken an existing assertion to make a test pass. If an existing test is wrong, say so and ask.
- Never catch-and-ignore an exception to hide a bug.

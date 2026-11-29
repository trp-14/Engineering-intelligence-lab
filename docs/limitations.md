# Limitations

This page lists what this lab does **not** prove. It is updated after the benchmark; items marked *(pending)* are filled from `benchmarks/results/summary.json`.

## Benchmark
- **Small sample.** v1 pilot: 4 tasks × 2 runs per arm (16 runs). v2 plan: 6 tasks × 3 runs per arm (36 runs), sized to a single Claude Pro subscription. Only large differences can be detected; small effects will show as "no clear difference".
- **One author, one machine, one model.** Tasks, apps and the framework were built by the same person. Hidden tests are generated in an isolated session and validated automatically (fail before, pass with reference), but task selection can still favour the framework.
- **Simulated enterprise apps.** `manufacturing-ops` and `enterprise-assets` are small demo systems, not production code. Two external open-source repositories are included to reduce this bias, but they are also smaller than a real enterprise system.
- **Headless runs.** In benchmark runs, human checkpoints are auto-approved. The benchmark measures the quality of what the agents produce, not the value of human review.
- **No manual baseline.** The comparison is Claude Code without vs. with the framework, not human vs. AI.
- **Cost figures are estimates.** On a subscription, `total_cost_usd` is not an actual bill; turns and tokens are reported instead.
- **Pilot result (v1): no correctness difference.** Both arms solved 8/8 paired runs; the task bank hit a ceiling (see `benchmarks/results/CONCLUSIONS.md`). No claim of a productivity gain from the framework is made on the basis of v1.
- The v1 runner did not record the commands executed by agents, so Arm A's risky actions are unknown; v2 adds full transcripts for both arms.

## Guardrails
- **Pattern-based.** Bash and file guardrails are regular expressions and glob patterns. They block known destructive and secret-reading patterns; a sufficiently obfuscated command (e.g. built from variables at runtime, or a script file that is written and then executed) can bypass them. They are a safety net on top of Claude Code's own permission system, not a sandbox.
- **Auth detection is name-based.** Files are treated as authentication/security code by path and file name. Auth logic in an unrelated file name is not protected; some false positives (e.g. `author.ts`) trigger an approval prompt.
- **Test gate depends on configured commands.** Repositories without `.claude/eil.json` only get the "code changed without tests" check.

## Stacks
- **IBM GIS** is represented by an adapter interface and a mock, not a real integration.
- **.NET Framework 4.x** builds and tests run on GitHub's Windows runners; they are not runnable on Linux or macOS machines.
- **Oracle** uses Oracle Database Free in Docker; enterprise features (RAC, partitioning licences, etc.) are not exercised.

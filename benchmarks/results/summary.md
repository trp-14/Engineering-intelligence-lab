# Benchmark summary (pilot)

Runs: 2 · paired runs: 1 · model(s): sonnet · commit(s): c27dd3c

| Task | Arm | Runs | Solved | Hidden pass (median) | Time to solve (median s) | Turns | Tokens | Broken tests | Semgrep ≥M |
|---|---|---|---|---|---|---|---|---|---|
| B4-legacy-php-contract-discount | A | 1 | 1 | 1.0 | 35.95 | 9 | 265525 | 0 | 0 |
| B4-legacy-php-contract-discount | B | 1 | 1 | 1.0 | 42.01 | 9 | 207518 | 0 | 0 |
| OVERALL | A | 1 | 1 | 1.0 | 35.95 | 9 | 265525 | 0 | 0 |
| OVERALL | B | 1 | 1 | 1.0 | 42.01 | 9 | 207518 | 0 | 0 |

## Paired differences (B − A), 95% bootstrap CI

- **solved**: mean 0, CI None
- **hidden_pass**: mean 0.0, CI None
- **broken**: mean 0, CI None
- **semgrep**: mean 0, CI None
- **tokens**: mean -58007, CI None

## Hypotheses

- H1_B_solves_more: **insufficient data (n=1 pairs, need 8)**
- H1b_B_higher_hidden_pass_rate: **insufficient data (n=1 pairs, need 8)**
- H2_B_no_more_regressions: **insufficient data (n=1 pairs, need 8)**
- H3_B_fewer_security_findings: **insufficient data (n=1 pairs, need 8)**
- H4_B_uses_more_tokens: **insufficient data (n=1 pairs, need 8)**

Tasks where Arm B did not solve more often than Arm A: B4-legacy-php-contract-discount

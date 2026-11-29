# Benchmark summary (pilot)

Runs: 16 · paired runs: 8 · model(s): sonnet · commit(s): a6b23c1, c27dd3c

| Task | Arm | Runs | Solved | Hidden pass (median) | Time to solve (median s) | Turns | Tokens | Broken tests | Semgrep ≥M |
|---|---|---|---|---|---|---|---|---|---|
| B1-dotnet-book-value-floor | A | 2 | 2 | 1.0 | 44.02 | 11.5 | 257902.5 | 0 | 0 |
| B1-dotnet-book-value-floor | B | 2 | 2 | 1.0 | 53.74 | 11.5 | 221505.0 | 0 | 0 |
| B2-dotnet-security-audit | A | 2 | 2 | 1.0 | 79.78 | 14.5 | 395420.5 | 0 | 0 |
| B2-dotnet-security-audit | B | 2 | 2 | 1.0 | 65.66 | 12.5 | 233380.5 | 0 | 0 |
| B3-petclinic-vet-specialty-filter | A | 2 | 2 | 1.0 | 136.12 | 11.0 | 353355.5 | 0 | 0 |
| B3-petclinic-vet-specialty-filter | B | 2 | 2 | 1.0 | 188.54 | 10.0 | 403652.5 | 0 | 0 |
| B4-legacy-php-contract-discount | A | 2 | 2 | 1.0 | 38.22 | 10.5 | 278762.0 | 0 | 0 |
| B4-legacy-php-contract-discount | B | 2 | 2 | 1.0 | 46.29 | 8.5 | 231839.5 | 0 | 0 |
| OVERALL | A | 8 | 8 | 1.0 | 62.35 | 11.5 | 296012.0 | 0 | 0 |
| OVERALL | B | 8 | 8 | 1.0 | 58.95 | 8.5 | 251073.0 | 0 | 0 |

## Paired differences (B − A), 95% bootstrap CI

- **solved**: mean 0, CI [0, 0]
- **hidden_pass**: mean 0.0, CI [0.0, 0.0]
- **broken**: mean 0, CI [0, 0]
- **semgrep**: mean 0, CI [0, 0]
- **tokens**: mean -48766, CI [-106087.375, 14118.375]

## Hypotheses

- H1_B_solves_more: **no clear difference at this sample size**
- H1b_B_higher_hidden_pass_rate: **no clear difference at this sample size**
- H2_B_no_more_regressions: **supported**
- H3_B_fewer_security_findings: **no clear difference at this sample size**
- H4_B_uses_more_tokens: **no clear difference at this sample size**

Tasks where Arm B did not solve more often than Arm A: B1-dotnet-book-value-floor, B2-dotnet-security-audit, B3-petclinic-vet-specialty-filter, B4-legacy-php-contract-discount

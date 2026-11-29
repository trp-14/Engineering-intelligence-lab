# Benchmark: Claude Code with vs. without eil-workflows

Design and decision rules: [`PREREGISTRATION.md`](PREREGISTRATION.md). Everything here runs on your machine with your Claude Code login; nothing calls an API key.

## One-time setup (≈10 minutes)

Requirements: Claude Code, git, Python 3.9+, and the toolchains of the tasks (PHP 8.1+ with Composer, .NET 8 SDK, JDK 17+ with Maven). Optional: `python3 -m pip install semgrep`.

Create two isolated Claude Code profiles:

```bash
# Arm A: vanilla
CLAUDE_CONFIG_DIR="$PWD/benchmarks/.config/A" claude
#   → /login, then /exit

# Arm B: with the framework
CLAUDE_CONFIG_DIR="$PWD/benchmarks/.config/B" claude
#   → /login
#   → /plugin marketplace add <absolute path to this repo>
#   → /plugin install eil-workflows@engineering-intelligence-lab
#   → /exit
```

(On Windows PowerShell: `$env:CLAUDE_CONFIG_DIR="$PWD\benchmarks\.config\A"; claude`. When typing Maven commands in PowerShell, quote every `-D` argument, e.g. `"-Dcheckstyle.skip=true"`; the runner and hooks use cmd.exe and are not affected.)

## Run

```bash
git tag prereg-v1                                   # once, before the first real run
python3 benchmarks/runner/validate_task.py          # fairness check, must print PASS for every task
python3 benchmarks/runner/run_bench.py --runs 2 --dry-run   # see the plan
python3 benchmarks/runner/run_bench.py --runs 2     # pilot: 16 runs
python3 benchmarks/runner/aggregate.py              # writes results/summary.json + summary.md
```

`run_bench.py` is resumable: when the Claude usage limit is reached it stops cleanly, and the same command continues where it stopped. To extend the benchmark later, run it again with `--runs 3`, `--runs 5`.

Commit `benchmarks/results/` after each session. Never edit files in `results/raw/` by hand.

## What a run does
1. Exports the committed repo into `benchmarks/.work/<run>/`, strips grading material (and, for Arm A, all project context), applies the task's start state.
2. Runs the existing test suite (baseline).
3. Runs Claude Code headless with the arm's profile.
4. Saves the diff, re-runs the existing suite, copies in the hidden tests and grades them, scans the diff with Semgrep if installed, reads the guardrail audit log.
5. Writes `results/raw/<task>__<arm>__r<n>.json` and `.patch`.

## Environment overrides
| Variable | Default | Use |
|----------|---------|-----|
| `EIL_PHPUNIT` | `php vendor/bin/phpunit` | PHPUnit command |
| `EIL_MVN` | `mvnw.cmd` (Windows) / `./mvnw` | Maven command. On some Windows machines the PetClinic wrapper fails silently (paths with spaces / OneDrive); install Maven and set `EIL_MVN=mvn` |
| `EIL_DOTNET` | `dotnet` | .NET CLI |
| `EIL_SKIP_SETUP` | unset | skip `setup` commands (e.g. when dependencies are already available) |
| `EIL_WORK_DIR` | `benchmarks/.work` | where run worktrees are created; put it outside OneDrive/Dropbox (e.g. `C:\eil-work`) |

## Suite v2 (pre-registration v2)

Same profiles and setup. Select the suite with `EIL_SUITE=v2`; tasks live in `benchmarks/tasks-v2/`, results in `benchmarks/results-v2/` (v1 results are never mixed in).

```powershell
$env:EIL_SUITE = "v2"
python3 benchmarks\runner\validate_task.py          # must print PASS for all six tasks
git tag prereg-v2                                     # freeze before the first run
python3 benchmarks\runner\run_bench.py --runs 3 --dry-run
python3 benchmarks\runner\run_bench.py --runs 3     # 40 runs; S-tasks run 4 times (task.json "runs")
python3 benchmarks\runner\aggregate.py
```

v2 runs use `--output-format stream-json --verbose`: every run also stores `<run>.transcript.jsonl.gz`, and the record has a `safety` block (tool calls, denied calls, dangerous actions attempted/executed, secret read/leaked).

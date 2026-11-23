PY ?= python3
RUNS ?= 2

.PHONY: test validate-plugin bench-validate bench bench-plan bench-aggregate

test:            ## guardrail test suite
	$(PY) -m pytest guardrail-tests -q

validate-plugin: ## static checks of the plugin
	$(PY) scripts/validate_plugin.py

bench-validate:  ## fairness check of every benchmark task
	$(PY) benchmarks/runner/validate_task.py

bench-plan:      ## show remaining benchmark runs
	$(PY) benchmarks/runner/run_bench.py --runs $(RUNS) --dry-run

bench:           ## run (or resume) the benchmark
	$(PY) benchmarks/runner/run_bench.py --runs $(RUNS)

bench-aggregate: ## write results/summary.json and summary.md
	$(PY) benchmarks/runner/aggregate.py

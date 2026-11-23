PY ?= python3

.PHONY: test validate-plugin

test:            ## guardrail test suite
	$(PY) -m pytest guardrail-tests -q

validate-plugin: ## static checks of the plugin
	$(PY) scripts/validate_plugin.py

PYTHON ?= python3

.PHONY: test lint sample-run

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check scripts tests

sample-run:
	$(PYTHON) scripts/reddit_problem_finder.py analyze --input tests/fixtures/reddit/freelance-operations.json --query "freelance operations" --run-id sample-run

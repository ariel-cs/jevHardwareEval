.PHONY: setup test lint

setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -e ".[dev]"

test:
	.venv/bin/python -m pytest -q

lint:
	.venv/bin/ruff check .

validate:
	PYTHONPATH=src .venv/bin/python -m jevbench.cli validate --root results

run:
	PYTHONPATH=src .venv/bin/python -m jevbench.cli run-all --machine $(MACHINE)

validate:
	PYTHONPATH=src .venv/bin/python -m jevbench.cli validate --root results

run:
	PYTHONPATH=src .venv/bin/python -m jevbench.cli run-all --machine $(MACHINE)

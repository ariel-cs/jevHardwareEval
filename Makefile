.PHONY: setup test lint validate run jev report report-all analyze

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

jev:
	bash setup/install_jev.sh

report:
	PYTHONPATH=src .venv/bin/python -m jevbench.cli report --machine $(MACHINE)

report-all:
	PYTHONPATH=src .venv/bin/python -m jevbench.cli report --machine $(MACHINE) --consolidate --compare

analyze:
	PYTHONPATH=src .venv/bin/python analysis/aggregate.py
	PYTHONPATH=src .venv/bin/python analysis/viability.py
	PYTHONPATH=src .venv/bin/python analysis/make_tables.py
	PYTHONPATH=src .venv/bin/python analysis/make_figures.py

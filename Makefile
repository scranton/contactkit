.PHONY: venv deps lint test ingest normalize

venv:
	uv venv --clear && . .venv/bin/activate

deps:
	. .venv/bin/activate && uv pip install -e .[dev]

lint:
	.venv/bin/ruff check src scripts

test:
	.venv/bin/python -m pytest -q

ingest:
	.venv/bin/python scripts/01_ingest.py

normalize:
	.venv/bin/python scripts/02_normalize.py

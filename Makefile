.PHONY: venv deps lint test ingest normalize check-requirements-sync requirements

venv:
	uv venv --clear && . .venv/bin/activate

deps:
	. .venv/bin/activate && uv pip install -r requirements.in

lint:
	.venv/bin/ruff check src scripts

test:
	.venv/bin/python -m pytest -q

ingest:
	.venv/bin/python scripts/01_ingest.py

normalize:
	.venv/bin/python scripts/02_normalize.py

check-requirements-sync:
	bash -c "comm -23 <(grep -v '^#' requirements.txt) <(grep -v '^#' requirements.lock) | grep . && echo 'requirements.txt and requirements.lock are not in sync!' && exit 1 || true"

requirements:
	. .venv/bin/activate && uv pip compile requirements.in --output-file requirements.txt
	. .venv/bin/activate && uv pip compile requirements.in --output-file requirements.lock

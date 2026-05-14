.PHONY: help sync test lint format type-check check clean

# Keep the .venv off the exFAT SSD — wheel installs fail with macOS metadata files.
export UV_PROJECT_ENVIRONMENT := $(HOME)/.cache/somatric-eda-venv

help:
	@echo "make sync          Install workspace + dev deps into ~/.cache/somatric-eda-venv"
	@echo "make test          Run pytest"
	@echo "make lint          Run ruff lint"
	@echo "make format        Run ruff format"
	@echo "make type-check    Run pyright"
	@echo "make check         Run lint + format-check + type-check + tests"
	@echo "make clean         Remove venv and caches"

sync:
	uv sync --dev

test:
	uv run pytest -ra

lint:
	uv run ruff check .

format:
	uv run ruff format .

type-check:
	uv run pyright

check: lint
	uv run ruff format --check .
	uv run pyright
	uv run pytest -ra

clean:
	rm -rf $(UV_PROJECT_ENVIRONMENT)
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .ruff_cache -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +

#!/usr/bin/env bash
# Offline gate: lint, types, tests. Live (paid) tests are never run here.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
uv run --group dev ruff check src tests
uv run --group dev mypy src
uv run --group dev pytest -m "not live" -q

#
# Copyright 2026 ABSA Group Limited
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

# Quality gates shared by local development and CI (.github/workflows/tests.yml).
# Requires uv (https://docs.astral.sh/uv/) and GNU Make.

.DEFAULT_GOAL := help

.PHONY: help all install lint format format-check security complexity types test coverage coverage-html audit qa

help:
	@echo "Usage: make TARGET"
	@echo "  all            Install the dev dependencies and run all CI gates: install qa"
	@echo "  install        Create .venv and install the locked dev dependencies"
	@echo "  lint           Ruff lint, including security S and complexity C90 rules"
	@echo "  format         Apply Ruff fixes, including import sorting, and format code"
	@echo "  format-check   Check code formatting with Ruff"
	@echo "  security       Ruff security rules only - flake8-bandit S"
	@echo "  complexity     Ruff complexity rules only - mccabe C90"
	@echo "  types          Type check with mypy"
	@echo "  test           Unit tests without coverage"
	@echo "  coverage       Unit tests with coverage - fails below 80 percent"
	@echo "  coverage-html  Same as coverage, plus an HTML report in htmlcov"
	@echo "  audit          Audit locked dependencies for known vulnerabilities - uv audit"
	@echo "  qa             Run all CI gates: lint format-check types coverage audit"

all: install qa

install:
	uv sync --locked

lint:
	uv run ruff check .

# Remaining lint errors must not stop the formatter; `make lint` reports them.
format:
	uv run ruff check --fix --exit-zero .
	uv run ruff format .

format-check:
	uv run ruff format --check .

security:
	uv run ruff check --select S .

complexity:
	uv run ruff check --select C90 .

types:
	uv run mypy src

test:
	uv run pytest

coverage:
	uv run pytest --cov=src --cov-report=term-missing

coverage-html:
	uv run pytest --cov=src --cov-report=term-missing --cov-report=html

audit:
	uv audit --locked --preview-features audit-command

qa: lint format-check types coverage audit

PYTHON ?= python3
PYTEST ?= pytest

.PHONY: help lint format test-core test ddt-audit check-ddt check-rtm check-quarantine new-app allure-report

help:
	@echo "Company QA Framework commands:"
	@echo "  make lint              - Run ruff linter and format check"
	@echo "  make format            - Auto-format Python files with ruff"
	@echo "  make test              - Run every test in this repository"
	@echo "  make test-core         - Run offline self-tests for core/ framework"
	@echo "  make ddt-audit         - Generate styled XLSX audit reports from CSV suites"
	@echo "  make check-ddt         - Validate DDT CSV/XLSX schemas and PII hygiene"
	@echo "  make check-rtm         - Audit manual_qa/rtm_template.csv traceability"
	@echo "  make check-quarantine  - Enforce quarantine.json 5-business-day SLA"
	@echo "  make new-app NAME=... DEST=... - Create a Python suite in your app repository"
	@echo "  make allure-report     - Build Allure HTML report from allure-results/"

lint:
	ruff check .
	ruff format --check .

format:
	ruff format .

test:
	$(PYTEST)

test-core:
	$(PYTEST) tests_self -m core

ddt-audit:
	$(PYTHON) scripts/run_ddt_audit.py

check-ddt:
	$(PYTHON) scripts/check_ddt_schema.py

check-rtm:
	$(PYTHON) scripts/validate_rtm.py

check-quarantine:
	$(PYTHON) scripts/check_quarantine.py

new-app:
	$(PYTHON) scripts/new_app.py --name "$(NAME)" --dest "$(DEST)"

allure-report:
	allure generate allure-results -o allure-report --clean

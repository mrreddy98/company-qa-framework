PYTHON ?= python3
PYTEST ?= pytest

.PHONY: help lint format test-core test-ddt test-api test-e2e test-smoke ddt-audit check-ddt check-rtm check-quarantine new-app allure-report

help:
	@echo "Company QA Framework commands:"
	@echo "  make lint              - Run ruff linter and format check"
	@echo "  make format            - Auto-format Python files with ruff"
	@echo "  make test-core         - Run offline self-tests for core/ framework"
	@echo "  make test-ddt          - Run inline + CSV/XLSX data-driven tests"
	@echo "  make test-api          - Run API tests in parallel against live target"
	@echo "  make test-e2e          - Run Playwright POM UI tests"
	@echo "  make test-smoke        - Run P0 smoke tests"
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

test-core:
	$(PYTEST) tests_self -m core

test-ddt:
	$(PYTEST) apps -m ddt --alluredir=allure-results

test-api:
	$(PYTEST) apps -m "api and not flaky" -n auto --alluredir=allure-results

test-e2e:
	$(PYTEST) apps -m "e2e and not flaky" --alluredir=allure-results

test-smoke:
	$(PYTEST) -m "smoke and not flaky" --alluredir=allure-results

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

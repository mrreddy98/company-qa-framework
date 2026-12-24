# Day 1 Setup

For people who **change this framework** or use its Python helpers. If you only want to test your app, start with [Start here](../START_HERE.md): you need Python for `qa.py`, and your app keeps its own tools.

---

## 1. You need

| Tool | Version | For |
| :--- | :--- | :--- |
| Python | 3.11 or newer | `qa.py` and `core/` |
| Git | Any current version | |
| Make | Optional | Short commands |
| Allure, k6, Playwright browsers | Optional | Reports, load and browser tests |

On Windows, use WSL2 and keep the repository inside the Linux file system, not under `/mnt/c`. It is much faster.

---

## 2. Install

```bash
git clone <your-framework-repo-url> company-qa-framework
cd company-qa-framework
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Never commit `.env`. For browser or Locust tests, also run:

```bash
pip install -r requirements-e2e.txt
playwright install chromium
```

---

## 3. Check on every commit

```bash
pip install pre-commit
pre-commit install
```

This formats the code and blocks secrets, private keys and very large files.

---

## 4. Does it work?

None of these needs a running app:

```bash
ruff check . && ruff format --check .
pytest
python scripts/qa.py plan recipes/python/example
python scripts/run_ddt_audit.py
```

The last command writes a sample Excel report to `reports/ddt/`.

---

## 5. Problems

| You see | Do this |
| :--- | :--- |
| `ModuleNotFoundError: No module named 'core'` | Run from the repository root with `.venv` active. In your app's suite, set `PYTHONPATH="$QA_HOME"` |
| `'...' not found in markers configuration option` | Check the spelling, or register the marker in `pytest.ini` |
| Formatting fails in CI | `ruff format . && ruff check --fix .` |
| Browser is missing | `playwright install chromium` |
| `Unknown QA_ENV` | Use `local`, `dev`, `staging` or `prod` |
| `REFUSED` in production | Expected without a `prod` command in `qa.yaml`: [environments](../architecture/ENVIRONMENTS_AND_SECRETS.md#production-is-read-only) |

---

## 6. Next

- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Contributing](../../CONTRIBUTING.md) and [code review standards](CODE_REVIEW_STANDARDS.md)
- [Python suite onboarding](NEW_APP_ONBOARDING.md), to use the helpers in your app

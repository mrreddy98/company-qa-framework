# Changelog

Changes that people who use this framework will notice. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Rulebook: one list of test categories and gates for every app type and language.
- Recipe contract, with version support, free choice of tools through `qa.yaml`, and time-limited waivers.
- Recipes for web, PWA, API, mobile and desktop stacks, and `recipes/custom/` for others.
- `scripts/qa_plan.py` lists what an app must test; `scripts/qa_gate.py` applies the gates to JUnit XML and coverage from any language.
- CI files for GitLab, Azure DevOps, Bitbucket and Jenkins, beside GitHub Actions.
- Guides: Start here, departments, test design techniques, manual or automated, project selection, data/ML/LLM testing, enterprise rollout.
- Checklists: API, security, performance plan, languages and regions, mobile, device matrix, PWA, web and responsive.
- GraphQL collection template for Bruno.
- Security policy, contributing guide and issue template links.

### Fixed

- Several app suites can run together in one pytest run.
- The Trivy action is pinned to a full commit SHA.

## 1.0.0 - 2026-12-24

First version. Not tagged in Git.

### Added

- Shared Python test engine: HTTP client, assertions, data-driven tests, page objects, metrics and flaky-test quarantine.
- App template, and `scripts/new_app.py` to create a new suite.
- QA strategy, defect, flakiness, test data and release documents; manual QA templates.
- Load, security and accessibility setups; GitHub Actions workflows.

# ADR-005: Zero-Trust Secrets & Redacted Logging

- **Status:** Accepted
- **Date:** 2026-12-24
- **Decision Makers:** `@company/security`, `@company/platform-arch`, `@company/sdet-core`

## Context

QA automation frameworks routinely handle sensitive material: staging admin passwords, Bearer JWTs, API keys, and OAuth tokens. Common failure modes in test repos include:
- Real `.env` files committed accidentally.
- Hardcoded fallback passwords in fixtures (`os.getenv("PASS", "Admin123!")`).
- HTTP client logging hooks dumping raw `Authorization` headers or login JSON payloads into public/shared CI logs.
- Playwright network/trace logs retaining session tokens long-term.

Because CI logs and artifacts are often visible to wide engineering teams and retained for weeks, a single unredacted log line turns a test runner into a credential exfiltration channel.

## Decision

We enforce a **defense-in-depth Zero-Trust posture** across code, configuration, logs, and CI:

1. **No Secrets in Git:** Only `.env.example` with obvious placeholders (`change-me-in-local-env`) is tracked. Real `.env` is gitignored.
2. **Typed Environment Injection:** All runtime secrets enter exclusively through `pydantic-settings` (`core/config.py`) fed by local `.env`, GitHub Environment Secrets, or short-lived OIDC → Vault leases.
3. **Fail-Safe Logging Redaction:** `core/logger.py` applies `SecretRedactingFormatter` universally to mask `Bearer <token>` values and sensitive JSON keys (`password`, `token`, `secret`, `api_key`, `authorization`).
4. **Metadata-Only HTTP Hooks:** `core/http/event_hooks.py` logs only HTTP method, URL, status code, reason phrase, and latency — never request/response bodies or headers.
5. **Strict TLS Outside Local:** `ignore_https_errors` is allowed solely when `QA_ENV=local`. All higher environments require valid TLS certificates.
6. **Automated Enforcement:** Pre-commit hooks, Semgrep (`.semgrep.yml`), Gitleaks (`.gitleaks.toml`), and Trivy secret scanning block hardcoded credentials and `verify=False` before merge.

## Consequences

### Positive
- Eliminates accidental credential leakage into Git history, Allure reports, and CI console logs.
- Satisfies baseline enterprise compliance controls (SOC 2, ISO 27001, least-privilege auditing).
- PRs execute safely without requiring live secrets to be exposed to forked or unprivileged workflows.

### Negative / Trade-offs
- Debugging malformed auth payloads occasionally requires inspecting safe error codes or reproducing locally with a debugger rather than reading raw bodies in CI logs.
- Teams must maintain short-lived secret store wiring (Vault/GitHub Environment Secrets) when onboarding live staging suites.

## Alternatives Considered

| Alternative | Why Rejected |
| :--- | :--- |
| **Encrypt `.env.staging` in Git using GPG/SOPS only** | Still couples secret rotation to Git commits and exposes encrypted blobs to offline attack if keys leak. (Acceptable only as an interim bridge where Vault/OIDC is unavailable.) |
| **Log full HTTP request/response bodies and rely on regex scrubbing alone** | Regex-only scrubbing misses novel token formats, nested encodings, or PII fields. Metadata-only logging is far safer by construction. |
| **Single shared admin token across all tests/environments** | Violates RBAC isolation and increases blast radius if compromised. |

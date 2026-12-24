# Non-Functional Security Gates

Defense-in-depth open-source security verification aligned with our CI/CD quality gates.

> **Authorization Rule:** Active scanners (`OWASP ZAP`, `Nuclei`) MUST ONLY run against authorized `staging` / `dev` environments — **never** target production without written security authorization.

---

## 1. Security Control Matrix

| Layer | Tool | Config / Policy | Example Command | CI Gate Threshold |
| :--- | :--- | :--- | :--- | :--- |
| **SAST** | Semgrep | [`.semgrep.yml`](./.semgrep.yml) | `semgrep scan --config non_functional/security/.semgrep.yml --error .` | **0** Error / High findings |
| **SCA (Dependencies)** | Trivy (`fs`) | [`trivy.yaml`](./trivy.yaml) | `trivy fs --config non_functional/security/trivy.yaml .` | **0** Critical / High CVEs (blocking on release/weekly gate) |
| **Secret Scanning** | Trivy (`secret`) / Gitleaks | [`.gitleaks.toml`](./.gitleaks.toml) | `gitleaks detect --config=non_functional/security/.gitleaks.toml --source=. --redact` | **0** leaked secrets (**Blocking on PR**) |
| **SBOM (Supply Chain)** | Trivy (CycloneDX) | [`trivy.yaml`](./trivy.yaml) | `trivy fs --format cyclonedx --output reports/security/sbom.cdx.json --skip-dirs .venv .` | Generated weekly + on every release gate |
| **DAST (Web / API)** | OWASP ZAP | Baseline / API OpenAPI scan | `zap-baseline.py -t https://staging.example.com -r reports/security/zap.html` | **0** High alerts |
| **Template Scanner** | Nuclei | Curated API/CVE tags | `nuclei -u https://staging.example.com -tags api,misconfig,exposure` | **0** Critical / High findings |
| **Container Scan** | Trivy (`image`) | Same severity bar | `trivy image --severity HIGH,CRITICAL <image>:<tag>` | **0** Critical / High unwaived CVEs |

---

## 2. Custom Semgrep Rules Covered (`.semgrep.yml`)

| Rule ID | Severity | What It Catches |
| :--- | :--- | :--- |
| `qa-no-hardcoded-secrets` | `ERROR` | Hardcoded passwords, API keys, bearer/access/auth tokens, private keys |
| `qa-no-time-sleep-in-tests` | `WARNING` | Blind `time.sleep()` inside test suites or Page Objects (excludes `core/http/retry.py`) |
| `qa-no-ssl-verify-disabled` | `ERROR` | `verify=False` TLS bypass in `httpx` or `requests` calls |
| `qa-no-raw-sql-fstring` | `ERROR` | f-string interpolation directly inside `.execute()` / `.executemany()` |
| `qa-no-eval-or-exec` | `ERROR` | Unsafe dynamic code execution via `eval()` or `exec()` |

---

## 3. Waiver & Exception Process

1. Prefer **fixing the root cause** (upgrade dependency, parameterize query, rotate secret) over suppressing a rule.
2. Temporary waivers require a tracked security issue ID, business justification, owner, and expiry date (**max 30 days** for High; **0-day SLA** for active Critical secrets).
3. All waivers MUST be approved by `@company/security` via PR review (enforced by [`.github/CODEOWNERS`](../../.github/CODEOWNERS)).

---

## 4. Related Documentation

- [`ENVIRONMENTS_AND_SECRETS.md`](../../docs/architecture/ENVIRONMENTS_AND_SECRETS.md) — RBAC isolation, Vault/OIDC, rotation cadence, leak response playbook
- [`OWNERSHIP_AND_LICENSING.md`](../../docs/architecture/OWNERSHIP_AND_LICENSING.md) — License policy, SBOM retention, pinning
- [`ADR-005`](../../docs/adr/ADR-005-zero-trust-secrets-and-logging.md) — Zero-trust secrets & redacted logging decision

# Non-Functional Security Gates

Standard open-source checks aligned with our CI/CD quality gates (never target production without written authorization):

| Layer | Tool | Example Command | Gate Threshold |
| :--- | :--- | :--- | :--- |
| **SAST** | Semgrep | `semgrep --config auto .` | 0 Critical / High findings |
| **SCA / Secrets / Container** | Trivy | `trivy fs --severity CRITICAL,HIGH .` | 0 Critical / High CVEs |
| **Template Scanner** | Nuclei | `nuclei -u https://staging.example.com -tags api` | 0 High / Critical |
| **DAST (Web / API)** | OWASP ZAP | `zap-baseline.py -t https://staging.example.com` | 0 High alerts |
| **Accessibility** | axe-core / Lighthouse | Embed `@axe-core/playwright` or run Lighthouse CLI | 0 WCAG Critical violations |

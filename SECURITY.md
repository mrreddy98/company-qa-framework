# Security policy

## Report a problem privately

Do **not** open a public issue, pull request or discussion for a vulnerability or a leaked secret.

On GitHub, use private vulnerability reporting:

1. Open the main page of this repository.
2. Open the **Security and quality** tab (called **Security** in some versions).
3. Click **Report a vulnerability** and fill in the form.

Only the maintainers can see the report. Details: [GitHub's guide for reporters](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately).

**No such button?** The feature is off. Open an issue that says only "Please enable private vulnerability reporting", with no details, and wait for the reply. If your team uses a copy on another Git host, use that host's private or confidential issue.

## What to include

- The file, script, recipe or workflow, and the version (tag or commit)
- Steps to repeat it, as short as possible
- What an attacker could do with it
- A fix, if you have one

Replace real tokens, addresses and personal data with fake values. **Found a live secret?** Say where it is, not what it is. Its owner must revoke it first; deleting the file is not enough. See [what to do after a leak](docs/qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md#6-policy-violation-handling).

## What happens next

A maintainer confirms the report, rates it with the [defect standard](docs/qa_strategy/DEFECT_LIFECYCLE_AND_SLA.md), fixes it in private, then publishes an advisory and a [changelog](CHANGELOG.md) entry. Tell us if you want to be credited.

## Which versions get fixes

The latest release and the `main` branch. Apps that pin an older version should [upgrade](docs/reference/ENTERPRISE_ROLLOUT.md#6-versions-of-this-framework).

## In scope

| Report here | Report elsewhere |
| :--- | :--- |
| Scripts, shared code, recipes, CI files and templates in this repository | A problem in an **app** that uses the framework: tell that app's team |
| A recipe that teaches an unsafe setup | A problem in a third-party tool: tell its maintainers, and us if we should change the pinned version |

Test only on your own copy. You have no permission here to test any company's live systems.

## For maintainers

Turn the feature on once: **Settings → Advanced Security → Private vulnerability reporting → Enable**. See [GitHub's setup guide](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository). It is available for public repositories.

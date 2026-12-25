# Run the quality gate on any Git host

GitHub Actions: copy `recipes/<your stack>/ci.yml`. For another host, copy one file from here:

| Host | Copy | To |
| :--- | :--- | :--- |
| GitLab | `gitlab-ci.yml` | `.gitlab-ci.yml` |
| Azure DevOps | `azure-pipelines.yml` | `azure-pipelines.yml` |
| Bitbucket Cloud | `bitbucket-pipelines.yml` | `bitbucket-pipelines.yml` |
| Jenkins | `Jenkinsfile` | `Jenkinsfile` |

All four do the same:

```text
pull request:  test -> gate
main branch:   test -> gate -> dev + check -> stage + check -> approval -> production + check
every night:   all tests -> gate
```

## Set up

1. Copy the file and change every line marked `CHANGE`. `QA_REF` must be a full commit SHA of this framework. To update the rules, change it in a pull request.
2. Take `JUNIT` and `COVERAGE` from `reports` in your recipe's `recipe.yaml`.
3. Set the address of each environment. Keep passwords in the secret store of your host, never in the file.
4. Make the test job a **required check** on the main branch. Without this, the gate can be ignored.
5. Limit who may start the production step:
   - GitLab: protected environment `production`
   - Azure DevOps: only people with *Queue builds* permission can approve; for a named list, add an approval to an environment
   - Bitbucket: deployment permissions of the `Production` environment
   - Jenkins: `submitter` in the file
6. For production, add your read-only command to `qa.yaml`, as in [this example](../recipes/api-any/example/qa.yaml). Without it, the production check stops with `REFUSED`.

`./install.sh` and `./deploy.sh` stand for your own commands. If the check after a production deploy fails, roll back; no pipeline here does that for you.

## The two commands behind it

Any other CI system can run these as well:

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
python "$QA_HOME/scripts/qa.py" gate --app . --stage pr \
  --junit 'reports/junit/*.xml' --coverage lcov:reports/coverage/lcov.info --markdown reports/gate.md
```

Run the gate even when a test fails, so that you see all problems at once. If the list of unstable tests is not in `quarantine.json`, add `--quarantine FILE`.

**None of these four files has run on its host yet.** The three YAML files were checked against public schemas for each host, and the Jenkinsfile only for Groovy syntax. Try the file on a branch first.

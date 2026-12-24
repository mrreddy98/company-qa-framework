# Test any API from the outside

For a backend in any language. The tests only send HTTP requests, so they work the same for Java, Go, PHP or Python, and in every environment. **Developers own these tests**; an SDET helps.

## Set up

You need Python 3.11 or newer and a copy of this framework.

```bash
export QA_HOME=/path/to/company-qa-framework
pip install -r "$QA_HOME/requirements.txt"
```

Copy `example/qa/` and `example/qa.yaml` to your app. Then change `openapi.json`, `qa/orders_client.py` and the tests. If your language has its own recipe, remove the `recipes` line from `qa.yaml`, so that both are used.

| File in `qa/` | What it checks | When |
| :--- | :--- | :--- |
| `test_orders_api.py` | Results, limits, bad input, and the promise in `openapi.json` | Every pull request |
| `test_smoke.py` | "Is it alive?", only reading | After every deploy, also in production |
| `test_resilience.py` | A frozen dependency and a restart | Nightly |

## Try the example

```bash
cd recipes/api-any/example
python service.py up          # a small stand-in for your API
export APP_API__URL=http://127.0.0.1:8099
export QA_PAUSE_DEPENDENCY="python service.py pause-store"
export QA_RESUME_DEPENDENCY="python service.py resume-store"
export QA_RESTART_APP="python service.py restart"
python "$QA_HOME/scripts/qa.py" run . --env local --only api contract resilience
python service.py down
```

## Write the first test

```python
@pytest.mark.p0
def test_ten_percent_off_at_the_limit(api: OrdersClient) -> None:
    response = api.total({"unit_price_cents": 10_000, "quantity": 1})
    assert response.status_code == 200
    assert response.json() == {"total_cents": 9_000}
    assert_matches_contract(response)
```

For each endpoint, also test: no login, someone else's data, missing and extra fields, both sides of each limit, and an unknown ID.

## Local, dev, stage, production

The tests stay the same. Only `QA_ENV` and `APP_API__URL` change:

```bash
APP_API__URL=https://stage.example.com python "$QA_HOME/scripts/qa.py" run . --env stage --only api
```

In production only tests marked `prod_safe` run, and the client refuses POST, PUT, PATCH and DELETE. A GET that changes data is not blocked, so also use a test account that can only read.

## Load and security

- **Load:** install [k6](https://grafana.com/docs/k6/), then see [non_functional/load](../../non_functional/load/README.md). Set `HEALTH_PATH` and `LIST_PATH` to your paths. Never aim it at production.
- **Security:** Trivy finds vulnerable packages, leaked secrets and unsafe settings. It does not read your code's logic: add Semgrep and ZAP from [non_functional/security](../../non_functional/security/README.md).

GraphQL works as well: send the query with `post()` and check `errors` in the reply. gRPC needs a client in your own language.

**Tested here:** Python 3.13 on Linux, against `service.py`: all tests, the production lock and a k6 smoke run. Trivy's scan for secrets and settings ran; its scan for vulnerable packages and the longer load test did not.

# Python suite template

Blank suite for API, browser and data-driven tests. **Do not add your app to this folder or this repository.** Create the suite in your app's own repository:

```bash
python scripts/new_app.py --name orders --dest /path/to/your-app/qa
```

Then replace the examples, in this order:

1. `routes.py`: every API path, so no test holds an address.
2. `schemas.py`: requests and responses, with `Decimal` for money.
3. `client.py`: one method per endpoint.
4. `assertions.py`: checks that you repeat.
5. `pages/`: page objects that find elements by role, label or test ID.
6. `data/`: CSV rows for data-driven tests.
7. `tests/`: one folder per kind of test. Put `[P0]` on the most important one.

Set `<APP>_API__URL` and `<APP>_WEB__URL` as environment variables. Tests that need a missing address are skipped.

Step by step: [Python suite onboarding](https://github.com/mrreddy98/company-qa-framework/blob/main/docs/onboarding/NEW_APP_ONBOARDING.md).

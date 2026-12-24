# Security testing

**Mission:** make sure nobody can see, change or break what they should not.

**Owns:** `security`. Scans run on every pull request; the manual part runs before release.

## What to check

| App | Focus |
| :--- | :--- |
| Web | Access control, injection, unsafe HTML, cookies and headers, dependencies |
| PWA | As web, plus: no private data left in the cache after logout |
| Mobile | Tokens in Keychain or Keystore, no secrets in the package, deep links that check their input |
| API | Can user A read user B's record? Can a normal user call an admin route? Are there limits? |

Steps and expected results: [security checklist](../../manual_qa/security_checklist.md). Tools and commands: [security gates](../../non_functional/security/README.md).

## The first test to write

Most teams start with login. Start with this instead. It is short, and scanners rarely find it.

```python
def test_p0_user_cannot_read_another_users_order(client_a, client_b):
    order_id = client_a.create_order()
    assert client_b.get(f"/orders/{order_id}").status_code in (403, 404)
```

## What a senior sees that juniors miss

- **Hiding a button is not access control.** Call the endpoint directly.
- **Write access, not only read.** Try to change a field such as `role` or `price` that the form never sends.
- **The list endpoint.** `/orders/7` is protected, but `/orders?user=7` is not.
- **Fail closed.** When the permission service is down, the answer must be "no".
- **A clean scan means "no known patterns".** It does not mean secure.

## In and out

| Inputs | Outputs |
| :--- | :--- |
| Role and permission list, two users per role, two tenants, API schema | Scan reports, completed checklist, findings with severity and safe proof |

## Exit criteria

- [ ] No open critical or high finding without a dated, approved waiver.
- [ ] Every endpoint that takes an ID has an "other user" test.
- [ ] No secret in the code, the build or the logs.

## Handoffs

- From [automation](automation.md): the endpoint list and API client.
- To developers: finding, how to repeat it, and the fix pattern. Never in a public ticket; see [SECURITY.md](../../SECURITY.md).
- To [release](release.md): open findings and waivers.

> Only test systems you are authorised to test. Never run active scans on production without written approval.

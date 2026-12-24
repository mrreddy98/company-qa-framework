# GraphQL collection template

Bruno requests for a GraphQL API. For REST, use [`_template`](../_template/).

1. Copy it: `cp -r api_collections/_template_graphql api_collections/<your_app>`
2. Set `baseUrl` and `graphqlPath` in `environments/local.bru`. Enter `password` in Bruno's secret variables, never in the file.
3. Replace the order example with your own types. Keep the five kinds of check: health, login, success, not found, no login.
4. Open the folder in Bruno, or run it with the Bruno CLI: `bru run --env local`

**GraphQL is different:** many servers answer HTTP 200 even when the query failed. Always check `errors`, not only the status.

`04` checks a missing order and `05` checks a missing login. Add a third one with a **real order of another user**; that is the most important access test. See the [security checklist](../../manual_qa/security_checklist.md#1-access-control-start-here).

More to check by hand: [API checklist](../../manual_qa/api_checklist.md).

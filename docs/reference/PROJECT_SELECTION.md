# Which app type and recipe do I need?

Answer the questions for the thing you **ship**, not for the whole company. A product with a React front end, an API and an Android app is three plans, one per folder.

```mermaid
flowchart TD
    S[What do you ship?] --> U{Does a person see a screen?}
    U -- yes --> B{Where does it run?}
    U -- no --> N{What is it?}
    B -- in a browser --> P{Has a service worker,<br/>or must it install or work offline?}
    P -- no --> WEB[web]
    P -- yes --> PWA[pwa]
    B -- on a phone or tablet,<br/>from a store --> MOB[mobile]
    B -- installed on a computer --> DES[desktop]
    N -- a service others call --> API[api]
    N -- a package others import --> LIB[library]
    N -- a pipeline or a model --> DAT[data]
```

## From type to recipe

Use the general recipe for your type, plus the one for your language or framework.

| Type | General recipe | Add for your stack |
| :--- | :--- | :--- |
| `web` | [web-any](../../recipes/web-any/README.md) | [react-ts](../../recipes/react-ts/README.md) |
| `pwa` | [pwa](../../recipes/pwa/README.md) | [react-ts](../../recipes/react-ts/README.md) |
| `api` | [api-any](../../recipes/api-any/README.md) | [python](../../recipes/python/README.md), [node-api](../../recipes/node-api/README.md), [java](../../recipes/java/README.md), [kotlin](../../recipes/kotlin/README.md), [dotnet](../../recipes/dotnet/README.md), [go](../../recipes/go/README.md), [rust](../../recipes/rust/README.md), [php](../../recipes/php/README.md), [ruby](../../recipes/ruby/README.md), [cpp](../../recipes/cpp/README.md) |
| `mobile` | [mobile-any](../../recipes/mobile-any/README.md) | [android](../../recipes/android/README.md), [ios](../../recipes/ios/README.md), [flutter](../../recipes/flutter/README.md), [react-native](../../recipes/react-native/README.md) |
| `desktop` | [desktop-any](../../recipes/desktop-any/README.md) | the recipe for your language |
| `library` | none | the recipe for your language |
| `data` | [data, ML and LLM guide](DATA_ML_LLM_TESTING.md) | usually [python](../../recipes/python/README.md) |

Stack not listed? Copy [`recipes/custom/`](../../recipes/custom/); see [Contributing](../../CONTRIBUTING.md#add-a-recipe).

## Common mixed cases

| Situation | What to do |
| :--- | :--- |
| Full-stack framework with pages and API routes in one app | List both types in `qa.yaml`: `app_type: [web, api]` |
| Django or Rails with server-rendered pages | `[web, api]` if it has a public API, else `web` |
| Hybrid app: web pages in a native shell | `mobile`. Also run the [web and responsive checklist](../../manual_qa/web_responsive_checklist.md) on the pages inside |
| Desktop app built with web technology | `desktop`, with component tests from the web recipe |
| API that calls an LLM | `[api, data]` |
| Scheduled job or queue worker | `api`: it has inputs, outputs and failures, only no screen |
| Admin tool with five internal users | Same type, lower risk tier: see [rollout](ENTERPRISE_ROLLOUT.md#1-sort-apps-by-risk) |
| Monorepo | Run `qa.py plan` on the root. It finds the apps inside and plans each one |

## Then

Run `python scripts/qa.py plan /path/to/app --type <type>` and continue at step 3 of [Start here](../START_HERE.md#3-copy-the-recipe).

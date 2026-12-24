# Testing departments

A department is a **responsibility**, not a team you must hire. Each one owns categories in the [rulebook](../../rulebook/rulebook.yaml). Owning means: someone can say "this is good enough to release" and show why.

| Department | The question it answers |
| :--- | :--- |
| [Functional](functional.md) | Does it do what users need, including when they do odd things? |
| [Automation](automation.md) | Will we know within minutes when a change breaks something? |
| [Performance](performance.md) | Is it fast enough at peak, and does it recover? |
| [Security](security.md) | Can someone see or do what they should not? |
| [Accessibility](accessibility.md) | Can everyone use it, with any input method? |
| [Mobile](mobile.md) | Does it work on real devices, browsers and networks? |
| [Data](data.md) | Is the data correct, and is test data safe? |
| [Release](release.md) | Do we have the evidence to ship? |

## Every category, its owner and its checklist

Whether a category is required depends on your app type. `qa_plan.py` tells you.

| Category | Department | Method | Manual checklist |
| :--- | :--- | :--- | :--- |
| `static` | [automation](automation.md) | auto | |
| `unit` | [automation](automation.md) | auto | |
| `component` | [automation](automation.md) | auto | |
| `integration` | [automation](automation.md) | auto | |
| `api` | [automation](automation.md) | auto | extra: [API](../../manual_qa/api_checklist.md) |
| `contract` | [automation](automation.md) | auto | |
| `e2e` | [automation](automation.md) | auto | |
| `visual` | [automation](automation.md) | auto | |
| `accessibility` | [accessibility](accessibility.md) | both | [WCAG 2.2 AA](../../manual_qa/accessibility_manual_checklist.md) |
| `security` | [security](security.md) | both | [Security](../../manual_qa/security_checklist.md) |
| `performance` | [performance](performance.md) | auto | plan: [Performance](../../manual_qa/performance_test_plan.md) |
| `compatibility` | [mobile](mobile.md) | both | [Device matrix](../../manual_qa/compatibility_matrix.md), [Web and responsive](../../manual_qa/web_responsive_checklist.md) |
| `offline` | [mobile](mobile.md) | both | [PWA](../../manual_qa/pwa_offline_checklist.md), [Mobile](../../manual_qa/mobile_device_checklist.md) |
| `device` | [mobile](mobile.md) | manual | [Mobile](../../manual_qa/mobile_device_checklist.md) |
| `data_quality` | [data](data.md) | auto | |
| `resilience` | [performance](performance.md) | auto | |
| `exploratory` | [functional](functional.md) | manual | [Charter](../../manual_qa/exploratory_charter.md), [Languages and regions](../../manual_qa/i18n_l10n_checklist.md) |
| `uat` | [release](release.md) | manual | [UAT sign-off](../../manual_qa/uat_signoff_template.md) |

## One person, several hats

| Team size | How to split |
| :--- | :--- |
| 1–3 developers | Each developer owns automation for their own code. One person holds security and performance. A **different person from the author** does exploratory. The product owner does UAT. |
| 4–10 | Name one owner per department; two or three each is normal. Rotate exploratory every release. |
| Several teams | Each team keeps functional and automation. Share specialists for security, performance and devices. |

Three rules when you wear several hats:

1. **Wear one at a time.** Book 45 minutes as "security" and use only that checklist. Mixed sessions find less.
2. **Do not sign off your own work.** Swap with a colleague, even for 20 minutes.
3. **Write the owner's name down** in the [test plan](../../manual_qa/master_test_plan_template.md). "Everyone" means nobody.

The formal split by job role is the [RACI table](../qa_strategy/MASTER_TEST_STRATEGY.md#5-roles--raci-matrix).

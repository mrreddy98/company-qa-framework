# Test design techniques

You cannot test every input. These nine techniques help you pick the few that find the most bugs.

All examples use one small checkout, which you can run: [`examples/sample_checkout.py`](../../examples/sample_checkout.py). Its rules:

- The amount must be more than 0. The age must be 18 to 120.
- `SAVE10` takes 10% off any order.
- `FLAT50` takes 50.00 off orders of 500.00 or more. Below that it is an error.
- Any other code is an error. No code is fine.

## Which one do I need?

| Your feature has | Use |
| :--- | :--- |
| Many inputs that behave the same | [1. Equivalence partitioning](#1-equivalence-partitioning-ep) |
| A minimum, maximum, length or date limit | [2. Boundary values](#2-boundary-value-analysis-bva) |
| Rules that combine ("if A and B, then…") | [3. Decision table](#3-decision-table) |
| Statuses that change over time | [4. State transition](#4-state-transition) |
| Many independent settings | [5. Pairwise](#5-pairwise) |
| A user goal with several steps | [6. Use case](#6-use-case) |
| A history of bugs, or a tricky area | [7. Error guessing](#7-error-guessing) |
| So many inputs that you do not know where to start | [8. Classification tree](#8-classification-tree) |
| A rule that must hold for every input | [9. Property-based](#9-property-based) |

Start with 1 and 2. They cover most forms and functions. Every example below starts from this helper:

```python
from decimal import Decimal

import pytest

from examples.sample_checkout import process_checkout


def checkout(amount, promo="", age="30"):
    return process_checkout("asha", "asha@example.com", age, amount, promo)
```

## 1. Equivalence partitioning (EP)

**Idea:** group inputs that should behave the same, then test one from each group. If 200.00 works, 201.00 almost certainly does too.

| Group for `amount` | One value | Expected |
| :--- | :--- | :--- |
| Valid number above 0 | `200.00` | success |
| Zero or negative | `-5` | error |
| Not a number | `abc` | error |
| Missing | `None` | error |

Four tests instead of thousands. **Common mistake:** testing only the valid group.

## 2. Boundary value analysis (BVA)

**Idea:** bugs sit at the edges, because people mix up `>` and `>=`. Test just below, on, and just above each limit.

```python
@pytest.mark.parametrize(
    "amount, status",
    [("499.99", "ERROR"), ("500.00", "SUCCESS"), ("500.01", "SUCCESS")],
)
def test_flat50_minimum(amount, status):
    assert checkout(amount, "FLAT50").status == status
```

Do both ends of a range: ages 17, 18, 19 and 119, 120, 121. "Just below" is one smallest step: one cent for money, one day for dates, one character for text.

**Common mistake:** testing 400 and 600. Both pass even when the code says `> 500`.

## 3. Decision table

**Idea:** list every combination of conditions and write the expected result. Gaps in the spec become visible.

| Rule | Code | Amount ≥ 500 | Expected for 120.00 or 600.00 |
| :---: | :--- | :---: | :--- |
| 1 | none | no | 120.00 |
| 2 | none | yes | 600.00 |
| 3 | `SAVE10` | no | 108.00 |
| 4 | `SAVE10` | yes | 540.00 |
| 5 | `FLAT50` | no | error: minimum not reached |
| 6 | `FLAT50` | yes | 550.00 |
| 7 | unknown | no | error: invalid code |
| 8 | unknown | yes | error: invalid code |

Each row is one test case. **Common mistake:** leaving out rows that "cannot happen". Ask what should happen; users will get there.

## 4. State transition

**Idea:** draw the statuses, then test the allowed moves **and** the forbidden ones. The forbidden ones find the bugs.

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Paid: pay
    New --> Cancelled: cancel
    Paid --> Shipped: ship
    Paid --> Cancelled: cancel and refund
    Shipped --> Delivered: deliver
```

| From | pay | ship | deliver | cancel |
| :--- | :---: | :---: | :---: | :---: |
| New | Paid | ✗ | ✗ | Cancelled |
| Paid | ✗ | Shipped | ✗ | Cancelled |
| Shipped | ✗ | ✗ | Delivered | ✗ |
| Delivered | ✗ | ✗ | ✗ | ✗ |
| Cancelled | ✗ | ✗ | ✗ | ✗ |

Five allowed moves and fifteen forbidden ones. For each ✗, check three things: the call is refused, the status is unchanged, and nothing else happened (no email, no refund). Paying twice is the most valuable test in this table.

## 5. Pairwise

**Idea:** many bugs need only two settings to meet. So cover every *pair*, not every full combination.

Three payment types × three clients × three promo cases = 27 combinations. Nine rows cover every pair:

| # | Payment | Client | Promo |
| :---: | :--- | :--- | :--- |
| 1 | card | web | none |
| 2 | card | android | SAVE10 |
| 3 | card | ios | FLAT50 |
| 4 | wallet | web | SAVE10 |
| 5 | wallet | android | FLAT50 |
| 6 | wallet | ios | none |
| 7 | bank | web | FLAT50 |
| 8 | bank | android | none |
| 9 | bank | ios | SAVE10 |

Do not build this by hand for bigger sets. Use a tool such as [PICT](https://github.com/microsoft/pict) or [allpairspy](https://pypi.org/project/allpairspy/). **Common mistake:** using pairwise for business rules. Rules that depend on each other need a decision table.

## 6. Use case

**Idea:** test a whole goal, with its detours.

**Goal:** a shopper buys with a promo code.

| Path | Steps | Expected |
| :--- | :--- | :--- |
| Main | Add items for 600.00, enter `FLAT50`, pay | Order created; 550.00 charged; one email |
| Alternative | Enter `FLAT50` at 450.00, see the error, add an item for 100.00, enter it again | Accepted; 500.00 charged |
| Alternative | Remove an item after the code was accepted, total now 450.00 | Discount removed; the shopper is told why |
| Failure | Payment is declined | No order; cart and code are kept |
| Failure | Connection drops after "Pay" | One charge at most; the shopper can see the result |

Automate the main path as `e2e`. Cover most detours at `api` level.

## 7. Error guessing

**Idea:** use experience. Ask "how would I break this?" Keep a team list and add to it after every production bug.

| Guess | Try it on the checkout |
| :--- | :--- |
| Extra spaces and case | `" flat50 "`: accepted here, by design |
| Smaller than the smallest unit | `0.001`: accepted, and the total becomes `0.00` |
| Number formats | `1e3` is accepted as 1000.00, but `1,000.00` is an error |
| Special numbers | `NaN`, `Infinity` |
| Double action | Click "Pay" twice, fast |
| Time | Code expires at midnight. Whose midnight? |
| Text | `José`, `李雷`, an emoji, 10,000 characters |

The second row is a real finding: the sample accepts an order that costs nothing. That is what this technique is for. Raise it as a question: should amounts with more than two decimals be refused?

## 8. Classification tree

**Idea:** split the input into independent aspects, then split each aspect into classes. Combine the leaves into tests.

```mermaid
flowchart TD
    O[Checkout input] --> A[Amount]
    O --> P[Promo code]
    O --> G[Age]
    A --> A1[below 500]
    A --> A2[500 or more]
    A --> A3[invalid]
    P --> P1[none]
    P --> P2[SAVE10]
    P --> P3[FLAT50]
    P --> P4[unknown]
    G --> G1[18 to 120]
    G --> G2[outside]
```

| Test | Amount | Promo | Age |
| :---: | :--- | :--- | :--- |
| 1 | below 500 | none | valid |
| 2 | 500 or more | FLAT50 | valid |
| 3 | below 500 | SAVE10 | valid |
| 4 | 500 or more | unknown | valid |
| 5 | invalid | none | valid |
| 6 | below 500 | none | outside |

Six tests touch every leaf. Use one invalid value per test: with two, you do not know which one caused the error. The tree is the overview; use techniques 2, 3 and 5 to add detail where the risk is.

## 9. Property-based

**Idea:** state a rule that is always true. A tool generates hundreds of inputs and tries to break it. When it does, it shows you the smallest failing input.

```python
from hypothesis import given, strategies as st

amounts = st.decimals(min_value="0.01", max_value="99999.99", places=2)


@given(amount=amounts, promo=st.sampled_from(["", "SAVE10"]))
def test_total_is_positive_and_never_above_the_amount(amount, promo):
    result = checkout(amount, promo)
    assert Decimal("0") < result.total <= amount
```

Change `places=2` to `places=3` and the rule breaks, for the reason found in technique 7.

Good rules to look for:

- **Limits:** a discount never makes the total negative.
- **Round trip:** save then load gives the same order.
- **Same result twice:** applying a status update again changes nothing.
- **Order does not matter:** the total is the same whichever item was added first.

Tools: [Hypothesis](https://hypothesis.readthedocs.io/) for Python, [fast-check](https://fast-check.dev/) for JavaScript and TypeScript. **Common mistake:** copying the production formula into the test. State a rule, not the calculation.

## Next

Put the cases in a [test case](../../manual_qa/test_case_template.md) or a data-driven test, then decide [what to automate](MANUAL_VS_AUTOMATION.md).

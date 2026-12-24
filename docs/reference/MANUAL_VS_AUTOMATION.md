# Manual or automated?

Automation repeats a check cheaply. People notice what nobody thought to check. You need both.

## Decide in one minute

```mermaid
flowchart TD
    A[A check you want] --> B{Does a person need to judge it?<br/>looks, feel, clarity}
    B -- yes --> M[Manual checklist or charter]
    B -- no --> C{Is it a P0 or P1 risk?}
    C -- yes --> AU[Automate at the lowest level that can catch it]
    C -- no --> D{Will it run often and stay stable?}
    D -- yes --> R{Is the ROI above zero in 6 months?}
    D -- no --> M
    R -- yes --> AU
    R -- no --> M
```

| Automate | Keep manual |
| :--- | :--- |
| Calculations, rules, permissions | First look at a new feature |
| Anything that broke before | Is this screen clear? |
| The same steps on many browsers or data rows | Screen reader experience |
| Login, checkout and other P0 paths | Calls, battery and camera on a real phone |
| | Screens that are redesigned every week |

P0 and P1 checks are automated even with a poor ROI. The formula ignores the cost of an outage.

## The ROI formula

This is the formula behind the "Automation ROI" number in [release KPIs](../qa_strategy/RELEASE_READINESS_AND_KPIS.md#3-executive-qa--sdet-kpis).

```text
saved = minutes per manual run × runs per month × months ÷ 60
cost  = hours to build + (hours to maintain per month × months)
ROI   = (saved − cost) ÷ cost

break-even in months = hours to build ÷ (hours saved per month − hours to maintain per month)
```

## Worked numbers, over 6 months

These are examples, not benchmarks. Put in your own numbers.

| | A. Checkout in the browser | B. The same rule at API level | C. Yearly report screen |
| :--- | ---: | ---: | ---: |
| Manual run | 20 min | 20 min | 10 min |
| Runs per month | 10 | 10 | 1 every 3 months |
| Build | 6 h | 2 h | 5 h |
| Maintain per month | 0.5 h | 0.25 h | 0.25 h |
| **Saved** | 20 h | 20 h | 0.33 h |
| **Cost** | 9 h | 3.5 h | 6.5 h |
| **ROI** | **1.22** | **4.71** | **−0.95** |
| **Break-even** | 2.1 months | 0.65 months | never |

What this shows:

- **A** pays back, but stays under the company target of 1.5.
- **B** checks the same rule at a lower level and pays back almost four times as well. Move the check down first; ask for more automation time second.
- **C** should stay on a checklist.

## What people forget to count

- **Time to investigate failures.** A flaky test costs more than its maintenance line. Add it.
- **Runs that never happened.** Nobody would test by hand on every commit. Count only the runs you would really do.
- **Speed of the answer.** Hearing it after five minutes, not five days, has value that the formula leaves out.

## Moving a check from manual to automated

1. It was run by hand at least twice, and the expected result is clear.
2. The feature has been stable for two releases, or it is P0 or P1.
3. Someone is named to maintain it.
4. After automating it, remove it from the manual checklist. Doing both wastes the gain.

> As of 2.1.0, `se-feasibility (v1)` is merged into `se-feasibility`. This file is the full text of the original skill, translated into English for this edition; the relative links were corrected after the move.

# Feasibility — Feasibility Assessment

**Verify first, then judge.** Do not modify requirements, architecture, or code.

"Success" is defined as **achieving the target result within a confirmed environment, cost, and time.** If any one of these three qualifiers is missing, the assessment is meaningless.

## Process

1. **Confirm the goal and the definition of success.** If nobody can say what "achieved" looks like, go back to `se-clarify` first. Do not force an assessment.
2. **Verify**: technical capability, existing implementations, external dependencies, permissions, data, hardware, and **current prices**.
3. **Assess item by item**: technology, architectural fit, external dependencies, verification method, cost, time, and main risks.
4. **Choose a probability range based on evidence.** Do not give a falsely precise percentage.
5. **Produce the report**, then ask the user whether to keep the plan / reduce the scope / verify more / stop.

**Do not** automatically continue into planning or implementation.

Prices and external capabilities can change, so check the official source and **note the date checked**. If it cannot be found, write "unknown". Do not estimate a number and then let it become a fact.

## Grades

The lower bound of each range is inclusive and the upper bound is exclusive; 100% belongs to the last grade.

| Probability of success | Icon | Verdict | Recommendation |
|---|---|---|---|
| 0%–12.5% | 🔴 | Almost impossible | Stop, or switch to a feasible alternative |
| 12.5%–37.5% | 🟠 | Fairly difficult | Reduce the scope, or verify the key assumptions first |
| 37.5%–62.5% | 🟡 | Medium difficulty | List the items to verify first |
| 62.5%–87.5% | 🟡🟢 | Fairly likely to succeed | List the main remaining risks |
| 87.5%–100% | 🟢 | Very likely to succeed | List the main remaining risks |
| Insufficient evidence | ⚪ | **Cannot be assessed** | List the missing key evidence |

**⚪ is not evasion; it is a legitimate conclusion.** When a core dependency has not been verified, or success is not clearly defined, forcing a number is worse than saying "unknown", because that number will be used to make decisions.

## Judgment rules

- The percentage is an **engineering estimate range**, not a statistical guarantee. Say so in the report.
- List **supporting evidence, opposing evidence, assumptions, and unknowns** separately. Give each item an evidence grade.
- **Do not average the items.** A single critical blocker can cap the overall result. If a dependency cannot be obtained, the verdict is 🔴 no matter how good the other six items are.
- Write cost as a **monetary range**. When there is no reliable price, write only low / medium / high and explain why.
- Write time as a **range with premises**, and **label implementation time and external waiting time separately** (review, procurement, replies from others). Mixing the two makes people think that adding staff will speed things up.
- Always give the **smallest way to reduce the risk**: narrow the scope, build a prototype, research first, or stop.

## Report format

```markdown
# Feasibility assessment: <name>

**Conclusion: <verdict> | Probability of success <range>** <icon>

> This range is an engineering estimate based on current evidence, not a statistical guarantee.
> Date checked: <YYYY-MM-DD>

## Definition of success
In <environment>, achieve <observable result> within <cost> and <time>.

## Assessment

| Aspect | Conclusion | Basis | Evidence grade |
|---|---|---|---|
| Technology | | | |
| Architectural fit | | | |
| External dependencies | | | |
| Verification method | | | |
| Cost | | | |
| Time (implementation / external waiting listed separately) | | | |

## Key risks
Put a single critical blocker first.

## Assumptions and unknowns
| Item | Assumption or unknown | What happens if it is wrong | How to verify it cheaply |
|---|---|---|---|

## Recommendation
Continue / reduce the scope / verify first / stop — plus the **smallest next step**.
```

## Completion criteria

- The top of the report shows the verdict, the range, and the date checked.
- Cost, time, evidence, assumptions, and unknowns are all explained, each with an evidence grade.
- No guess is written as a precise probability.
- Implementation time and external waiting time are separated.
- Requirements, architecture, specifications, and code were not modified automatically.

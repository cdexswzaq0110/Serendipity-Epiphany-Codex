# Feasibility: Full Procedure

**Check first, then judge.** Do not change requirements, architecture or code.

Success means **reaching the target outcome in a confirmed environment, within a confirmed cost and time.** Without all three qualifiers the assessment means nothing.

## Procedure

1. **Confirm the goal and the definition of success.** If nobody can say what "achieved" looks like, clarify that first. Do not force an assessment.
2. **Check the facts:** technical capability, existing implementations, external dependencies, permissions, data, hardware and **current prices**.
3. **Assess each aspect:** technology, architectural fit, external dependencies, verification method, cost, time, main risks.
4. **Choose a probability band from the evidence.** Never give a falsely precise percentage.
5. **Write the report,** then ask the user which they want: keep the plan, reduce scope, verify more, or stop.

**Do not** move on to planning or implementation by yourself.

Prices and external capabilities change, so check the official source and **note the date you checked**. If you cannot find out, write "unknown". Do not estimate a number and let it turn into a fact.

## Evidence grades

Give every item one grade:

| Grade | Meaning |
|---|---|
| **Confirmed** | Read directly or actually run; cite the source |
| **Inferred** | Derived from confirmed facts; say which ones |
| **Candidate** | Possible, but other explanations are still open |
| **Unknown** | Looked for and not found; say where you looked |
| **Unverified** | Planned or claimed, but never run |

## Probability bands

Each band includes its lower bound and excludes its upper bound. The last band includes 100%.

| Probability | Icon | Verdict | Recommendation |
|---|---|---|---|
| 0%-12.5% | 🔴 | Almost impossible | Stop, or switch to a workable alternative |
| 12.5%-37.5% | 🟠 | Unlikely | Reduce scope, or test the key assumption first |
| 37.5%-62.5% | 🟡 | Uncertain | List what to verify first |
| 62.5%-87.5% | 🟡🟢 | Likely | List the main remaining risks |
| 87.5%-100% | 🟢 | Very likely | List the main remaining risks |
| Not enough evidence | ⚪ | **Cannot be assessed** | List the key evidence that is missing |

**⚪ is a legitimate conclusion, not an evasion.** When a core dependency is untested or success is undefined, a forced number is worse than "unknown", because people will base decisions on it.

## Judgement rules

- A percentage is an **engineering estimate**, not a statistical guarantee. Say so in the report.
- List **supporting evidence, opposing evidence, assumptions and unknowns** separately, each with its grade.
- **Do not average the aspects.** One critical blocker caps the whole result. If a dependency cannot be obtained, the answer is 🔴 however good the other six look.
- Give cost as a **range of money**. Without a reliable price, write only low, medium or high, and say why.
- Give time as a **range with its conditions**, and **separate implementation time from waiting time** (reviews, procurement, replies). Mixed together, they suggest that adding people would speed things up.
- Always give the **smallest way to reduce the risk:** a smaller scope, a prototype, research first, or stopping.

## Report format

```markdown
# Feasibility: <name>

**Conclusion: <verdict> | Probability of success <band>** <icon>

> This band is an engineering estimate based on current evidence, not a statistical guarantee.
> Facts checked on: <YYYY-MM-DD>

## Definition of success
In <environment>, within <cost> and <time>, achieve <observable outcome>.

## Assessment

| Aspect | Conclusion | Basis | Evidence grade |
|---|---|---|---|
| Technology | | | |
| Architectural fit | | | |
| External dependencies | | | |
| Verification method | | | |
| Cost | | | |
| Time (implementation and waiting listed separately) | | | |

## Key risks
Any single critical blocker goes first.

## Assumptions and unknowns
| Item | Assumption or unknown | If it is wrong | Cheap way to check |
|---|---|---|---|

## Recommendation
Continue, reduce scope, verify first or stop, plus the **smallest next step**.
```

## Done when

- The top of the report shows the verdict, band and date checked.
- Cost, time, evidence, assumptions and unknowns are all covered, each with a grade.
- No guess is written as a precise probability.
- Implementation time and waiting time are separate.
- Requirements, architecture, specs and code were not changed.

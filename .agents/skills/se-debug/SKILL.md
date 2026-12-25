---
name: se-debug
description: Finds a root cause with a reproducible case, measurable hypotheses and one variable at a time, then verifies the fix against regressions. Use for bugs, test failures or unexpected behaviour.
---

# Debugging

## When to use it, and when not

Use it for a bug, a failing test, an intermittent error or a result that does not match expectations. If the requirement itself is unclear, clarify it first. With no failure signal, do not disguise a large refactor as debugging.

## Steps

1. Build a minimal reproducible case. Record the environment, input, expected result, actual result and how to reproduce it.
2. Build a feedback loop that is red before the fix. For intermittent problems, measure the frequency and timeline first.
3. Form falsifiable hypotheses from observations, each with a prediction and a way to measure it.
4. Change one variable at a time and keep the results. Narrow the boundary first, then read the most likely code path.
5. Once the root cause is found, make the smallest fix. Do not patch symptoms over a data or state problem.
6. Rerun the original case, neighbouring regression tests and any wider tests needed.
7. Confirm nothing outside the contract changed. Record the root cause, evidence and what is still unverified.
8. If three rounds of fixes fail for the same error, stop. **Get outside signal** (below), then return to step 3. If the causes still cannot be told apart, report the evidence and the next hypothesis that would separate them.

## Get outside signal: read, change nothing

Trying again with the same information is the same call, not a retry. By the third round, what is missing is usually a fact outside this codebase.

Read in this order: the relevant section of the official docs, the dependency source actually installed (not the API you remember), then a reference project using the same dependencies. Write three lines before returning to step 3:

```text
Root cause candidate: <mechanism, falsifiable> [inferred]
Options: <A / B, and what each gives up>
Next step: <which step to return to, which observable to check>
```

Without these lines the signal was not gathered. If the hypothesis did not change, the reading did not count. Read-only lookups can run in parallel; if they need a clean context, use a separate session.

## Questions the output must answer

- How is it reliably reproduced, and what was the failing evidence before the fix?
- Which hypotheses were tested, and what did each measurement rule out?
- What is the causal chain from root cause to symptom?
- What was the smallest fix, and what did regression checks show?
- What is still unverified or intermittent?

## Verification

- The original case failed before the fix and passes after it.
- Each experiment changed one variable, and the results are traceable.
- Neighbouring regression tests pass on the same version.
- The root cause predicts the observed symptom; it is not just correlated.

## Full procedure

For the red, shrink, guess, measure, fix, green loop and the three-strikes rule, read [references/v1-debug.md](references/v1-debug.md).

## Anti-patterns

- Changing several places at once, then not knowing which one worked.
- Fixing on intuition without reproducing.
- Rerunning only the test that turned green.
- Hiding an unknown cause with a retry, a sleep or a broad exception handler.
- Rewording the same attempt when stuck.

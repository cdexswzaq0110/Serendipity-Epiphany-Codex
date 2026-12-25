---
name: se-debug
description: Locate a root cause with a reproducible case, measurable hypotheses, and one changed variable at a time, then verify the fix with regression checks. Use for bugs, test failures, or unexpected behavior.
---

# Debugging

## When to use / when not to use

Use this for a bug, a test failure, an intermittent error, or a result that does not match expectations. If the requirement itself is unclear, clarify it first. Without a failure signal, do not pass off a large refactor as debugging.

## Steps

1. Build a minimal reproducible case. Record the environment, input, expected result, actual result, and how to reproduce it reliably.
2. First create a feedback loop that is red before the fix. For intermittent problems, first measure the frequency and the timeline.
3. Form falsifiable hypotheses from observations. For each one, write down its prediction and how to measure it.
4. Change only one variable at a time and keep the result. Narrow the boundary first, then read the most likely code path.
5. Once the root cause is found, make the smallest fix. Do not cover a data or state problem with a symptom patch.
6. Rerun the original reproduction, the adjacent regression tests, and any necessary full test run.
7. Confirm that the fix does not change behavior outside the contract. Record the root cause, the evidence, and what remains unverified.
8. If three consecutive rounds of fixes for the same error fail, stop trying. First **gather external signal** (see below), then return to step 3. If the hypotheses still cannot be told apart, report the evidence and the next hypothesis that could distinguish them.

## Gathering external signal: a read-only pass

Trying again with the same information is not a retry; it is the same call. If you are still in the same place after the third round, what is missing is usually a fact from outside this codebase.

Read without changing anything, in this order: the relevant section of the official documentation → the source of the dependency actually installed on this machine (not the API you remember) → a reference project that uses the same dependencies. After reading, output three lines before returning to step 3:

```text
Root-cause candidate: <mechanism, falsifiable> [inferred]
Options: <A / B, and what each gives up>
Next step: <which step to return to, and which observable to check>
```

Without these three lines, the pass is not complete. If you read for a round and the hypothesis did not change, it is as if you had not read. Read-only lookups can be handed off in parallel. When the reading needs a clean context, open a separate working session.

## Questions the output must answer

- How is the failure reproduced reliably, and what is the evidence of failure before the fix?
- Which hypotheses were tested, and what did each measurement rule out?
- What is the causal chain between the root cause and the symptom?
- What is the smallest fix, and what were the regression results?
- Which unverified or intermittent risks remain?

## Verification

- The original case fails before the fix and passes after it.
- Each experiment changes only one variable, and its result can be traced.
- Adjacent regression tests pass on the same version.
- The root-cause explanation predicts the observed symptoms rather than merely correlating with them.

## Full procedure

For the complete original v1 process (red → shrink → guess → measure → fix → green, and what to do when three fixes fail), read [references/v1-debug.md](references/v1-debug.md).

## Anti-patterns

- Changing several places at once, so that after success nobody knows which variable mattered.
- Fixing by intuition without a reproduction.
- Rerunning only the single test that turned green, without checking for regressions.
- Hiding an unknown root cause behind retries, sleeps, or broad exception handling.
- Rewriting it another way and trying again when stuck. If the information has not changed, neither has the distribution of outcomes, so gather external signal first.

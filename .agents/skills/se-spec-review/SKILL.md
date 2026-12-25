---
name: se-spec-review
description: Judge each acceptance criterion as pass, fail, or cannot_verify and require checkable evidence. Use for a read-only specification review after implementation is complete.
---

# Specification review

## When to use / when not to use

Use this when there are fixed acceptance criteria and an artifact to review, answering item by item "was the right thing done?" Without a stable contract, do not pretend to review. Do not comment on naming, architecture, style, or other engineering quality.

## Steps

1. Fix the contract version and the complete AC list. Confirm there are no missing, duplicate, or unknown IDs.
2. Check the artifact, diff, test output, and documents read-only. When necessary, run verifications that do not change state.
3. Give each AC exactly one verdict: `pass`, `fail`, or `cannot_verify`.
4. `pass` must cite checkable evidence, such as output from a command run in this review, a file and location, or a reproducible interface result.
5. `fail` states the expected result, the actual result, and the smallest gap. Do not fix the code while you are there.
6. `cannot_verify` states what is missing, why it cannot be judged now, and who can supply it.
7. The specification passes only when every AC is `pass`. If any is `cannot_verify`, hand it to the decision maker; it must not be treated as `pass`.

## Questions the output must answer

- Is the verdict for each AC `pass`, `fail`, or `cannot_verify`?
- Where is the checkable evidence for each `pass`?
- For each `fail`, what is the gap between expected and actual?
- For each `cannot_verify`, what is the reason and which evidence is missing?
- Is the contract complete and is its version consistent?

## Verification

- The set of ACs in the output is identical to the contract.
- Every `pass` can be traced back to a specific command result or file location.
- Every `cannot_verify` has a reason, and no vague wording is used to avoid a verdict.
- The artifact was not modified during the review, and no quality comments were mixed in.

## Full procedure

For the complete two-axis review process (pinning the baseline, finding the sources for both axes, isolated dispatch, the finding format, findings as claims rather than orders, consolidation, and Test That Cannot Fail), read [references/two-axis-review.md](references/two-axis-review.md).

## Anti-patterns

- Declaring a pass in one go from an overall impression.
- Treating a test's name as evidence without output from this run.
- Treating `cannot_verify` as "no problem".
- Overlooking a wrong requirement because the code is beautiful, or failing an AC over a style issue.

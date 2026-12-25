---
name: se-spec-review
description: Judges every acceptance criterion as pass, fail or cannot_verify, with checkable evidence. Use for a read-only spec review after implementation is finished.
---

# Spec Review

## When to use it, and when not

Use it when there are fixed acceptance criteria and something to review. It answers one question per criterion: was the required thing done? Without a stable contract, do not pretend to review. Do not comment on naming, architecture, style or other engineering quality.

## Steps

1. Fix the contract version and the full list of ACs. Confirm there are no missing, duplicate or unknown IDs.
2. Inspect the deliverable, diff, test output and documents read-only. Run checks that do not change state when needed.
3. Give each AC exactly one verdict: `pass`, `fail` or `cannot_verify`.
4. A `pass` must cite checkable evidence: output from a command run now, a file and location, or a reproducible interface result.
5. For a `fail`, state the expected result, the actual result and the smallest gap. Do not fix the code along the way.
6. For `cannot_verify`, state what is missing, why it cannot be judged now and who can supply it.
7. The spec passes only when every AC is `pass`. Give any `cannot_verify` to the decision-maker; never count it as a pass.

## Questions the output must answer

- Is each AC pass, fail or cannot_verify?
- Where is the checkable evidence for each pass?
- What is the gap between expected and actual for each fail?
- Why is each cannot_verify undecided, and what evidence is missing?
- Is the contract complete, and is the version consistent?

## Verification

- The set of ACs in the output matches the contract exactly.
- Every pass leads back to a specific command result or file location.
- Every cannot_verify has a reason, and no vague wording avoids a verdict.
- The deliverable was not modified during review, and no quality comments were mixed in.

## Full procedure

For the two-axis review (pinning a baseline, finding sources, isolated reviewers, finding format, handling disputes, summarizing), read [references/two-axis-review.md](references/two-axis-review.md).

## Anti-patterns

- Declaring a pass from an overall impression.
- Citing a test's name as evidence without output from this run.
- Treating cannot_verify as "no problem".
- Missing a wrong requirement because the code is elegant, or failing an AC over style.

---
name: se-quality-review
description: Reviews engineering quality independently after the spec review has fully passed, giving every finding a high, medium or low severity, a location and a reason. Use at the quality review stage.
---

# Quality Review

## When to use it, and when not

Use it only after every AC in the spec review is `pass`. It asks whether the work is done well and is safe to maintain. If any AC is `fail` or `cannot_verify`, stop. Do not repeat the spec review or fix the code directly.

## Steps

1. Get the deliverable, a diff summary, its fingerprint (commit or hash), verification results and the quality criteria. Do not consult the spec reviewer's text.
2. Read the change and the context it needs. Check correctness risks, security, data integrity, compatibility, error handling, performance and maintainability.
3. Use `references/smell-baseline.md` to calibrate common smells, but report only those with a specific location and consequence.
4. Give each finding a severity. High: may cause errors, a security incident or an unsafe delivery. Medium: a clear maintenance or reliability risk. Low: an improvement with limited impact.
5. Each finding has a location, reason, trigger condition and smallest direction for improvement. If the evidence is thin, lower the certainty or leave it out.
6. State clearly whether there are high-severity findings. No findings does not prove perfection.

## Questions the output must answer

- What are the high, medium and low findings?
- Where is each one, why does it matter and what does it actually cause?
- Under what condition does it trigger, and what is the smallest improvement?
- Is there a high-severity problem that prevents safe delivery?

## Verification

- The review started only after every spec verdict was confirmed as pass.
- Every finding has a navigable location and a specific reason.
- Severity follows the consequence, not personal style.
- No preference, unproven guess or spec gap is dressed up as a quality finding.

## Full procedure

For the code smell baseline, read [references/smell-baseline.md](references/smell-baseline.md). The detailed finding format and summary procedure are in the `se-spec-review` skill, if installed.

## Anti-patterns

- Spending effort on quality before the spec has passed.
- Writing "poor readability" with no location or consequence.
- Marking everything high, or picking only at formatting and naming.
- Fixing while reviewing, which invalidates the evidence version.

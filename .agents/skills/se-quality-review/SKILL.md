---
name: se-quality-review
description: Independently check engineering quality after every specification criterion has passed, giving each finding a high, medium, or low severity, a location, and a reason. Use in the quality review stage.
---

# Quality review

## When to use / when not to use

Use this only after the specification review is entirely `pass`, to answer "is it done well, and is it safe to maintain?" If any AC is `fail` or `cannot_verify`, stop first. Do not re-review the specification or fix the code directly.

## Steps

1. Obtain the artifact under review, the diff summary, the fingerprint, the verification results, and the quality criteria. Do not consult the specification reviewer's text.
2. Read the change and the necessary context. Check correctness risk, security, data integrity, compatibility, error handling, performance, and maintainability.
3. Use `references/smell-baseline.md` to calibrate common smells, but report only those that point to a specific location and consequence.
4. Give every finding a severity: high = may cause an error or a security incident, or cannot be delivered safely; medium = clear maintenance or reliability risk; low = an improvement with limited impact.
5. Every finding includes a location, a reason, a trigger condition, and the smallest direction for improvement. If the evidence is insufficient, lower the certainty or do not report it.
6. State explicitly whether there are high-severity findings. Having no findings does not prove perfection.

## Questions the output must answer

- What are the high / medium / low severity findings?
- What is the location, reason, and actual consequence of each finding?
- Under what conditions is it triggered, and what is the smallest direction for improvement?
- Is there a high-severity problem that blocks safe delivery?

## Verification

- The review started only after confirming that the specification review is entirely `pass`.
- Every finding has a navigable location and a specific reason.
- Severity is decided by consequence, not personal style.
- No preference, unconfirmed guess, or specification gap is packaged as a quality finding.

## Full procedure

For the code smell baseline, read [references/smell-baseline.md](references/smell-baseline.md). The finding format and the consolidation process are in the full procedure of `se-spec-review`.

## Anti-patterns

- Spending effort on a quality review before the specification passes.
- Listing only "poor readability" with no location or consequence.
- Marking every problem as high, or picking only at formatting and naming.
- Modifying while reviewing, which invalidates the version the evidence refers to.

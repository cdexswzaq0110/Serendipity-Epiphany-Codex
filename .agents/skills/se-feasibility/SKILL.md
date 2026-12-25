---
name: se-feasibility
description: Assess technology, data, whether AI is necessary, schedule, cost, risk, and security, and give a go or no-go conclusion with stated premises. Use before committing to design or implementation.
---

# Feasibility assessment

## When to use / when not to use

Use this when an idea has taken shape but work has not been committed, and there are expensive or irreversible assumptions. Do not use it when the work is already explicitly approved and only needs to be implemented to contract. It is not architecture design, and it is not a way to delay a small reversible experiment with vague risks.

## Steps

1. Restate the goal, scope, constraints, and decision deadline.
2. Check separately: technical capability, integration points, data source / quality / rights, schedule, people, and monetary cost.
3. Ask "is AI really necessary?" Could rules, search, statistics, or a manual process meet the goal at lower cost? If AI is used, define the error tolerance and the evaluation method.
4. Check security, privacy, regulation, vendor lock-in, operations, and maintenance risk.
5. For each key assumption, propose the smallest time-boxed test with a decidable result. Separate confirmed facts from inferences.
6. Compare the value and cost of keeping the status quo, a reduced option, and the original option.
7. Converge on "go / go after adjustment / no-go", and list the premises the conclusion depends on and the conditions that would invalidate it.

## Questions the output must answer

- Are the technology and data sufficient to reach the goal? How will gaps be verified?
- Is AI necessary, and what is the simpler alternative?
- Are the schedule, cost, security, and operational risks acceptable?
- Is the recommendation go, go after adjustment, or no-go?
- Which premises does the recommendation depend on, and what evidence would change it?

## Verification

- Every high-risk item has evidence, an owner, or a minimal verification method.
- The conclusion holds only within the listed premises, and no unknown is written as a certainty.
- At least one smaller alternative and the cost of doing nothing have been compared.

## Full procedure

For the complete original v1 feasibility report process, read [references/v1-feasibility.md](references/v1-feasibility.md).

## Anti-patterns

- Substituting "it is technically possible" for product feasibility.
- Assuming AI is needed because it is popular.
- Listing risks without giving a decision and premises.
- Blocking a reversible MVP experiment with full production governance.

---
name: se-feasibility
description: Assesses technology, data, whether AI is needed, schedule, cost, risk and security, then gives a conditional go or no-go. Use before committing to design or implementation.
---

# Feasibility Assessment

## When to use it, and when not

Use it when an idea has taken shape, nothing has been committed yet and some assumptions are expensive or irreversible. Skip it when the work is approved and only needs building to contract. It is not architecture design, and it is not a way to stall a small reversible experiment with vague risks.

## Steps

1. Restate the goal, scope, constraints and decision deadline.
2. Check separately: technical capability, integration points, data source, quality and rights, schedule, people and money.
3. Ask whether AI is really needed. Could rules, search, statistics or a manual process reach the target for less? If AI is used, define the error tolerance and how it will be evaluated.
4. Check security, privacy, regulation, vendor lock-in, operations and maintenance.
5. For each key assumption, propose the smallest time-boxed test with a clear verdict. Separate what is confirmed from what is inferred.
6. Compare value and cost for three options: do nothing, a smaller version, and the original plan.
7. Conclude with **go**, **go after changes** or **no-go**, plus the conditions the conclusion depends on and what would overturn it.

## Questions the output must answer

- Are the technology and data good enough? How will the gaps be checked?
- Is AI necessary? What is the simpler alternative?
- Are schedule, cost, security and operational risk acceptable?
- Is the recommendation go, go after changes or no-go?
- What does it depend on, and what evidence would change it?

## Verification

- Every high risk has evidence, an owner or a smallest test.
- The conclusion holds only under the listed conditions, and no unknown is written as a certainty.
- At least one smaller alternative and the cost of doing nothing were compared.

## Full procedure

For probability bands, judgement rules and a report template, read [references/v1-feasibility.md](references/v1-feasibility.md).

## Anti-patterns

- Letting "technically possible" stand in for product feasibility.
- Assuming AI is needed because it is popular.
- Listing risks without a decision or its conditions.
- Blocking a reversible MVP experiment with full production governance.

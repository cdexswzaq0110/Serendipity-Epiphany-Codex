---
name: se-problem-definition
description: Define the problem, target users, scope, success metrics, and assumptions to confirm. Use while an idea is still vague or before handing it downstream.
---

# Problem definition

## When to use / when not to use

Use this to converge an idea into a verifiable problem, or when the team understands the users, scope, or success differently. If a valid contract already fixes the problem and scope, go straight to feasibility or the product contract. Do not use it to design architecture or to implement.

## Steps

1. State in one sentence the current pain, who is affected, and the observable consequence. Look up the facts that can be obtained first; do not push the investigation back onto the user.
2. Identify the primary user, the usage context, the current alternative, and the most painful friction.
3. List "in scope" and "out of scope" separately, and flag any boundary gap that would cause rework.
4. Define measurable success metrics, the baseline, the target value, and the observation period. Mark unknowns as unknown.
5. List the assumptions, the state of their evidence, the impact if they fail, and the smallest way to verify them.
6. Ask only questions that would change the output. Start with those where a wrong answer causes rework, and ask for no more than three human decisions per round.
7. Have the user confirm the problem and scope, then hand over to feasibility or the product contract.

## Questions the output must answer

- What is the real problem to solve, and what is the evidence?
- Who is affected, in what context, and what is the current alternative?
- What will and will not be done in this round?
- How is success measured, and what are the baseline and target?
- Which items are assumptions, unknowns, or questions waiting for the user?

## Verification

- The problem statement describes an outcome, not a presumed solution.
- Every success metric has an observable measurement method.
- The scope includes both what is in and what is out, and no key assumption is disguised as fact.
- For every question, you can point to the part of the output that a different answer would change.

## Anti-patterns

- Choosing the technology first and working backwards to the problem.
- Treating "improve the experience" as a success criterion although it cannot be measured.
- Asking the user for facts that can be found in the codebase or environment.
- Interrogating the user with many questions that do not affect decisions, for the sake of completeness.

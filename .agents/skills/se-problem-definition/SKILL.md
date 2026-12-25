---
name: se-problem-definition
description: Defines the problem, target users, scope, success metrics and open assumptions. Use when an idea is still vague, or before handing an idea to anyone downstream.
---

# Problem Definition

## When to use it, and when not

Use it to turn an idea into a problem that can be verified, or when the team disagrees about users, scope or success. If a valid contract already fixes the problem and scope, go straight to feasibility or the product contract. Do not use it to design architecture or write code.

## Steps

1. State the current pain, who feels it and its observable consequence in one sentence. Look up the facts you can reach first; do not hand the research back to the user.
2. Name the primary user, the situation, the current workaround and the worst point of friction.
3. List what is in and what is out, and mark any gap in the boundary that would cause rework.
4. Define measurable success metrics with a baseline, target and observation period. If a value is unknown, write "unknown".
5. List assumptions with their evidence status, the impact if they are wrong and the smallest way to check each one.
6. Ask only questions whose answers change the output, starting with the ones that cause rework if wrong. At most three human decisions per round.
7. Have the user confirm the problem and scope before handing over to feasibility or the product contract.

## Questions the output must answer

- What is the real problem, and what is the evidence?
- Who is affected, in what situation, and what do they do today?
- What is in this round, and what is not?
- How is success measured? What are the baseline and target?
- Which items are assumptions, unknowns or questions for the user?

## Verification

- The problem statement describes an outcome, not a preset solution.
- Every success metric has an observable way to measure it.
- Scope says both what is in and what is out, and no key assumption is dressed up as fact.
- For every question, you can say which part of the output a different answer would change.

## Anti-patterns

- Choosing the technology first and working back to a problem.
- Treating "improve the experience" as a success criterion.
- Asking the user for facts the codebase or environment already shows.
- Interrogating the user about everything for the sake of completeness.

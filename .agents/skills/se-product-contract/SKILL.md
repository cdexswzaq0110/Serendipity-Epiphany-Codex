---
name: se-product-contract
description: Turn a defined problem into user stories, individually checkable acceptance criteria, UX flows, and non-functional requirements. Use before technical design and work breakdown.
---

# Product contract

## When to use / when not to use

Use this when the problem and its feasibility are clear enough and product and engineering need the same test for "done". If the problem is still undefined, do the problem definition first. Do not specify internal architecture or code-quality preferences here.

## Steps

1. Split the goal into a small number of user stories: who, in what context, wants to accomplish what, and gains what value.
2. Draw the main UX flow, including entry, success, failure, empty state, cancellation, and recovery.
3. For each story, write acceptance criteria that can be judged independently: given state, action, observable result.
4. Avoid words without a threshold, such as "correct", "friendly", or "fast". Add a value, a sample, or a decision rule where needed.
5. Define the necessary non-functional requirements: performance, usability, security, privacy, compatibility, accessibility, and observability. Keep only those that affect the design of this round.
6. List what is out of scope, dependencies, assumptions, and open questions, and name who decides.
7. Walk through the acceptance criteria one by one, and confirm that another person or a program can judge them without guessing the intent.

## Questions the output must answer

- Which user stories make up the value of this round?
- How does the user go from entry to success, failure, and recovery?
- How is each acceptance criterion observed and judged?
- Which non-functional requirements would change the solution?
- What are the out-of-scope items, dependencies, assumptions, and open decisions?

## Verification

- Every story has at least one checkable acceptance criterion.
- Every criterion has exactly one clear result and does not depend on "looks reasonable".
- The failure and empty states of the UX are not swallowed by the happy path.
- Non-functional requirements have a threshold or an explicit way to judge them.

## Anti-patterns

- Treating implementation tasks as user stories.
- Acceptance criteria that restate the requirement but cannot be checked.
- Smuggling undecided technical choices into the contract.
- Enumerating every edge case up front, so the MVP cannot move forward.

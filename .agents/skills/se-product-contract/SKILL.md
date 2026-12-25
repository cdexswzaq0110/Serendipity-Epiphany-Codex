---
name: se-product-contract
description: Turns a defined problem into user stories, individually checkable acceptance criteria, UX flows and non-functional requirements. Use before technical design and work breakdown.
---

# Product Contract

## When to use it, and when not

Use it when the problem and feasibility are clear enough, and product and engineering need the same test for "done". If the problem is still undefined, define it first. Do not specify internal architecture or code style here.

## Steps

1. Break the goal into a few user stories: who, in what situation, wants to do what, and what they gain.
2. Map the main UX flow, including entry, success, failure, empty state, cancellation and recovery.
3. Write acceptance criteria for each story that can be judged independently: given a state, an action and an observable result.
4. Avoid words without a threshold, such as "correct", "friendly" or "fast". Add a number, a sample or a rule.
5. Define the non-functional requirements that affect this round's design: performance, availability, security, privacy, compatibility, accessibility, observability. Leave out the rest.
6. List what is out of scope, dependencies, assumptions and open questions, and say who decides each.
7. Walk through every criterion. Another person or program must be able to judge it without guessing the intent.

## Questions the output must answer

- Which user stories make up the value of this round?
- How does the user get from entry to success, failure and recovery?
- How is each acceptance criterion observed and judged?
- Which non-functional requirements would change the solution?
- What is out of scope, depended on, assumed or undecided?

## Verification

- Every story has at least one checkable acceptance criterion.
- Every criterion has one clear result and does not rely on "looks reasonable".
- The failure and empty states are not swallowed by the happy path.
- Every non-functional requirement has a threshold or an explicit way to judge it.

## Anti-patterns

- Writing implementation tasks as user stories.
- Criteria that restate the requirement but cannot be checked.
- Smuggling an undecided technical choice into the contract.
- Listing every edge case up front, so the MVP cannot move.

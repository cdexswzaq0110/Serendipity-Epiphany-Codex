---
name: se-work-order
description: Turns an approved requirement into a work order with stable AC IDs, a check for each criterion, files in scope, non-goals and dependencies. Use before assigning work or starting implementation.
---

# Work Order

## When to use it, and when not

Use it when a requirement will be handed to another person, an agent or a later session. It does not suit ideas still being explored, and a single obvious one-line fix does not need a work order for form's sake.

## Steps

1. Write the work as an outcome, and link it to the approved product contract or problem.
2. Give the acceptance criteria stable IDs: `AC1`, `AC2` and so on. Never renumber them, even if the order changes.
3. For each AC, add how to verify it, the data needed and the observable passing result. Verification must touch the deliverable itself. If it has an interface, someone must actually walk through the main flow; automated tests and API calls only supplement that.
4. List the modules and files likely to change. If a location is unknown, give the module and a search starting point; never invent a file name. If you do not know the codebase's conventions, first read neighbouring code, existing patterns and where tests live. That only fills in codebase knowledge: if nobody can say what done looks like, go back to problem definition or the product contract.
5. State what will not be done, so the implementer does not expand the scope.
6. List prerequisites, external dependencies, ordering constraints, write conflicts and open questions with their decision-maker.
7. Have someone who was not in the discussion simulate judging each AC. Rewrite any that requires guessing the intent.

## Questions the output must answer

- What observable result does this work order deliver?
- How is each of `AC1…ACn` verified and judged?
- Which modules or files change, and what will not be done?
- What are the dependencies, order, conflicts and open questions?
- Could another person or program accept it item by item without the author explaining?

## Verification

- AC IDs are unique and stable, and each pairs with one verification method. Gaps in the numbering are fine.
- Every passing result can be judged from a command, a file, the interface or a manual check.
- Scope and non-goals keep neighbouring requirements out.
- Dependencies and write conflicts are described separately.

## Anti-patterns

- "Development complete" or "confirmed working" as acceptance criteria.
- Treating implementation steps as the only result.
- Changing an AC's text while keeping its old review result.
- Leaving out non-goals, so the scope becomes unlimited.

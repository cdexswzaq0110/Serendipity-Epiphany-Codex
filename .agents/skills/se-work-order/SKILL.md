---
name: se-work-order
description: Turn approved requirements into a deliverable work order with stable AC numbers, a verification for each, the scope of changes, exclusions, and dependencies. Use before dispatching work or starting implementation.
---

# Work order

## When to use / when not to use

Use this when a requirement is handed to another person, an agent, or the next working session. It does not suit ideas still being explored, and a single obvious one-line fix does not need a work order for form's sake.

## Steps

1. Write "what to do" in outcome language, and link it back to the approved product contract or problem.
2. Give the acceptance criteria stable IDs: `AC1`, `AC2`, and so on. Do not renumber them later, even if the order changes.
3. For each AC, add the verification method, the data needed, and the observable passing result. Verification must touch the deliverable itself. If there is an operable interface, actually walk through the main flow once; automated tests and API calls are only a supplement.
4. List the modules and files expected to change. For unknown locations, list the module and the search entry point; do not invent filenames. If you do not know this codebase's conventions, first do a read-only check of adjacent implementations, existing patterns, and where tests live, and write the ACs and scope from that. This fills in codebase knowledge only. If nobody can say "what done looks like", the intent has not taken shape: go back to the problem definition or product contract, and do not decide for the decision maker in the work order.
5. List explicitly what will not be done, so that the implementer does not expand the scope.
6. List prerequisites, external dependencies, ordering constraints, write conflicts, and open questions that need someone's decision.
7. Have someone who did not take part in the discussion simulate judging each item. Send back for rewriting any AC that requires guessing the intent.

## Questions the output must answer

- What observable result does this work order deliver?
- How is each of `AC1…ACn` verified and judged?
- Which modules or files will change, and what will not be done?
- What are the dependencies, ordering, conflicts, and open questions?
- Can another person or program accept each item without the original author's explanation?

## Verification

- AC IDs are unique and stable, gaps in the numbering are allowed, and each text matches its verification method one to one.
- The passing result of each AC can be judged by a command, a file, an interface observation, or a manual check.
- The scope and exclusions keep adjacent requirements from seeping in.
- Dependencies and write conflicts are described separately.

## Anti-patterns

- Using "development finished" or "confirmed normal" as an acceptance criterion.
- Treating implementation steps as the only result.
- Changing an AC's text while reusing the old review result.
- Leaving out the exclusions, so that the work order becomes unlimited in scope.

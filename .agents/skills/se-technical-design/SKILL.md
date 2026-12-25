---
name: se-technical-design
description: Turns a product contract into architecture, components, APIs, a data model, trade-offs, a rollback plan and ADRs. Use before breaking work down, or before a structural change.
---

# Technical Design

## When to use it, and when not

Use it for changes with several components, a data model, external integrations or an expensive rollback. Skip it for a small local fix whose seam is known. If the product contract is unclear, go back upstream; do not decide requirements on the product's behalf.

## Steps

1. Read the product contract and the current system. Take stock of components, constraints, traffic, data and deployment boundaries.
2. Estimate the scale and find the first bottleneck. Without numbers, state your assumptions; do not fake precision.
3. Define component responsibilities, data flow, synchronous and asynchronous boundaries, and how failures spread.
4. Define the API contract, data model, invariants, lifecycle, migration and compatibility strategy.
5. Compare at least two workable options. Record the trade-offs, why one was chosen and why the others were not.
6. Design error handling, observability, security, capacity, rollback and degraded modes.
7. Record important, long-lived decisions as ADRs, and cut vertical slices that can be verified independently.
8. For depth, read the matching file: [estimation](references/estimation-tables.md), [entities, API and high-level design](references/stages-3-5.md), [deep dives](references/deep-dive-patterns.md), [data layer](references/data-layer.md), [resilience](references/resilience-checklist.md), [document template](references/deliverable-template.md).

## Questions the output must answer

- What are the architecture and component boundaries, and how does data flow?
- How are the API, data model and invariants defined?
- What are the capacity assumptions and the first bottleneck?
- What was chosen, what was given up and what does it cost?
- How is it migrated, kept compatible, observed, degraded and rolled back?
- Which decisions need an ADR, and where are the implementation seams?

## Verification

- Every acceptance criterion traces to a component or interface.
- Units and assumptions agree, and the bottleneck rests on a calculation or an existing measurement.
- Every data invariant has a named protector in the database, code or process.
- Rollback covers data and external contracts, not just "revert the code".
- Every slice goes through all the layers it needs, carries its own tests and can be verified alone. The first slice is the smallest version that runs and can be tested.

## Anti-patterns

- Many diagrams, but no responsibilities or interfaces.
- Adopting heavy architecture for an imagined scale nobody measured.
- Describing only the ideal flow, not failure or rollback.
- Writing an ADR for every small choice, or none for irreversible ones.
- Slicing by layer (loader, retrieval, API, tests last) or making a tests-only slice, so the early slices cannot be verified alone.

---
name: se-technical-design
description: Turn a product contract into architecture, components and APIs, a data model, trade-offs, rollback, and ADRs. Use before breaking down implementation or making a structural change.
---

# Technical design

## When to use / when not to use

Use this for changes involving several components, a data model, external integration, or a high rollback cost. Do not use it for a small local fix whose seam is already known. If the product contract is unclear, go back upstream first; do not decide requirements on behalf of the product.

## Steps

1. Read the product contract and the current state. Take stock of existing components, constraints, traffic, data, and deployment boundaries.
2. Estimate the order of magnitude and find the first bottleneck. Without numbers, state the assumption explicitly and do not feign precision.
3. Define component responsibilities, data flow, synchronous / asynchronous boundaries, and failure propagation.
4. Define the API contract, data model, invariants, lifecycle, migration, and compatibility strategy.
5. Compare at least two options that are actually feasible. Record the trade-offs, the reasons for adoption, and why the others were not adopted.
6. Design error handling, observability, security, capacity, rollback, and degradation paths.
7. Write important, long-lived decisions as ADRs, and cut vertical slices that can be verified independently.
8. For a deeper check of the data layer, resilience, and estimation, read the corresponding documents in `references/`.

## Questions the output must answer

- What are the architecture and component boundaries, and how does data flow?
- How are the API, data model, and invariants defined?
- What are the capacity assumptions and the first bottleneck?
- What was chosen, what was given up, and what does it cost?
- How are migration, compatibility, observation, degradation, and rollback handled?
- Which decisions need an ADR, and where are the implementation seams?

## Verification

- Every acceptance criterion can be traced to a component or interface.
- Estimation units match the assumptions, and the bottleneck is supported by a calculation or an existing measurement.
- Every data invariant has an explicit guardian in the database, the code, or the process.
- Rollback is not the single sentence "revert the code"; it covers data and external contracts.
- Every slice passes through all the layers it needs, carries its own tests, and can be verified on its own. The first slice already delivers the smallest version that runs and can be tested.

## Anti-patterns

- Many diagrams, but no responsibilities or interfaces.
- Introducing a heavy architecture for an imagined scale without measuring.
- Writing only the ideal flow, with no failure or rollback.
- Recording every small decision as an ADR, or not recording irreversible decisions at all.
- Slicing by layer (loader, retrieval, API, and tests only at the end), or having a slice that only writes tests: none of the earlier slices can be verified on their own.

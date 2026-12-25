---
name: se-minimal-implementation
description: Search for existing implementations and fulfil a work order with the smallest working change, with no stubs, claiming completion only on fresh verification evidence. Use when starting to change code.
---

# Minimal implementation

## When to use / when not to use

Use this when the work order and acceptance criteria are clear enough and code needs to change. If the requirement still has gaps that would cause rework, clarify first. Do not use it for pure research or a read-only review.

## Steps

1. Read the work order, acceptance criteria, project instructions, and related code. Confirm the branch and working tree: if on main, create a branch yourself (it is reversible, so there is no need to stop and ask). Leave uncommitted changes that do not belong to this task as they are, and commit only the files you changed.
2. First search for existing functions, packages, platform capabilities, and similar tests, to avoid implementing the same thing twice.
3. First ask whether this needs a model at all. If the pass condition can be written as a script (rename, grep, formatting, lint, test, build), leave it to a script, an existing command, or CI. Write it yourself only when semantic judgment is needed. Then choose the smallest option by the ladder: nothing to write → already exists → standard library → platform native → installed dependency → a short addition → the smallest working slice.
4. Change only the scope needed to complete the current AC, and keep existing interfaces and user-facing behavior.
5. Do not deliver stubs, placeholders, fake data, or empty functions, and do not leave the core work as a TODO.
6. Add or update tests that reach the changed behavior. Run tests, lint, or a build in proportion to the risk.
7. After changing code, you must obtain new verification output for that version before saying it is done. Old results, adjacent tests, and "it should pass" do not count.
8. Check the diff, untracked files, and secrets. Clean up temporary artifacts from this round, and do no unrelated refactoring.

## Questions the output must answer

- Which existing capabilities were reused, and why was a change still needed?
- What was changed, and how does it map to the work order and the ACs?
- Which verifications were actually run after the change, and what were the results?
- What is unverified, what are the risks, and what was deliberately not done?

## Verification

- Every completed AC has rerunnable evidence from this version.
- The search results and the diff show that no existing capability was rebuilt in parallel.
- The deliverable works, with no stubs, placeholders, or core TODOs.
- The diff contains only necessary changes, with no secrets or unrelated files.

## Full procedure

For the things that must never be skipped, the `DEBT:` marker for deliberate simplification, the over-engineering review, and the criteria for a seam, read [references/minimal-change.md](references/minimal-change.md).

## Anti-patterns

- Adding a framework, an abstraction layer, or a dependency at the very start.
- Deleting or weakening tests to turn them green.
- Reusing pre-change test results after a change.
- Treating "the file exists" as evidence that the feature works.
- Asking a model to "see whether it looks right" for a check that is already a script (lint, test, grep), which swaps a deterministic gate for a probabilistic one.

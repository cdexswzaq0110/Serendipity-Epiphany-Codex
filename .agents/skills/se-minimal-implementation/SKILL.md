---
name: se-minimal-implementation
description: Implements a work order with the smallest working change after searching for existing code. No stubs, and "done" requires fresh verification evidence. Use when starting to change code.
---

# Minimal Implementation

## When to use it, and when not

Use it when the work order and acceptance criteria are clear enough and code needs to change. If a gap in the requirement would cause rework, clarify it first. Do not use it for pure research or read-only review.

## Steps

1. Read the work order, acceptance criteria, project instructions and related code. Check the branch and working tree. If you are on main, create a branch yourself; it is reversible, so do not stop to ask. Leave uncommitted changes that are not part of this task as they are, and commit only files you changed.
2. Search for existing functions, packages, platform features and similar tests before writing anything new.
3. Ask whether this needs a model at all. If the rule can be scripted (rename, grep, format, lint, test, build), leave it to a script, an existing command or CI. Then take the first option that works: do not write it, already exists, standard library, platform feature, installed dependency, a short addition, the smallest working slice.
4. Change only what the current AC needs. Keep existing interfaces and user-visible behaviour.
5. Do not deliver stubs, placeholders, fake data, empty functions or core work left as a TODO.
6. Add or update tests that exercise the changed behaviour. Run tests, lint or a build in proportion to the risk.
7. After changing code, get new verification output for that version before saying it is done. Old results, neighbouring tests and "it should pass" do not count.
8. Check the diff, untracked files and secrets. Remove this round's temporary files. Do not refactor unrelated code.

## Questions the output must answer

- What existing capability was reused, and why was a change still needed?
- What changed, and how does it map to the work order and ACs?
- Which checks were actually run after the change, and what did they show?
- What is unverified, risky or deliberately not done?

## Verification

- Every completed AC has rerunnable evidence from this version.
- The search results and diff show no parallel reinvention of something that exists.
- The deliverable works, with no stub, placeholder or core TODO.
- The diff contains only necessary changes, no secrets and no unrelated files.

## Full procedure

For what must never be skipped, `DEBT:` markers, over-engineering review and the test for a seam, read [references/minimal-change.md](references/minimal-change.md).

## Anti-patterns

- Starting by adding a framework, an abstraction layer or a dependency.
- Deleting or weakening a test to get a green light.
- Reusing test results from before the change.
- Treating "the file exists" as evidence that the feature works.
- Asking a model to "take a look" at something a script already checks. That swaps a deterministic gate for a probabilistic one.

> As of 2.1.0, `se-two-axis-review` is merged into `se-spec-review` and `se-quality-review`. This file is the full text of the original skill, translated into English for this edition; the relative links were corrected after the move.

# Two-Axis Review

Confirm whether the current result **can be delivered**. Do not look for problems for their own sake.

## Why the two axes must not be merged

A change can pass one axis and fail the other:

- It follows every convention but **builds the wrong thing** → Standards passes, Spec fails.
- It does exactly what the ticket says but **breaks the project's conventions** → Spec passes, Standards fails.

**"All conventions pass but the wrong thing was built" is the most expensive failure.** A merged ranking lets 8 small Standards issues bury 1 fatal Spec issue. So report them separately, **do not rank them together, and do not rerank across axes**.

---

## Phase 1 — Pin the baseline

1. Use the fixed point the user specified (commit SHA, branch, tag, `main`, `HEAD~5`). If none was specified, ask.
2. Confirm that the ref resolves (`git rev-parse <fixed-point>`) and the diff is not empty. **A bad ref or an empty diff must fail here, not inside the two Threads.**
3. Record the diff command (three-dot form, comparing against the merge-base) and the commit list:

```bash
git diff <fixed-point>...HEAD
git log <fixed-point>..HEAD --oneline
```

4. **Freeze the Snapshot.** Both Threads must receive the same one.

## Phase 2 — Find the sources for both axes

**Spec source** (in order): issue references in commit messages → a path given by the user → a specification under `docs/`, `specs/`, or `.scratch/` with the same name as the branch → ask the user. If there is none, skip the Spec Thread and write "no specification to compare against" in the report.

**Standards source**: any convention document in the repo (`CONTRIBUTING.md`, `CODING_STANDARDS.md`, `CLAUDE.md`, `CONTEXT.md`).

Whatever the repo says, the Standards axis always carries the code smell baseline from `references/smell-baseline.md` of `se-quality-review`. **The repo's explicit conventions always win** and override the baseline when they conflict.

## Phase 3 — Dispatch two isolated Threads

**The first round must be mutually isolated.** Reviewer A must not see Reviewer B's conclusions, and vice versa. If there is not enough parallel capacity, dispatch them in sequence, but the two first-round conclusions must still be produced independently.

Thread contract:

```text
You are temporary Reviewer <A / B> for this review. Carry out only the assigned <Spec / Standards> axis.
You are not the Developer, and you do not manage consensus.

Review only the provided fixed Snapshot, the approved documents, the related code, and the Developer's evidence.
In the first round, do not look at the other Reviewer's conclusions, and do not extend into the other axis on your own.

Report only Findings that have evidence. Zero Findings is a valid result.
You may read the code and run verifications that do not modify the project.
You must not modify files, commit, push, dispatch agents, or claim three-party consensus.

Report: Reviewer identity, assigned axis, Snapshot, Findings, verification commands, exit codes, conclusion.
```

| Axis | What to check |
|---|---|
| **Spec (Reviewer A)** | Whether each deliverable and acceptance criterion holds and has reproducible evidence; whether behavior is wrong, missing, half done, or **includes unapproved content (scope creep)**; whether errors, boundaries, and failure paths meet the requirements; whether the user can directly observe the result |
| **Standards (Reviewer B)** | Whether the acceptance and test evidence is credible, and whether the tests can really catch wrong behavior; whether data flow, naming, module responsibility, public interfaces, and error handling are clear; duplication, unnecessary abstraction, hidden coupling, and risks derived from this change; whether it violates project conventions, ADRs, security, performance, or compatibility; the code smell baseline |

Every Spec Finding must cite the corresponding specification content. Every Standards Finding must cite the source of the convention or name the smell.

---

## Finding format

```text
[Blocking / Important / Suggestion] file:line or locatable range — problem
Evidence: reproducible command, output, or explicit code path     [evidence grade]
Impact: the requirement violated or the engineering risk
Suggestion: smallest direction for a fix
```

| Severity | Definition |
|---|---|
| **Blocking** | The result cannot run, there is a security or data risk, or a core requirement is wrong or missing |
| **Important** | A clear error, a misleading test, or an evidenced architecture, maintenance, performance, or compatibility risk |
| **Suggestion** | A local improvement that does not affect delivery; **it must not block** |

Severity is **orthogonal to the evidence grade**: even a "Suggestion" must be "confirmed". Severity must not be raised without new evidence.

### Do not

- Manufacture a Finding to prove that a review took place. **Zero Findings is legitimate.**
- Package a personal preference as a convention. Personal preference alone cannot support a Finding.
- Repeat formatting problems that a tool already blocks reliably.
- Expand into unrelated old code, unless this change caused a regression in it.
- Demand a refactor or a wider scope without evidence.

---

## Phase 4 — A Finding is a claim, not an order

**This is the most important rule in this skill.**

A Reviewer's Finding is a **claim that needs verification**, not an order the Developer must simply carry out.

1. The Developer **must reproduce** every Finding.
2. If it holds → fix it and provide new evidence.
3. If it does not hold → offer a **reproducible counterproof** through a test, program behavior, the specification, or official documentation, or propose the **smallest test** that can settle the dispute.
4. A Reviewer **re-verifies only their own** Findings: report `closed` when the fix holds, `withdrawn` when the counterproof holds, and keep it open and point out the gap when evidence is insufficient.
5. **The Developer saying it is fixed does not close a Finding**; the original Reviewer must confirm.
6. A Reviewer must not refuse to withdraw a Finding just because they raised it.

When neither side has new evidence, **stop arguing back and forth** and return the disputed point and the existing evidence to the Scheduler. **Do not ask another model to vote**: a vote is not evidence.

The Scheduler is neutral and does not vote. It only checks whether both sides reached their conclusions from the same Snapshot and reproducible evidence. The side with insufficient evidence must supply more or revise its conclusion.

Hand the decision to a person (GIL) only when what is missing is a decision about **product choice, requirement scope, public behavior, or irreversible risk**.

---

## Phase 5 — Consolidation

Put the two reports under the headings `## Spec` and `## Standards`, verbatim or lightly tidied.

**Do not merge them, and do not rerank across axes.**

End with one line: the total number of Findings for each axis, and the most severe one **within each axis**. **Do not pick an overall champion across axes**; that is exactly what separating the axes is meant to prevent.

If there are Suggestions but no open Blocking or Important Findings → it may be judged as passing.

## Completion criteria

- The fixed point is pinned and verified, and both axes received the same Snapshot.
- The first-round conclusions of the two axes were produced independently.
- Every Finding has a location, evidence, impact, smallest direction for a fix, and an evidence grade.
- All Blocking and Important Findings have been fixed or disproved, and re-verified as closed or withdrawn by the original Reviewer.
- The two axes are presented separately, with no merged ranking.

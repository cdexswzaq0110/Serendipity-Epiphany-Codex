# Two-Axis Review

Decide whether the current result **can be delivered**. Do not look for problems for their own sake.

## Why the two axes must stay separate

A change can pass one axis and fail the other:

- It follows every standard but **builds the wrong thing**: Standards pass, Spec fails.
- It does exactly what the ticket says but **breaks project conventions**: Spec passes, Standards fail.

**"Follows every standard but builds the wrong thing" is the most expensive failure.** In a merged ranking, eight small Standards issues bury one fatal Spec issue. So report them separately, **with no combined ranking and no reordering across axes**.

---

## Phase 1: Pin the baseline

1. Take the fixed point from the user: a commit SHA, branch, tag, `main` or `HEAD~5`. If none was given, ask.
2. Confirm the ref resolves (`git rev-parse <fixed-point>`) and the diff is not empty. **A bad ref or empty diff must fail here, not inside two reviewers.**
3. Record the diff command (three dots, which compares against the merge base) and the commit list:

```bash
git diff <fixed-point>...HEAD
git log <fixed-point>..HEAD --oneline
```

4. **Freeze the snapshot.** Both reviewers must receive the same one.

## Phase 2: Find the source for each axis

**Spec sources,** in order: issue references in commit messages, a path from the user, a spec named after the branch under `docs/`, `specs/` or `.scratch/`, then ask the user. If there is none, skip the Spec reviewer and write "no spec to compare against" in the report.

**Standards sources:** any standards document in the repo, such as `CONTRIBUTING.md`, `CODING_STANDARDS.md`, `CLAUDE.md` or `CONTEXT.md`.

Whatever the repo says, the Standards axis also includes a code smell baseline. The `se-quality-review` skill has one in `references/smell-baseline.md`; if it is not installed, use the classic refactoring smells. **The repo's written standards always win** over the baseline.

## Phase 3: Two isolated reviewers

**The first round must be isolated.** Neither reviewer may see the other's conclusions. If they cannot run in parallel, run them one after the other, but still produce each first-round conclusion independently. Without subagents, finish and save the Spec review before starting Standards.

Reviewer contract:

```text
You are temporary Reviewer <A/B> for this review. Work only on the <Spec/Standards> axis.
You are not the developer, and you do not manage consensus.

Review only the frozen snapshot, approved documents, related code and the developer's evidence.
In the first round, do not look at the other reviewer's conclusions or extend into the other axis.

Report only findings backed by evidence. Zero findings is a valid result.
You may read code and run checks that do not modify the project.
Do not modify files, commit, push, dispatch agents or claim a three-way consensus.

Report: reviewer, axis, snapshot, findings, verification commands, exit codes, conclusion.
```

| Axis | Checks |
|---|---|
| **Spec (Reviewer A)** | Whether each deliverable and acceptance criterion holds, with reproducible evidence. Whether behaviour is wrong, missing, half done or **adds something not approved (scope creep)**. Whether errors, boundaries and failure paths match the requirement. Whether the user can observe the result directly |
| **Standards (Reviewer B)** | Whether the test evidence is credible and tests can really catch wrong behaviour. Whether data flow, naming, module responsibility, public interfaces and error handling are clear. Duplication, needless abstraction, hidden coupling and risks introduced by this change. Violations of project standards, ADRs, security, performance or compatibility. The code smell baseline |

Every Spec finding must quote the spec it relates to. Every Standards finding must cite the standard or name the smell.

---

## Finding format

```text
[blocking / important / suggestion] file:line or locatable range - the problem
Evidence: reproducible command, output or explicit code path   [evidence grade]
Impact: the requirement violated, or the engineering risk
Suggestion: the smallest direction for a fix
```

| Severity | Definition |
|---|---|
| **Blocking** | The result does not run, has a security or data risk, or a core requirement is wrong or missing |
| **Important** | A clear error, a misleading test, or an evidenced risk to architecture, maintenance, performance or compatibility |
| **Suggestion** | A local improvement that does not affect delivery. **It may not block** |

Severity and **evidence grade are independent**. The grades are confirmed, inferred, candidate, unknown and unverified. Even a suggestion must be confirmed. Do not raise severity without new evidence.

### Do not

- Invent findings to prove a review took place. **Zero findings is legitimate.**
- Dress up personal preference as a standard. Preference alone is not a finding.
- Repeat formatting problems that tools already block reliably.
- Extend into unrelated old code, unless this change caused a regression there.
- Demand a refactor or wider scope without evidence.

---

## Phase 4: A finding is a claim, not an order

**This is the most important rule in this procedure.**

A reviewer's finding is a **claim to be verified**, not an order the developer must follow.

1. The developer **must reproduce** every finding.
2. If it holds, fix it and provide new evidence.
3. If it does not, give a **reproducible counter-example** from a test, program behaviour, the spec or official documentation, or propose the **smallest test** that would settle the dispute.
4. A reviewer **rechecks only their own** findings. Report `closed` if the fix holds and `withdrawn` if the counter-evidence holds. Otherwise leave it open and name the gap.
5. **"The developer says it is fixed" does not close a finding.** The original reviewer must confirm.
6. A reviewer may not refuse to withdraw a finding because it is their own.

When neither side has new evidence, **stop arguing** and hand the point and the evidence to the coordinator. **Do not ask another model to vote.** A vote is not evidence.

The coordinator is neutral and does not vote. They check only that both sides used the same snapshot and reproducible evidence. The side with too little evidence must add some or revise its conclusion.

Escalate to a human only when a decision is missing on **product choice, scope, public behaviour or irreversible risk**.

---

## Phase 5: Summarize

Put the two reports under `## Spec` and `## Standards`, verbatim or lightly edited.

**Do not merge them or rank across axes.**

End with one line: the number of findings on each axis, and the most serious one **within each axis**. **Do not choose an overall worst.** That is exactly what separate axes prevent.

If only suggestions remain and no blocking or important finding is open, the review can pass.

## Done when

- The fixed point is pinned and verified, and both axes used the same snapshot.
- The two first-round conclusions were produced independently.
- Every finding has a location, evidence, impact, smallest fix and evidence grade.
- Every blocking or important finding was fixed or refuted, then closed or withdrawn by its original reviewer.
- The axes are presented separately, with no combined ranking.

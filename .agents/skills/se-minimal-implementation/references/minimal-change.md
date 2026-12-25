> As of 2.1.0, `se-minimal-change` is merged into `se-minimal-implementation`. This file is the full text of the original skill, translated into English for this edition; the relative links were corrected after the move.

# Minimal Change — The Minimal Implementation Ladder

**The best code is the line you did not write.** What gets minimized is the **output**, not the **understanding**.

## The ladder

Before writing any code, stop at the **first rung that holds**:

```
1. Does this need to exist?             → No: skip it (YAGNI)
2. Does this codebase already have it?  → Reuse the existing helper / util / pattern; do not rewrite it
3. Can the standard library do it?      → Use it
4. Does a native platform feature cover it? → Use it
5. Does an installed dependency solve it?   → Use it
6. Can it be one line?                  → Write one line
7. Only now: write the smallest thing that works → Write only what the task needs
```

**The ladder runs after you understand the problem; it does not replace understanding.** Read the task first, read the code it will touch, trace the real flow once, and then climb.

> A small diff you do not understand is not a minimal change. It is **a second bug wearing the coat of efficiency**.

## Rung 0: does this need a model?

**The best model call is the one never made.** The ladder decides "whether to write code". This rung handles an **earlier** question: who should carry out this work.

The criterion is the same as "mechanize first" in Serendipity's `.claude/ABLATION.md` (this reference is installed into Agora, Codex, and other locations, so it uses no relative link), applied to the task level rather than to always-loaded instructions:

**If the pass condition can be written as shell → a script. If it needs semantic understanding → only then a model.**

| Kind of work | Give it to | Why |
|---|---|---|
| rename, grep, format checks, lint, test, build | Script / `package.json` / `Makefile` / CI / hook | Deterministic: the same result every time, no context spent, and it runs whether or not the model cooperates |
| Semantic interpretation, architecture trade-offs, vague requirements, naming | Model | No pass condition can be written as shell |

Asking a model to do deterministic work costs three times over: tokens, latency, and **it may judge differently each time**. A `grep -rn` does not say yes today and no tomorrow.

> **Probabilistic inside, deterministic at the edges.** The model makes judgments inside, and deterministic things guard the boundary.

**If a check is already a script, run it when verifying.** Do not ask a model to "see whether it looks right"; that swaps a deterministic gate back to a probabilistic one.

## Bug fix = root cause, not symptom

A report names a **symptom**.

Grep **every caller** of the function you are about to change and fix it once in the shared function. One guard there is a smaller diff than one at every call site. Patching only the path named in the ticket leaves a sibling caller that is still broken.

## Rules

- Do not add an abstraction that was not explicitly requested.
- Do not add a new dependency if it can be avoided.
- Do not write boilerplate nobody asked for.
- **Deleting beats adding. Boring beats clever. The fewer files, the better.**
- The shortest working diff wins, but only after you understand the problem. The smallest change in the wrong place is not a minimal change; it is a second bug.
- When two standard-library approaches are equally long, choose the one that is **correct at the edge cases**. The goal is to write less code, not to pick the more fragile algorithm.

## Things that must never be skipped

| Area | Why |
|---|---|
| **Understanding the problem** | Finish reading and tracing the real flow before choosing a rung |
| **Input validation at trust boundaries** | Anything from outside that is not validated is a hole |
| **Error handling that prevents data loss** | There is no way back from this kind of failure |
| **Security** | Same as above |
| **Accessibility** | Adding it back later costs far more than doing it from the start |
| **Calibration that real hardware needs** | The platform never equals the datasheet: clocks drift and sensors are biased |
| **Anything explicitly requested** | What the user asked for is the scope |

**A minimal implementation without a check is unfinished.** Non-trivial logic leaves behind **one runnable check**: the smallest one that fails when the logic breaks (an assert-style self-test or one small test file; no framework, no fixtures). Trivial one-line logic needs no test.

## Mark deliberate simplification

When you really cut a corner and it has a known ceiling (a global lock, an O(n²) scan, a rough heuristic), leave a one-line marker:

```python
# DEBT: full table scan, slow when rows > 10k. Upgrade: add an index or compare incrementally
```

Format: `DEBT: <ceiling>. Upgrade: <trigger or path>`

**A marker without an upgrade path rots.** Scan for them during regular `se-epiphany` retrospectives:

```bash
grep -rnE '(#|//|--) ?DEBT:' . --exclude-dir={node_modules,.git,dist,build}
```

Output one line each: `<file>:<line>, <what was simplified>. Ceiling: <limit>. Upgrade: <trigger>.`
Label those without an upgrade trigger `no-trigger`; those are the ones that quietly rot.
End with: `<N> markers, of which <M> have no trigger.`

## Over-engineering review

When reviewing a diff, write one finding per line: `<file>:L<line>: <tag> <what>. <what to replace it with>.`

| Tag | What it catches | Replace with |
|---|---|---|
| `delete:` | Dead code, unused flexibility, speculative features | Nothing |
| `stdlib:` | Hand-written code the standard library already has | Name the function |
| `native:` | A dependency or code doing what the platform already does | Name the native feature |
| `yagni:` | An abstraction with one implementation, config nobody sets, a layer with one caller | Inline it |
| `shrink:` | Same logic, fewer lines | Write out the shorter form |

Example:

```
L12-38: stdlib: a 27-line validation class. Whether the email contains "@" is one line; the real validation is the confirmation email.
L4:     native: pulls in moment.js for one formatting call. Intl.DateTimeFormat, 0 dependencies.
repo.py:L88: yagni: AbstractRepository has one implementation. Inline it until a second one appears.
L52-71: delete: wraps a retry around an idempotent local call. Needs no replacement.
```

End with a single number: `net: -<N> lines possible.` If there is nothing to cut, write `Already minimal, ship it.` and stop.

**The scope is limited to over-engineering.** Correctness bugs, security vulnerabilities, and performance problems are **explicitly out of scope**; those go through `se-two-axis-review`. One assert-style self-test is this skill's minimum, so **never list it as deletable**.

This skill only lists; it does not apply. Say so explicitly if you want the changes applied.

## Criterion for a seam

Use the deletion test to decide whether an abstraction deserves to exist:

**Imagine deleting this module.** If the complexity disappears, it was only a pass-through: delete it. If the complexity reappears in N callers, it is earning its keep: leave it.

**One adapter means a fake seam; two mean a real one.** If nothing actually varies across it, do not open a seam. A seam with a single implementation is speculative generality wearing the coat of architecture.

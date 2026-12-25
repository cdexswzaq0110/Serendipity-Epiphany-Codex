# Minimal Change: The Ladder

**The best code is the line you did not write.** Minimize the **output**, not the **understanding**.

## The ladder

Before writing any code, stop at the **first** rung that holds:

```
1. Does this need to exist?             No: skip it (YAGNI)
2. Does this codebase already have it?  Reuse the helper, util or pattern
3. Can the standard library do it?      Use it
4. Does the platform cover it?          Use it
5. Does an installed dependency do it?  Use it
6. Can it be one line?                  Write one line
7. Only now: write the smallest thing that works, and only what the task needs
```

**Climb the ladder after you understand the problem, not instead of understanding it.** Read the task, read the code it touches, trace the real flow once, then climb.

> A small diff you do not understand is not a minimal change. It is **a second bug dressed as efficiency**.

## Rung 0: Does this need a model?

**The best model call is the one you did not make.** The ladder asks whether to write code. This rung asks something earlier: who should do this work?

**If the condition can be written as a script, use a script. A model comes in only when the task needs semantic understanding.**

| Work | Give it to | Why |
|---|---|---|
| Rename, grep, format check, lint, test, build | Script, `package.json`, `Makefile`, CI, hook | Deterministic: same result every time, no context used, and it runs whether or not the model cooperates |
| Interpreting meaning, architectural trade-offs, vague requirements, naming | Model | No condition you could script |

Giving deterministic work to a model costs three things: tokens, latency and **a verdict that may differ each time**. A `grep -rn` does not say yes today and no tomorrow.

> **Probabilistic inside, deterministic at the edges.** The model makes judgements inside; something deterministic guards the boundary.

**If a check is already scripted, run the script to verify.** Do not ask a model to "see if it looks right".

## Fixing a bug means the root cause, not the symptom

A bug report names a **symptom**.

Search for **every caller** of the function you are about to change and fix the shared function once. One guard there is a smaller diff than one per call site. Patching only the path named in the ticket leaves a sibling caller broken.

## Rules

- Do not add an abstraction nobody asked for.
- Avoid new dependencies when you can.
- Do not write boilerplate nobody wants.
- **Deleting beats adding. Boring beats clever. Fewer files is better.**
- The shortest working diff wins, but only after you understand the problem. The smallest change in the wrong place is a second bug.
- When two standard library options are equally short, choose the one that handles **edge cases correctly**. The goal is less code, not a more fragile algorithm.

## What must never be skipped

| Area | Why |
|---|---|
| **Understanding the problem** | Read and trace the real flow before choosing a rung |
| **Input validation at trust boundaries** | Unchecked external input is a hole |
| **Error handling that prevents data loss** | There is no way back from this kind of failure |
| **Security** | Same |
| **Accessibility** | Retrofitting costs far more than building it in |
| **Calibration that real hardware needs** | A platform never equals its spec sheet: clocks drift, sensors are biased |
| **Anything explicitly requested** | What the user asked for is the scope |

**A minimal implementation without a check is unfinished.** Non-trivial logic leaves behind **one runnable check**, the smallest that fails when the logic breaks: an assert-style self-test or one small test file, with no framework or fixtures. One-line trivial logic needs no test.

## Mark deliberate simplifications

When you knowingly cut a corner with a known ceiling (a global lock, an O(n²) scan, a crude heuristic), leave one line:

```python
# DEBT: full table scan, slow above 10k rows. Upgrade: add an index or compare incrementally
```

Format: `DEBT: <ceiling>. Upgrade: <trigger or path>`

**A marker without an upgrade path rots.** Scan for them regularly:

```bash
grep -rnE '(#|//|--) ?DEBT:' . --exclude-dir={node_modules,.git,dist,build}
```

Print one line each: `<file>:<line>, <what was simplified>. Ceiling: <limit>. Upgrade: <trigger>.`
Tag any without an upgrade trigger `no-trigger`. Those are the ones that rot quietly.
End with: `<N> markers, <M> without a trigger.`

## Over-engineering review

When reviewing a diff, use one line per finding: `<file>:L<line>: <tag> <what>. <replace with what>.`

| Tag | Catches | Replace with |
|---|---|---|
| `delete:` | Dead code, unused flexibility, speculative features | Nothing |
| `stdlib:` | Hand-written code the standard library already has | Name the function |
| `native:` | A dependency or code doing what the platform does | Name the native feature |
| `yagni:` | An abstraction with one implementation, config nobody sets, a layer with one caller | Inline it |
| `shrink:` | Same logic, fewer lines | Write the shorter form |

Examples:

```
L12-38: stdlib: a 27-line validator class. Checking for "@" takes one line; the real validation is the confirmation email.
L4:     native: moment.js added for one format call. Intl.DateTimeFormat, 0 dependencies.
repo.py:L88: yagni: AbstractRepository has one implementation. Inline it until a second one appears.
L52-71: delete: retry wrapped around an idempotent local call. No replacement needed.
```

End with one number: `net: -<N> lines possible.` If there is nothing to cut, write `Already minimal, ship it.` and stop.

**The scope is over-engineering only.** Correctness bugs, security holes and performance problems are **explicitly out of scope**; they belong in a spec or quality review. One assert-style self-test is the minimum this skill requires, so **never list it as deletable**.

This review only lists findings. Apply them only when asked.

## A test for a seam

To decide whether an abstraction deserves to exist, use the deletion test:

**Imagine deleting this module.** If the complexity disappears, it was only a pass-through, so delete it. If the complexity reappears in N callers, it is earning its place, so keep it.

**One adapter means a fake seam. Two make a real one.** If nothing actually varies across it, do not open a seam. A seam with a single implementation is speculative generality dressed as architecture.

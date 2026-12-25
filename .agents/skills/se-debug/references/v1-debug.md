> As of 2.1.0, `se-debug (v1)` is merged into `se-debug`. This file is the full text of the original skill, translated into English for this edition; the relative links were corrected after the move.

# Debug — The Debugging Loop

**Do not change code without a reproducible failure.** Changing by guesswork has two outcomes: it happens to work (you do not know why, so it will come back), or it does not (you now have two variables).

## The loop

```
1. Red      — build a loop that fails because of this bug
2. Shrink   — minimize it until only the necessary conditions remain
3. Guess    — propose one falsifiable hypothesis
4. Measure  — add instrumentation that tells whether the hypothesis is true
5. Fix      — fix the root cause, not the symptom
6. Green    — the loop turns green, and the regression test stays
```

**Finish each stage before entering the next.** Skipping stage 1 is the most common and the most expensive mistake.

---

### 1. Red

Build something that **fails every time**: a test, a script, or a sequence of commands.

"The loop is red" is a **binary, observable state**: it either fails because of this bug or it does not. That is more precise than "I more or less reproduced it", and here precision is everything.

If you cannot get to red, you do not yet know what the bug is. Go back and collect facts: which input, which environment, which version, and when it started.

For an intermittent failure, first find the conditions that make it fail reliably (order, concurrency, timing, data volume). If you cannot find them, first measure the reproduction rate (how many of 20 runs are red).

### 2. Shrink

Remove one thing at a time and keep it red.

If removing something turns it green, **that thing is a necessary condition**. Put it back and write it down.

What is left at the end is the **necessary and sufficient condition** for this bug. By the time this step is done, the hypothesis has usually surfaced on its own.

### 3. Guess

Write down **one** falsifiable hypothesis:

```
Hypothesis: <mechanism>.
If true, <some observable> will be <some value>.
If false, it will be <another value>.
```

**A hypothesis that cannot discriminate is not a hypothesis** ("it is probably a cache problem").

### 4. Measure

Add instrumentation to see that observable: logs, breakpoints, `print`, timestamps, state dumps.

**Look first, then change.** The output of this stage is a fact [confirmed], not a modification.

If the hypothesis is refuted, go back to stage 3 and write the next one. **Record refuted hypotheses**: they are material for a `dead_end` Lesson.

### 5. Fix

**Fix the root cause, not the symptom.**

A report names a symptom. Grep **every caller** of the function you are about to change. Fixing the shared function once is a smaller diff than patching every call site. Patching only the path named in the ticket leaves a sibling caller that is still broken.

After fixing, ask once: **which family does this bug belong to?** One wrong assumption breeds a whole family of traps.

### 6. Green

- The original red loop turns green.
- **The regression test stays**, placed at a seam confirmed by `se-design`, not wherever is convenient.
- A regression test that would not turn red for this bug is worth nothing (see Test That Cannot Fail in the full procedure of `se-spec-review`).

---

## The rule of three

**When you reach the third fix for the same bug, stop changing code.**

Do not keep trying. Instead:

1. State the thing you have been assuming all along that may be wrong.
2. **Go and gather external signal** (see below). Step 1 tells you what to read, which gives this step its direction.
3. Ask one diagnostic question (to a person, or to yourself).
4. **Write a Lesson** (`se-epiphany`). Something fixed three times will certainly come back a fourth.

### Gathering signal: a read-only pass

**Trying again with the same information is not a retry; it is the same call.** If you are still in the same place the third time, what is missing is usually not more attempts but facts from outside this codebase.

Start a **read-only** pass and look, in order, at: the relevant section of the official documentation → the actual source of the dependency (the copy installed on this machine, not the API you remember) → how a reference project using the same dependencies does it.

After reading all three, output three lines, and only then return to stage 3 to form a hypothesis:

```text
Root-cause candidate: <mechanism, falsifiable>                    [inferred]
Options: <A / B, and what each gives up>
Next step: <which stage to return to, and which observable to check>
```

**Without these three lines, the signal has not been gathered.** If you read for a round and the hypothesis did not change, it is as if you had not read.

Choose the isolation level by the criteria in `se-scheduling`: reading without writing the working tree → Thread (`thread-scout` suits "where is this thing" questions); reading that needs a clean context → Process.

## Anti-patterns

| Do not | Because |
|---|---|
| Change on a guess and watch as you go | Each change adds another variable |
| Rewrite it another way and try again when stuck | If the information has not changed, neither has the distribution of outcomes. Gather signal first |
| Change two places at once | Even if it works, you will not know which one did it |
| Add a `try/catch` to make the error disappear | That is not a fix; it moves the explosion further away |
| Add a `sleep` to turn a flaky test green | Wait on a condition, not on time |
| Fix only the path named in the ticket | The sibling callers are still broken |
| Declare completion without leaving a regression test | It will come back, and next time nobody will remember |

## Completion criteria

- There is a loop that **once turned red because of this bug** and is now green.
- The root cause is named, and the other callers of the same shared function have been checked.
- The regression test sits at a confirmed seam.
- If the rule of three was invoked, a Lesson has been written.

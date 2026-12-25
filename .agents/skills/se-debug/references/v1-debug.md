# Debugging: The Full Loop

**No reproducible failure, no code change.** Changing code on a guess ends one of two ways. Either it happens to work, you do not know why, and it will come back. Or it does not, and now you have two variables.

## The loop

```
1. Red      Build a loop that fails because of this bug
2. Shrink   Reduce it to the necessary conditions
3. Guess    State one falsifiable hypothesis
4. Measure  Add instrumentation that can tell true from false
5. Fix      Fix the root cause, not the symptom
6. Green    The loop turns green and the regression test stays
```

**Finish each stage before starting the next.** Skipping stage 1 is the most common mistake and the most expensive.

---

### 1. Red

Build something that **fails every time**: a test, a script or a series of commands.

"The loop is red" is a **binary, observable state**. It fails because of this bug, or it does not. That is more precise than "I think I reproduced it", and here precision is everything.

If you cannot make it red, you do not yet know what the bug is. Go back and collect: which input, which environment, which version, when it started.

For intermittent failures, first find what makes it fail reliably: ordering, concurrency, timing, data volume. If you cannot, measure the rate, such as how many of 20 runs are red.

### 2. Shrink

Remove one thing at a time and keep it red.

If removing something turns it green, **that thing is necessary**. Put it back and write it down.

What remains is the set of conditions this bug needs. By now the hypothesis has often surfaced by itself.

### 3. Guess

Write down **one** falsifiable hypothesis:

```
Hypothesis: <mechanism>.
If true, <some observable> will be <some value>.
If false, it will be <another value>.
```

**A hypothesis that cannot discriminate is not a hypothesis** ("it's probably the cache").

### 4. Measure

Add instrumentation to look at that observable: logs, breakpoints, prints, timestamps, state dumps.

**Look first, change later.** This stage produces a confirmed fact, not an edit.

If the hypothesis is refuted, go back to stage 3 and write the next one. **Keep a record of refuted hypotheses.** A dead end is worth writing down as a lesson.

### 5. Fix

**Fix the root cause, not the symptom.**

A bug report names a symptom. Search for **every caller** of the function you are about to change. One fix in the shared function is a smaller diff than one patch per call site, and patching only the path named in the ticket leaves a sibling caller broken.

After fixing, ask once: **which family does this bug belong to?** One wrong assumption produces a whole family of traps.

### 6. Green

- The original red loop turns green.
- **The regression test stays,** at an agreed test seam and not wherever was convenient.
- A regression test that would not go red for this bug is worth nothing.

---

## The three-strikes rule

**On the third attempt at the same bug, stop changing code.**

Do not keep trying. Instead:

1. Say out loud the thing you have been assuming that might be wrong.
2. **Get outside signal** (below). Step 1 tells you what to read.
3. Ask one diagnostic question, of a person or of yourself.
4. **Write a lesson.** Something that took three attempts will come back a fourth time.

### Outside signal: read, change nothing

**Trying again with the same information is not a retry. It is the same call.** If the third attempt has gone nowhere, what is missing is usually not another try but a fact from outside this codebase.

Start a **read-only** stretch of work, in this order: the relevant section of the official docs, the dependency's actual source as installed on this machine (not the API you remember), then how a reference project uses the same dependency.

Write three lines, and only then return to stage 3:

```text
Root cause candidate: <mechanism, falsifiable>          [inferred]
Options: <A / B, and what each gives up>
Next step: <which stage to return to, which observable to check>
```

**Without these three lines you have not gathered signal.** If you read for a round and the hypothesis did not change, it does not count.

If your tool supports subagents, a read-only one suits "where is this?" questions. If you need a clean context to think, use a separate session.

## Anti-patterns

| Do not | Because |
|---|---|
| Start changing code on a hunch and watch what happens | Every change adds a variable |
| Try a different wording when stuck | The information is the same, so the odds are the same. Get signal first |
| Change two places at once | If it works, you will not know which one did it |
| Add a `try/catch` so the error disappears | That moves the explosion further away. It does not fix it |
| Add a `sleep` to make a flaky test green | Wait for a condition, not for time |
| Fix only the path named in the ticket | The sibling callers are still broken |
| Declare it done without a regression test | It will return, and nobody will remember |

## Done when

- There is a loop that **was once red because of this bug** and is now green.
- The root cause is named, and other callers of the same shared function were checked.
- The regression test sits at an agreed seam.
- If the three-strikes rule applied, a lesson was written.

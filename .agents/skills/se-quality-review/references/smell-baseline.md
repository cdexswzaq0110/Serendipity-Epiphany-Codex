# Code Smell Baseline

The Standards axis always carries this baseline, **even when the repo has no written conventions at all**. It is the list of classic smells from the refactoring literature, plus three that I have run into repeatedly in practice.

These constraints bind it:

1. **The repo's explicit conventions always win.** If the repo endorses a practice, suppress it and do not report it, even if the baseline would flag it.
2. **It is always a judgment call**, never a hard violation. Say "possible Feature Envy", not "violates".
3. **Skip everything a tool already enforces** (do not repeat what the formatter, linter, or type checker can catch).

Read each entry as **what it is → how to fix it**. Compare it against the diff, not the entire codebase.

| Smell | What it is | How to fix it |
|---|---|---|
| **Mysterious Name** | The name of a function, variable, or type does not reveal what it does or holds | Rename it. If no honest name can be found, the design itself is still muddled |
| **Duplicated Code** | The same shape of logic appears in several hunks or files of this change | Extract the shared shape and call it from both places |
| **Feature Envy** | A method reaches into another object's data more than it uses its own | Move the method onto the data it envies |
| **Data Clumps** | The same few fields or parameters always travel together (a type wants to be born) | Wrap them in a type and pass that |
| **Primitive Obsession** | A primitive or string stands in for a domain concept that deserves its own type | Give the concept its own small type |
| **Repeated Switches** | The same `switch` / `if` chain on the same type recurs in the change | Replace it with polymorphism, or a map shared by both places |
| **Shotgun Surgery** | One logical change forces you to touch many files in the diff | Gather what changes together into one module |
| **Divergent Change** | One file or module is changed for several unrelated reasons | Split it so each module changes for only one reason |
| **Speculative Generality** | An abstraction, parameter, or hook added for a need the specification does not state | Delete it; inline it until there is a real need |
| **Message Chains** | A long `a.b().c().d()` path that the caller should not depend on | Hide the traversal behind a method on the first object |
| **Middle Man** | A class or function that mostly just forwards | Remove it and call the real target directly |
| **Refused Bequest** | A subclass or implementer ignores or overrides most of what it inherits | Drop the inheritance and use composition |

## Three extras (added by this project, from practice)

| Smell | What it is | How to fix it |
|---|---|---|
| **Silent Swallow** | Doing nothing after a `catch`, or logging one line and carrying on | Handle it explicitly or rethrow it. A swallowed error explodes somewhere far away in another form |
| **Phantom Config** | A setting was added, but only one value has ever been used and there is no second caller | Inline it as a constant, and open it up when a second real need appears |
| **Test That Cannot Fail** | The test asserts a mock's return value, or asserts something always true | Make it compare against real behavior. A test that cannot turn red is worse than no test |

The last one matters most: the Standards axis checks not only whether tests exist, but **whether the tests can actually catch wrong behavior**.

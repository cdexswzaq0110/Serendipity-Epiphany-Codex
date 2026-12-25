# Code Smell Baseline

The Standards axis always includes this baseline, **even if the repo has no written standards**. It is the classic list from the refactoring literature, plus three smells met repeatedly in practice.

Three constraints apply:

1. **The repo's written standards always win.** If the repo accepts a practice, do not report it even when the baseline would.
2. **It is always a judgement call,** never a hard violation. Write "possible Feature Envy", not "violates".
3. **Skip anything tools already enforce.** Do not repeat what the formatter, linter or type checker catches.

Read each row as **what it is, then how to fix it**. Compare it with the diff, not the whole codebase.

| Smell | What it is | Fix |
|---|---|---|
| **Mysterious Name** | A function, variable or type whose name does not reveal what it does or holds | Rename it. If no honest name comes to mind, the design itself is still unclear |
| **Duplicated Code** | The same logic appears in several hunks or files of this change | Extract the shared part and call it from both |
| **Feature Envy** | A method uses another object's data more than its own | Move the method to the data it envies |
| **Data Clumps** | The same few fields or parameters always travel together | Wrap them in a type and pass that |
| **Primitive Obsession** | A primitive or string stands in for a domain concept that deserves a type | Give the concept its own small type |
| **Repeated Switches** | The same `switch` or `if` chain on one type appears repeatedly | Use polymorphism or one shared map |
| **Shotgun Surgery** | One logical change forces edits to many files | Gather what changes together into one module |
| **Divergent Change** | One file or module changes for several unrelated reasons | Split it so each module has one reason to change |
| **Speculative Generality** | An abstraction, parameter or hook added for a need the spec does not mention | Delete it. Inline until a real need appears |
| **Message Chains** | A long `a.b().c().d()` path the caller should not depend on | Hide the walk behind one method on the first object |
| **Middle Man** | A class or function that mostly forwards | Remove it and call the real target |
| **Refused Bequest** | A subclass or implementer ignores or overrides most of what it inherits | Drop the inheritance and use composition |

## Three more from practice

| Smell | What it is | Fix |
|---|---|---|
| **Silent Swallow** | A `catch` that does nothing, or logs one line and carries on | Handle it explicitly or let it propagate. A swallowed error explodes later, somewhere else, looking like something else |
| **Phantom Config** | A setting with only one value ever used and no second caller | Inline it as a constant until a second real need appears |
| **Test That Cannot Fail** | A test that asserts a mock's return value, or something always true | Compare it with real behaviour. A test that cannot go red is worse than no test |

The last one matters most. The Standards axis asks not only whether tests exist but **whether they can catch wrong behaviour**.

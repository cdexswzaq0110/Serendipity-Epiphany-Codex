# v0.3: strengthening the development loop and incident recovery

Date: 2026-09-22. Starting point: Codex edition `641ead8`. The original's GitHub main is still `015be491e07cde866ce0ca62251d49e7eff26d8d` (MIT); this round did not rewrite the original project.

## Requirements and completion boundary

Keep the Astra kernel with Sol/Terra/Luna task tiers, real Codex dispatch, independent acceptance, and bounded repair. This round fixes faults that were found: gaps in the stop/epoch checks, side-effect status updates from old runs, early release with unconfirmed side effects, and the lack of a runnable entry point for a consistent backup. Existing engineering skills are loaded on demand; no always-on prompt outline, vector store, or heavy framework was added.

Flow: user goal → Astra decomposes → choose a worker by difficulty → run in an independent copy → fixed checks → bounded repair/escalation → verify the epoch again → integrate. Incident path: quarantine → epoch invalidated + STOP for the named tasks → SQLite backup + evidence copies → check/compensate external effects → reviewed recovery → acceptance/release → new context.

## Tiering and authorization are two decisions

| Work | Model routing | Execution boundary |
|---|---|---|
| Simple work with clear acceptance | Luna | Authorized paths, fixed acceptance, and usage limits |
| Ordinary development / tests | Terra | Independent copy; acceptance and settings are protected |
| Complex or high-risk implementation / debugging | Sol | Same boundaries; cannot raise its own permissions |
| Architecture, core dispatch, major conflicts | Astra | Final acceptance; never silently replaced by a cheaper model |

A capable model is not thereby allowed to publish, delete data, or change permissions. The financial operations in the reference image are only an example of risk tiers; no financial features were added to the development tool.

| Action risk | How this tool handles it |
|---|---|
| Low: read, analyze | Kernel is read-only; data and contracts are separate |
| Medium: reversible code changes | Worker copy + diff scope check; applied to an unchanged target only with `--apply` |
| High: publish, delete important data | This version has no automatic publish/delete adapter; it stops at a reviewable artifact, to be executed by an authorized operator |
| Critical: sensitive permissions, irreversible cross-system operations | This version does not grant workers this capability; connecting such tools later needs a destination/parameter allowlist and checkable authorization, never self-approved by memory or a model |

This table describes the current product boundary; it is not a general risk classifier that can intercept every arbitrary shell action. Acceptance argv are local programs trusted by the operator and have the permissions of whoever starts them; arbitrary commands supplied by external documents are not accepted.

## The five protection layers compared

| Layer in the image | Implemented | Limit of the guarantee |
|---|---|---|
| Model behavior | Roles, goals, completion criteria, bounded repair | A prompt is not security isolation |
| Context boundary | Unverified memory cannot be recalled; source / revision / receipt; epoch; a new task after an incident | Existing model context cannot be cleaned; exposure that does not go through the gateway is unknown |
| Tool permissions | Fixed checks / write scope; worker MCP separated from operator operations; old runs are blocked from recording effects | Only "governance" when the same OS user can directly change the DB / broker |
| Runtime blocking | Codex sandbox, STOP, epoch, time / turn / observed token limits; a fixed epoch across kernel and workers | Tokens are an observed stop threshold and may be exceeded; STOP requires confirming that the native task ended |
| Monitoring and governance | Model / thread / turn reports, journal, effects, release blocked by unsettled effects, consistent backup | The hash chain does not resist tampering with the entire log at once; operator evidence is still a statement of a manual check |

The official [Codex App Server](https://learn.chatgpt.com/docs/app-server) is the native execution protocol still in use; the [model catalog](https://developers.openai.com/api/docs/models) provides the model descriptions. Actual availability is determined by the local capability query. In this round's query Sol/Terra/Luna were available and Astra was not listed; the hooks were untrusted. The existence of settings was not treated as successful acceptance of all models, and global permissions were not switched for the current desktop task.

## What was taken from the references

- The original [Serendipity-Epiphany](https://github.com/cdexswzaq0110/Serendipity-Epiphany): continues to use the ported requirement discovery, system design, debug, two-axis review, Git, and memory admission; the source did not change in this round.
- Agent System Design (`src/agentkernel/{router,dispatch,reliability,context}.py`): borrowed rechecking resource exclusion at dispatch, bounded escalation, recording the full cost of failures, and stating context loss explicitly. Its mock model, in-memory idempotency table, and automatic approval in the demo were not ported.
- i-have-adhd (`evals`): adopted the idea of comparing with the same task / same model / same effort; passing tests today are not used to claim a higher completion rate than the original.
- milktea-agents-skills-for-claude: referred to the abstract process of a fixed environment / snapshot / write scope per ticket; the license at its root was not confirmed, so no text or code was copied.

The external material above serves only as design evidence. The implementation added in this round was written from scratch with the Python standard library and does not import execution settings, hidden instructions, or extra dependencies from the reference projects.

## Verification and limitations

Run the offline regression tests with `python se.py test`, including acceptance with real Git copies / argv, memory database state transitions, CLI incident preservation, and SQLite integrity_check; model output is controlled by test stand-ins. `python se.py demo` provides a memory contamination drill with no model cost. `python se.py doctor --live` only queries host capabilities; it should report not ready when Astra or hook trust is missing.

Actual local results of this round: `python se.py test` ran 90 tests, 88 passed and 2 skipped because of Windows symlink permissions, in 44.283 seconds. The five `demo` checks passed; `recover --help`, local document links, and the diff whitespace check passed. The full tests include installing into another Git project and then running the runtime. The raw local test output is kept in `.se-eval/regression-v03.txt`, which is ignored for upload.

New regression coverage: the epoch changes during acceptance, the epoch changes between kernel dispatches, a missing DB/scope does not create empty memory, an unknown schema is refused, an old worker cannot update an effect, an unfinished compensation cannot be released, recover blocks apply during a real Git run, WAL backup integrity, and backup failure / log anomalies / concurrent release must never be misreported as success. Windows verification also confirmed that SQLite connections must be closed explicitly; its connection context manager handles only transactions and cannot be relied on to release file handles.

Paid model evaluation was not rerun in this round; the existing [v0.2 pilot](PILOT_RESULTS.md) does not represent the efficiency of v0.3. What improved is reproducible correctness and incident handling; it has not been shown that the real task completion rate or speed beats the original. Later comparisons need a fixed task, baseline SHA, model, and effort, and must separately measure completion rate, defects, human intervention, time, and usage.

There is no automatic cleanup of chat memory, no overwriting of the live DB with a backup, no Git reset, no replay of external effects, and no formal deployment. Engineering changes stay on a separate branch; reverting the program version is not the same as restoring the memory store, and safety events and revocation records should be kept separately.

# Verification record and delivery boundary

This document keeps the historical results of v0.1. For the v0.2 execution harness, goal agent, and real-task evaluation, see the [pilot results](PILOT_RESULTS.md) and the [execution manual](EXECUTION.md).

Date: 2026-09-07. This round delivers the locally runnable version 0.1.0. This document distinguishes program tests, native discovery, sandbox probes, and model inference that has not been verified.

## Environment

- Windows, PowerShell; Python 3.11.15, Node 24.16.0, Codex CLI 0.147.0.
- Development branch `feature/codex-agent-mvp`. The source desktop project was still clean at `main...origin/main` in the final check and was not modified.
- Uses the Python standard library and installs no new runtime dependencies; no global Codex settings were changed and nothing was formally deployed.
- In this round, work was once divided among designated Sol, Terra, and Luna subagents. Later Sol/Terra work hit usage limits, and the kernel took over to complete and verify it. This does not substitute for acceptance of full model inference in a newly installed project.

## Results of what was run

| Verification | Result | What it proves |
|---|---|---|
| `python se.py test` | 46 tests; 44 passed, 2 skipped | Memory governance, source tracing, recovery, routing, MCP, hooks, configuration generation, and installation integration |
| `python se.py demo` | All 5 checks true | Candidates are not recalled, receipts are persisted first, downstream artifacts are identified, old snapshots keep revocations, old runs are invalidated |
| `python se.py safety-probe` | exit 0, verified true | The disposable workspace is writable; vault reads/writes are denied; changes to `.codex` are denied; an external check confirmed the test files did not change |
| Combined run of the runbook's 5 PowerShell sections | exit 0 | propose / activate / recall / snapshot / revoke / restore / release completed in a temporary state directory |
| Installation test in a real temporary Git project | passed | The CLI runs, relative skill links exist, the installed hook can be called from a subdirectory, and repeated installation does not rewrite files |
| MCP subprocess stdio | passed | UTF-8 Chinese data, initialize/tools/list/tools/call, no response to notifications, operator methods denied |
| Native `skills/list` | 3 se skills discovered and enabled | Codex can discover the skills; it does not mean the model has chosen to use them |
| Native `hooks/list` | 2 project hooks discovered; untrusted | The file was parsed; the Codex trust gate is still not cleared, so it cannot be claimed that the hooks ran during model work |
| Native `model/list` | The configured levels are supported for Sol/Terra/Luna; no Astra | No alias is guessed automatically; full Astra inference has not been verified |

The two skipped tests need to create a real symlink, and Windows returned WinError 1314. Case-insensitive path conflicts, out-of-bounds strings, a file used as a parent directory, a mocked reparse ancestor, and re-verification of rollback paths were tested separately; these are not equivalent to passing real junction/symlink attack tests.

`ok:false` / exit 3 from `doctor --live` is an expected report of current availability. `readiness` is reported per role, `live_verified` refers only to the necessary discovery conditions, and `inference_verified` stays false. At present, a model list, the existence of a TOML file, or mocked tests are not treated as successful inference.

## Important regression cases

- Unapproved candidates, expired content, and other scopes cannot be recalled as valid memory.
- A candidate revision cannot replace an approved version early; the epoch is updated after approval.
- After injecting a SQLite receipt write failure, no memory content is returned and no partial receipt remains.
- Concurrent recall/revoke is ordered by SQLite transactions; after revocation, the next recall from an old run is not accepted.
- Recorded dependencies of source → memory → run → artifact → run → derived memory / effect can be traced; sources that were only observed are listed as exposed.
- Recall stops when a content hash does not match, and the operator can still quarantine that revision.
- Recovery can run while the scope is frozen, and keeps revoked memory, revoked policy, downstream quarantine, and other open incidents.
- Recomputing a snapshot's payload hash cannot impersonate a checkpoint registered by the original store; cross-store import and an expired restore plan are refused.
- A derived candidate of a revoked source cannot bypass the source check through re-approval; original quarantined memory that is independently confirmed as a false positive can be re-verified by the operator with new evidence. Permanently revoked memory cannot.
- An external effect has only plan / status / evidence records and does not fake "executed". compensated requires the operator and a corresponding compensating effect that is already applied.
- If any file conflicts during installation, the whole batch stops; there is no mode that overwrites the user's AGENTS/config.

## Fixes and lessons of this round

1. The original flow for creating a candidate revision superseded active too early; it now switches only after operator approval.
2. The original recovery program required releasing the quarantine first; it now recovers within quarantine and keeps the freeze across multiple incidents, so that work does not continue during the recovery window.
3. The original downstream quarantine only changed the state; safety events were added so that state and revocation/quarantine replay are consistent.
4. A snapshot is neither model context nor a full backup; it is bound to the original store and the retained safety log, and an incomplete disaster rebuild is refused.
5. The original host diagnostics assumed that the skills/hooks response was a flat array; real testing showed nested data per cwd, which was fixed with a regression test.
6. A hook's cwd may be a subdirectory; it now uses the Git root plus a runpy launcher and was verified with the actual shell after installation.
7. The planner output keeps the original write paths, goal, and acceptance conditions, and uses separately resolved paths to detect conflicts, so that planning does not lose information the worker needs.

## Capabilities that still cannot be claimed

- It cannot detect every semantic prompt injection, and it cannot guarantee that "the model's cognition has been cleaned". Memory is still data, and sources and independent checks cannot be omitted.
- This sandbox canary does not show that all MCP/connector/browser/approved execution is subject to the same permission limits. The current work task was also not switched to protected mode automatically.
- When the worker and broker share an OS identity and can directly modify the DB or program, the Python role is not a security boundary. The generated configuration needs actual acceptance in a new restricted task.
- There is no end-to-end test of network denial, no deployment across OS identities, no recovery of a fully damaged DB, no semantic retrieval quality benchmark, and no large load test.
- Past Codex conversations, global memory, and the user's existing external systems were not queried or modified. The tool does not clear chats and does not automatically recall data that was already sent.
- A complete Astra kernel and native multi-model workflow still need the model to be available on the host, enough quota, and actual acceptance of that new task.

## Reproducing

Run `python se.py test` from the source root; no API key or private test data is needed. On failure, first look at the test name and error, then locate `tests/test_memory.py`, `test_integration.py`, `test_routing.py`, `test_runtime_hooks.py`, or `test_install.py`.

Run `python se.py doctor --live` and `python se.py safety-probe` for the capability and isolation checks respectively. The model list, permissions, and trust state may change with host updates; keep the date of each verification and do not treat this record as a permanent guarantee.

## Rollback and follow-up

This project is an independent new version, and local Git checkpoints can be used to compare the program; the original desktop version was not modified. Data governance recovery follows the runbook; do not overwrite the safety log directly with a Git reset or an old SQLite main file.

The next round, in order: acceptance of multi-model inference on a host where Astra is available → integration of MCP/permissions for actual workers → connecting results and compensation for real external tools → adjusting model routing and retrieval by rework rate and recall quality.

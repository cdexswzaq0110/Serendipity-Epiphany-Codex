# Execution tools and the goal agent

Requires Python 3.11+, Git, and a Codex CLI that is signed in with models available. All Python code uses only the standard library. `run`, `agent`, and `benchmark` consume Codex account usage; `plan`, `test`, and `report` do not call a model.

## Two entry points

- **Harness: `run`** accepts a task manifest that is already broken down, and performs dependency scheduling, real dispatch, scope checks, fixed acceptance, up to three attempts, serial integration, and acceptance after integration.
- **Agent: `agent`** accepts a goal, an authorized scope, and fixed acceptance. The kernel actually reads the working tree, and the model decides `dispatch / done / blocked`; tool results become the next round's observations. `done` must still pass external verification. It is a model decision loop built on the harness, not a fixed script renamed "agent".

Codex's native execution capability is provided by the [app-server thread/turn API](https://learn.chatgpt.com/docs/app-server). The Python side coordinates several native work tasks, each with its own local Git copy; there is no need to turn every internal piece of work into a separate project in the Codex app sidebar.

## Start running

The target must be a clean local Git repository with at least one commit. This makes the initial state, dependency inputs, and patches reproducible. Existing uncommitted changes are left as they are, and the command reports a block. Save your existing changes through your normal workflow first, then run.

```powershell
# Windows PowerShell: from the tool's source root, against a specified clean Git project
python se.py run --project C:/work/my-project --json C:/work/task.json
python se.py agent --project C:/work/my-project --json C:/work/goal.json
```

By default, output goes to `.se-state/run-<id>/` or `agent-<id>/`, containing the input contract, `events.jsonl`, `report.json`, isolated copies, each task's patch, and the final `result.patch`. A successful run means that the copy completed integration and the fixed checks passed. To apply the result to the target, add `--apply` to the command; the target must still be at its original HEAD, clean, and without a stop signal. After applying, the diff is left uncommitted; nothing is pushed or deployed automatically.

When installed into another project, the entry point is `python .se-codex/se.py` with `--project .`. The source version has a [run example](../examples/run.json) and a [goal example](../examples/goal.json); the examples use this project's module paths and fixed validators, and apply to a baseline copy of this project.

## Input contract

A task keeps the `plan` fields `id / goal / kind / complexity / risk / uncertainty / write_paths / depends_on / acceptance` and adds `verify` (a list of check IDs). The manifest's `checks` define `{id, argv, timeout_seconds}`, and `integration_checks` defines which checks run at integration. Commands are executed directly as argv, not through a shell; `{workspace}` and `{python}` are replaced with the actual root directory and the current Python.

These verification commands are local programs authorized by the operator and have the OS permissions of whoever started this tool; do not run a manifest from an unknown document. A worker can see the acceptance commands but cannot rewrite the acceptance list held by the main program. `tests/` is protected by default; if a task needs to add tests, you can specify `protected_paths` precisely in a reviewed manifest and keep a separate acceptance script. No test can fully prove the absence of defects, and the acceptance coverage is still decided by the operator.

The agent's goal contract uses `goal / acceptance / write_paths / checks / integration_checks`. The kernel can only choose existing check IDs and subpaths within the authorized scope; it cannot add acceptance commands or expand permissions. Important state is kept in the outer layer and does not depend on instructions in long-term memory.

In each round the agent atomically writes `agent_state` to the existing `report.json`: goal ID, Git baseline, bound memory epoch, current round, verified task IDs, patch hashes, check result summaries, and remaining calls / observed tokens / time. `python se.py report --run <agent directory>` can show the latest checkpoint during execution; full check output stays in the report/journal, and in the next round the kernel receives only structured state, check IDs, and pass/fail, not raw tool output treated as new instructions. This state is for tracking; it does not prove that the model's factual judgments are correct, and it is not a source of permissions.

If the same dispatch has failed twice in total within one agent run, a third proposal with exactly the same task content is blocked before it is dispatched again. The kernel may propose a new strategy that differs in substance, but it is still bound by the original limits on rounds, model calls, time, and tokens. This mechanism deduplicates by the exact content of the task contract; it is not a classifier that recognizes every semantically identical strategy. When the program is interrupted it only keeps the evidence; it does not provide automatic resume or replay external effects.

## Models and limits

Ordinary dispatch reads the native role settings in `.codex`. After the first failure, a fresh context carries the observed verification errors; the third attempt may escalate Luna → Terra, Terra → Sol, or Sol → Astra. There are at most three attempts, and unavailability, usage limits, required approval, out-of-scope writes, or rewritten Git history are not treated as program errors to retry indefinitely. Escalation events and actual host responses are recorded separately.

The agent kernel defaults to Astra. If the host catalog does not list it, the entry point returns `blocked`; there is no automatic alias or downgrade. For a simple demonstration or an explicit model comparison you can specify `--kernel-model gpt-5.6-luna --kernel-effort low`; the report lists this setting explicitly, and it cannot be called an Astra acceptance.

`max_model_calls` is the limit on turn starts that the outer layer can count; within each Codex turn there may still be several underlying model/tool round trips. `max_seconds` is checked while waiting for RPC, waiting for tools, and at scheduling boundaries; interruption and process cleanup add a short delay. `max_tokens` is a **stop threshold applied after usage is received**, not an exact billing cap. Inference in progress, parallel workers, and the last usage report may exceed the threshold. Without a usage report, success is not accepted and the next call is not started. Cached input is listed separately; cumulative tokens must not be read directly as money.

## What the records can prove

Each run keeps the requested model/effort, host thread settings, reroutes, thread/turn IDs, native usage, tool item types and exit codes, external check output, repairs, elapsed time, and the integration patch hash. The model's private reasoning is not saved; tool commands are recorded only as a digest hash, while final text and verification output may contain project content, so protect local state according to your project's data rules.

`provider_inference_model: null` means that the native protocol does not provide a separate underlying inference identity. The host's model setting plus reroute events are usable evidence and must not be passed off as proof of the underlying weights. The journal hash chain can detect accidental edits; when the same OS user can change the program or the whole log, it is not a tamper-proof external audit service.

## Stopping and contamination

```powershell
# Windows PowerShell; replace the path with the run directory actually reported
python se.py report --run C:/work/state/run-id
python se.py stop --run C:/work/state/run-id
```

`stop` writes a STOP signal; the transport asks to interrupt the native turn, and new dispatch and apply are prevented. A run that was interrupted, timed out, asked for input, or lost contact cannot be replayed automatically. `report` only reads records; if the main program was forcibly terminated, a final record of running means that it did not finish. You must first check the copies and the native execution state, then create a brand-new run with a new contract.

A manifest can attach `memory: {db, scope}` to bind an existing memory store. The supervisor checks frozen/epoch at the start, while waiting for tools, at dispatch, and at integration boundaries; on contamination, revocation, or a memory change it discards the old context and stops integration. This entry point currently does not automatically recall or write long-term memory, so that unknown memory is not slipped into the kernel. Sources / candidates / receipts / recovery still go through the gateway described in the [memory runbook](MEMORY_RUNBOOK.md). A contaminated native chat is not "washed clean" by the program.

v0.3 normalizes the DB path and saves it in the execution contract; monitoring only reads an existing scope, and a missing database or scope causes a refusal to run instead of automatically creating empty memory. Agent dispatch also always passes `memory.expected_epoch`, so that a child run does not take memory that changed between dispatches as its new baseline. Stop/epoch is checked again after fixed acceptance and before the patch is accepted, and this also applies when only a patch is output by default. To preserve an incident, use `recover --db ... --scope ... --json ... --run ...`; details and a runnable example are in the memory runbook.

Workers use workspace-write and the kernel uses read-only, and interactive approval is refused. Enumerable MCP servers, apps, web, and remote plugins are turned off in the configuration of this call only, without modifying the account's global settings. These are protection layers of a local program, not a general isolation guarantee against malicious programs. In particular, the write scope is accepted by diff, not by an OS path ACL; highly sensitive data still needs a dedicated permission profile or a separate OS identity.

## Verification

`python se.py test` runs only deterministic regression tests. The executor tests use real Git copies and independent Python checks, and the model stand-in only controls the result; for native inference acceptance, see the [benchmark guide](BENCHMARK.md) and the actual result documents. When a test fails, look at the named test, the stderr of the fixed check, and the run report, rather than prompting the model again to guess the cause.

# v0.2: closing the execution loop and the goal agent

## Goal and completion criteria

Connect the verified memory governance harness into a tool that can actually execute. Deliver five on-demand engineering skills, a Codex app-server executor, checkable task records, bounded repair and integration, a goal agent driven by model decisions, and same-task evaluation. Real inference, mock regression tests, and capability queries are labeled separately; an unavailable model or insufficient quota does not count as success.

## Scope by stage

1. `.agents/skills/`: port discovery, system-design, debug, two-axis-review, and git. Keep the useful decision criteria of the original, and remove Claude-specific tool names and duplicated always-on rules.
2. `src/se_codex/execution.py`, `runtime.py`, `cli.py`: Codex native thread/turn interface; execution records; isolated Git checkout; dependencies and write scope; external verification; at most two repair rounds and explicit escalation; serial integration and verification after integration.
3. `src/se_codex/agent.py`: user goal and acceptance manifest → model observation/decision → dispatch → receive tool results → decide again. The kernel defaults to Astra; no other model is substituted under its name. Model comparison is possible only when the operating entry point explicitly specifies a model.
4. `src/se_codex/benchmark.py`, `examples/`, `tests/`, documents: fixed tasks, starting commit, validators, and resource limits; compare workflow differences with the same model, then compare models with a fixed workflow. Keep failed and unavailable results.

## Data and flow

```text
goal / task manifest (authorized by the user)
→ schema, path, DAG, and model capability checks
→ run journal + isolated integration checkout
→ native Codex worker threads (parallel, each with its own checkout)
→ host model/usage/tool events + work results
→ write scope, fixed acceptance commands, diff check
→ bounded repair or explicit escalation
→ apply patches serially, verify again
→ verified patch; applied to an unchanged target working tree only when apply is specified
```

The journal records the requested model, host-reported model, reroutes, thread/turn IDs, usage, verification results, time, repairs, human intervention, and integration results. A host report is not cryptographic proof of the identity of the underlying weights. "Tests passed" in the model's final text must not be treated as external verification.

The agent is a model-driven decision loop; the harness is the boundary of state, tools, permissions, acceptance, and resources. Both share the executor, and the harness CLI remains usable on its own.

## Verification and boundaries

Use stdlib unittest to verify real Git isolation, the DAG, parallelism, blocking on failed dependencies, bounded repair, model mismatch, timeouts, out-of-scope writes, acceptance that a worker cannot rewrite, integration conflicts, and agent stop conditions. Acceptance of small-scale real Codex execution is recorded separately. The evaluation reports only observable data; a small sample cannot imply that all projects become faster or have fewer defects.

Keep the v0.1 checkpoint `dcb1891`; this round is on `feature/agent-execution`. Do not change the desktop original, do not change global Codex settings, and do not push or deploy. Execution artifacts contain no credentials and go to a dedicated state directory; interrupted external operations are not replayed automatically. On memory contamination, stop new dispatch and switch to a new context while keeping the old journal; it must not be claimed that the host's conversation history was cleared.

## Implementation record

Five engineering skills and `run / agent / benchmark / report / stop` are implemented. Of 72 tests, 70 passed and 2 were skipped because of the Windows symlink environment; the goal-agent run with a real Luna kernel + Terra worker succeeded. Native CLI 0.147.0 still does not list Astra, and the hooks are still untrusted; these limitations remain stated explicitly. Defects found by acceptance and engineering review, native models/usage, the trial matrix, and the items adjusted on the evidence are all recorded in [PILOT_RESULTS](PILOT_RESULTS.md). No third-party dependencies were added.

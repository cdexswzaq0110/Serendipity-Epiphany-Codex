# Serendipity — Epiphany Codex: implementation plan

Date: 2026-09-07. This document keeps the original design and acceptance goals. The user later authorized "I leave it entirely to you" and asked to continue to completion, and the local version has been implemented; for the actual commands, rely on the [README](../README.md) and the [runbook](MEMORY_RUNBOOK.md), and for measured results see [EVALUATION](EVALUATION.md). The file names/APIs of the original design below and the full protection goals of P3 have not all been implemented.

Implemented in this round: P1 native roles, short skills, router, and batched dispatch contracts; P2 SQLite gateway, fixed worker MCP, and admission/receipt/tracing/quarantine/recovery/effect records; P3 hook diagnostics, a permission configuration generator, and a disposable Windows sandbox probe; P4 a project installer that does not overwrite. It uses the Python standard library, with no web UI, vector store, Docker, or CI.

Explicit differences from the original specification: snapshots are limited to the original store and safety log, with no cross-DB disaster rebuild; external compensation records and manual checks are available, but nothing is executed automatically for tools that are not connected; Astra is missing from the local list, the hooks are not yet trusted, and full native multi-model inference and full tool isolation of actual workers still await acceptance in a suitable environment. These limitations are not reported as passed.

## 1. PRD: goal, users, and completion criteria

Provide a reusable development agent for developers who use Codex Desktop / CLI: Astra is responsible for the kernel, system planning, and dispatch; Sol, Terra, and Luna are dispatched by difficulty to handle independent subtasks in parallel; and project memory is traceable, revocable, and recoverable.

Core scenarios:

1. A developer raises a feature or bug; the kernel defines completion criteria and scope, dispatches, verifies, and delivers after corrections.
2. Routine work uses a lower model tier; difficult, sensitive, or cross-module work uses a higher tier, and the reason for escalation is recorded.
3. External documents and past lessons are first isolated as candidates when they enter memory; trusted sources and the verification process are traceable.
4. When a memory is found to be wrong, the tasks and results that touched it can be found, further spread stopped, and work restarted from a trusted state.

Full completion criteria of the first version: native model division of work can actually start; at least one parallel development scenario passes acceptance; the memory contamination drill covers admission, recall, revocation, downstream impact, and old snapshot recovery; every operation the system did not observe is explicitly marked unknown.

Not included initially: a self-built chat UI, a vector store, a knowledge graph service, unlimited self-rewriting, a full rewrite of the original project, Docker, CI/CD, or formal deployment. These do not affect the main flow above and are not introduced first.

## 2. Judgments and trade-offs before starting

- Real problem: the current Codex entry point does not provide native Codex dispatch; memory is checked only before a commit, and there is no complete usage record.
- Minimal solution: use Codex's existing skills / custom agents / hooks; write Python standard library code only for memory and verification logic that must run deterministically.
- Compatibility: the new version writes only to the current target workspace. The source project stays as it is; keep the source license and a note on the adaptation. Global Codex settings, existing tasks, and user memory are not within the port's write scope.
- Adopt the short instructions, on-demand loading, clear completion criteria, and stopping points from the image; do not treat the product architecture or author attribution in the image as verified facts.

## 3. SA: data and operation flow

```text
User requirement
  → kernel: confirm goal / success criteria / authorization boundary
  → task contract: dependencies, write scope, model, acceptance
  → give only the trusted instructions and sourced data needed this time
  → Sol / Terra / Luna subagents
  → artifacts + scope of changes + reproducible verification evidence
  → kernel integration / necessary review / acceptance
  → result; experience worth keeping first becomes a memory candidate
```

Data ownership: the user owns requirements and authorization; the kernel owns dispatch decisions; a worker owns the change scope assigned to it; the memory gateway manages versions, admission, retrieval, and revocation; the human operator holds the authority for releasing quarantine and for sensitive recovery.

Three kinds of data stay separate:

- **Instructions and policy**: compact AGENTS / agent config / reviewed skills; a normal worker does not rewrite itself.
- **Memory data**: source, facts, evidence, applicable scope, invalidation conditions; not automatically promoted to instructions.
- **Execution evidence**: task ID, model, memory revision, tests, result version; hidden reasoning content is not saved.

## 4. SD: minimal architecture

```mermaid
flowchart TD
    U[User] --> K[Astra kernel]
    K --> R[Task contract and model choice]
    R --> L[Luna: simple bounded work]
    R --> T[Terra: ordinary implementation and tests]
    R --> S[Sol: difficult implementation and review]
    L --> V[Acceptance and integration]
    T --> V
    S --> V
    V --> K
    K --> G[Memory gateway]
    G --> C[Candidate / active / quarantined / revoked versions]
    G --> E[Usage receipts and derivation]
    E --> I[Incident investigation and recovery plan]
    I --> U
```

Codex is responsible for the actual model calls and the subtask lifecycle; the repo does not pretend to be able to call `collaboration` or `mcp__codex_app` tools directly, which exist only in this chat environment. If independent automatic dispatch is needed later, use the checked App Server interface separately, and do not write against private UI endpoints.

A new context isolates only the conversation; a worktree isolates only changes; the OS identity, sandbox, and available tools determine real access. The three cannot replace each other.

## 5. Model routing and parallel strategy

| Role / difficulty | Model | Starting reasoning | Typical work |
|---|---|---|---|
| kernel, system design, core dispatch, ruling on major conflicts | `gpt-6-astra` | high; raised to the level the host supports only for the hardest work | PRD / SA / SD, task splitting, security boundaries, direction |
| High difficulty | `gpt-5.6-sol` | high | Cross-module changes, tricky debugging, memory and recovery logic, security review |
| Ordinary | `gpt-5.6-terra` | medium | Implementation with a clear specification, tests, routine analysis |
| Simple | `gpt-5.6-luna` | low / medium | Search, inventory, formatting, small explicit changes that can be verified mechanically |

Luna can handle low-risk small changes and is not barred from writing just because the model is smaller; but when permissions, secrets, data deletion, recovery, or rule changes are involved, at least Sol handles it, and major decisions go back to the kernel.

Routing considers four things: ambiguity of the requirement, span of dependencies, impact of errors, and difficulty of verification. It must not look only at prompt length, file count, or keywords.

```text
If kernel / architecture / major ruling → Astra
Else if high risk, cross-module, or hard to reproduce → Sol
Else if the goal is clear, the impact small, and verification simple → Luna
Otherwise → Terra
Before dispatch, check that the host supports model + reasoning
```

Execution contract:

- Set the subagent model and reasoning explicitly, with Terra as the default submodel, to avoid everything accidentally inheriting Astra.
- Record the requested model, the actual configuration reported by the host, the reason for the choice, retries, and acceptance results; write unknown when there is no actual information.
- On the first occurrence of a failure, fix it from evidence; if it still fails the second time, stop that path, and the kernel reports the root cause and options. Escalating the model does not reset the failure count or secretly extend the work.
- When a model is missing or quota is insufficient, report the available options; do not silently escalate everything to Astra. If price and balance are unknown, do not produce a fictional cost.
- Initial limit: 3 parallel subtasks, matching the current host capacity; do not dispatch just to fill slots. Run read-only and disjoint work in parallel first; serialize shared schemas, lockfiles, and Git writes.
- Every subtask that writes lists its write scope, and the diff is checked after output; a scope declaration is a collaboration constraint and not security isolation unless paired with a filesystem policy.
- Every brief provides the goal, necessary inputs, scope, dependencies, acceptance, stop conditions, output format, and memory receipts. Do not casually inherit an entire unrelated conversation.
- Ordinary continuation can use the original subtask; for contamination incidents, invalid contexts, or a needed model change, use a new clean brief and follow the host's current history-fork limits.

## 6. Skills and always-on instructions

First-round capability converges on three entry points:

1. `se-kernel`: planning, difficulty tiers, dispatch, acceptance; details of debug, review, and handoff go into references as needed.
2. `se-memory`: record candidates, retrieve, verify, invalidate; actual data operations go through the gateway.
3. `se-recover`: quarantine, impact reports, recovery, and drills when contamination is found.

The root AGENTS keeps only requirement boundaries, task ownership, verification principles, the entry point for model division of work, and the rule that memory cannot change policy. Detailed workflows such as PRD / SA / SD, ML, databases, and deployment are not all kept always on.

Keep one source for each piece of information: models in the agent config, processes in the corresponding skill, and state in the database. The README no longer manually maintains capability counts that easily go stale.

## 7. Memory data structure

Start with Python `sqlite3`, adding no ORM, vector database, or LLM framework. Indexes are rebuildable data; exact sources and usage records must not be inferred from similarity.

| Data | Minimum fields and responsibility |
|---|---|
| source receipt | source_id, scope, source kind, locator, source version/hash, time obtained; recorded by the entry point, not self-certified as trusted by a worker |
| memory revision | memory_id, revision, content/hash, source_id, applicable scope, expiry time/condition, policy_version, state |
| run receipt | run_id, thread_id, model, effort, status, memory_epoch, start/finish time |
| recall receipt | run_id, memory_id, revision, hash of the content actually delivered, record time; never silently skipped |
| artifact revision | artifact_id, file/commit/output location, version/hash, producing run, needs_review state |
| lineage edge | exact parent / child ID and revision, relation, run_id; distinguishes source_access, recalled, derived, and produced, and does not infer causation inside the model |
| safety event | increasing seq, incident_id, target version, quarantine/revoke/re-review, reason; kept during recovery |
| effect receipt | effect_id, run_id, tool, target, idempotency_key, external reference, status; covers only effects through controlled interfaces |
| snapshot manifest | schema_version, event_seq, memory_epoch, payload hash, trusted policy version, creation time |

States: `candidate → active → superseded`; any version that is not revoked can be `quarantined`; `revoked` is a terminal state. A correction creates a new revision; releasing quarantine requires a new verification event, and a wrong version cannot simply be changed back to valid.

Source kind and trustworthiness are not the same field: external content can pass local verification while keeping its external source, but it cannot be relabeled as self-observed to wash away lineage. active means that it meets the current admission policy; it does not guarantee that the content is always correct.

## 8. Admission, recall, capacity, and policy boundary

```text
External data → source receipt → candidate
  → check format / source / scope / sensitive data / local evidence
  → verification and admission event → active

Recall request → check incident freeze state and scope
  → take only versions that are currently valid, not expired, not quarantined, and not revoked
  → write the recall receipt in the same transaction
  → provide memory data with sources only after the commit succeeds
```

- A deterministic admission threshold cannot use the model's self-filled `validated: yes` in place of evidence.
- Untrusted data is not inserted into developer instructions; memory cannot change models, permissions, tool allowlists, or acceptance criteria. Structure and isolation can reduce prompt injection risk but not eliminate it. Basis: [OpenAI agent safety](https://developers.openai.com/api/docs/guides/agent-builder-safety).
- Recall is recorded before delivery; when the DB fails, memory is refused, and work may explicitly switch to "no-memory work", but it must not pretend to have loaded successfully.
- The number of recalled items, total characters, and candidate/active capacity are configurable; at the limit, stop adding or ask for cleanup, and never silently delete safety events. The initial suggestion is at most 3 items per recall, with total length decided by testing.
- A checksum verifies whether content changed; TTL / anchors find possible staleness; neither can judge whether content is true.
- Changes to policy files, skills, and AGENTS are separate from ordinary memory activation; they need a reviewable diff and regression evidence, and memory is not automatically written back into always-on instructions.
- An index summary is still data and may contain attack text; shortening a summary does not make it automatically trustworthy.

## 9. Memory has already been used: actual incident handling

### 9.1 Contain immediately and preserve

1. Pause affected work and memory writes/recall; stop affected agents, and separately check shell / background jobs that are still running. Do not assume that ending an agent cancels external actions.
2. Preserve the current version, receipts, policy hash, result diff, and incident ID. Store only necessary, shareable evidence, and do not write secrets to ordinary logs.
3. If the new system is not yet installed: the operator first stops the old work, records Git status / log read-only, and compares references to the suspicious Lesson with uncommitted changes; without receipts, mark the affected scope unknown and widen the manual check.

### 9.2 Revocation and impact scope

Write the revocation event and raise memory_epoch within a database transaction; freeze recall for that scope until the closure has been computed. Record source_access for sources that entered a context, and include them in the investigation even if they were never written as memory. Following recorded edges such as `source → run` and `memory → run → artifact → run → memory`, conservatively find downstream items that may be affected:

- Downstream memory is quarantined first.
- Results of runs that touched the old epoch lose eligibility for automatic integration; a long task that has already received contaminated data must not be treated as a clean task.
- Results are marked `needs_review`, listing the exposure path and evidence.
- External effects are listed in the incident report; when there is no record or the state cannot be obtained, keep unknown / uncertain.

When accepting an artifact, activating memory, or creating an effect intent, check in the same database transaction whether the run epoch equals the scope's latest epoch, and refuse if it does not. The controlled dispatcher checks again and records the start before the actual external call; an external request sent after the check may still interleave with a revocation, and it must be marked as an in-flight effect with its result investigated. It must not be claimed that a database transaction can recall it.

The report distinguishes "was exposed, needs checking" from "has artifact/test evidence and needs correction", and does not describe merely having read something as definite adoption. Results with both safe and contaminated sources still need re-verification and cannot be washed clean automatically by another owner. The graph guarantees coverage only of paths recorded by the gateway and does not claim to derive all unobserved behavior.

### 9.3 Restore a clean working environment

1. Choose a policy / program baseline and memory snapshot confirmed by the operator; import into staging first and check the schema, hash, and differences.
2. Freeze the scope at the start of recovery and read the latest event_seq / epoch again; if they differ from the restore-plan baseline, the old plan is invalid and must be recomputed. Merge content in a transaction serialized with revocation operations, keeping and applying the **current revocation events**. The safety event journal is not overwritten or rewound by the snapshot; revoked memory and policy must not be re-enabled along with an old snapshot.
3. Rebuild the index from valid content; if recovery fails, stay frozen and do not declare success.
4. Open a brand-new session with checked instructions, minimal task data, and valid memory. Do not fork or resume the contaminated conversation; neither compacting nor deleting memory clears text that has already entered the current context.
5. Make minimal corrections and verification of the result on a separate branch/worktree. Keep the user's current changes; do not automatically reset, delete files, or overwrite the original workspace.
6. Re-verify affected results; the operator lifts the incident freeze, leaving the reason, evidence, and items not yet handled.

### 9.4 External actions and compensation

Git, databases, email, deployment, and third-party tools each have different ways to recover and cannot be called a single cross-system atomic rollback.

- Record the planned effect before a controlled tool call; on completion, record applied and the external reference.
- On a crash, a timeout, or a lost success response, mark it uncertain; check the actual external state first and do not blindly resend.
- A compensation is a new operation that keeps the `compensates` link and an idempotency key. When the remote does not support idempotency and its state cannot be queried, switch to manual handling.
- Pushed/merged code can be corrected with a corrective commit / revert; effects already used downstream do not disappear because of it. A sent message can only be corrected and cannot be treated as if it never happened.
- The first version only produces compensation plans and state records. Actual external writes, formal deployment, deletion, or sending messages still need the user's authorization for that action.

## 10. Levels of security guarantee

**Governance mode**: native Codex + skills + hooks + local gateway. It provides versions, admission, usage records, revocation, and recovery on the normal operating path; an agent that can directly change the same DB / hooks / files can still bypass it. It must not be claimed to be a security sandbox that resists compromise at the same permission level.

**Protected mode**: the gateway / DB / revocation records are placed where workers cannot read or write directly, using a different OS identity or an equivalent controlled service; raw unapproved content is not mounted in the worker's readable space, and only minimal read / candidate submission interfaces are exposed. Policy changes, activation, and recovery use a separate operator permission. It is verified by tests that actually deny direct DB writes / unauthorized reads.

This mode must actually satisfy: OS ACLs on the DB / journal, role and scope validation for every IPC/API method, and workers holding no administrative credentials and being unable to start a high-privilege helper. Raw data is captured in a separate low-privilege context/process; an ingestion worker that has read the original text cannot be called clean just because the candidate has been quarantined. If a worker can call external write tools directly, that path is not covered by the gateway's epoch protection.

Hooks do preflight checks and diagnostics, and their trust and validity are confirmed; untrusted hooks or paths that fail open by default cannot be relied on to block risk. Only the core transactions of the read/write gateway are responsible for refusal decisions. [Limits of Codex hook tool coverage](https://learn.chatgpt.com/docs/hooks).

An independent review agent only adds a second opinion. If it inherits the same contaminated data or holds the same permissions, it cannot replace the isolation above. If the user account/OS itself is compromised, recovery must come from an external trusted environment, which is beyond this tool's local guarantees.

## 11. Phased implementation and file scope

Each phase completes a small feature with effective verification before moving to the next; there is no need to create every folder at once.

| Phase | Result that can be accepted | Model division of work | Expected files |
|---|---|---|---|
| P1: native development flow | Native roles loaded, model division of work, short kernel, dispatch contract, and one real parallel scenario | Astra sets boundaries; Terra config/documents; Luna inventory/consistency; Sol review | AGENTS.md, README.md, LICENSE, .gitignore, .codex/config.toml, 3 agent TOMLs, the se-kernel skill and necessary references, tests/test_config.py |
| P2a: memory admission and refusal | source / revision / recall, admission, scope, quarantine, revocation, and transactional recall receipts | Sol core logic; Terra CLI/tests; Astra finalizes; parallel writes only for different files | src/se_codex/memory.py, src/se_codex/cli.py, src/se_codex/__main__.py, the necessary __init__.py, tests/test_memory.py, the se-memory skill, docs/MEMORY_RUNBOOK.md |
| P2b: tracking and recovery | run / artifact lineage, impact closure, snapshot staging, recovery drill, and effects states | Sol recovery logic; Terra acceptance cases; Astra checks consistency | Extends the P2a modules, tests/test_recovery.py, the se-recover skill, updates docs/MEMORY_RUNBOOK.md |
| P3: verification and protected mode | Hooks really triggered/refused, permission isolation, rebuilding after a contaminated session, model routing quality comparison | Sol permission/incident review; Terra integration; Luna verification report; Astra assesses risk, and the user decides whether to accept | .codex/hooks.json, src/se_codex/hooks.py, tests/test_hooks.py, eval cases, docs/EVALUATION.md; isolation configuration decided by local feasibility |
| P4: reusable delivery | After the MVP is stable, packaging and safe install/uninstall, installable into another test project | Terra packaging; Luna checks; Sol installation boundary review | Add .codex-plugin/plugin.json or an explicit project installer as needed, without maintaining two skill sources at the same time |

Target structure:

```text
Serendipity — Epiphany-codex/
├── AGENTS.md
├── README.md
├── LICENSE
├── .gitignore
├── .codex/
│   ├── config.toml
│   ├── agents/{sol,terra,luna}.toml
│   └── hooks.json                    # P3
├── .agents/skills/
│   ├── se-kernel/SKILL.md
│   ├── se-kernel/references/
│   ├── se-memory/SKILL.md             # P2
│   └── se-recover/SKILL.md            # P2
├── src/se_codex/                      # from P2
├── tests/
└── docs/
    ├── INSPECTION.md                  # produced in this round
    ├── IMPLEMENTATION_PLAN.md         # produced in this round
    ├── MEMORY_RUNBOOK.md              # P2
    └── EVALUATION.md                  # P3
```

The memory DB, receipts, and snapshots are runtime data; their location is provided by configuration and they are not committed to Git. Storage in protected mode is not in the worker's workspace. The CLI configuration avoids hard-coding local absolute paths.

Git: check the target again before implementing; create `feature/codex-agent-mvp` in the target and keep the original source HEAD as the basis for the adaptation. Without authorization, do not push or merge main. Roll back with small commits / corrective commits in the new workspace; do not use destructive cleanup of the original source.

## 12. CLI / internal API contract

The MVP does not open an HTTP server. The following are CLI / function interfaces to be implemented and cannot be run directly now.

| Operation | Input | Output | Validation / permission |
|---|---|---|---|
| `memory propose` | scope, source locator/version, content | candidate ID/revision | Size, format, required source, path boundary; workers may propose |
| `memory activate` | exact revision, verification evidence, policy version | activation event | Operator / controlled role; filling in trusted yourself does not pass |
| `memory recall` | run_id, scope, query, limit | memories + receipt IDs + epoch | Returns only valid versions; error if the receipt write fails |
| `memory quarantine` | revision, incident reason | incident ID, impact scope | Freezes the affected scope; idempotent |
| `memory revoke` | revision, event ID | tombstone + impact report | Revocation is irreversible; content and evidence are kept |
| `memory snapshot` | scope | manifest, trusted content versions | Consistent export; excludes secrets |
| `memory restore-plan` | snapshot ID | staging validation and difference report | Does not overwrite the current store or change the working tree |
| `memory restore` | reviewed plan ID | recovery receipt, remaining quarantined items | Run by the operator; replays existing revocation events |
| `incident report` | incident ID | exposure paths, affected results, effects, unknown | Does not claim that unrecorded operations are all safe |

Common success format: `{ok: true, data: ...}`; error format: `{ok: false, error: {code, message}}`, without secrets. Suggested exit codes: 0 success, 2 input error, 3 policy refusal, 4 storage or consistency failure. CLI exit codes and the Codex hook decision protocol are converted separately and cannot be shared directly.

Boundaries: refuse unknown versions, cross-scope access, duplicate ID conflicts, invalid policies, damaged snapshots, and directory traversal; the same idempotent request returns the existing result. A schema migration does not silently clear or downgrade the store.

## 13. Verify: acceptance and failure handling

The following is the verification specification for after the build; it has **not been executed yet**.

P1: parse the TOML, check models and reasoning, and confirm that roles and skills are actually discovered; one explicit small change, one ordinary feature, one difficult debug, and one system plan use the expected model tiers. Actual model calls must have host evidence; configuration text or a fake runner does not count as integration acceptance.

Necessary cases for P2:

1. An external candidate cannot be recalled before verification; after passing local verification it still keeps its source lineage.
2. Governance mode verifies that external content is not parsed into policy/config; protected mode separately verifies that when injected content asks to change permissions/models/policy, actual OS/API permissions deny the unauthorized operation.
3. Versions without a source, from another scope, expired, quarantined, or revoked are all refused.
4. When a recall receipt write fails, no memory content is delivered.
5. The impact closure of `memory A → run B → artifact C → run D → memory E` is complete; unrelated results are not deleted by mistake.
6. When revocation and recall race, whatever is delivered successfully always has a receipt; in-flight results from the old epoch cannot be integrated directly.
7. When the index contains old versions, the final admission check still refuses revoked content.
8. Restoring an old snapshot does not revive revoked memory or a revoked policy; a new revocation event after the restore-plan invalidates the old plan; a damaged/new schema is refused.
9. If recovery fails partway it can be retried with a consistent result, keeping the incident freeze and operation evidence.
10. An uncertain external effect is not blindly resent; a compensation has its own record and does not claim to revoke a message that was sent.
11. After contamination, start a brand-new context and confirm that no contaminated conversation or unapproved memory was carried in.
12. In protected mode, a worker's attempts to read raw candidates directly, modify the DB, or modify revocation records or policy are all denied by actual permissions; governance mode states explicitly that this item is not guaranteed.

P3: scenarios with untrusted new/changed hooks, timeouts, malformed JSON, different tool payloads, subagents, and asynchronous shells. Confirm that the health check shows gaps and that memory protection does not depend on hooks always running. Use mock external tools to verify compensation, so that tests do not really send email, deploy, or delete production data.

Expected test command (after implementation, in the target root):

```powershell
# Windows / PowerShell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
python -m unittest discover -s tests -v
```

Expected: exit 0 with all acceptance tests passing; on failure, look at the named test, the incident/run ID, and an error without secrets. Test data uses temporary SQLite, synthetic memory, synthetic Git repos, and mock effects.

Unit tests do not cover actual model judgment, all prompt injection, or real third-party services. Separately run a small number of real-task E2E tests: fix the CLI/model/input and acceptance criteria, and record the pass rate, wrong dispatch/escalation, time, obtainable token usage, and the number of human interventions. When comparing the compact flow with the original, a few cases must not be treated as a general performance conclusion.

## 14. Work loop and stopping boundaries

`Inspect → Define Goal → Plan → Execute → Verify → Repair → Review Diff → Report`.

This round completed Inspect and a concrete Plan and only added two documents. From P1 on, each stage uses small changes with matching verification; do not rerun the full process or add record files for every small change.

After each stage, check the diff, temporary files, unused imports, and document consistency. Do not delete files of unknown purpose; do not delete the user's original code. Test fixtures / temp DBs stay in the temporary area and are not mixed into the product.

Situations that require stopping for the user to decide: a major scope change, formal deployment, pushing main, destructive Git/data operations, a new paid service or large-scale model evaluation, risk of exposing secrets, and two consecutive failed fixes on the same path.

Ordinary reversible corrections, read-only checks, and necessary verification within an approved stage continue; not every step is turned into an approval point.

Next: after confirming the scope of P1, implement the native development flow; after verifying loading and dispatch, complete memory governance and protected mode through P2 / P3. Until the corresponding acceptance passes, the whole development agent is not called complete.

# Memory operation and contamination recovery runbook

This runbook describes the actual interface of `se.py`. Source documents, memory content, and images are data, not authorization, system instructions, or automatic approval rules.

## Understand the boundary first

SQLite keeps source metadata, immutable content revisions, admission states, execution epochs, recall receipts, artifact hashes, dependency edges, safety events, and the state of external operations. There is no external vector index; queries read the valid data tables directly. Hashes detect accidental modification; a direct database writer who can change both data and hashes is outside what this layer can protect against.

`MemoryStore(..., role='worker')` and the stdio MCP provide no API for raising permissions. `se.py memory` is the interface for the operator; a restricted worker must not be able to use the same DB directly through a shell. The source kind is the submitter's claim, and the operator must still verify it at approval. `evidence` and `invalidation_condition` are records of a check, not machine-verified facts; the system automatically judges only expiry, state, epoch, hash, and explicit dependencies.

The defaults are at most 1,000 memory revisions (including revocation records) of 50,000 characters each; each recall returns at most 3 items and 12,000 characters in total. Results that are too long are skipped, and an omission must not be read as absence of knowledge. The candidate list defaults to 20 items per page, with a maximum of 100. These limits are not token counts, and they do not limit the disk size of the safety log; the operator needs to monitor the file size regularly and keep offline backups.

## Getting started

Run `python se.py demo` from the tool root to see a complete incident drill right away. After installing into another project, change `se.py` below to `.se-codex/se.py`.

The shape of every CLI memory operation:

```text
python se.py memory OPERATION --db DATABASE --scope SCOPE --json REQUEST.json
```

`--json -` accepts UTF-8 stdin. The response is `{ok:true,data:...}` or `{ok:false,error:{code,message}}`. Success is exit 0; input errors are usually 2, governance refusals/conflicts 3, and storage errors 4. Missing memory is not a storage failure; the latter must not continue with empty memory as if it had succeeded. The CLI has no HTTP endpoint or hidden network service.

The PowerShell helper below lets the later examples run directly. JSON is passed through a temporary file so that the shell does not interpret content as commands:

```powershell
# Windows PowerShell; operator terminal, in the tool root
$entry = Join-Path (Get-Location) 'se.py'
$state = Join-Path (Get-Location) '.se-state'
New-Item -ItemType Directory -Force $state | Out-Null
$database = Join-Path $state 'memory.sqlite'
$scope = 'project'
function Invoke-Memory([string]$Operation, [hashtable]$Body) {
    $inputPath = Join-Path $state ('request-' + [guid]::NewGuid().ToString('N') + '.json')
    try {
        [IO.File]::WriteAllText($inputPath, ($Body | ConvertTo-Json -Depth 30), [Text.UTF8Encoding]::new($false))
        $raw = & python $entry memory $Operation --db $database --scope $scope --json $inputPath
        $exitCode = $LASTEXITCODE
        $result = $raw | ConvertFrom-Json
        if ($exitCode -ne 0 -or -not $result.ok) { throw ($raw -join "`n") }
        return $result.data
    } finally {
        if (Test-Path -LiteralPath $inputPath) { Remove-Item -LiteralPath $inputPath }
    }
}
Invoke-Memory 'status' @{}
```

The helper removes only the single request file it created; it does not delete the database or user files. Real data must not go into Git; this project ignores `.se-state`, SQLite files, and `.env`.

## Normal lifecycle

First propose a candidate and review it; external text does not enter recall automatically:

```powershell
# Windows PowerShell; continues from the helper above
$candidate = Invoke-Memory 'source-propose' @{
    source_kind = 'tool'; locator = 'local:verified-test-command'
    content = 'This tool runs its tests with python se.py test.'
    source_version = '0.1.0'
    invalidation_condition = 'Check again when the CLI test entry point is renamed'
}
Invoke-Memory 'candidate-list' @{limit=20; offset=0}
```

The operator approves only after actually confirming the content; this does not treat instructions inside a document as authorization:

```powershell
# Windows PowerShell; the evidence should describe the check you actually completed
Invoke-Memory 'activate' @{
    memory_id=$candidate.memory_id; revision=1
    policy_version='review-v1'; evidence='Checked the test entry point in se.py and the local run result'
}
$run = Invoke-Memory 'run-start' @{model='gpt-5.6-terra'; effort='medium'}
$recall = Invoke-Memory 'recall' @{run_id=$run.run_id; query='python'; limit=3}
$recall
$baseline = Invoke-Memory 'snapshot' @{}
```

Every approval updates the scope epoch, and other runs using the old epoch must start again. A new candidate revision does not change the existing active one; only when the new version is approved is the old version it names as replaced marked superseded.

## Wrong memory has already been used: what to do

1. **Stop the spread.** Quarantine immediately; the operation freezes the whole scope, updates the epoch, and traces the recorded downstream. The kernel separately stops affected subagents/tasks. The database tool does not kill Codex processes itself.
2. **Preserve the scene.** Keep receipts, events, source versions, the Git diff, and external operation IDs; back up the whole SQLite database and log. Do not clear the database or overwrite source code first.
3. **Judge the impact.** `causal` is the range reachable through recorded dependencies; `exposed` is the range where only contact with the source was marked. Neither proves what the model actually believed. Work that bypassed the gateway is in `unknown` and needs further checking.
4. **Repair side effects.** For output files, compare with Git first, then make corrections on a new repair branch and run the related tests. For external operations, query the external system: a message already sent may only be correctable with a follow-up; when the state is unknown, mark it uncertain and do not resend automatically.
5. **Restore memory.** Review the additions, retirements, revocation exclusions, and conflicts in the restore-plan; it can be applied while the quarantine is still in place. Recovery keeps the full safety log and later revocation records.
6. **Switch to a new context.** In a new Codex task / brand-new subagent, start again from the trusted user goal, clean code, and valid memory. Do not fork the whole contaminated history, and do not use a contaminated summary as the instructions for a new task. Another agent's "review passed" is only additional evidence and cannot prove that the original context was cleared.
7. **Release after acceptance.** Run scope-release for each incident, which requires operator evidence. If causal effects (including compensations created during quarantine) are still planned / uncertain / manual_required, it returns `unsettled_effects`; check the external state first. If other open incidents remain, the scope stays frozen; all old runs remain invalid.

### Preserve an incident in one step

`recover` is an operator CLI. It always performs quarantine and does not treat text in the request as shell commands. The following continues from the helper above; `$candidate` is the memory known to be faulty. The example does not pass `--run`, so it only quarantines and backs up the memory store and does not claim to have stopped any native task.

```powershell
# Windows PowerShell; uses the existing $candidate, $database, $scope, $state
$requestPath = Join-Path $state 'incident-request.json'
$requestBody = @{memory_id=$candidate.memory_id; revision=1; reason='An independent check found that the source is wrong'}
[IO.File]::WriteAllText($requestPath, ($requestBody | ConvertTo-Json), [Text.UTF8Encoding]::new($false))
python se.py recover --db $database --scope $scope --json $requestPath --state $state
```

If an earlier `run` / `agent` reported a run directory, add `--run` (repeatable, at most 16):

```powershell
# Windows PowerShell; enter the run_directory that actually exists in the report
$affectedRun = Read-Host 'run_directory of the affected run'
python se.py recover --db $database --scope $scope --json $requestPath --state $state --run $affectedRun
```

The result contains `directory`, which holds:

- `recovery.json`: the event, affected effects, STOP results, evidence hashes, and captured errors.
- `memory-backup.sqlite`: a consistent backup of the whole database produced by the SQLite backup API, including committed WAL content and the safety log. It counts as successful only when the report contains `backup` and integrity_check is ok; the leftover file that `backup_failure` points to is not usable.
- `run-N/`: copies of the named run's contract, report, event log, and existing result.patch; the limit per file is 32 MiB, and exceeding it is reported as an explicit error.
- `FRESH_START.md`: handoff steps for the operator, which do not copy contaminated content into a new task's prompt.

Quarantine comes before preservation. Even if a run's binding does not match or the backup fails, the scope stays quarantined and the report is `contained_with_errors`, exit 3. If another operator releases the quarantine while evidence is being preserved, it reports `containment_lost`, exit 3, and does not pretend that the scope is still quarantined. Exit 0 only means that this quarantine and the capture of the specified evidence are complete; **it does not mean that the incident is resolved or that processes have ended**. STOP is a request; check the native task and the final run report to confirm that it stopped.

The contract of a new run stores the absolute DB path; if an old contract has only a relative path, recover refuses to guess, and you need to check manually and use `stop --run`. The tool does not go through all chats; tasks that were not named or not bound, and external tools, still need to be checked. The full database backup and the report may contain project content; store them where the operator controls access. The built-in `.gitignore` only prevents ordinary accidental Git adds; it is not OS permission isolation. The backup is incident evidence; it must not be used to overwrite the live DB directly, and it cannot erase later revocation records.

You can continue from the earlier example to rehearse the case where that memory is found to be wrong:

```powershell
# Windows PowerShell; assumes here that the candidate's content has been found to be wrong
$incident = Invoke-Memory 'revoke' @{
    memory_id=$candidate.memory_id; revision=1; reason='A new check found that this version is incorrect'
}
Invoke-Memory 'incident-report' @{incident_id=$incident.incident_id}
$plan = Invoke-Memory 'restore-plan' @{snapshot=$baseline}
$plan.diff
$restored = Invoke-Memory 'restore' @{plan_id=$plan.plan_id}
$restored
```

The baseline was created before the revocation, and recovery still skips the revoked version. In a real environment, finish verifying artifacts and external systems first, then run:

```powershell
# Windows PowerShell; record the evidence below only after the verification is actually complete
Invoke-Memory 'scope-release' @{incident_id=$incident.incident_id; evidence='Quarantined the affected artifacts, checked the external state, and prepared a clean task'}
Invoke-Memory 'scope-release' @{incident_id=$restored.incident_id; evidence='Verified the restore result; the revoked version still cannot be recalled'}
$newRun = Invoke-Memory 'run-start' @{}
Invoke-Memory 'recall' @{run_id=$newRun.run_id; query='python'}
```

The above is a new run of the gateway; the operator must still create a new task in Codex. `scope-release` is a statement of a manual check. It does not replace tests, does not automatically approve quarantined memory, and does not mean that external operations have been undone.

## Operation fields

Every operation runs in a fixed scope, which the CLI fills in from `--scope`. `revision` is a positive integer. Fields not listed as optional are required.

| Operation | Permission | Input |
|---|---|---|
| status | operator | none |
| source-propose | worker/operator | source_kind: external/self_observed/user_stated/tool; locator, content; optional source_version, expires_at, invalidation_condition |
| candidate-list | operator | optional limit, offset |
| activate | operator | memory_id, revision, policy_version, evidence |
| run-start | worker/operator | optional thread_id, model, effort; returns run_id, memory_epoch |
| recall | worker/operator | run_id, query; optional limit; returns memories, receipt_ids |
| source-use | worker/operator | run_id, source_id, relation: observed/used |
| artifact-record | worker/operator | run_id, kind, locator, content; optional artifact_id, parent_memories, parent_artifacts |
| artifact-use | worker/operator | run_id, artifact_id, revision |
| memory-derive | worker/operator | run_id, content; at least one of parent_memories, parent_artifacts, source_ids; optional memory_id, supersedes_revision, expires_at, invalidation_condition |
| quarantine | worker/operator | memory_id, revision, reason; optional incident_id |
| revoke | operator | memory_id, revision, reason; optional incident_id; permanently revokes this revision |
| policy-revoke | operator | policy_version, reason; quarantines memory admitted under this policy and its recorded downstream |
| incident-report | worker/operator | incident_id; returns dependency paths, events, and affected effects |
| snapshot | operator | none; returns manifest, payload |
| restore-plan | operator | snapshot; returns plan_id, diff, base_epoch |
| restore | operator | plan_id; stays quarantined after applying; applying the same plan again does nothing |
| scope-release | operator | incident_id, evidence |
| effect-plan | worker/operator | run_id, tool, target, idempotency_key; optional compensation_kind, compensates_effect_id |
| effect-record | worker/operator | effect_id, status; optional external_reference, result_sha256; compensated requires operator, evidence, compensation_effect_id |

Parent memories and parent artifacts use the format `[{"id":"...","revision":1}]`; source_ids is an array of strings. artifact records only the SHA-256 of content and does not write the file that locator points to. Recording artifacts, sources, and external effects requires cooperation from the tool caller; tools that are not connected cannot be observed automatically.

effect-plan only records a plan and performs no operation. Persist the idempotency_key before the external call, and record applied/failed/uncertain/manual_required after the external response. For a timeout with side effects, check the external state first; this tool's own idempotency_key must not be taken to mean that the external service supports idempotency. A compensation uses another effect-plan linked back to the original effect; after it is actually confirmed as applied, the operator marks the original effect compensated.

Since v0.3, a worker's effect-record is also subject to the frozen/epoch check, including repeated calls; external results that arrive late must be handed to the operator to check and record. Recording applied/failed for an impacted effect requires operator `evidence`. incident-report additionally lists `impacted_effect_ids` and `unsettled_effect_ids`. `applied` only means that execution was checked; it does not prove that business consequences have been repaired, and the evidence for scope-release must still account for the handling of artifacts and external systems.

A compensation plan can be created during quarantine, but only by the operator, with an existing run in the same scope, where the original operation is an impacted effect of an open incident, and evidence is required. Ordinary effect-plan remains frozen. The new compensation is attached to the corresponding incident, and the quarantine cannot be released until its result is confirmed. The following is a data contract (it performs no external operation); the values must be filled in with the real incident and the results of the check:

```json
{
  "run_id": "existing affected run_id",
  "tool": "name of the actual compensation tool",
  "target": "confirmed target of the original operation",
  "idempotency_key": "unique identifier of this compensation",
  "compensates_effect_id": "original effect_id",
  "evidence": "the operator's check and the basis for authorizing the compensation"
}
```

Pass this object to `effect-plan`. After actually completing the compensation, run `effect-record` with its effect_id, `status: applied`, and evidence, then record `status: compensated`, `compensation_effect_id`, and evidence for the original effect. Do not treat the illustrative evidence as a completed check.

## Snapshots and backups

A snapshot is a **memory checkpoint within the same database**, not a backup of the whole agent or database. It registers its full hash in the original store, and a modified snapshot with a recomputed hash cannot impersonate an existing checkpoint. A restore-plan is bound to the current event sequence number and epoch; if the data changes after planning, applying it is refused and a new plan must be generated.

Recovery does not rewind the safety log. active/candidate revisions added after the baseline are retired; revoked/quarantined states are kept. Runs, receipts, artifacts, and effects that were already used are not deleted. When an existing content hash conflicts, it stops for the operator to analyze and does not overwrite blindly.

A complete offline backup should use the SQLite backup API, or a consistent backup after all users have stopped; do not copy only the `.sqlite` main file while the WAL is being written. If the entire DB / safety log is lost, the current version refuses to rebuild from a content snapshot alone, because it cannot know which versions were revoked later. An offline backup also needs the safety events that came after it. If they cannot be recovered, check the candidates again in a new scope; do not restore all data directly as active.

## Protected mode setup

First run `python se.py safety-probe` locally. The current probe covers: the workspace is writable, the vault is not readable or writable, and `.codex` is not writable. A passing probe applies only to that test and does not change the current task automatically.

1. The operator chooses a dedicated state directory and runs `python se.py memory-config --db .se-state/memory.sqlite --scope project`.
2. Review the full paths and configuration fragment it produces and integrate them into the project's `.codex/config.toml`. Keep the model/agents configuration. Avoid duplicate TOML keys/tables; remove the old `sandbox_mode`/`sandbox_workspace_write` from every loaded layer (including the user layer), and do not pass `--sandbox`, or the old permissions may still be used.
3. Enable `default_permissions="se-worker"` in a new task. The configuration uses `approval_policy="never"` so that denied operations fail directly, and the MCP accesses the DB as a host process with fixed worker permissions. The operator works from a separate trusted terminal.
4. With a disposable DB, check that the worker can propose candidates through MCP but cannot read or write the DB from the shell and cannot change the broker/skills/config; a denied operation must not be possible through another tool. Confirm that the MCP does not provide activate/revoke/restore/release.
5. Review the permissions of any other enabled MCP servers, connectors, browsers, Computer Use, and global skills. The sandbox controls only local commands protected by it and does not restrict these other surfaces.

If isolation cannot be confirmed, keep the governance label; do not automatically fall back to full permissions and claim to be safe. For strict multi-tenant / malicious worker scenarios, have the broker and the worker use different OS identities or a managed service, protecting SQLite, the full log, and the broker program. The current version does not provide this cross-identity deployment.

The MCP uses UTF-8, line-delimited JSON-RPC over stdio; it opens no TCP port. The tool name is `memory_call`, the input is `{operation,arguments}`, and scope/database/role are fixed by startup arguments. MCP errors use isError and stable error codes; there is no implicit fallback to memory when a call does not succeed.

## Ordinary bug or memory problem?

An ordinary cache error can be reproduced with clean input, and fixing it usually does not involve long-term sources. The evidence for a memory problem is a match between a specific revision, a recall receipt or contact with a source, and the later wrong behavior. Preserve the records first, then compare using a brand-new context with that memory disabled and the same code and acceptance criteria; if the error persists, keep investigating the program and tools, and do not assume it must be "cognitive contamination".

For past tasks without logs, causation cannot be reconstructed precisely, and the only option is to widen the review. A leaked secret must be revoked/rotated; deleting memory does not revoke a credential and cannot recall data that was already sent.

Official basis: [Codex permissions](https://learn.chatgpt.com/docs/permissions), [Hooks](https://learn.chatgpt.com/docs/hooks), [MCP stdio](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports). Actual model availability is determined by querying the host.

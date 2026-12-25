<div align="center">

# Serendipity — Epiphany · Codex

**English** · [繁體中文](README.zh-TW.md)

**Multi-model collaborative development · Verifiable execution loop · Traceable memory recovery**

Python 3.11+ · Standard library only · MIT License

[Quick start](#verify-it-now) · [Model roles](#how-development-tasks-are-divided) · [Execution flow](#real-execution-and-the-goal-agent) · [Memory recovery](#what-memory-can-do) · [Documentation](#documentation)

</div>

A Codex development tool: an execution harness that can be used on its own, plus a goal agent driven by model decisions. Python 3.11+, standard library only. When Agora is available, Agora handles execution and injects the synchronized SE skills; `se.py` is the standalone mode for when there is no Agora.

This is an independent Codex edition adapted from the workflow and memory-governance design of the original Serendipity — Epiphany, and it keeps the MIT license. The source project was not overwritten. For what was adopted and what was left out, see the [inspection of the original](docs/INSPECTION.md) and the [implementation specification](docs/IMPLEMENTATION_PLAN.md).

## Architecture overview

The kernel is responsible for understanding the goal and integrating the results; workers divide the work by difficulty. Only work whose dependencies are complete and whose write scopes do not conflict runs in parallel, with at most 3 workers at a time.

```mermaid
flowchart TB
    Goal["User goal<br/>completion criteria · write scope · resource limits"]
    Kernel["Astra Kernel<br/>plan · decompose · dispatch · final acceptance"]
    Skills["Engineering skills loaded on demand<br/>explore · design · debug · review · Git"]
    Queue["Dependency and write-scope check<br/>choose model by difficulty"]

    subgraph Workers["Independent work · up to 3 in parallel"]
        direction LR
        Luna["Luna<br/>simple with clear acceptance"]
        Terra["Terra<br/>ordinary development and tests"]
        Sol["Sol<br/>complex or high-risk implementation"]
    end

    Runtime["Codex execution layer<br/>app-server work task · separate Git copies"]
    Verify["Fixed acceptance commands<br/>bounded repair and model escalation"]
    Integrate["Integrate patches in order<br/>integration checks · memory epoch check"]
    Output["Deliverables<br/>patch · run report · usage · verification record"]

    Goal --> Kernel
    Skills -.-> Kernel
    Kernel --> Queue
    Queue --> Luna & Terra & Sol
    Luna & Terra & Sol --> Runtime
    Runtime --> Verify --> Integrate --> Output

    classDef kernel fill:#8957e5,stroke:#6e40c9,color:#fff
    classDef worker fill:#1f6feb,stroke:#1158c7,color:#fff
    classDef checked fill:#238636,stroke:#196c2e,color:#fff
    class Kernel kernel
    class Luna,Terra,Sol,Runtime worker
    class Verify,Integrate,Output checked
```

| How it is used | Who decides the next step | How completion is judged |
|---|---|---|
| `se.py run` — execution harness | Predefined tasks and dependencies | Fixed task checks and integration checks |
| `se.py agent` — goal agent | The kernel decides what to dispatch from the goal and observed results | Must still pass the fixed acceptance specified by the user |

Before starting, `doctor --live` can query the app-server `model/list`. Routing keeps the requested model and records the resolved model, its source, and the reason for any fallback; `models_cache.json` is only a diagnostic hint.

---

## Verify it now

Open a terminal in this project's root:

```powershell
# Windows PowerShell / PowerShell 7; requires Python 3.11+, Git, and Codex CLI
python se.py doctor
python se.py plan --json examples/tasks.json
python se.py demo
python se.py test
python se.py doctor --live
python se.py safety-probe
```

`plan` returns the models and non-conflicting execution waves. `demo` actually rehearses contamination and recovery in a temporary database. `test` runs the regression tests. None of these commands calls an inference model or uses a paid API. `doctor --live` only reads the capability list of the local app-server; `safety-probe` only touches disposable test files.

Historical results from 2026-09-07 show that the model list did not include the Astra model requested at the time. Since v0.4, `doctor --live` produces a resolved profile from the live list and explains any fallback; other items that are not ready (such as untrusted hooks) still make the overall diagnosis fail. For the full verification and its limits, see [EVALUATION.md](docs/EVALUATION.md).

## How development tasks are divided

| Work | Role | Model | Reasoning effort |
|---|---|---|---|
| Core dispatch, system planning, architecture, and final integration | kernel | Project default; may resolve to a fallback when live | Follows the resolved profile |
| Complex, high-risk, or highly uncertain work | sol | `gpt-5.6-sol` | high |
| Ordinary development and tests | terra | `gpt-5.6-terra` | medium |
| Simple, low-risk work with clear acceptance | luna | `gpt-5.6-luna` | low |

Open this folder in Codex, use `$se-kernel`, and describe the goal. The kernel first confirms the completion criteria, then dispatches independent work through Codex's native subagents. Each piece of work includes a goal, inputs, write scope, dependencies, verification, and a stop condition, with at most 3 workers at a time. These are subagents of the current task, so there is no need to create a sidebar task for every small step.

The native configuration is in `.codex/config.toml` and `.codex/agents/*.toml`. The router reads models from these files instead of maintaining a second model list. `plan` only plans. Since v0.2, `run` really starts Codex app-server work tasks, while `agent` lets a model observe the goal, decide what to dispatch, and receive the verification results. Both keep thread/turn IDs, host model data, usage, and the integration patch; see [Execution](docs/EXECUTION.md).

If a requested model does not exist, live execution uses the app-server list to choose its default or an available model and records requested, resolved, source, and reason; it does not guess aliases. Exhausted usage, insufficient requirements, overlapping write scopes, or dependency cycles still stop explicitly.

## Real execution and the goal agent

```mermaid
flowchart TD
    Plan["Plan and task contract<br/>fixed acceptance · dependencies · write scope"]
    Dispatch["Real dispatch<br/>runs in a separate Git copy"]
    Trace["Record execution evidence<br/>thread / turn · host model · usage"]
    Check{"Task checks pass?"}
    Retry{"Attempts left?"}
    Repair["Repair from failure evidence<br/>third attempt may escalate one level"]
    Merge["Integrate verified patches in order"]
    Final{"Integration checks and<br/>memory epoch valid?"}
    Patch["Output result.patch and report"]
    Apply["Applied only with explicit --apply<br/>and an unchanged target HEAD and working tree"]
    Stop["Stop and keep the evidence<br/>report the failure or blocking reason"]

    Plan --> Dispatch --> Trace --> Check
    Check -->|Yes| Merge --> Final
    Check -->|No| Retry
    Retry -->|Yes| Repair --> Dispatch
    Retry -->|No| Stop
    Final -->|Yes| Patch
    Final -->|No| Stop
    Patch -.-> Apply

    classDef step fill:#1f6feb,stroke:#1158c7,color:#fff
    classDef checked fill:#238636,stroke:#196c2e,color:#fff
    classDef bounded fill:#bf8700,stroke:#9e6a03,color:#fff
    class Plan,Dispatch,Trace,Merge step
    class Patch,Apply checked
    class Retry,Repair,Stop bounded
```

```powershell
# Windows PowerShell; the target must be a clean, committed Git project. These commands use model quota
python se.py run --project C:/work/my-project --json C:/work/task.json
python se.py agent --project C:/work/my-project --json C:/work/goal.json
```

Each worker uses a separate Git copy; work with dependencies waits for its upstream to finish. The default is a single pass followed by acceptance through fixed argv commands in the outer layer. Only a failed acceptance enters bounded repair, with at most three attempts, and the third may escalate one level. After success, no extra model call is made to judge "done". This default comes from [PILOT_RESULTS](docs/PILOT_RESULTS.md): in a small sample, closed-loop was slower and more expensive than single-pass and had a worse pass rate. By default only a verified patch is produced; add `--apply` to apply it to an unchanged target.

In each round, the goal agent saves a queryable baseline, memory epoch, verified tasks, patch hashes, and remaining budget in its report. After the same dispatch has failed twice in total, a third dispatch of it is blocked. See [Execution](docs/EXECUTION.md).

Fixed acceptance commands run on the local machine and must be trusted by the operator. Blocks such as STOP, a denied permission, or an invalidated memory epoch are not bypassed by ordinary repair retries. Usage is tracked from what the host reports and is not a hard billing cap.

The thirteen skills are loaded on demand: nine core skills from the SE bundle, plus the Codex-specific kernel, memory, recover, and Git skills. Specification review and quality review are separate. The kernel receives only a short index and reads details when needed.

The entry point for comparisons on the same real tasks is `python se.py benchmark --json examples/benchmark.json`. It uses fixed commits and fixed acceptance, compares workflows at the same model and effort, then compares models at a fixed workflow and effort; see [Benchmark design](docs/BENCHMARK.md). Passing tests and evaluation results must be interpreted separately.

One real goal-agent run and model/workflow pilots on two project tasks have been completed. For the results and the defects found, see the [v0.2 pilot report](docs/PILOT_RESULTS.md). The existing small sample does not show that overall efficiency beats the original.

v0.3 additions of 2026-09-22: the `recover` incident entry point, restrictions on releasing a scope with unconfirmed external effects, traceable compensation during quarantine, and epoch checks across kernel and workers. For the design, how the five layers of protection in the reference image were put into practice, and the limits of verification, see the [v0.3 iteration record](docs/ITERATION_V03.md). The latest local capability query still does not list Astra; the specified core model is kept and the block is reported, with no automatic downgrade.

## What memory can do

```mermaid
flowchart TB
    subgraph Admission["Daily use: memory is data and cannot become policy"]
        direction TB
        Source["Source and revision evidence"] --> Candidate["Candidate memory"]
        Candidate --> Review["Operator checks and approves"]
        Review --> Active["Valid, approved revision"]
        Active --> Receipt["Recall and receipt committed in one transaction"]
        Receipt --> Used["Record usage links<br/>run → artifact / effect"]
    end

    subgraph Recovery["Contamination handling: quarantine, trace, manual check, fresh start"]
        Incident["Contaminated revision found"] --> Freeze["Quarantine memory · freeze scope<br/>bump epoch to invalidate old runs"]
        Freeze --> Trace["Trace recorded downstream artifacts and external effects"]
        Trace --> Reconcile["Operator checks and compensates<br/>reviews a snapshot restore if needed; keeps permanent revocations"]
        Reconcile --> Gate{"Operator has checked artifacts and external state<br/>and no causally linked effect is unsettled?"}
        Gate -->|No| Frozen["Stay quarantined and gather evidence"]
        Frozen --> Reconcile
        Gate -->|Yes| Release["Operator releases the quarantine"]
        Release --> Fresh["Create a brand-new Codex task<br/>using only re-verified data"]
    end

    Used -.-> Trace
    Freeze --> Handoff["recover incident handoff<br/>send a STOP request to the named runs<br/>try a consistent backup and record success or failure"]

    classDef data fill:#1f6feb,stroke:#1158c7,color:#fff
    classDef caution fill:#bf8700,stroke:#9e6a03,color:#fff
    classDef checked fill:#238636,stroke:#196c2e,color:#fff
    class Source,Candidate,Receipt,Used data
    class Incident,Freeze,Frozen,Handoff caution
    class Active,Release,Fresh checked
```

Memory is data with a source. It cannot change system instructions, models, permissions, or acceptance criteria. An external document keeps its external source even after it is approved as fact. STOP is a request to stop; whether execution actually stopped must be confirmed separately. Backup and quarantine do not clear an existing model context either.

- The worker MCP can only propose candidates, recall approved revisions, record usage and artifacts, and request quarantine.
- Only the operator CLI can approve, permanently revoke, revoke an admission policy, restore, and release a quarantine.
- Recall commits the receipt before returning content; if storage fails, no memory is returned.
- Contamination marks downstream items along the recorded dependency chain and invalidates runs from old epochs.
- A snapshot can be used only while the original database and safety journal still exist; an old snapshot cannot override a permanent revocation.
- External operations are recorded as planned / applied / uncertain and so on. Compensation requires a matching result and operator evidence. The tool does not pretend that it can recall a message already sent or automatically restore every external system.

For complete operation, every API field, and the incident process, see the [memory runbook](docs/MEMORY_RUNBOOK.md).

When a contaminated revision is known, `python se.py recover --db DATABASE --scope SCOPE --json REQUEST.json --run RUN_DIRECTORY` quarantines the memory, writes STOP to the named runs bound to the same memory store, attempts a consistent SQLite backup, and keeps an incident handoff file, all in one step. A failed backup is marked as unusable in the report, and the quarantine is not released automatically. This command does not call a model, does not overwrite work results, and does not claim to have cleared an existing model context; the runbook has a complete runnable example.

## Enabling it and permission boundaries

The ordinary CLI runs in **governance mode**. An agent that can write SQLite directly, modify the broker code, or run the operator CLI can bypass the role rules. A short prompt, keyword filtering, and hooks cannot replace permission isolation.

```powershell
# Windows PowerShell; only creates this project's state directory and prints reviewable settings
New-Item -ItemType Directory -Force .se-state | Out-Null
python se.py memory-config --db .se-state/memory.sqlite --scope project
```

The generator prints an MCP and permissions configuration fragment with real absolute paths and does not change global settings. The MCP starts with fixed worker authority; the sandbox denies direct reads and writes to the state directory and protects `.codex`, the skills, and the broker code. Follow the enabling steps in the runbook: first remove the old `sandbox_mode` setting from every loaded layer, then merge the new settings and create a **new task**. Other MCP servers, browsers, connectors, and approved external tools have their own permissions and must be restricted separately.

What has been verified so far is the file boundary in a disposable sandbox; permissions were not switched for the current full-permission task. Codex manages the loading and trust state of hooks. Review the project hooks, then trust them explicitly in the Codex hooks interface. The installer does not bypass the trust mechanism.

## Install into another project

First synchronize the skills from an explicitly specified SE bundle (it does not guess a sibling repo and does not use symlinks):

```powershell
# Windows PowerShell
python scripts/sync_skills.py install --bundle C:/path/to/se-bundle-2.2.0 --dest .agents/skills
python scripts/sync_skills.py check --dest .agents/skills
```

> **English edition:** `.agents/skills/` already contains the nine core skills translated from the Traditional Chinese SE 2.2.0 bundle, and `manifest.json` records the hash of each original file under `translation`. Because the bundle itself is in Chinese, `install` refuses to overwrite this directory unless you add `--replace-translation`. `check` works as before.

By default only the nine core skills are installed. Add `--with-extended` only when you need the extended SE set (for example `se-agent-eval`, new in 2.2.0: design a rerunnable evaluation for an LLM feature or agent). The canonical source of the four Codex-specific skills is `skills-local/`. The synchronizer rejects name conflicts, verifies in a staging directory, and then replaces the destination as a whole.

```powershell
# Windows PowerShell; first set $target to the existing Git project you want to use
$target = Read-Host 'Full path of the target Git project'
python se.py install --target $target
python se.py install --target $target --apply
```

The first command only lists the plan. The second adds the native `.codex` roles, 13 skills, a compact `AGENTS.md`, and the `.se-codex` runtime and documents. If any existing file has different content, the whole batch stops; nothing is overwritten or merged automatically. Identical content can be installed repeatedly. There is no global installation and no dependency download. If AGENTS or config files already exist, integrate them item by item from the dry-run list.

After installation, run `python .se-codex/se.py demo` from the target root, and add `--project .` when diagnosing the target configuration. To uninstall, review the added files one by one from the `created` list in the installation result; the tool offers no recursive uninstall that could delete other files by mistake.

## Project structure

```text
Serendipity-Epiphany-Codex/
├── AGENTS.md                 # Compact entry point, delivery and memory boundaries
├── se.py                     # CLI entry point
├── .codex/
│   ├── config.toml           # Native Codex settings
│   └── agents/               # Astra / Sol / Terra / Luna role configuration
├── skills-local/             # 4 canonical SE-Codex-specific skills
├── scripts/sync_skills.py    # Merge, atomic installation, and hash verification
├── .agents/skills/           # Generated result: 9 SE core + 4 local skills (core skills in English)
├── src/se_codex/             # Dispatch, execution, memory, and recovery runtime
├── tests/                   # Regression and integration tests
├── examples/                # Example task, goal, and benchmark contracts
└── docs/                    # Runbooks, design, and measured evidence
```

## Documentation

| What you want to do | Document to read |
|---|---|
| Run development tasks or start the goal agent | [Execution and contracts](docs/EXECUTION.md) |
| Manage memory, handle contamination, and confirm recovery steps | [Memory runbook](docs/MEMORY_RUNBOOK.md) |
| Understand the v0.3 safety additions and verification scope | [v0.3 iteration record](docs/ITERATION_V03.md) |
| Compare harness improvements and model differences | [Benchmark design](docs/BENCHMARK.md) · [Real pilot results](docs/PILOT_RESULTS.md) |
| See environment diagnostics and the limits of the sandbox test | [Verification record](docs/EVALUATION.md) |
| Understand what was kept from the original and the implementation boundaries | [Inspection of the original](docs/INSPECTION.md) · [Implementation specification](docs/IMPLEMENTATION_PLAN.md) |
| Plan more general autonomous capabilities | [AGI adoption concept](docs/AGI_ROADMAP.md) |

## Priorities for the next round

If the aim is an agent that is more general and autonomous and can accumulate reliable experience, see the [AGI adoption concept](docs/AGI_ROADMAP.md). It is a phased design proposal and does not claim that multiple models plus long-term memory are AGI.

1. On a host that actually provides Astra with quota available, complete acceptance of native multi-model tasks, record latency, usage, and rework rate, and then adjust the difficulty tiers.
2. Enable the generated permission configuration in a dedicated worker task, and verify the overall boundary of MCP, other tools, and the real database. For highly sensitive environments, use a separate OS identity or a managed broker.
3. Connect receipts and a compensation interface to external tools that are actually used. Start with Git / file workflows, then expand as needed.
4. Decide whether semantic retrieval is needed from the actual recall quality. The current version uses keyword retrieval and does not add a vector database up front.

Not included: importing global memory, cleaning existing chat content, rebuilding across databases after a disaster, automatic deployment, or GitHub pushes. Each of these needs its own data and acceptance criteria.

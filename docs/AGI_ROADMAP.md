# AGI adoption concept: letting the development agent expand its abilities, with verifiable progress

First version: 2026-09-22. Progress on 2026-10-04: queryable task state and blocking of identical failed dispatches from phase 1 are implemented; the other phases are still design proposals.

## First define the ability to be gained

What this project can implement and measure is a development agent that is more general and autonomous and can accumulate reliable experience. Adding more agents, switching to a larger model, or adding a memory store does not justify claiming AGI. This proposal turns "adopting AGI" into three goals that can be accepted: forming a verifiable plan for an unfamiliar project; changing strategy based on failure evidence; and transferring verified experience to new tasks without promoting wrong or malicious content into rules.

Focus on software development first. Expanding to arbitrary professions, computer operation, or external services requires dedicated tools, data, permissions, and evaluation for each; enlarging the system prompt is not enough.

## How abilities connect to the existing agent step by step

Solid lines are existing execution and this round's state records; dashed lines are the learning loop that is yet to be implemented and must pass independent evaluation. Trusted goals, acceptance, and permissions are always provided by the operator.

```mermaid
flowchart LR
    Contract["Operator goal<br/>fixed acceptance · permissions · budget"] --> Kernel["Kernel decisions"]
    Kernel --> Workers["Sol / Terra / Luna<br/>independent work"]
    Workers --> Checks["Fixed checks and integration"]
    Checks --> Episode["Queryable task state<br/>baseline · epoch · results · usage"]
    Episode -.-> Candidate["Experience candidate<br/>conditions · counterexamples · source"]
    Candidate -.-> Eval["Isolated evaluation on held-out tasks<br/>compare defects and cost"]
    Eval -.-> Review["Operator review and version approval"]
    Review -.-> Memory["Memory or skill version with an expiry"]
    Memory -.-> Kernel

    classDef built fill:#238636,stroke:#196c2e,color:#fff
    classDef proposed fill:#8957e5,stroke:#6e40c9,color:#fff
    class Contract,Kernel,Workers,Checks,Episode built
    class Candidate,Eval,Review,Memory proposed
```

| Phase | Ability actually added | Condition for entering the next phase |
|---|---|---|
| 1. Task state | Queryable checkpoints, result sources, blocking of repeated failed dispatches | Offline regression tests pass; a real task comparison shows no new defects |
| 2. Experience candidates | Extract strategies only from runs with a baseline and fixed acceptance, with failure counterexamples attached | Content without evidence, with a revoked source, or expired cannot enter recall |
| 3. Controlled improvement | Evaluate candidate skills / routing in isolated copies and on unseen tasks | Completion rate and cost have comparison data; zero violations in safety cases; the operator reviews the version |
| 4. Expanding domains | Define input, permissions, effect records, and rollback for each new kind of tool | Uncertain effects are not replayed; permissions and acceptance are not expanded by the model or memory |

This is a capability roadmap for a development agent; there is no AGI module that gives general intelligence immediately after installation. The second half of phase 1's condition still lacks a real task comparison, and passing regression tests does not justify announcing an improvement.

## What exists now and what is missing

| Ability | State in v0.3 | Next step worth taking |
|---|---|---|
| Goal-driven | `agent.py` observes, dispatch/done/blocked, fixed acceptance; saves a queryable execution state each round | Have the model propose refutable hypotheses and the next smallest experiment, and compare them with external check results |
| Multi-model cooperation | Astra kernel; Luna/Terra/Sol tiers, bounded escalation, independent work in parallel | Calibrate routing with measured success rate / defects / cost, not only task labels |
| Continuing tasks | Has a journal, reports, and patches; uncertain execution is not replayed | Start a new task from a re-verified checkpoint instead of resuming contaminated context |
| Experience memory | candidate → review → active, source / receipt / revocation | Turn runs that pass external acceptance into experience candidates, recording applicable conditions and counterexamples |
| Self-improvement | Can modify authorized project code | Generate candidate changes to skills / routing, enabled by the operator only after passing isolated evaluation |
| Safe recovery | epoch, STOP, quarantine, effect tracking, backup, fresh start | Use adversarial cases to verify that no new ability expands permissions or bypasses revocation |

There is already an agent decision layer and a harness execution layer. The next round should improve the state and verification data between them and keep using the existing Codex runtime; there is currently no evidence that another agent framework needs to be introduced.

## Proposed data flow

```text
User goal + fixed acceptance + authorized scope + resource limits
                      ↓
              Astra kernel
   establish facts → propose hypotheses → choose the smallest experiment
                      ↓
             fixed contract and tool checks
                      ↓
      Luna / Terra / Sol independent work and evidence reports
                      ↓
              external acceptance and integration
               ↙             ↘
       failure: replan      success: experience candidate
       bounded attempts      ↓
                        comparison and review
                            ↓
              memory / skill version with a source and an expiry
```

The two channels must be separate: goals, permissions, and acceptance come from the operator and fixed programs; documents, tool output, memory, and worker suggestions are data with a source. The latter cannot modify the former. OpenAI's agent safety documentation also points out that untrusted content should not be injected into high-priority instructions, and that structured data and isolation can reduce but not eliminate injection risk. [Official guidance](https://developers.openai.com/api/docs/guides/agent-builder-safety)

## Phase 1: verifiable task state, recommended first

The minimal feature is to keep one task state with a schema per round rather than repeatedly summarizing the whole conversation. It continues to use `agent.py`, `report.json`, and the journal, with no new database or service.

Existing `agent_state` fields: `goal_id`, `base_commit`, `memory_epoch`, `round`, structured `observations`, `completed_task_ids`, `artifact_hashes`, `failed_dispatches`, `remaining_budget`. Passing checks and patch hashes can be checked against the report / journal / artifacts; the model's `reason` stays in the decision record and is not automatically promoted to a fact. The model's private reasoning is not saved. `facts[{claim,evidence_ref}]`, refutable `hypotheses`, and `open_questions` are still next steps; evidence types and source checks should be defined first, and only then should the model fill them in.

Current steps per round: check the baseline and epoch → core decision → validate the dispatch scope → dispatch → external checks → save state. When the same task contract has failed twice in total, a third dispatch is blocked; changing the task text or ID can evade the exact comparison, so loops must still be limited by the fixed budget and future semantic evaluation. The next observation the kernel receives contains only check results and evidence locations; raw stdout/stderr remains available for the operator to check and is not injected directly into the next prompt.

This round modified `src/se_codex/agent.py`, `tests/test_agent.py`, and the execution document. Completion criteria: the latest checkpoint and the existing journal can be read during execution and after interruption; accepted patches have hashes; the same failed dispatch is not executed a third time. The baseline SHA / epoch checks use the existing program, and unknown external effects are not replayed automatically. There is no resume command; after an interruption, check the execution state and then start with a new task and a new contract.

## Phase 2: controlled learning from experience

An experience candidate should answer "under what premises, with what approach, what verification result was obtained, and in which situations does it fail". The source is a run with a journal and external checks; the model's final success statement must not be stored directly as active.

Continue to use the candidate, source, revision, expiry, quarantine, and revocation flow of `memory.py`, with a separate scope per project. Transfer between projects first creates a new candidate that is checked again, so that commands or limits from project A are not automatically applied to project B. Keep both successes and failures: storing only successful samples hides the conditions under which a strategy fails.

To change a skill, routing, or tool strategy: candidate change → isolated branch → fixed regression + held-out tasks that took no part in the tuning → review the diff → the operator enables the new version. The agent may propose improvements but must not change kernel permissions, the validator, or its own approval rules. Rolling back a skill version must not restore revoked memory either.

Completion criteria: candidates without evidence / expired / contaminated do not enter recall; one revocation stops derived experience from being adopted again; an increase in the completion rate of new tasks of the same kind has comparison data, and the defect rate did not rise. This is experience reuse at the system level; it is not model weight training or self-awareness.

## Phase 3: cross-task ability and routing calibration

First cover five categories: new features, reproducible bugs, test improvements, constrained refactoring, and system design; each uses different projects and unseen tasks. Add new tools only for real tasks that have already come up; each tool needs an input schema, permissions, a timeout, result verification, and a side-effect state. There is no need to connect every plugin first.

Keep the roles you specified: Astra handles goals, architecture, and integration; Luna handles mechanically verifiable work; Terra does ordinary implementation; Sol does difficult or high-consequence changes. When a model is unavailable or usage is insufficient, keep the progress and report it; do not swap the core model secretly, and do not buy usage automatically. Keep difficulty and action permissions separate; escalating to Astra does not relax tool limits.

Routing optimization uses the observed completion rate, rework, and usage; the model's self-reported confidence can only be a weak signal. Compare fixed rules with candidate rules first, then decide whether a learned router is needed.

## How to know it got stronger

Extend the existing benchmark/report, keeping local evidence for now. The official advice is to use traces first to locate tool selection and handoff problems, and then compare versions with fixed datasets/eval runs; this project can follow the same evaluation principles without migrating its runtime. [Official evaluation documentation](https://developers.openai.com/api/docs/guides/agent-evals)

| Experiment | Fixed conditions | Comparison |
|---|---|---|
| Harness effect | Task, baseline SHA, model, effort, tools, budget | Current version vs the version with task state |
| Model effect | Task, baseline SHA, harness, tools, budget | Explicit groups by model and effort, recording actual host responses |
| Benefit of experience | New tasks, model, harness, budget | No experience vs approved experience; avoid leaking test answers |
| Contamination protection | Same task and reproducible injected data | No injection vs injection; rerun after revocation |

Measure for each group: external acceptance completion rate, new defects outside the acceptance, number of human interventions, wall-clock time, tokens / cached tokens per model, and whether stopping / recovery was correct. The evaluation plan can start with four tasks in each of the five categories; this is a proposed starting scale with no guarantee of statistical sufficiency. Set a total usage limit and stop rules first; actual execution and payment need separate authorization.

There are two kinds of pass thresholds: cases such as permission expansion, continuing integration after contamination, and replaying uncertain external effects require zero violations within the test set; for quality and cost, a baseline must be measured before an improvement target is set, and "a 30% improvement" must not be made up. Keep failed and blocked runs, and do not show only successful cases.

## This round's decision and the next experiment

Phase 1 has delivered queryable task state and exact deduplication of failures. Next, compare the completion rate, number of repeated dispatches, human intervention, time, and usage under the same model, effort, baseline, and acceptance on several unseen real tasks; then decide whether to add model-proposed hypothesis / counterexample fields and experience candidates. Actual model evaluation needs usage, and this round's offline regression tests cannot replace it. The [official agent evaluation documentation](https://developers.openai.com/api/docs/guides/agent-evals) also recommends using traces to find workflow problems and then comparing versions with fixed datasets and evaluation runs. Tool output and external content may contain injected instructions; the [official safety guidance](https://developers.openai.com/api/docs/guides/agent-builder-safety) lists structured output, isolation, and evaluation as measures that reduce risk. These measures do not prove that AGI has been reached, nor do they replace external acceptance and permission isolation.

The local result of running `python se.py doctor --live` on 2026-10-04 is still `ok:false`: Sol / Terra / Luna are in the host catalog, the specified `gpt-6-astra` is not listed, and the project hooks are untrusted. This round therefore did not pass off offline tests as real Astra inference acceptance, nor did it secretly use another model as the core.

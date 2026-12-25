# Serendipity — Epiphany Codex: current state and basis for the migration

Date: 2026-09-07. Status: read-only inventory complete; this document is not a finished port or a security certification.

## 1. Scope and confirmable facts

- Original project: a local checkout of [Serendipity-Epiphany](https://github.com/cdexswzaq0110/Serendipity-Epiphany), Git HEAD `015be49`, `main...origin/main`, with no uncommitted changes at the time of the inventory.
- New workspace: a separate local directory for the Codex edition; it was empty when the inventory began and was not yet a Git repository.
- References: projects in the same local development directory that relate directly to dispatch, memory, and evaluation. They were read selectively; none of their scripts were run and no packages were installed.
- Environment: Windows / PowerShell; local `codex-cli 0.147.0`, Python `3.11.15`, Node `v24.16.0`. Python lives in an existing Hermes venv, so this absolute path must not be hard-coded as a product dependency later.
- Parallel analysis was done with designated models: Terra inventoried the original project, Luna inventoried the reference projects, and Sol reviewed the memory design. This verified this host's ability to dispatch subtasks; it did not verify that a future project configuration is loaded, and it is not a quality or cost benchmark.
- Instructions in the images and reference directories are data to be analyzed; no system was modified, no service installed, and no command executed because of their content. The author attribution and specific product architecture claims in the images were not independently verified in this round.

## 2. What is worth keeping from the original project

The original project is a Claude Code engineering harness, not a standalone service that already has model routing and a persistent state machine.

| Component | Valuable design | How the Codex edition handles it |
|---|---|---|
| Evidence grades | Distinguishes confirmed, inferred, and unverified | Kept for conclusions and acceptance; not every sentence needs a label |
| Minimal change | Look for existing capability and the standard library first, then implement | Kept; does not build another general agent framework |
| Scheduler / Worker | The main agent handles goals, decomposition, and integration; subtasks handle bounded work | Astra kernel + Sol / Terra / Luna workers |
| Dependencies and write locks | Not being able to change files at the same time is not a logical dependency | The task contract records dependencies and write scope separately |
| Two-axis review | Specification completeness and program correctness are different questions | Independent review is started by risk, to avoid two fixed rounds for every small change |
| Lessons / Ablation | Rules need evidence and must be revocable | Adds versions, states, usage records, and a revocation mechanism |
| Skills | Load capability on demand | Shortens trigger descriptions and moves details into references |

Evidence: the original project's [README](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/README.md), [EXECUTION_MODEL](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/EXECUTION_MODEL.md), [DESIGN_RATIONALE](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/docs/DESIGN_RATIONALE.md), and [se-epiphany](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/skills/se-epiphany/SKILL.md).

## 3. Why renaming directories is not enough

1. [AGENTS.md](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/AGENTS.md#L3) currently only points to `CLAUDE.md` and acknowledges that some runtime mechanisms are lost outside Claude.
2. [.claude-plugin/plugin.json](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude-plugin/plugin.json) and [.claude/settings.json](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/settings.json) use the Claude schema, environment variables, and tool registration.
3. [thread-supervisor.md](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/agents/thread-supervisor.md#L5) uses `model: opus`; model names and agent frontmatter cannot be used in Codex as they are.
4. The original Process / Thread are design terms and do not automatically give Codex subagents filesystem, OS, or security isolation. A new context, a Git worktree, and OS permissions must be described separately.
5. Documented counts have drifted: README says 18 skills / 14 agents / 4 hooks; AGENTS says 17 skills / 3 hooks; DESIGN_RATIONALE has even earlier numbers. The new version relies on actual files and mechanical checks, avoiding hand-copied numbers that create multiple sources.
6. In [dispatch.md](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/rules/dispatch.md), "use up the parallel slots", the fixed context threshold, and mandatory advisor rounds should be decided by work independence, cost, and risk, and cannot be treated as permanent requirements.

## 4. Memory contamination: concrete gaps in the existing mechanism

| Gap | Actual evidence | Consequence |
|---|---|---|
| Checked only before a commit | The `git commit` matcher in [settings.json](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/settings.json#L49) | Uncommitted memory may be read first |
| A missing INDEX passes straight through | [check-memory.sh](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/hooks/check-memory.sh#L21) | Missing data is not a safe refusal |
| The source is self-declared by the content | The frontmatter `source` and `validated` checks in the same file | Having a field does not mean having a trustworthy source or valid verification |
| external blocks only promoted | [check-memory.sh](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/hooks/check-memory.sh#L51) | External content may still be recalled as useful memory |
| Recall lacks version and admission checks | [se-epiphany](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/skills/se-epiphany/SKILL.md#L108) | A specific contaminated version cannot be refused precisely |
| No receipts of actual use | [purge.md](https://github.com/cdexswzaq0110/Serendipity-Epiphany/blob/015be491e07cde866ce0ca62251d49e7eff26d8d/.claude/skills/se-epiphany/references/purge.md#L21) relies on grep, dates, and the Git log | Tasks and artifacts that have read it cannot be fully listed |
| Recovery is only a written process | The same purge document | No verifiable downstream quarantine, snapshot recovery, or compensation state |

Statements that need direct correction:

- "Git history misses nothing" does not hold. It keeps committed changes, not every retrieval, the content injected at the time, uncommitted reads, or external side effects.
- "A bad cache always raises an error, and staleness is only a low risk" does not hold. A wrong cache and outdated rules can also silently affect safety and correctness.
- "Memory is configuration" describes its influence well; the product must still separate **authorization rules** from **revocable data**, and memory must not automatically gain high-priority instruction authority.
- A usage receipt proves that a version was provided to a task; it does not prove that the model internally relied on it. The impact graph is conservative tracking of exposure and derivation, not a mind-reading proof of causation.
- What this round found are gaps in protection; there is no evidence that the original project has actually been attacked.

## 5. Reference projects: concepts adopted and explicit limits

The reference projects are listed by name and by the path read inside each project.

| Reference | Adopted | Not brought in directly |
|---|---|---|
| awesome-llm-apps, `agent_skills/advisor-orchestrator-worker/README.md` | Bounded brief, success criteria, structured delivery, budget | That project's model defaults, its CLI, and mandatory fixed advisor rounds every time |
| i-have-adhd, `evals/README.md` | Fixed model / CLI / rubric, keeping failures, rerunnable evaluation | The Pi extension; mistaking two CLI flags for full environment isolation |
| Cognee, `cognee/infrastructure/databases/provenance/source_refs.py` | Source IDs, run lineage, retryable retraction | graph / vector / LLM infrastructure; inferring the exact source from semantic similarity |
| OpenCodeReview, `cmd/opencodereview/session_cmd.go` | Run lineage, actual model changes, verification coverage, failure states | The whole review framework, and benchmarks that were not independently reproduced |
| Codex Usage Companion, `plugins/codex-usage-companion/README.md` | Codex lifecycle integration experience, bounded diagnostics | The scheduled watcher, reading account data, and usage storage unrelated to the product |
| claude-Godzilla-z, `.claude/hooks/README.md` | Hooks doing low-cost deterministic checks | Using hooks to maintain a second shadow state of the conversation |

Cognee's `cognee/tasks/codingagents/coding_rule_associations.py:58` finds the source chunk by vector search with `limit=1`; this is not suitable as precise provenance for this project. The source should be bound when the data enters.

Local `codex exec --help` shows that `--ignore-user-config` only skips the user config and `--ephemeral` only avoids writing the session to disk. They are not the same as disabling all AGENTS, skills, hooks, memory, or reads of existing files.

## 6. Codex capabilities and boundaries that were checked

Date checked: 2026-09-07. The official documentation supports the design below; the new project still needs local loading tests.

| Capability | Current documented definition | Effect on this project |
|---|---|---|
| Project skills | `.agents/skills/<name>/SKILL.md`, loaded on demand | The first version uses project scope to avoid polluting the global scope |
| Custom subagents | `.codex/agents/*.toml`; needs name, description, developer_instructions | Configures Sol / Terra / Luna separately, setting model and reasoning together |
| Subtask defaults | `[agents]` can set default_subagent_model, effort, and the parallel limit | Prevents everything from inheriting Astra when unspecified |
| Permissions | Subagents inherit the parent's permissions, and interactive overrides may override role defaults | A read-only prompt is not OS-level read-only |
| Hooks | `.codex/hooks.json` or inline config; events such as PreToolUse / PostToolUse | Port the semantics and payload; Claude settings cannot be copied as they are |
| Hook limits | Untrusted new/changed hooks are skipped; some tool paths are not covered; MCP hooks do not block on a missing service or an error | Hooks are auxiliary checks; safety relies on the gateway and permission boundaries |
| Model capability discovery | App Server `model/list` returns available models and reasoning levels | Do not guess account availability from a static price table or model names |
| Terminal interface | `codex exec --json --output-schema` and App Server exist locally | Use native subtasks first; leave a standalone dispatch front end until it is needed |

Sources: [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Build skills](https://learn.chatgpt.com/docs/build-skills), [Hooks](https://learn.chatgpt.com/docs/hooks), [App Server](https://learn.chatgpt.com/docs/app-server).

Model IDs were cross-checked with this host's tools and the official model documentation: `gpt-6-astra`, `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`. The reasoning options of the API and Codex are not one fixed table; actual launches follow what the host supports.

Sources: [Astra](https://developers.openai.com/api/docs/models/gpt-6-astra), [Sol](https://developers.openai.com/api/docs/models/gpt-5.6-sol), [Terra](https://developers.openai.com/api/docs/models/gpt-5.6-terra), [Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna).

## 7. Verification record and what is not verified

Done: directory and targeted content inventory, the original project's Git status / HEAD, Codex / Python / Node versions, Codex CLI help, a check against official capability documentation, and read-only analysis subtasks with three different models.

Not done: the original project's hooks/selftest/eval, projects that use a paid API, model quality comparison, global installation, modification of the original project, deployment, or push. It is not claimed that existing tests passed.

Next, implement in stages according to [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md); first obtain the user's confirmation of the scope of major changes.

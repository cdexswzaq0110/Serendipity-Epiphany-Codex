# Changelog

## Unreleased

- English edition: the README, `docs/`, and the output of `scripts/sync_skills.py` are now in English. The Traditional Chinese README is kept as `README.zh-TW.md`.
- Skills synchronized to SE 3.0.0 (`0712a40`), the English version of the bundle. This is more than a translation: upstream also rewrote parts of the reference files, mostly in `se-technical-design`.
- The installer also copies `README.*.md`, so the language link works in installed copies.

## 0.4.1 - 2026-12-01

- Skills synchronized to SE 2.2.0 (`92d3cf3`). Among the core skills only `se-technical-design` changed: one item was added to both the verification and anti-pattern sections. Every slice must pass through all the layers, carry its own tests, and be verifiable on its own; the first slice must already run and be testable; do not slice by layer. The evidence is a real Agora run that sliced by layer into 4 tasks and added tests only at the end.
- The extended skill `se-agent-eval` added in SE 2.2.0 (four-tuple, hidden grader, pass^k, measuring "claims completion but fails") and the nested-execution additions to `se-preflight` are both in the extended set; they are not installed by default and appear only with `--with-extended`.
- For the comparison table and the entries not included, see `docs/design/2026-12-01-v2.2-coverage/` in SE.

## 0.4.0 - 2026-11-17

- Skills are now synchronized from the SE 2.1.0 bundle (2.1.0 consolidates PRs #6–#15 of SE main; the full procedures of the core skills are in their own `references/`). Nine core skills and four `skills-local/` skills are merged atomically into `.agents/skills/`, with a single manifest that verifies missing files, unexpected files, and normalized SHA-256.
- Old names: `se-discovery` → `se-problem-definition`; `se-system-design` → `se-technical-design`; `se-two-axis-review` → `se-spec-review` + `se-quality-review`; `se-debug` keeps its name but now uses the canonical SE 2.1.0 content.
- Live model resolution follows the app-server `model/list` and keeps the requested/resolved model, source, and reason; the cache is only for diagnostics.
- `run` / `agent` default to a single pass followed by fixed external acceptance; only failures enter bounded repair.
- Documented the Agora execution mode and the standalone `se.py` mode for when there is no Agora.

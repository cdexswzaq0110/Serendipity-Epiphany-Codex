# v0.2 real execution and iteration results (2026-09-08)

## Conclusion

This round completed an execution harness that can actually call Codex and a model decision agent, and ran the closed loop on real project tasks. **There is no evidence that it is stronger or cheaper than the original across the board.** Instead, the small-task comparison revealed an oversized skill index and insufficient acceptance coverage; both problems have been addressed with implementation changes and regression tests.

## Development-time trial with the same tasks and the same starting point

The baseline is fixed at `dcb1891d783866a4ab5e64fa08ab9d7c8ee92722`. The tasks are compatibility of ordinary worker defaults and the path of the memory runbook after installation; each arm did both tasks, once per task. All effort is low. Each task used an independent Git clone and fixed Python acceptance, with the order interleaved by seed.

| Workflow / model | Passed the original contract | Also passed later engineering checks | Total seconds | Native total tokens (including cached input) | RPC human-input requests |
|---|---:|---:|---:|---:|---:|
| single-pass / Luna | 2/2 | 1/2 | 141.234 | 400,419 | 0 |
| closed-loop / Luna | 1/2 | 0/2 | 181.655 | 523,128 | 0 |
| closed-loop / Terra | 0/2 | 0/2 | 182.031 | 544,939 | 0 |

The three unfinished closed-loop trials stopped after native usage reports exceeded the 250,000 threshold. Time includes outer execution and checks, and tokens are the host's cumulative usage; cached input is included, so this number cannot be converted directly into money. The human intervention column counts only RPC input requests during execution; it does not mean that no human / main-agent corrections were made while developing this tool.

The original contract did not check that "ordinary worker defaults must not be applied when there is no kernel or specialist configuration". Both routing artifacts failed this check, which was added afterwards; each has one confirmed engineering defect and cannot be considered correct just because the original acceptance succeeded. This is a post-hoc review, not a held-out test fixed in advance. The official implementation allows only ordinary Terra routing to use the complete worker defaults and keeps the explicit failure when the kernel, Sol, or other settings are missing.

The two arms with the same model show workflow/prompt/context differences; the two arms with the same workflow and effort show model differences. The sample is too small, was not repeated, and the tool was modified during development, so these are only descriptive trials. The original Claude harness was not run, so this table cannot decide whether the original or the Codex edition is stronger overall.

An earlier trial failed because the case declaration touched a protected path and the 100,000-token threshold was too low; it is still kept in local state and was not deleted from the original records. For the completed data and limitations, see also the [structured results](PILOT_RESULTS.json). The acceptance in the current example has been strengthened, so future new results cannot be merged directly with results from the old contract.

## Adjustments based on the results

- Removed the full skill index from ordinary small-task workers; a skill is provided only for architecture and review work, or after an observed verification failure. The kernel keeps the complete short index.
- Provided the fixed verification argv to the worker, reducing the round trips spent finding out how to test.
- Check usage before accepting a result; the native side only offers stopping after observation, with no hard token cap, and the documentation and reports state this limit explicitly.
- Implemented regression tests for the kernel/default boundary and narrowed the path replacement in installed documents.
- The new benchmark saves a manifest snapshot and executor hashes; old trials are traced back through each run's saved manifest, events, and patch.

Among these changes, shrinking the worker index was adopted after the comparison above; the whole matrix was not rerun, so it cannot be claimed that the gap in the table has been eliminated.

## The real goal agent

A complete native run on the installer path problem, using the same baseline:

```text
Luna kernel reads the goal → dispatch
→ Terra medium worker implements → external Python checks → isolated integration
→ Luna kernel reads the result → done
→ final external checks pass → result.patch is produced
```

The result was `completed`, with three native turn starts, 155.672 seconds, and 464,013 total tokens, of which cached input was 358,144. The real thread/turn ID was kept each time; the separate underlying model identity is still unknown, and only the host settings and reroute events can be checked. This run explicitly specified a Luna kernel to verify a simple task and is not an Astra kernel acceptance. The final patch did fix the installer; after adopting it, the official version further limited the string replacement to the inline runbook path.

## Locally reproducible verification

Run `python se.py test`. A model stand-in is used for deterministic state-machine tests; the Git clone, scope, acceptance argv, patch integration, epoch stop on contamination, dependency blocking, parallel barrier, bounded escalation, and hash chain checks are all actually executed. The native trials above are entirely separate from these stand-in tests.

This round does not include production deployment, a GitHub push, fixing native Astra availability, isolation of all external tools, global chat cleanup, or large-scale performance conclusions. Safety recovery still follows the [memory runbook](MEMORY_RUNBOOK.md).

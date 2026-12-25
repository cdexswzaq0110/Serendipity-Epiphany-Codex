# Stage 8: Resilience and Observability Checklist

Go through every group as working notes. In the deliverable, include only the items that led to a decision, plus one line naming what does not apply and why. A blank does not tell the reader whether you considered it.

If an answer is already in another section, point to it. Do not write it twice.

## Competing for state

- Which operations compete for the same state? What protects it? Go from simple to complex: conditional update, row lock, optimistic concurrency, reservation.
- If several locks are taken, are they always taken in the same order?
- Is there a hot key? Can the problem be changed instead, by splitting a counter or aggregating beforehand?

Use a single-node solution first. If `UPDATE ... WHERE status = 'available'` solves it, do not introduce a distributed lock.

## Overload

| Layer | Question |
|---|---|
| Rate limiting | Per user, IP, tenant or endpoint? |
| Concurrency limiting | What protects thread and connection pools? |
| Queueing | Which work can wait? |
| Autoscaling | What triggers it? Queue depth or latency usually says more than CPU. Is it fast enough for the spike? |
| Load shedding | What is dropped first? Usually retries, then low priority, then non-core features |
| Isolation and backpressure | Which dependencies need their own pool? Can downstream slow upstream down? |

A queue absorbs a burst. It does not fix a permanent shortage: a queue that keeps growing means too little capacity, not too small a queue.

## Calls that can fail

| Defence | Question |
|---|---|
| Timeout | Does every external call have one? Start at 2-3x the dependency's p99, within the caller's own budget |
| Retry | **Only when repeating is safe:** a read, an idempotent write or a call with an idempotency key. Then retry timeouts, 5xx and 429, but not other 4xx or business errors. If a duplicate would break a red line, do not retry an unclear result; see "At least once or at most once?" in `deep-dive-patterns.md` |
| Idempotency | Does each state-changing call carry a key? |
| Backoff and jitter | Without jitter, clients retry together and cause a second spike |
| Failover | Can switching lose data, or leave two leaders? |
| Fallback | What does the user see when the dependency is down? |

Timeouts are the most basic defence and the most often forgotten. Without one, a slow dependency fills the caller's thread pool and takes it down as well.

## Protecting data

- Queues usually deliver at least once. Do consumers deduplicate in the same transaction as their write?
- Who is alerted by the dead-letter queue, and what do they do?
- What reconciles your database with external systems, and how often?
- If an upload succeeds but saving its metadata fails, what cleans up?
- Backups: are they on a different machine or service from the database? How much data may be lost, how long may recovery take, and has a restore been tested?
- After a restore, which external actions (payments, messages) might be repeated, and how are they reconciled first?

## Metrics

| Signal | Note |
|---|---|
| Latency | Separate successes from failures. Fast failures make the average look good |
| Traffic | Requests per second, by path |
| Errors | Include silent ones: status 200 with wrong content |
| Saturation | CPU, memory, connection pool, queue depth |

Metrics by component:

| Component | Watch |
|---|---|
| Cache | Hit rate, evictions, hot keys, database load on a miss |
| Queue | Depth, age of the oldest message, consumer lag, retries, dead letters |
| Shards | Load and latency per shard, skew, cross-shard queries |
| Real-time | Open connections, reconnect rate, publish lag |
| Search | Query latency, indexing lag |
| Long tasks | Start delay, duration by type, duplicate runs |

Global averages hide problems. One shard at 100% and nine idle ones average 10%.

## Alerts

**Wake people for symptoms, not causes.**

- Bad: CPU above 80%. Users may not be affected.
- Good: error rate above 1%, or p99 above the target for 5 minutes. Users feel it.

Broken invariants are the exception. Alert on the first double booking, not on a rate.

An availability target should not be 100%. A 99.9% target allows about 43 minutes of failure in a 30-day month, and that budget tells the team when to pause features and fix stability.

## Logs and traces

- Structured logs with a request ID, no personal data or secrets.
- Sample routine logs, keep all errors, set a retention period.
- Trace requests across services once there is more than one.

Order of use: metrics show **that** something is wrong, traces show **where**, logs show **why**.

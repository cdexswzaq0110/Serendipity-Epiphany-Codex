# Resilience and Observability Checklist (Stage 8)

Run through it once; not every item needs depth. **If you checked an item and judged it not applicable, write down why.** A blank and "not applicable" are two different things.

---

## Resilience

### Resource contention

```
□ Which operations compete for the same state? What protects it?
   (atomic update → row lock → OCC → reservation mechanism, from low to high complexity)
□ If locks are used → are they acquired in order to prevent deadlock?
□ Is there a hot partition / celebrity problem?
   Can the problem itself be changed? (counter striping, pre-aggregation, splitting the hot spot into N keys)
```

**Complexity ladder: use a single-node solution first, and go multi-node only when it cannot hold.** If one conditional update, `UPDATE ... WHERE status='available'`, solves it, do not start with a distributed lock.

### Overload protection (six layers)

```
□ Rate limiting        per user / IP / tenant / endpoint
□ Concurrency limiting protects thread pools and connection pools (closer to real resources than a rate limit)
□ Queue peak shaving   which work can be asynchronous?
□ Auto-scaling         what is the trigger metric? Prefer queue depth or P99 latency, not CPU alone
□ Load shedding        what is dropped first under overload? Retried requests → low priority → non-core
□ Request prioritization / Bulkhead / Backpressure
   Which dependencies need isolation? (start with 3–5) Can downstream tell upstream to slow down?
```

**A queue absorbs bursts, but it cannot hide permanent overload.** A queue that keeps growing means insufficient capacity, not a queue that is too small.

### Reliable delivery (six lines of defense)

```
□ Timeout        Does every external call have one? How was the value chosen? (2–3 times the downstream P99)
□ Retry          What should be retried? 5xx / timeout yes; 4xx / business errors no
□ Idempotency    Do state-changing operations have an idempotency key?
□ Backoff+Jitter Is there exponential backoff with jitter? (without jitter, synchronized retries cause a second peak)
□ Failover       Can switching lose data? Synchronous / semi-synchronous / consensus / fencing token
□ Fallback       What is the degraded response? What is returned after the circuit breaker opens?
```

**The timeout is the most basic line of defense and the one most often forgotten.** A call without a timeout eats up the upstream thread pool, and one slow downstream drags down the whole chain.

### Data protection

```
□ The queue is at-least-once → is the consumer idempotent? (deduplication table + write in the same transaction)
□ Does the DLQ have an alert? Who handles it?
□ Reconciliation job: reconciles the DB with external systems (storage / third parties)
□ Cleanup of partial failures: when the upload succeeds but the metadata write fails, who reclaims it?
```

---

## Observability

### Metrics — the four golden signals

```
□ Latency     separate successful from failed requests (failures are often fast and pull the average down)
□ Traffic     RPS
□ Errors      separate explicit 5xx from implicit errors (returns 200 but the content is wrong)
□ Saturation  CPU / memory / connection pool / queue depth
```

**Alert on symptoms, not on causes**:

- ❌ CPU > 80% (alert fatigue, and high CPU does not necessarily affect anyone)
- ✅ Error rate > 1%, P99 latency > 1 second (users really feel it)

### Metrics specific to each system type

| System | Specific metrics |
|---|---|
| Cache | hit rate, eviction rate, hot key distribution, DB fallback QPS, origin offload |
| Queue | queue depth, oldest message age, consumer lag, retry rate, DLQ count |
| Sharded | per-shard QPS/CPU/latency, traffic skew, number of cross-shard queries |
| Real-time | active connections, reconnect rate, pub/sub lag, per-topic subscribers |
| Search | search latency, indexing latency, sync lag, segment count, shard size |
| Long tasks | scheduled delay, processing time by job type, duplicate execution count |

> **Global averages lie.** Look at p95/p99, per key, per shard, and per tenant. If one shard is burning at 100% while the other nine are idle, the average is only 10%.

### Logs

Structured JSON + correlation ID · sample INFO, keep 100% of ERROR · TTL 30–90 days.

```
❌ logger.info("User 123 created order 456 for $100")
✅ logger.info("order_created", user_id=123, order_id=456, amount=100)
```

### Traces

OpenTelemetry + context propagation across services.

**How the three work together in troubleshooting**: Metrics tell you **there is a problem** (P99 jumped) → Traces tell you **which segment it is in** (some downstream service is slow) → Logs tell you **why** (the actual error of that request).

### SLI / SLO / Error Budget

**An SLO should not be 100%.** 99.9% → a budget of 43 minutes per month. The budget is used to decide "should we push features now, or fix stability?"

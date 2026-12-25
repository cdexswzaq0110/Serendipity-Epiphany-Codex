# Stage 6: Deep Dive Patterns

Choose the bottleneck first, then look here for the pattern. Do not choose a pattern because it is listed.

## Symptom to pattern

| Symptom | Pattern |
|---|---|
| The same answer is requested over and over | **Scale reads,** in this order: index, query shape, denormalize, replica, cache, CDN |
| Many state changes that need different guarantees | **Scale writes:** sort them into the four classes below and give each its own path |
| Work does not fit in one HTTP request | **Long-running tasks:** job record, queue, workers, and a watcher that recovers stuck jobs |
| Large files, but queries only need metadata | **Blobs:** metadata in the database, bytes in object storage, presigned URLs, multipart upload |
| Clients must learn of changes quickly | **Real-time updates.** Two separate hops: source to server (pub/sub) and server to client (polling, SSE, WebSocket) |
| Ranking by relevance, not exact match | **Search:** change capture into a search index, relevance ranking, boosting |
| Insight from raw events | **Data pipeline:** batch or stream, enrichment, pre-aggregated tables |
| An LLM needs authoritative or private knowledge | **Retrieval:** ingestion, hybrid retrieval, reranking, answers that cite sources |
| Many users want one limited resource | **Contention,** simplest first: conditional update, row lock, optimistic concurrency, reservation with expiry |
| Traffic exceeds the limit | **Overload protection:** see the overload section of `resilience-checklist.md` |
| An external dependency is unreliable | **Reliable delivery:** timeout, retry, idempotency, backoff with jitter, failover, fallback. First settle the question below: at least once or at most once? |
| A reply arrives after the state has moved on | **Late success:** see below |

### Four classes of write

| Class | Example | Path |
|---|---|---|
| Must be correct now | Payment, seat booking | Synchronous transaction, as short as possible |
| Must not be lost, may be late | Confirmation email, invoice | Saved in the same transaction (outbox), then a queue |
| High volume, some loss acceptable | Views, clicks, telemetry | Buffered and batched |
| Derived from other data | Counters, search index, feeds | Rebuilt asynchronously from the source of truth |

### At least once or at most once?

After a timeout you do not know whether the other side acted. Decide what is worse, a duplicate or a miss, **before** choosing a retry policy:

| Worse outcome | Policy | What it costs |
|---|---|---|
| **A miss** (an order never reaches the warehouse) | Retry until confirmed; the receiver deduplicates by key | Duplicates, unless the receiver is idempotent |
| **A duplicate** (paying twice, sending the same reminder twice) | Save the attempt before calling. After an unclear result, **do not resend**. Look up the status, or hand it to a person | Some misses, which someone must be able to see |

If the provider accepts an idempotency key or offers a status lookup, use it. Then a retry is safe and most of the trade-off disappears. If it offers neither, no design gives exactly once; say so plainly.

### Late success

A payment is confirmed after its reservation expired. Choose one and write it into the state machine:

- **Authorize first, capture later.** Capture only if the reservation is still valid, otherwise release the authorization. Preferred when the provider supports it.
- **Try to reserve again.** If the item is still free, complete the order. If not, refund automatically.
- **Make the reservation outlast the payment window,** including the provider's longest delay, and keep the refund path as a fallback.

## Ready-made sets

Use these as a starting point when the system clearly fits one type. Drop any item your estimates do not justify.

| Type | Deep dive 1 | Deep dive 2 | Deep dive 3 |
|---|---|---|---|
| **Read-heavy** | Fast read path: index, cache, CDN, hot keys | Cache correctness: expiry, invalidation, versioned keys | Growth: stateless servers, replicas, when sharding becomes necessary |
| **Resource competition** | Preventing double booking: conditional update, unique or exclusion constraint | User experience under contention: a reservation with expiry, so the lock is held for milliseconds while the user takes minutes | Surviving the opening spike: a waiting room (sizing in `estimation-tables.md`), queue, backpressure |
| **High-volume events** | Absorbing writes: write classes, partition key, hot partitions | Fast aggregation: columnar store, batch or stream, materialized views | No loss, no double counting: at-least-once delivery, idempotent consumers, deduplication |

## What makes a deep dive convincing

- The problem includes a timeline: "At t=0 both requests read `available`. At t=8 ms both write `booked`."
- The rejected option fails for a reason specific to this system, such as "holding a row lock while the user pays keeps it for up to 5 minutes".
- The verification step names a metric, a threshold and what to do when it is crossed.

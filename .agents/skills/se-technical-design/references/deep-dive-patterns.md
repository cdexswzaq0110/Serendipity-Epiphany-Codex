# Deep Dive Pattern Library

After choosing 2–3 bottlenecks, look here for the matching patterns and combinations that can be applied directly.

---

### Symptom → pattern

| Symptom | Pattern to apply |
|---|---|
| The same answer is requested too many times | Scaling Reads: index → query shape → denormalize → replica → cache → CDN |
| Too many state changes, each needing different guarantees | Scaling Writes: split writes into four classes with different pipelines |
| A request cannot finish within the HTTP timeout | Long Running Tasks: Job/JobRun + Watcher + Queue + Worker |
| The bytes are large but queries are on metadata | Large Blobs: split into five paths + presigned URL + multipart |
| Clients must learn quickly that data has changed | Real-time Updates: two hops |
| Relevance ranking is needed rather than exact matching | Search: CDC indexing pipeline + BM25 + boosting |
| Extracting insight from raw events | Data Pipeline: batch vs stream + CDC / fan-out / enrichment |
| An LLM needs authoritative / live / proprietary knowledge | RAG: ingestion → hybrid retrieval → rerank → grounded generation |
| Many people compete for the same limited resource | Contention: atomic update → row lock → OCC → reservation mechanism |
| Traffic exceeds the system's limit | Overload Protection: six layers of protection |
| External dependencies are unreliable | Reliable Delivery: timeout → retry → idempotency → backoff+jitter → failover → fallback |


### Three ready-made combinations

| System type | Three Deep Dives |
|---|---|
| **A Read-heavy** | ① How to make the read path fast (index → cache → CDN + hot key) ② Cache consistency (TTL + invalidation + versioned key) ③ How to scale (stateless + replica + when sharding is finally needed) |
| **B Resource contention** | ① How to avoid double booking (logical availability / atomic update / unique constraint) ② User experience under concurrency (a reservation mechanism shrinks the contention window from minutes to milliseconds) ③ Not dropping requests at peak (queue + backpressure) |
| **C High-throughput events** | ① How to absorb writes (four classes + partition key + hot partition) ② How to aggregate quickly (OLAP + batch vs stream + materialized view) ③ How to avoid duplicates and losses (at-least-once + idempotency + deduplication table) |


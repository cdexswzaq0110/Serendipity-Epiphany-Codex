# Stage 2 Estimation Lookup Tables

Look at these two when judging the first bottleneck and deciding how to scale.

---

**Step 4: at the same 10k QPS, different systems hurt in completely different places**

| System shape | First bottleneck |
|---|---|
| Read-heavy redirect / content pages | cache hit rate, hot key, network bandwidth |
| Contention for limited resources (room booking, ticket rushes) | row lock, transaction duration, overbooking |
| Matching / ordering-sensitive (trading, chat) | ordering within one key, fan-out, hot partition |
| Long tasks (transcoding, LLM inference) | worker capacity, queue lag, retry, timeout |
| High-frequency location / signal reporting | write throughput (a DB cannot sustain >10k/s), geo query efficiency |
| Massive aggregate analytics | full table scans, OLTP and analytics competing for resources |

**Step 5: symptom → what to think of first, and what not to jump to too early**

| Symptom | Think of first | Do not jump too early to |
|---|---|---|
| Many hot reads | Cache, read replica, materialized view | Sharding |
| Contention on a single row / key | Lock, conditional update, queue by key | More app servers |
| Write peaks that can be deferred | Queue, batch, backpressure | Writing synchronously to every downstream |
| Data volume affects operations | Partition, archive, backup | Many shards from the start |
| High cross-region latency | Regional cache, read replica, async replication | Strong cross-region synchronization for every operation |


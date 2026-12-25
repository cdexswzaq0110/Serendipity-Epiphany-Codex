# Stage 7: Data Layer Decisions

All four questions **must be answered**. Read this document only when you reach Stage 7.

---

### ① Where to store it

For each kind of data, ask: OLTP or OLAP? What shape is the data? What is the access pattern?

| Data | Stored where | Why | Access pattern |
|---|---|---|---|

### ② How to partition it

**First ask: is sharding really needed?** Data volume < a few TB and QPS in the thousands → tune indexes / cache / read replicas first. Consider sharding only when approaching ~50 TiB, writes > 10k TPS, uncached reads must be < 5 ms, or cross-region deployment is needed.

Three conditions for a shard key plus one extra check: high cardinality · even distribution · aligned with query patterns · **whether strongly consistent operations can stay in a single shard** (the most important).

⚠️ Different data models can have different shard keys.

### ③ How to replicate it

Read-heavy, write-light → Single-Leader + read replicas. Multi-DC writes / collaborative editing → Multi-Leader + conflict resolution. Highly available writes with acceptable eventual consistency → Leaderless quorum.

Finance / inventory → semi-synchronous. General → asynchronous + handling of the three replication lag problems.

**Must answer: how is Read-After-Write handled?** Read your own data from the primary / track the LSN / a brief window of reading from the primary.

### ④ How to keep it consistent

**Break the system into paths and decide one by one.** This is the third of the seven iron rules put into practice:

| Path | Consequence of reading stale data | Choice | Protection mechanism |
|---|---|---|---|
| Booking | Overselling, irreversible | CP | transaction + unique constraint |
| Browse | Briefly sees an old price | AP | cache + short TTL |
| Search | Can still see something just delisted | AP | but verify against the source of truth before booking |

Across services: ❌ do not force 2PC ✅ Transactional Outbox + Saga + Idempotency.

**The output must include an Invariant → protection mechanism table.**

---


# Stage 7: Data Layer

Answer all four questions.

## 1. Where is it stored?

For each kind of data: transactional or analytical? What shape? How is it read?

| Data | Store | Why | Access pattern |
|---|---|---|---|

Default to one relational database until an access pattern rules it out.

## 2. How is it split?

**First ask whether it needs splitting at all.** Up to a few terabytes and a few thousand transactions per second, tune indexes, caching, replicas and table partitioning first.

Consider sharding when tuning is exhausted and one of these holds: the data no longer fits comfortably on one node, sustained writes exceed what one primary can take (benchmark it; often around 10k transactions per second), or data must live in several regions.

A shard key needs:

- many distinct values
- even distribution
- alignment with the main query
- **operations that need strong consistency stay inside one shard.** This is the most important one

Different kinds of data can use different shard keys.

If you decide not to shard, say so and write the trigger that would reopen the question.

## 3. How is it replicated?

| Situation | Choice | Watch out for |
|---|---|---|
| Most systems, more reads than writes | Single leader with read replicas | Replication lag |
| Writes in several regions, collaborative editing | Multi-leader | Conflict resolution |
| Writes must stay available, eventual consistency is fine | Leaderless with quorums | Stale reads, repair |

Money and stock: use synchronous or semi-synchronous replication to at least one standby, so that failover does not lose confirmed writes. Elsewhere asynchronous is usually fine.

**Always answer: how does a user see their own write?** Read their own data from the primary, track the replication position, or read from the primary for a short period after a write. With no read replicas, say that the question does not arise.

## 4. How consistent is each path?

Decide path by path. Never apply one guarantee to the whole system.

| Path | Effect of stale data | Guarantee | Protection |
|---|---|---|---|
| Book | Oversold, hard to undo | Strong | Transaction and unique constraint |
| Browse | Old price shown briefly | Eventual | Cache with short expiry |
| Search | A removed item still appears | Eventual | Check the source of truth again before booking |

Across services, avoid distributed two-phase commit by default. Use a transactional outbox, compensating steps (saga) and idempotent consumers.

## Required output: invariants to protections

One row for every invariant from Stage 3.

| Invariant | Protection | What the loser of a race sees |
|---|---|---|
| One confirmed booking per home and date | Unique index on `(home_id, date)` where status is confirmed | `409 Conflict` with alternative dates |

"Checked in application code" is not a protection. Two requests can pass the check at the same moment.

Test each protection against the entity's real shape. A unique index on a start time does not stop two bookings of different lengths from overlapping. That needs an exclusion constraint, fixed time slots or a lock on the parent row.

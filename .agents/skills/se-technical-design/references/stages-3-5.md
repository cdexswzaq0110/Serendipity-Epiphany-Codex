# Stages 3-5: Entities, API, High-level Design

## Stage 3: Core entities and invariants

Get the data structures right first. A good one removes special cases that code would otherwise have to handle.

### Choose 3-6 core entities

Something is an entity if it has its own lifecycle, is queried on its own and has rules of its own. Otherwise it is a field on another entity.

### Answer these for each entity

1. What is it? Key fields and types.
2. Where does it come from? User input, an external system or generated.
3. Who consumes it downstream?
4. Which component is the source of truth?
5. Who modifies it? One writer, or several competing?
6. What is its lifecycle, and how long is it kept?
7. What states can it be in?
8. Is any of it duplicated elsewhere, and what does that cost?
9. Is there a special case that a different structure would remove?

In the document, put questions 1, 4, 5 and 6 in the table. Mention the others only where the answer affects the design.

### Write the invariants

These decide the consistency design later. Format: `Within <scope>, <condition> must always hold`.

```
Within one home_id and date, there is at most one confirmed booking.
Within one vehicle_id, there is at most one trip in ASSIGNED or IN_PROGRESS.
Within one chat_id, message_id strictly increases.
Within one account, balance >= 0.
Within one (alert_id, version, device_id), at most one notification is recorded as sent.
```

Every invariant must map to a concrete protection in Stage 7: unique constraint, exclusion constraint, CHECK, conditional update, row lock or single-writer ownership.

Be careful with promises about the outside world. "Recorded as sent once" can be enforced in your database. "Delivered exactly once" by a third party usually cannot.

### Draw a state machine for every stateful entity

For an entity with only two states, one line of text is enough.

```
CREATED -> RESERVED (expires_at) -> PAID -> COMPLETED
               |                     |
               v                     v
            EXPIRED              CANCELLED
```

Mark the terminal states. Polling, retries and dead-letter handling depend on them. Also state who triggers each time-based transition, and what happens if an event arrives after a terminal state, such as a payment that succeeds after the reservation expired (see "Late success" in `deep-dive-patterns.md`).

## Stage 4: API contract

### Start from the caller

| Caller | Cares about | Default |
|---|---|---|
| External client | Stability, compatibility, easy debugging | REST |
| Frontend combining many resources | Avoiding over- and under-fetching | GraphQL, if its costs (N+1 queries, query complexity limits, field-level authorization) are worth it |
| Internal service | Typed contracts, low latency | gRPC, or REST if the team already runs it |
| Admin or operator | Permissions, audit trail | REST with strict role checks and an audit log |
| Webhook receiver | Retries, deduplication, authenticity | REST with a signature and an event ID |

If the operation is a command and not a resource (`matchDriver`, `scoreFeed`), use an explicit command endpoint. Do not force it into a strange resource.

### Nine-point check

| Point | Question |
|---|---|
| Resource | What is the main resource? Does the URL reflect the domain? |
| Action | CRUD or command? |
| Consistency | Is a new item readable immediately? |
| Idempotency | Does retrying a POST create a duplicate? Is an `Idempotency-Key` needed? |
| Pagination | Offset or cursor? Use a cursor when items are added or reordered while paging |
| Versioning | How are breaking changes shipped? |
| Security | Who may call it? Scopes, roles, ownership checks? |
| Rate limit | Per user, IP, key, tenant or endpoint? |
| Observability | Request ID, latency, error rate, audit log? |

### Tasks too long for one request

Return `202` and a job to poll:

```http
POST /v1/reports        -> 202 Accepted
                           Location: /v1/jobs/job_123
GET  /v1/jobs/job_123   -> { "status": "running", "progress": 40, "result_url": null }
```

## Stage 5: High-level design

Goal: one complete request journey that works. Start with the first line and add a layer only when an estimate or requirement calls for it.

```
1. Client -> API server -> Database        it works
2. + Load balancer / API gateway           more than one server, entry control
3. + Cache                                 Stage 2 says reads are the bottleneck
4. + Queue + worker                        some work can happen later
5. + Object storage + CDN                  large binary files
6. + Search or analytics read model        relevance search or heavy aggregation
```

Write **one numbered flow per functional requirement**. Include the main failure branch for each critical write.

Then justify each component. The third column may not be empty:

| Component | Problem it solves | New problem it introduces |
|---|---|---|
| Cache | Repeated reads hit the database | Stale data, stampedes, hot keys, an unprotected database when the cache is down |
| Queue | A slow downstream blocks the main path | Duplicate delivery, backlog, dead letters, ordering |
| Sharding | One machine's capacity limit | Cross-shard queries, resharding, hot shards |

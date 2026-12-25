# Stages 3–5: Entities, API, High-Level Design

Read this document only when you reach Stage 3. Stages 0–2 and Stage 6 onwards stay in `SKILL.md`.

---

## Stage 3 — Core entities and invariants

**Data structures first, then code. Use good data structures to eliminate special cases.**

### Pick 3–6 Core Entities

Criterion: has an independent lifecycle ∧ is queried independently ∧ has its own invariants. If it is only an attribute of another Entity → make it a field.

### Answer nine questions for each Entity

```
1 What the data is        fields, types
2 Where it comes from     user input / external system / system generated
3 Where it flows          which downstreams consume it
4 Who owns it             which service is the source of truth
5 Who modifies it         a single writer or several competing parties
6 Lifecycle               created → … → terminated; how long it is kept
7 State transitions       draw the smallest state machine
8 Duplicate data          is it denormalized, and what does that cost
9 Special cases           are there any that can be eliminated
```

### Write the invariants ← this step determines the consistency design later

Format: `<within what scope>, <what condition> must always hold`

```
For the same home_id + date, at most one confirmed booking
For the same av_id, at most one ride with status IN ('ASSIGNED','IN_PROGRESS')
Within the same chat_id, message_id must increase monotonically
The account balance must be >= 0
The same (alert_id, version, device_id) is pushed at most once
```

**Every invariant must map to a specific protection mechanism in Stage 7**: unique constraint / CHECK / atomic update / row lock / single-writer ownership.

### A stateful Entity always needs a minimal state machine

```
Booking:  CREATED → RESERVED(+expiration) → PAID → COMPLETED
                         ↓                    ↓
                     EXPIRED              CANCELLED
```

**Terminal states must be explicitly defined**: polling, retries, and the DLQ all depend on them.

---

## Stage 4 — API contract

### First identify the caller

| Caller | What it values | Suggested style |
|---|---|---|
| External client | Stable, compatible, easy to debug | **REST** (default) |
| Front end that combines several resources and whose field needs change fast | Less over- / under-fetching | GraphQL (+ the cost of N+1, complexity, field auth) |
| Internal service | Typed contract, low latency, throughput | **gRPC** |
| Admin / operator | Permissions and an audit trail | REST + strict RBAC + audit log |
| Webhook | Retries, idempotency, signatures | REST + HMAC signature + event_id |

A clear resource lifecycle → REST. Otherwise (`MatchDriver()`, `ScoreFeed()`) → RPC or an explicit command endpoint. **Do not force it into a strange resource.**

### Nine-item checklist (one pass is already quite complete)

```
□ Resource       What is the main resource? Does the URL reflect the domain model?
□ Action         CRUD or a command?
□ Consistency    Is it readable right after creation? Are queries eventually consistent?
□ Idempotency    Does retrying a POST create duplicates? Is an Idempotency-Key needed?
□ Pagination     Offset or cursor? (continuous inserts / changing order → cursor)
□ Versioning     How are breaking changes handled?
□ Security       Who may call it? Token scope, RBAC, ABAC, mTLS?
□ Rate limit     per user / IP / API key / tenant / endpoint?
□ Observability  request id, latency, error rate, audit log?
```

### Long tasks always use the 202 pattern

```http
POST /v1/qr-codes  → 202 Accepted, Location: /v1/jobs/job_123
GET  /v1/jobs/job_123 → { status, progress, result_ref }
```

---

## Stage 5 — High-Level Design

**Goal: draw the complete journey of one request, and get it running first. Do not chase perfection here.**

Start from the Client-Server line and add layers step by step:

```
① Client → API Server → Database        (get it running first)
② + API Gateway / Load Balancer         (entry governance)
③ + Cache                               (if S2 judged the bottleneck to be reads)
④ + Queue + Worker                      (if there is work that can be deferred)
⑤ + Object Storage + CDN                (if there are large binaries)
⑥ + Search / Analytics read model       (if search or analytics is needed)
```

**One FR = one numbered flow.** This is the easiest format to explain clearly.

**Annotate every layer with "why it is here"**, and never leave the third column of the output table empty:

| Component | What problem it solves | **What new problem it introduces** |
|---|---|---|
| Cache | Latency from the redirect path hitting the DB every time | stale data, stampede, hot key, no protection for the DB when the cache is down |
| Queue | A matching failure should not affect the main service's availability | duplicate consumption, backlog, DLQ, ordering |
| Sharding | The capacity limit of a single machine | cross-shard query, resharding, hot shard |

> **The third column is what separates senior from junior.**

---

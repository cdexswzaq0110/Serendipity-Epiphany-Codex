# System Design Document Template (Stage 9 deliverable)

Ten fixed sections. **Section 9 is where the value of this document lies**: a design document without a trade-off summary is just a caption for an architecture diagram.

---

```markdown
# <System name> System Design Document

- Author / date / version
- Status: draft / reviewed / final

## 1. Requirements

### 1.1 Functional Requirements
1. Users should be able to <verb> <noun>, <constraint>
(3–5 items; real work may have more, but mark P0/P1/P2)

### 1.2 Non-Functional Requirements
| Aspect | Target | How it is measured |
|---|---|---|
| Availability | | |
| Latency | p95 / p99 | |
| Consistency | Which paths need which guarantees | |
| Scale | | |

### 1.3 Out of Scope
- (write down explicitly what will not be done)

### 1.4 Assumptions and items to confirm
| Question | My assumption | Impact if the assumption is wrong | Evidence grade |
|---|---|---|---|

## 2. Scale estimation

- Average QPS: ___, peak QPS: ___ (read/write ratio ___)
- Data volume: ___ / day, retained for ___ → total ___
- Latency budget: ___ ms (p95), broken down as follows ...

**First bottleneck hypothesis**
> I judge that the first bottleneck of this system is in ______, because ______.
> So my design handles this layer first and starts with the simplest approach for the others.

## 3. Core entities and data model

### Core Entities
| Entity | Main fields | Source of truth | Who modifies it | Lifecycle |
|---|---|---|---|---|

### Invariants
1. <Within what scope>, <what condition> must always hold (see §7 for the protection mechanism)

### State machine
(one for each stateful Entity; terminal states must be explicit)

## 4. API design

### External API
(annotate each endpoint with: idempotency, pagination method, rate limit dimension)

### Internal API (if any)

### Results of the nine-item checklist
| Item | Decision |
|---|---|
| Resource / Action / Consistency / Idempotency / Pagination / Versioning / Security / Rate limit / Observability | |

## 5. Architecture overview

### Architecture diagram (a text version is fine)

### Flow for each FR
(one FR = one numbered flow)

### Why each component exists
| Component | What problem it solves | **What new problem it introduces** |
|---|---|---|

## 6. Deep Dives

(2–3 of them, each with five parts: problem / option comparison / choice and reason / cost / how to verify)

## 7. Data layer decisions

### Where to store it
| Data | Stored where | Why | Access pattern |

### How to partition it (Partitioning / Sharding)
(Is it really needed? The three shard key conditions + whether strongly consistent operations can stay in a single shard)

### How to replicate it (Replication)
(architecture choice + synchronization strategy + how Read-After-Write is handled)

### How to keep it consistent (Consistency)
| Path | Consequence of reading stale data | Choice | Protection mechanism |

### Invariant → protection mechanism
| Invariant (§3) | Protection mechanism |
|---|---|

## 8. Resilience and observability

(checklist results + key metrics and alert thresholds)

| Metric | Threshold | Who is alerted | On the symptom or on the cause |
|---|---|---|---|

## 9. Trade-off summary  ← this section is where the value of the document lies

| Decision | Choice | What was given up | When to re-evaluate |
|---|---|---|---|

## 10. Risks and what is not covered

- Not covered in this version:
- Known risks:
- Next steps:
```

---

## Writing reminders

- **Give every conclusion an evidence grade** (`rules/evidence-grades.md`): an estimated number is **inferred**; only a load-test number is **confirmed**. Writing estimates as if they were measurements is the easiest mistake to make in this document.
- **Register**: §1 uses L1 business language, §3–§8 use L3 engineering language, and §2 and §9 are the L2 bridge (`rules/register.md`).
- **Section 10 is not a disclaimer**; it is a map for the person taking over. Writing "known risks: none" usually means nobody thought it through.
- Do not write secrets, API keys, personal data, or real endpoints into the document.

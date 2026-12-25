# Stage 9: Document Template

Ten sections, always in this order. Remove the guidance in parentheses. If a section does not apply, keep the heading and say why in one line.

Match length to the problem: about 1,500 words for a small internal tool, 3,000-4,000 for a typical product feature or service, more only for a platform. Do not pad.

**Write each protection once.** Explain it fully where it matters most, usually a deep dive, and refer to it elsewhere by name, such as "exclusion constraint, see deep dive 1".

---

```markdown
# <System name>: System Design

- Status: Draft
- Date:

**Summary.** (3-5 sentences: what it does, the first bottleneck, the key decision and what it costs.)

## 1. Requirements

### 1.1 Functional requirements
1. Users can <verb> <noun>, <constraint>

### 1.2 Non-functional requirements
| Aspect | Target | How it is measured | Label |
|---|---|---|---|
| Availability | | | |
| Latency (p95 or p99) | | | |
| Consistency | (by path) | | |
| Scale | | | |

### 1.3 Constraints and out of scope
(what must be kept: team, existing systems, technology already in use. Then what this version will not do)

### 1.4 Assumptions to confirm
| Assumption | If it is wrong |
|---|---|

## 2. Capacity estimate

| Quantity | Calculation | Result | Label |
|---|---|---|---|
| Average and peak reads per second | | | |
| Average and peak writes per second | | | |
| Data volume over the retention period | | | |

Latency budget: (breakdown)

> The first bottleneck in this system is most likely ___, because ___.

## 3. Entities and data model

| Entity | Key fields | Source of truth | Modified by | Lifecycle |
|---|---|---|---|---|

### Invariants
- I1. Within <scope>, <condition> must always hold.

### State machines

## 4. API

(Endpoints with request, response, important errors and idempotency.)

| Point | Decision |
|---|---|
(all nine points)

## 5. High-level design

### Diagram

### Flows
(one numbered flow per functional requirement, with the main failure branch)

### Why each component exists
| Component | Problem it solves | New problem it introduces |
|---|---|---|

## 6. Deep dives
(2-3, each with Problem, Options, Choice, Cost, How to verify)

## 7. Data layer

### Storage
| Data | Store | Why | Access pattern |
|---|---|---|---|

### Splitting
### Replication
### Consistency by path
| Path | Effect of stale data | Guarantee | Protection |
|---|---|---|---|

### Invariants to protections
| Invariant | Protection | What the loser of a race sees |
|---|---|---|

## 8. Resilience and observability

(Decisions from the checklist, then what does not apply and why.)

| Metric | Threshold | Who is alerted | What they do |
|---|---|---|---|

## 9. Trade-offs

| Decision | Chosen | Given up | Revisit when |
|---|---|---|---|

## 10. Risks and next steps
- Known risks: (include anything here that was not run or tested)
- Obligations to check with a specialist: (regulated data, or "none identified")
- Not covered in this version:
- Next steps:
```

---

## Writing notes

- Section 1 is for everyone: business language, and no product or framework names except as given constraints. Sections 3-8 are for engineers: exact fields, status codes and constraints. Sections 2 and 9 connect the two, so explain what each number or choice means for the business.
- Section 10 is a map for whoever takes over. "Known risks: none" usually means nobody looked.

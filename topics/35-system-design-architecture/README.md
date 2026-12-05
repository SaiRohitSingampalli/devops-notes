# 35 · System design, architecture decisions, and production readiness

[Index](../../README.md) · [← 34 Platform engineering](../34-platform-engineering/README.md) · [36 FinOps →](../36-finops-sustainability/README.md)

> **In short:** System design turns requirements into an architecture that works, survives failures, can be operated, and is affordable. This chapter teaches a repeatable design process: gathering requirements, estimating load and storage, choosing building blocks and an architecture style, designing data ownership, reasoning about reliability and dependencies, building in security and operability, recording decisions in ADRs and C4 diagrams, production readiness, and how to approach system design interviews, including SRE-style non-abstract design.

**Before you start:** Cloud foundations (chapter 18), resilience (chapter 30), databases (chapter 32), and distributed systems basics (chapter 33).  
**Related topics:** [18 Cloud foundations](../18-cloud-architecture/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [32 Databases and caching](../32-databases-data-reliability/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [43 Principal engineering](../43-principal-engineering/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Designing systems that are easy to deploy and operate |
| SRE | Core | Reliability-focused design and production readiness reviews |
| Platform engineer | Core | Designing platform services and their interfaces |

## Contents

- [1. A repeatable design process](#1-a-repeatable-design-process)
- [2. Requirements before components](#2-requirements-before-components)
- [3. Estimating: orders of magnitude](#3-estimating-orders-of-magnitude)
- [4. Building blocks](#4-building-blocks)
- [5. Architecture styles](#5-architecture-styles)
- [6. Designing data](#6-designing-data)
- [7. Reliability reasoning](#7-reliability-reasoning)
- [8. Security in the design](#8-security-in-the-design)
- [9. Designing for operations](#9-designing-for-operations)
- [10. Documenting decisions](#10-documenting-decisions)
- [11. Production readiness](#11-production-readiness)
- [12. System design interviews](#12-system-design-interviews)
- [13. Architecture leadership (for senior engineers)](#13-architecture-leadership-for-senior-engineers)
- [14. Troubleshooting guide (design anti-patterns)](#14-troubleshooting-guide-design-anti-patterns)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 gives the overall process. Sections 2–3 cover requirements and estimation. Sections 4–6 cover building blocks, architecture styles, and data. Sections 7–9 cover reliability, security, and operability. Sections 10–11 cover documenting decisions and production readiness. Section 12 covers design interviews with a worked example. Section 13 is for senior engineers. Sections 14–17 are for practice.

## 1. A repeatable design process

```mermaid
flowchart LR
  R[1. Requirements and constraints] --> E[2. Estimates]
  E --> H[3. High-level design]
  H --> D[4. Deep dives: data, hard parts]
  D --> F[5. Failure modes and limits]
  F --> O[6. Operations: deploy, observe, recover, cost]
  O --> T[7. Trade-offs and decisions recorded]
  T -.revisit when requirements change.-> R
```

There is no context-free "best architecture". A strong design names its requirements, compares alternatives, explains trade-offs, plans how to validate assumptions, and accounts for the cost of operating it.

## 2. Requirements before components

### Kinds of requirements

| Kind | Questions |
|---|---|
| Functional | What must the system do? Which user journeys matter most? |
| Scale | How many users, requests, events, and bytes? Peak versus average? Growth? |
| Latency | What response times do users and callers need, at which percentile? |
| Availability | What SLO? What happens to the business during downtime? (chapter 28) |
| Consistency and correctness | Which data must never be wrong, lost, or duplicated? Which can be stale, and for how long? |
| Durability and recovery | RTO and RPO per data set (chapter 30) |
| Security and privacy | Data classification, regulations, residency, audit needs |
| Cost | Budget, cost per transaction targets |
| Team and time | Skills available, team size, deadline, existing platforms |

**Separate hard requirements from preferences**, and **write down assumptions** ("we assume orders are under 50 items"). Revisit them when evidence changes. Many bad designs come from solving the wrong problem precisely.

## 3. Estimating: orders of magnitude

Estimates tell you whether you need one database or a sharded fleet, one server or hundreds. Round aggressively; the goal is the right order of magnitude.

```python
"""Back-of-the-envelope estimates for an order service. Round numbers; the goal is the order of magnitude."""
import math

daily_active_users = 10_000_000
requests_per_user_per_day = 20
peak_factor = 3                    # busiest hour versus the daily average
orders_per_day = 1_000_000
order_record_bytes = 2_000         # row plus indexes, roughly
replicas = 3                       # copies kept by the database
response_bytes = 20_000            # average API response
rps_per_instance = 300             # measured in a load test at the latency target
target_utilization = 0.7

seconds_per_day = 86_400
avg_rps = daily_active_users * requests_per_user_per_day / seconds_per_day
peak_rps = avg_rps * peak_factor
storage_per_year_gb = orders_per_day * order_record_bytes * 365 * replicas / 1e9
egress_gbps = peak_rps * response_bytes * 8 / 1e9
instances = math.ceil(peak_rps / (rps_per_instance * target_utilization))

print(f"average load:          {avg_rps:,.0f} requests/s")
print(f"peak load:             {peak_rps:,.0f} requests/s")
print(f"order data per year:   {storage_per_year_gb:,.0f} GB including {replicas} replicas")
print(f"peak egress:           {egress_gbps:.1f} Gbit/s")
print(f"app instances at peak: {instances} (before adding headroom for losing a zone)")
print("Rule of thumb: 1 million requests per day is about 12 requests per second on average.")
```

The result: about 2,300 requests per second on average, 7,000 at peak, about 2.2 TB of order data per year with replicas, 1.1 Gbit/s of peak egress, and 34 application instances before zone headroom (chapter 31 adds that).

### Numbers worth remembering (approximate)

| Operation | Rough time |
|---|---|
| Main memory reference | 100 nanoseconds |
| Read 1 MB sequentially from memory | Tens to hundreds of microseconds |
| Random read from an NVMe SSD | Tens to 100 microseconds |
| Round trip within a data center or zone | Hundreds of microseconds |
| Round trip between zones in a region | About a millisecond or two |
| Read 1 MB sequentially from an SSD | About a millisecond |
| Hard disk seek | About 10 milliseconds |
| Round trip across a continent | Tens of milliseconds |
| Round trip between continents | 100–200 milliseconds |

| Conversion | Value |
|---|---|
| Seconds in a day | 86,400 (about 100,000 for quick math) |
| 1 million per day | About 12 per second |
| 1 billion per month | About 400 per second |

Exact values depend on hardware and networks; the **ratios** are what matter: memory is far faster than disks, and network round trips between regions dominate anything inside one machine.

## 4. Building blocks

| Block | Use when | Chapters |
|---|---|---|
| DNS and global load balancing | Route users to healthy regions | 03, 46, 55 |
| CDN | Static content and cacheable responses near users | 46 |
| Load balancer | Spread traffic across instances; health checks; TLS | 55 |
| API gateway | Authentication, rate limiting, routing for APIs | 38, 48 |
| Stateless application tier | Business logic; scale horizontally | 08, 37 |
| Cache | Hot reads; expensive computations | 32 |
| Relational database | Transactions, relationships, flexible queries | 32 |
| Key-value or document store | Simple access patterns at very large scale | 32 |
| Object storage | Files, images, backups, data lakes | 47 |
| Queue | Decouple and buffer work | 33 |
| Event stream | Ordered, replayable events; fan-out to many consumers | 33 |
| Search index | Full-text and faceted search | 32 |
| Workflow engine | Multi-step processes with retries and compensation | 33 |
| Batch and stream processing | Analytics, transformations | 49 |
| Feature flags and configuration | Safe, gradual changes | 14 |
| Identity provider | Authentication for users and services | 22 |

Use the **fewest** blocks that meet the requirements. Every added component is something to deploy, secure, monitor, upgrade, and debug at 3 a.m.

## 5. Architecture styles

| Style | Strengths | Costs | Fits |
|---|---|---|---|
| Monolith | Simple to build, test, deploy, and debug; transactions are easy | Grows tangled; one deploy unit; scales as one | Small teams, new products |
| **Modular monolith** | Clear internal boundaries with monolith simplicity | Needs discipline to keep boundaries | Many teams' best default |
| Microservices | Independent deployment, scaling, and ownership per service | Network calls, distributed data, eventual consistency, testing and operational complexity | Many teams with clear domain boundaries and mature platforms |
| Event-driven | Decoupling, buffering, fan-out | Harder to trace and reason about; consistency work (chapter 33) | Workflows across domains, integrations |
| Serverless | No servers to manage; scales to zero | Limits, cold starts, vendor coupling (chapter 37) | Event-driven and spiky workloads |
| Cell-based | Limits blast radius by splitting into independent copies | Routing layer; cross-cell operations are harder (chapter 46) | Large, critical, multi-tenant systems |

**Conway's law**: systems mirror the communication structure of the organizations that build them. Split services along **domain and team boundaries**, not technical layers. Microservices that must be deployed together and share a database are a **distributed monolith**: all the costs of both styles, the benefits of neither.

## 6. Designing data

| Question | Why it matters |
|---|---|
| Who **owns** each data set? | One service is the authority; others ask it or receive its events. Shared databases between services couple them tightly |
| What consistency does each operation need? | Money and inventory need strong guarantees; counters and recommendations can be eventual (chapter 33) |
| What is the read/write ratio and access pattern? | Decides indexes, caches, replicas, and the data store type |
| How will it grow, and how will it be partitioned? | Decide the partition key before it is painful to change |
| How long is it kept, and how is it deleted? | Storage costs, privacy obligations |
| How is it backed up and restored? | RPO and RTO (chapter 30) |

**API design** (chapter 48) is part of data design: idempotent operations with idempotency keys, pagination, versioning, and clear error semantics.

## 7. Reliability reasoning

- **Availability math** (chapter 18): dependencies in series multiply; redundancy helps only if failures are independent.
- **Common-mode failures**: shared identity, DNS, region, deployment pipeline, configuration system, database, or one operator's command can take down every "redundant" copy at once. Look for them explicitly.
- **Critical versus non-critical dependencies**: for each dependency, decide whether the system fails, degrades, or continues when it is down (chapter 30).
- **Overload**: how does the system behave at twice its capacity? It should shed load, not collapse.
- **Change safety**: most outages follow changes; design for progressive rollout and fast rollback (chapter 14).

### A failure mode table

For each component, think through how it fails:

| Component | Failure | Effect on users | Detection | Mitigation |
|---|---|---|---|---|
| Payment provider | Slow (p99 = 10 s) | Checkout hangs | Dependency latency alert | 3 s timeout, queue payment and confirm later, circuit breaker |
| Orders database primary | Lost | Writes fail for about a minute | Error ratio alert | Multi-AZ failover, client reconnect, retries with idempotency keys |
| Cache cluster | Restarted, empty | Database overload risk | Cache hit ratio, database CPU | Request coalescing, rate limits, gradual warm-up |
| One zone | Unavailable | Lost capacity | Zone health, error ratio | Spare capacity per zone, zonal shift |
| Deployment | Bad release | Errors for some users | Canary analysis | Automatic rollback |

## 8. Security in the design

- Draw **trust boundaries** and decide authentication and authorization at each (chapter 24).
- **Classify data** and apply encryption, access control, retention, and residency accordingly.
- Use **workload identities** for service-to-service calls; no shared secrets in code (chapter 22).
- Plan **audit trails** for sensitive actions.
- **Threat-model** the design before building (STRIDE, chapter 24).

## 9. Designing for operations

| Area | Design questions |
|---|---|
| Deployment | How is it released safely? How are schema changes handled? How fast is rollback? |
| Observability | Which SLIs and SLOs? Which dashboards and alerts? How are requests traced? |
| Capacity | What limits it first? How does it scale, and how fast? |
| Recovery | Backups, restore tests, failover, and runbooks |
| Upgrades | How are dependencies, runtimes, and the platform upgraded? |
| Cost | Cost per request or customer; main cost drivers; cost alerts |
| Ownership | Which team owns each component, and who is on call? |

A design that cannot be deployed, observed, and recovered by the team that owns it is not finished, however elegant the diagram.

## 10. Documenting decisions

### Architecture decision records (ADRs)

An ADR captures one significant decision so future engineers know **why** things are the way they are.

```text
ADR 0007: Use managed PostgreSQL instead of a database on Kubernetes

Status:        Accepted (2026-11-20)
Context:       The orders service needs a relational database with point-in-time recovery
               and failover. The platform team is three people; nobody has run PostgreSQL
               operators in production.
Requirements:  RPO 5 minutes, RTO 1 hour, encryption, 14-day PITR, under $2,000 per month.
Options:       1. Managed PostgreSQL (cloud service)  2. CloudNativePG on our clusters
               3. Self-managed on virtual machines
Decision:      Option 1.
Consequences:  + Backups, failover, and patching handled by the provider; fastest to production.
               - Less control over versions and extensions; higher unit cost; provider coupling.
Evidence:      Restore test: 22 minutes for a 50 GB copy; cost estimate attached.
Revisit when:  Data exceeds 2 TB, cost exceeds budget, or we need unsupported extensions.
```

Record rejected options fairly, keep ADRs next to the code (for example `docs/adr/`), and never edit an accepted ADR: supersede it with a new one. The repository's [ADR template](../../templates/architecture-decision.md) is a starting point.

### Diagrams with the C4 model

| Level | Shows | Audience |
|---|---|---|
| 1. System context | The system, its users, and external systems | Everyone |
| 2. Containers | Applications, databases, queues, and how they communicate | Engineers and operators |
| 3. Components | The main parts inside one container | Developers of that container |
| 4. Code | Classes and functions (usually generated, rarely drawn) | Rarely needed |

```mermaid
flowchart LR
  C[Customer] -->|HTTPS| WEB[Web and mobile apps]
  WEB -->|REST| API[Shop API]
  API --> DB[(Orders database)]
  API --> Q[Order events queue]
  Q --> W[Fulfillment worker]
  API -->|HTTPS| PAY[Payment provider: external]
  W --> WH[Warehouse system: external]
```

Diagrams as code (Mermaid, Structurizr, PlantUML) can be versioned and reviewed with the code.

### Design documents and RFCs

For bigger changes, a short design document (problem, goals and non-goals, proposal, alternatives, risks, rollout, open questions) reviewed by peers catches mistakes cheaply. Keep them short; nobody reads 40 pages.

## 11. Production readiness

Before launch, check the evidence (chapter 28 has the full checklist):

| Area | Evidence expected |
|---|---|
| Ownership | Team, on-call rotation, dependencies, escalation paths |
| Reliability | SLOs, failure modes, capacity and overload behavior tested |
| Delivery | Versioned artifacts, tests, migration and rollback paths |
| Security | Threat model, scoped identities, secrets management, audit |
| Data | Backups with tested restores, retention, integrity checks, deletion |
| Operations | Dashboards, alerts with runbooks, support process, cost visibility |

Readiness is **proportional to risk**: a short-lived internal prototype does not need the same controls as a payment platform, but its limitations must be written down. Use the [production readiness template](../../templates/production-readiness.md).

## 12. System design interviews

### How to approach one

| Phase | Time (45 minutes) | What to do |
|---|---|---|
| Clarify | 5–8 minutes | Ask about users, journeys, scale, latency, consistency, availability, and constraints. State assumptions |
| Estimate | 3–5 minutes | Requests per second, storage, bandwidth: orders of magnitude |
| High-level design | 10 minutes | Main components and data flow; explain why each exists |
| Deep dives | 10–15 minutes | The hardest parts: data model, consistency, the bottleneck, caching |
| Failure and operations | 5–8 minutes | Failure modes, overload, deployment, observability, recovery |
| Trade-offs | Throughout | Name alternatives and why you chose; what you would revisit |

**SRE interviews** often use **non-abstract large system design (NALSD)**: you must make the design concrete, with numbers of machines, disks, network bandwidth, and what happens when components fail, rather than boxes and arrows only. Show your arithmetic.

### A worked example: order processing at 2,000 requests per second

**Requirements (clarified):** customers place orders; checkout must succeed or fail clearly (no double charges); confirmation emails can be delayed; 99.9% availability for checkout; RPO 5 minutes; peak 2,000 checkout requests per second; one region with three zones.

```mermaid
flowchart TB
  U[Clients] --> LB[Load balancer, 3 zones]
  LB --> API[Checkout API: stateless, autoscaled]
  API -->|idempotency key| DB[(PostgreSQL primary + standby, PITR)]
  API --> PAY[Payment provider with idempotency keys]
  API -->|same transaction| OB[(Outbox table)]
  OB --> RELAY[Outbox relay] --> BUS[Event stream: orders]
  BUS --> EMAIL[Email worker]
  BUS --> SHIP[Fulfillment worker]
```

| Decision | Reason |
|---|---|
| Stateless API across three zones | Survives a zone loss with headroom |
| Idempotency keys from the client through to the payment provider | Retries never double-charge |
| Relational database with a synchronous standby | Orders need transactions and no lost confirmed writes |
| Transactional outbox to an event stream | Order and event never diverge (chapter 33) |
| Asynchronous email and fulfillment | Slow downstream systems do not slow checkout |
| SLO alerts on checkout success and latency; lag-as-time on workers | Detect user impact, not machine noise |

**Change a requirement halfway** (a good interviewer will): "We now need two regions active at once." Then discuss data ownership across regions (one writer per customer, or a distributed SQL database), latency, and failover, and admit the cost and complexity this adds (chapter 46).

## 13. Architecture leadership (for senior engineers)

| Topic | Guidance |
|---|---|
| Lightweight governance | ADRs and design reviews for significant decisions; a small set of standards with reasons; a technology radar of adopt, trial, hold |
| Autonomy with alignment | Teams decide within guardrails; standardize what crosses team boundaries (APIs, identity, telemetry, deployment) |
| Evolutionary architecture | Fitness functions (automated checks for important properties such as latency budgets and dependency rules) that keep the architecture healthy as it changes |
| Technical debt | Make it visible with costs and risks; pay it down alongside feature work, tied to outcomes |
| Communication | Explain trade-offs in business terms: risk, cost, time, and options; present at least two viable options |
| Complexity budget | Every new technology needs an owner, training, and operational support; say no to resume-driven choices |
| Revisiting decisions | Revisit when workload, team, prices, limits, or risks change materially, not because a new tool is fashionable |

## 14. Troubleshooting guide (design anti-patterns)

| Symptom | Likely cause | Fix |
|---|---|---|
| Every release needs several services deployed together | Distributed monolith: wrong boundaries or shared database | Re-draw boundaries around domains; one owner per data set |
| Requests are slow because they call 10 services in a chain | Chatty synchronous design | Aggregate data, cache, go asynchronous where the user does not need the answer now |
| A shared database blocks every team's change | Multiple services own the same tables | Assign ownership; expose data through APIs or events |
| "Redundant" systems failed together | Common-mode dependency (DNS, identity, config, deploy pipeline) | Identify shared dependencies; isolate or add fallbacks |
| The system collapses under a spike | No load shedding, unbounded queues, retries without budgets | Overload design (chapter 30) |
| Costs explode with growth | No unit cost model; chatty cross-zone traffic; over-provisioning | Cost per request, data locality, right-sizing (chapter 36) |
| Nobody knows why the architecture is this way | Decisions not recorded | ADRs; architecture overview kept current |
| A new technology nobody can operate | Adopted for novelty | Complexity budget; operational readiness before adoption |

## 15. Practice labs

### Lab 1: estimation drill (basic)

Run the estimation script from section 3. Then estimate for a photo-sharing service: 50 million daily users, each viewing 50 photos and uploading 0.2 photos per day, 2 MB per photo, three replicas, and a 4× peak factor. Calculate peak reads and writes per second, storage per year, and peak egress. Which number surprised you, and what would you put a CDN in front of?

### Lab 2: write an ADR (basic)

Write an ADR with the template for a decision you know (or: "Use a queue between checkout and email sending"). Include at least two rejected options with honest pros and cons, the evidence you have or would gather, and the conditions for revisiting.

### Lab 3: C4 diagrams (intermediate)

Draw the system context and container diagrams (C4 levels 1 and 2) for the sample service from the projects (local service, Kubernetes deployment, observability stack, backups) in Mermaid. Add trust boundaries and the protocols used on each arrow.

### Lab 4: a 40-minute design exercise (intermediate)

Design an order-processing service in 40 minutes using the phases in section 12. Spend the first part on requirements, then draw the data and failure paths, then operations and trade-offs. Halfway through, change one requirement (for example "orders must be visible in another region within 1 second") and explain how the design changes.

### Lab 5: failure mode analysis (intermediate)

For your Lab 4 design, fill in a failure mode table (section 7) with at least eight rows covering every component and dependency, including the deployment pipeline and identity provider. Mark which failures your design cannot survive yet and what it would cost to fix them.

### Lab 6: a production readiness review (advanced)

Review a real service (or the sample service) with the [production readiness template](../../templates/production-readiness.md). Collect evidence for each area, list gaps with owners and priorities, and decide whether you would approve launch, with which accepted risks.

### Lab 7: a non-abstract design (advanced)

Design a log ingestion pipeline for 500,000 log lines per second at 500 bytes each, searchable for 7 days and archived for 1 year. Calculate ingest bandwidth, daily volume, storage for both tiers with replication and compression (assume 5:1), the number of ingestion nodes (assume 50 MB/s per node at 60% utilization), and what happens when one node or one zone fails.

### Lab 8: an architecture review process (senior)

Design a lightweight architecture review process for 20 teams: what needs a review (thresholds), the document template, who reviews, turnaround time, how decisions are recorded, how standards are proposed and changed, and how you measure whether the process helps rather than slows teams down.

## 16. Interview questions

<details><summary><b>1. (Basic) What is the best architecture?</b></summary>

There is no context-free best architecture. A strong answer identifies requirements and constraints, compares alternatives, explains trade-offs, plans validation, and considers the cost of operating the result with the team available.

</details>

<details><summary><b>2. (Basic) Why estimate before designing?</b></summary>

Orders of magnitude decide the design: one database or a sharded fleet, a single region or a CDN, synchronous or batched processing. Estimates also reveal the bottlenecks to discuss and prevent over-engineering.

</details>

<details><summary><b>3. (Basic) Monolith or microservices?</b></summary>

A modular monolith is often the best start: simple to deploy and debug, with clear internal boundaries. Microservices make sense when many teams need independent deployment and scaling along clear domain boundaries and the platform can support the operational cost. Splitting too early creates a distributed monolith.

</details>

<details><summary><b>4. (Intermediate) What is an ADR, and why write one?</b></summary>

An architecture decision record captures the context, options, decision, consequences, and evidence for one significant decision, plus when to revisit it. It preserves the reasoning so future engineers do not repeat debates or undo decisions without understanding them.

</details>

<details><summary><b>5. (Intermediate) What are common-mode failures?</b></summary>

Failures that hit all redundant copies at once because they share something: identity, DNS, a region, a configuration system, a deployment pipeline, a database, or the same bug. Redundancy helps only against independent failures, so design reviews should look for shared dependencies explicitly.

</details>

<details><summary><b>6. (Intermediate) Why should each data set have one owning service?</b></summary>

Shared databases couple services: schema changes need coordination, one service's queries can overload another's, and nobody owns correctness. With one owner, others use its API or events, and changes stay local.

</details>

<details><summary><b>7. (Advanced) How do you make checkout safe against retries and double charges?</b></summary>

Generate an idempotency key at the start of the checkout, pass it through every retry to the payment provider and the order write, enforce uniqueness in the database, and use a transactional outbox for follow-up events so consumers can deduplicate.

</details>

<details><summary><b>8. (Advanced) What is non-abstract large system design?</b></summary>

An SRE design style that requires concrete numbers: machines, disks, bandwidth, and failure behavior, with the arithmetic shown, rather than abstract boxes. It tests whether the design can actually be built and operated within real limits.

</details>

<details><summary><b>9. (Advanced) What belongs in a production readiness review?</b></summary>

Evidence of ownership and on-call, SLOs and failure behavior, capacity and overload tests, safe delivery and rollback, security (threat model, identities, secrets), data protection with tested restores, and operational readiness (dashboards, alerts with runbooks, support, cost), proportional to the service's risk.

</details>

<details><summary><b>10. (Senior) How do you balance team autonomy with architectural consistency?</b></summary>

Standardize only what crosses boundaries (APIs, identity, telemetry, deployment, security controls), let teams decide the rest within guardrails, record decisions in ADRs, use fitness functions to protect key properties automatically, and make the standard path the easiest one.

</details>

<details><summary><b>11. (Senior) When would you revisit an old architecture decision?</b></summary>

When the assumptions in its ADR no longer hold: workload size or shape, team structure and skills, prices or service limits, risk and regulation, or new evidence from incidents. Not because a new tool is popular.

</details>

## 17. Cheat sheet

| Step | Ask |
|---|---|
| Requirements | Journeys, scale, latency, consistency, availability, RTO/RPO, security, cost, team |
| Estimate | Requests per second (average and peak), storage per year, bandwidth, instances |
| Design | Fewest building blocks; boundaries along domains and teams |
| Data | One owner per data set; consistency per operation; partitioning; retention |
| Reliability | Failure mode table; common-mode failures; overload behavior |
| Operations | Deploy, observe, recover, upgrade, cost, ownership |
| Record | ADRs, C4 diagrams, design documents |

| Quick math | Value |
|---|---|
| 1 million per day | ≈ 12 per second |
| 1 billion per month | ≈ 400 per second |
| Day | 86,400 s (≈ 10⁵) |
| Year | ≈ 3.15 × 10⁷ s |

## References

- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)
- [Azure architecture center: cloud design patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/)
- [Google SRE workbook: non-abstract large system design](https://sre.google/workbook/non-abstract-design/)
- [Google SRE book: the evolving SRE engagement model (production readiness)](https://sre.google/sre-book/evolving-sre-engagement-model/)
- [The C4 model](https://c4model.com/)
- [Michael Nygard: documenting architecture decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- [Architecture decision records](https://adr.github.io/)
- [Martin Fowler: monolith first](https://martinfowler.com/bliki/MonolithFirst.html)
- [AWS: reducing the scope of impact with cell-based architecture](https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/reducing-scope-of-impact-with-cell-based-architecture.html)
- [Latency numbers every programmer should know](https://gist.github.com/jboner/2841832)

---

[Index](../../README.md) · [← 34 Platform engineering](../34-platform-engineering/README.md) · [36 FinOps →](../36-finops-sustainability/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

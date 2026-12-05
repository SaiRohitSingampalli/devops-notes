# 42 · Migration, modernization, and decommissioning

[Index](../../README.md) · [← 41 AI-assisted operations](../41-ai-assisted-operations/README.md) · [43 Principal engineering →](../43-principal-engineering/README.md)

> **In short:** Migrations move workloads and data from one place or technology to another without losing data, users, or control. This chapter covers discovery and dependency mapping, migration strategies (the "7 Rs"), planning waves and success criteria, data migration (offline copy, replication, change data capture, validation), application patterns (strangler fig, parallel runs, branch by abstraction), moving to containers, cutover runbooks and the point of no return, rollback, decommissioning, and running large modernization programs.

**Before you start:** Cloud foundations (chapter 18), databases (chapter 32), and release engineering (chapter 14).  
**Related topics:** [14 Release engineering](../14-release-engineering/README.md) · [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [32 Databases and caching](../32-databases-data-reliability/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [35 System design](../35-system-design-architecture/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [50 On-prem, virtualization, Windows](../50-onprem-virtualization-windows/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Migrating applications and infrastructure |
| SRE | Useful | Cutovers without outages |
| Platform engineer | Useful | Moving teams onto the platform and retiring old systems |

## Contents

- [1. Migration is a sequence of controlled steps](#1-migration-is-a-sequence-of-controlled-steps)
- [2. Discovery: know what you are moving](#2-discovery-know-what-you-are-moving)
- [3. Migration strategies: the 7 Rs](#3-migration-strategies-the-7-rs)
- [4. Planning: waves, pilots, and success criteria](#4-planning-waves-pilots-and-success-criteria)
- [5. Data migration](#5-data-migration)
- [6. Validating data](#6-validating-data)
- [7. Application migration patterns](#7-application-migration-patterns)
- [8. Moving applications to containers and Kubernetes](#8-moving-applications-to-containers-and-kubernetes)
- [9. Cutover](#9-cutover)
- [10. Rollback and the point of no return](#10-rollback-and-the-point-of-no-return)
- [11. Decommissioning](#11-decommissioning)
- [12. Running modernization programs (for senior engineers)](#12-running-modernization-programs-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–4 cover why migrations fail, discovery, strategies, and planning. Sections 5–6 cover data migration and validation. Sections 7–8 cover application migration patterns and moving to containers. Sections 9–10 cover cutover and rollback. Section 11 covers decommissioning. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. Migration is a sequence of controlled steps

**What it is.** A migration moves something (applications, data, infrastructure, users) from a source to a target: data center to cloud, one cloud service to another, VMs to Kubernetes, an old database engine to a new one, a monolith to services.

**Why migrations fail.**

| Cause | Example |
|---|---|
| Unknown dependencies | A batch job on another server reads the database directly; a partner connects by IP address |
| Data underestimated | Copy takes days, not hours; data quality problems surface during the move |
| Too many changes at once | New cloud, new database, rewritten code, and a reorganization in one cutover |
| No rehearsal | The first full run is the real cutover |
| No rollback plan | New writes land in the target and there is no way back |
| "It runs" mistaken for "it works" | Performance, integrations, security, backups, and monitoring not verified |
| Forgotten decommissioning | Old systems keep costing money and remain an attack surface |

Each migration is a series of **small, verified, reversible steps** for as long as possible, with one clearly planned point where reversal becomes expensive.

## 2. Discovery: know what you are moving

| Inventory item | How to find it |
|---|---|
| Applications and owners | CMDB, cloud tags, interviews; confirm every owner |
| Runtime dependencies | Network flow logs, connection tables (`ss -tnp`), service maps from tracing (chapter 25), firewall rules |
| Configuration dependencies | Hardcoded hostnames and IP addresses in config and code, DNS records, `/etc/hosts` files |
| Data | Databases, file shares, object storage: size, growth, change rate, retention, residency |
| Scheduled work | Cron jobs, Windows scheduled tasks, ETL jobs, reports nobody remembers |
| Identity | Service accounts, LDAP or Active Directory dependencies, certificates, secrets |
| External parties | Partner integrations, IP allow-lists at partners, vendor licenses tied to hardware |
| Non-functional needs | Latency, availability, RTO and RPO, compliance, peak periods and freeze windows |

**Observe for long enough.** Monthly and yearly jobs (billing, year-end reports) are invisible in a week of traffic data. Combine automated discovery with interviews and a "scream test" only as a last resort (section 11).

## 3. Migration strategies: the 7 Rs

| Strategy | What it means | Good for | Watch out for |
|---|---|---|---|
| **Retire** | Turn it off | Unused or duplicate systems (often 10% or more of an estate) | Hidden users; data retention obligations |
| **Retain** | Leave it where it is, for now | Recently upgraded, hard to move, or near end of life | Revisit the decision later |
| **Rehost** ("lift and shift") | Move VMs as they are | Speed, data center exits | Carries old problems along; cloud costs may be higher until optimized |
| **Relocate** | Move a whole platform (for example a VMware environment) to cloud-hosted equivalents | Very fast moves with little change | Same as rehost |
| **Replatform** ("lift and reshape") | Small changes to use managed services: managed database, containers | Good value for effort | Behavior differences in the managed service |
| **Repurchase** (replace) | Move to a SaaS product | Commodity functions: email, CRM, ticketing | Data migration, integrations, process change |
| **Refactor** (re-architect) | Redesign for cloud-native patterns | Systems that need new capabilities or scale | Highest cost and risk; long timelines |

These are options per workload, **not a maturity ladder**. Most estates use several; many workloads should be rehosted first and modernized later, once they are running in the new environment.

## 4. Planning: waves, pilots, and success criteria

### Success criteria

Define them before starting, per workload:

| Area | Example criterion |
|---|---|
| User behavior | Same journeys work; error rate and latency within SLO |
| Performance | p99 latency within 10% of baseline at peak load |
| Data integrity | Counts, checksums, and business invariants match (section 6) |
| Reliability | Backups, monitoring, alerts, and runbooks in place and tested |
| Security and access | Least-privilege access, secrets moved, audit logging on |
| Cost | Within the forecast; tagging complete (chapter 36) |
| Supportability | Owners trained; on-call ready |

### Waves and move groups

- **Group tightly coupled systems** (chatty calls, shared databases, low-latency needs) into move groups that migrate together; loosely coupled systems can move separately over a hybrid network link (chapter 50).
- **Pilot** with something representative enough to teach real lessons but small enough to recover from safely.
- Order waves by **risk and dependencies**: early waves build the platform, tooling, and confidence; critical systems come once the process is proven.
- Large programs run as a **migration factory**: standard runbooks, templates, automation, and a steady cadence of waves.

### Keep changes separate

Avoid combining a location move, a database engine change, a code rewrite, and an organizational change in one cutover. If constraints force it, list each change's risks explicitly and add rehearsals.

## 5. Data migration

### Approaches

| Approach | How | Downtime | Use when |
|---|---|---|---|
| Offline (dump and restore) | Stop writes, export, transfer, import, start | Hours, proportional to size | Small data or generous maintenance windows |
| Replication | Native replication from the source engine (physical or logical) to the target | Minutes for the final switch | Same or compatible engines |
| Change data capture (CDC) | Baseline copy plus a stream of changes read from the transaction log (for example Debezium, managed database migration services) | Minutes | Different engines, continuous sync, gradual moves |
| Application-level dual writes | The application writes to both stores | Low | Rarely the best choice: writes can fail independently and diverge |
| Physical transfer | Ship storage devices from the provider | Days of shipping | Very large data over limited bandwidth |

### Will it fit the window?

```python
"""Can we migrate the data over a weekend? Estimate copy time before promising a date."""
data_tb = 40                    # data to copy
link_gbps = 1                   # network link between source and target
efficiency = 0.6                # real throughput vs line rate: protocol overhead, sharing, throttling
daily_change_gb = 300           # changes per day that must be replicated after the baseline copy
window_hours = 48

throughput_gb_per_hour = link_gbps * efficiency / 8 * 3600
baseline_hours = data_tb * 1000 / throughput_gb_per_hour
change_hours_per_day = daily_change_gb / throughput_gb_per_hour

print(f"effective throughput: {throughput_gb_per_hour:,.0f} GB/hour")
print(f"baseline copy:        {baseline_hours:,.1f} hours ({baseline_hours / 24:.1f} days)")
print(f"keeping up with changes needs {change_hours_per_day:.2f} hours of transfer per day")
if baseline_hours > window_hours:
    print("Verdict: the copy alone does not fit the window. Copy in advance and replicate changes "
          "(change data capture), so the cutover only moves the final changes.")
else:
    print("Verdict: fits in the window only if nothing goes wrong. Rehearse and keep a fallback.")
```

Copying 40 TB over a 1 Gbit/s link at 60% efficiency takes about 6 days, so a weekend window is impossible without copying in advance and replicating changes.

### The online data migration sequence

```mermaid
sequenceDiagram
  participant S as Source (authority)
  participant T as Target
  participant A as Application
  S->>T: 1. Baseline copy (schema + data)
  S-->>T: 2. Continuous change replication (CDC or native)
  Note over S,T: 3. Validate: counts, checksums, invariants, replication lag
  A->>S: 4. Write freeze (or read-only mode) at cutover
  S-->>T: 5. Final changes drain, lag reaches zero, final validation
  A->>T: 6. Authority switches: application writes to target
  T-->>S: 7. Optional reverse replication keeps a rollback path
  Note over S,T: 8. Reconcile, keep source read-only for the recovery window, then decommission
```

### Example: PostgreSQL logical replication

```sql
-- On the source (PostgreSQL with wal_level = logical): publish the tables
CREATE PUBLICATION orders_pub FOR TABLE orders, order_items;

-- On the target (schema created first; logical replication does not copy DDL):
CREATE SUBSCRIPTION orders_sub
  CONNECTION 'host=old-db.internal dbname=shop user=replicator'
  PUBLICATION orders_pub;

-- Watch progress on the target
SELECT subname, received_lsn, latest_end_lsn, latest_end_time FROM pg_stat_subscription;

-- At cutover, after writes stop: move sequences ahead of the copied data
SELECT setval('orders_id_seq', (SELECT max(id) FROM orders) + 1000);
```

**Known gaps to plan for** (check your versions): schema changes are not replicated, sequence values usually need setting at cutover, tables need primary keys (or a replica identity) for updates and deletes, and large objects are not supported. Managed migration services and CDC tools have their own lists of unsupported types and features: read them before choosing.

## 6. Validating data

Never trust "the job finished successfully".

| Check | What it catches |
|---|---|
| Row counts per table | Missing or duplicate rows |
| Checksums per chunk (ranges of primary keys) | Changed values; finds where differences are without comparing every row over the network |
| Business invariants | Sum of order totals per day, number of active customers, balances that must net to zero |
| Sample comparisons | Spot checks of full records, including encodings, time zones, and decimals |
| Replication lag | How far behind the target is during sync |
| Application tests against the target | Queries and reports behave the same |

```python
"""Verify a data copy: row counts, then checksums per chunk, then the exact rows.

Two SQLite databases stand in for the source and the target. Comparing hashes of
chunks finds differences without comparing every row across the network.
"""
import hashlib
import sqlite3

CHUNK = 1000


def make_db(rows):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, total_cents INTEGER)")
    db.executemany("INSERT INTO orders VALUES (?, ?, ?)", rows)
    return db


rows = [(i, f"customer-{i % 997}", (i * 37) % 50_000) for i in range(1, 10_001)]
source = make_db(rows)
target_rows = [r for r in rows if r[0] != 4321]                      # a row lost in the copy
target_rows = [(i, c, 0 if i == 8765 else t) for i, c, t in target_rows]   # a corrupted value
target = make_db(target_rows)


def chunk_hash(db, low, high):
    digest = hashlib.sha256()
    for row in db.execute("SELECT id, customer, total_cents FROM orders "
                          "WHERE id >= ? AND id < ? ORDER BY id", (low, high)):
        digest.update(repr(row).encode())
    return digest.hexdigest()


count_s = source.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
count_t = target.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
print(f"row counts: source {count_s}, target {count_t}")

max_id = source.execute("SELECT MAX(id) FROM orders").fetchone()[0]
for low in range(1, max_id + 1, CHUNK):
    high = low + CHUNK
    if chunk_hash(source, low, high) == chunk_hash(target, low, high):
        continue
    print(f"chunk {low}-{high - 1} differs; comparing rows:")
    query = "SELECT id, customer, total_cents FROM orders WHERE id >= ? AND id < ?"
    s_rows = {r[0]: r for r in source.execute(query, (low, high))}
    t_rows = {r[0]: r for r in target.execute(query, (low, high))}
    for key in sorted(s_rows.keys() | t_rows.keys()):
        if s_rows.get(key) != t_rows.get(key):
            print(f"  id {key}: source={s_rows.get(key)} target={t_rows.get(key)}")
```

The counts reveal one missing row; the chunk checksums narrow both problems to two chunks of 1,000 rows, and the row comparison finds the lost row 4321 and the corrupted total on row 8765. Real tools work the same way at scale. Note that counts alone would have missed the corrupted value.

## 7. Application migration patterns

| Pattern | How it works | Use when |
|---|---|---|
| **Strangler fig** | Put a routing layer (proxy or gateway) in front of the old system; move capabilities one by one to the new system; the old one shrinks until it can be removed | Replacing a large system gradually |
| **Branch by abstraction** | Inside the code, put an interface in front of the old implementation, build the new one behind it, switch with a flag, delete the old one | Replacing a component without long-lived branches |
| **Parallel run** | Run old and new side by side on the same inputs and compare outputs; the old one stays authoritative | Calculations where correctness is critical (billing, pricing) |
| **Shadow traffic** | Copy production requests to the new system and discard its responses | Performance and behavior comparison; control side effects and sensitive data |
| **Anti-corruption layer** | A translation layer between old and new models so the old design does not leak into the new one | Integrating with legacy systems long-term |
| **Feature flags** | Route users or tenants to the new path gradually | Gradual cutovers, quick rollback (chapter 14) |

```mermaid
flowchart LR
  U[Users] --> R[Routing layer]
  R -->|/orders, /payments: moved| N[New services]
  R -->|everything else| O[Legacy system]
  N -.events or API.-> O
```

**Plan for version skew.** During overlap, old and new run together: test old and new clients, message schemas in both directions, sessions and caches, and long-running jobs that started on the old system.

## 8. Moving applications to containers and Kubernetes

Replatforming to containers often exposes assumptions that worked on a long-lived VM:

| Assumption on the VM | Problem in containers | Fix |
|---|---|---|
| Configuration files edited on the server | Containers are rebuilt and replaced | Environment variables, ConfigMaps, secrets managers (chapter 22) |
| State on local disk (uploads, sessions, caches) | Lost when the pod is replaced | Object storage, external session stores, persistent volumes only where needed |
| Logs written to files | Nobody collects them | Log to stdout and stderr (chapter 27) |
| Fixed hostnames and IP addresses | Pods move and change addresses | Service discovery and DNS names |
| Sticky sessions | Uneven load and lost sessions on scale-in | Stateless sessions or a shared store |
| Long startup and no health endpoints | Restarts and broken rollouts | Startup, readiness, and liveness probes (chapter 08) |
| Ignores SIGTERM | Dropped requests during deployments | Graceful shutdown handling |
| Licenses tied to hosts or CPU counts | License violations or failures | Check licensing terms before moving |
| Runs as root, writes anywhere | Rejected by security policy | Non-root user, read-only root filesystem (chapter 52) |

## 9. Cutover

### The runbook

A cutover runbook lists **every step with an owner, an expected duration, a validation check, and a go/no-go point**. Rehearse it at least once on production-like data and time each step.

```text
Cutover: orders database, old-db -> managed PostgreSQL        Commander: Priya     Scribe: Tom
T-7 days   Lower DNS TTL for orders-db.internal to 60 s; confirm replication lag < 5 s for 3 days
T-1 day    Rehearsal results reviewed; go/no-go meeting; status page notice scheduled
T-0 00:00  Announce start in #cutover; freeze deployments
    00:05  Put application in read-only mode                         check: write errors = 0
    00:10  Wait for replication lag = 0; run final validation          check: counts + checksums match
    00:20  GO/NO-GO #1 (last cheap rollback point: just leave read-only mode on the old database)
    00:25  Set sequences; point the app to the new database; remove read-only mode
    00:30  Smoke tests; watch error rate, latency, and business metrics  check: within SLO
    00:45  GO/NO-GO #2: after this, rollback needs reverse replication (section 10)
    01:00  Announce completion; hypercare: on-call with the migration team for 7 days
```

### Practices

| Practice | Why |
|---|---|
| Named commander and scribe | One decision-maker; a timestamped log for later review (chapter 29) |
| Explicit go/no-go criteria | Decisions are made on evidence, not hope or fatigue |
| Lower DNS TTLs days in advance | Clients pick up the switch quickly; caches respect the old TTL until it expires |
| Freeze other changes | Fewer variables if something goes wrong |
| Monitoring and dashboards ready before starting | You must see the new system's health immediately |
| Communication plan | Status updates for users and stakeholders at known times |
| Hypercare period | Extra support for days after cutover, when hidden issues surface |

## 10. Rollback and the point of no return

Switching traffic back is easy; **switching data back is not.** Once the new system accepts writes, the old system is out of date.

| Situation | Rollback approach |
|---|---|
| Before the authority switch | Cancel: leave the source authoritative; nothing to reconcile |
| After the switch, reverse replication running | Switch back; reverse replication has kept the source current |
| After the switch, no reverse replication | Export new writes from the target and replay or reconcile them into the source: slow and error-prone |
| Data format changed irreversibly | Roll forward: fix the problem in the new system |

Decide **in advance** where the point of no return is, what evidence is needed to pass it, and who decides. Keep the source intact and read-only for an agreed recovery window after cutover.

## 11. Decommissioning

An unused system still costs money, still holds data, and can still be attacked. Decommission deliberately.

| Step | Check |
|---|---|
| Confirm zero use | Traffic, logins, and queries at zero for weeks, including month-end and year-end jobs |
| Scream test, carefully | Disable access (not delete) for a period, with a quick way to restore, and announce it |
| Archive data per retention rules | Legal holds, regulatory retention, and restore tests of the archive (chapter 47) |
| Remove access paths | DNS records, load balancers, firewall rules, VPN routes, partner allow-lists |
| Revoke identity | Service accounts, API keys, certificates, secrets, IAM roles (chapter 22) |
| Remove automation | Scheduled jobs, CI pipelines, monitoring checks and alerts, backups of the old system (after the archive is verified) |
| Update records | CMDB, architecture diagrams, runbooks, on-call docs |
| Commercial cleanup | Licenses, support contracts, cloud accounts, and billing |
| Sign-off | Owner, security, and finance confirm completion |

## 12. Running modernization programs (for senior engineers)

| Topic | Guidance |
|---|---|
| Business case | Tie modernization to outcomes: speed of change, reliability, cost, risk reduction (end-of-support software), new capabilities |
| Avoid big-bang rewrites | Full rewrites take longer than planned while the old system keeps changing; prefer incremental replacement with the strangler fig |
| Portfolio view | Classify the estate with the 7 Rs; sequence by value, risk, and dependencies; track progress per wave |
| Platform first | A landing zone, paved roads, and migration tooling before mass moves (chapters 18 and 34) |
| Measure | Workloads migrated, incidents caused, cost versus forecast, systems decommissioned (the step most often skipped) |
| People | Train teams before their workloads move; pair migration experts with application owners; plan for operating the new environment |
| Risk management | Rehearsals, go/no-go criteria, freeze windows around business peaks, and executive awareness of the point of no return |
| Finishing | Budget explicitly for decommissioning and the "long tail"; a migration is not done while both systems run |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Application broken after move, works in tests | Undiscovered dependency (hardcoded IP, batch job, partner allow-list) | Longer discovery with flow logs; search config and code for addresses; contact partners early |
| Performance worse after rehost | Chatty calls now cross a network link; different disk performance; undersized instances | Move dependent systems together; right-size; check storage IOPS and throughput |
| Replication lag grows | Target too slow, large transactions, network limits, unsupported operations retried | Scale the target, batch tuning, more bandwidth, check the tool's limits |
| Counts match but data differs | Encoding, time zone, decimal precision, or truncation issues | Checksums and sample comparisons; explicit type mapping |
| Duplicate key errors after cutover | Sequences not advanced on the target | Set sequences above the maximum copied IDs |
| Some clients still hit the old system | DNS caching beyond the TTL; hardcoded addresses; connection pools | Lower TTLs early; restart pools; monitor the old system's traffic |
| Cutover overran the window | Steps untimed; no rehearsal; validation slower than expected | Rehearse with production-size data; time every step; set go/no-go deadlines |
| Old system still running months later | Decommissioning not planned or funded | Decommissioning tasks in the plan with owners and dates |

## 14. Practice labs

### Lab 1: transfer time (basic)

Run the transfer estimate in section 5. Change the link to 10 Gbit/s and the data to 200 TB. At what data size does a 48-hour window stop being realistic for each link? What would you do instead?

### Lab 2: data reconciliation (basic)

Run the reconciliation script in section 6. Add a duplicated row and a changed customer name, and confirm both are found. Then explain why you compare chunk hashes instead of transferring all rows to compare them.

### Lab 3: dependency discovery (intermediate)

On a test VM running the sample service and a database, capture active connections over time (`ss -tnp` on a schedule), cron jobs, listening ports, and hostnames in configuration files. Produce a dependency list with owners and a move-group proposal.

### Lab 4: logical replication cutover (intermediate)

With two PostgreSQL containers, set up logical replication as in section 5, run a load generator that writes orders, and perform a cutover: read-only mode, wait for zero lag, validate, set sequences, switch the application, and measure the write downtime.

### Lab 5: strangler fig (advanced)

Put a reverse proxy in front of the sample service. Implement one endpoint in a new service and route only that path to it, with a header-based override for testing. Then move it to 100% and remove the old code path.

### Lab 6: a cutover rehearsal (advanced)

Write a full cutover runbook for Lab 4 with timings, owners, go/no-go points, and rollback steps. Rehearse it twice, record actual durations, and identify the exact point after which rollback requires data reconciliation.

### Lab 7: decommissioning checklist (advanced)

Pick a system that was migrated (real or from Lab 4) and complete the decommissioning checklist in section 11 with evidence for each item: traffic graphs, archived data with a restore test, removed DNS records and credentials, and billing confirmation.

### Lab 8: a modernization program plan (senior)

Plan the migration of 200 applications from a data center whose lease ends in 18 months: discovery approach, classification with the 7 Rs, wave plan, platform prerequisites, team structure, success metrics, risks (including business peak seasons), and decommissioning.

## 15. Interview questions

<details><summary><b>1. (Basic) What are the 7 Rs of migration?</b></summary>

Retire, retain, rehost, relocate, replatform, repurchase (replace), and refactor. They are options per workload, not a ladder; most estates use several, and rehosting first with modernization later is common.

</details>

<details><summary><b>2. (Basic) Why do migrations fail?</b></summary>

Unknown dependencies, underestimated data movement, too many simultaneous changes, no rehearsals, no rollback plan, success defined as "it runs", and forgotten decommissioning.

</details>

<details><summary><b>3. (Basic) "We can migrate over the weekend." What do you ask?</b></summary>

Dependency inventory, data volume and transfer rate, change rate, rehearsal results and timings, validation method, rollback plan and point of no return, staffing, and business acceptance. Time on a calendar is not a migration plan.

</details>

<details><summary><b>4. (Intermediate) How do you migrate a large database with minimal downtime?</b></summary>

Copy a baseline in advance, replicate changes continuously (native replication or CDC), validate counts, checksums, and invariants while in sync, then at cutover freeze writes briefly, let lag reach zero, validate, set sequences, and switch the application. Keep reverse replication or the source read-only for a recovery window.

</details>

<details><summary><b>5. (Intermediate) Why are dual writes risky?</b></summary>

The two writes can fail independently, so the stores diverge silently, and ordering can differ between them. Prefer a single authority with replication or change data capture, or the outbox pattern (chapter 33).

</details>

<details><summary><b>6. (Intermediate) What is the strangler fig pattern?</b></summary>

A routing layer in front of the old system sends selected capabilities to new implementations one at a time, until the old system handles nothing and can be removed. It replaces big-bang rewrites with incremental, reversible steps.

</details>

<details><summary><b>7. (Advanced) Where is the point of no return in a data migration?</b></summary>

When the new system starts accepting writes that the old system does not receive. After that, rollback needs reverse replication or reconciliation of new writes. Plan where it is, the evidence required to pass it, and who decides.

</details>

<details><summary><b>8. (Advanced) How do you validate a data migration?</b></summary>

Row counts, checksums per chunk of primary keys (narrowing down differences cheaply), business invariants, sample comparisons of full records including encodings and time zones, replication lag, and application tests against the target.

</details>

<details><summary><b>9. (Senior) Rewrite or incrementally modernize?</b></summary>

Usually incremental: rewrites take longer than estimated, the old system keeps changing, and value arrives only at the end. Incremental replacement delivers value early and reduces risk. A rewrite can make sense for small systems or when the old platform cannot be run safely at all.

</details>

<details><summary><b>10. (Senior) How do you make sure a migration actually finishes?</b></summary>

Define completion as the old system decommissioned, budget and schedule the long tail and decommissioning from the start, track systems retired as a key metric, and keep executive attention until the old environment's costs and risks are gone.

</details>

## 16. Cheat sheet

| Phase | Key actions |
|---|---|
| Discover | Inventory, dependencies (flow logs, config search, interviews), data sizes and change rates |
| Decide | 7 Rs per workload; move groups; success criteria |
| Prepare | Landing zone, tooling, rehearsals, runbooks, lowered DNS TTLs |
| Data | Baseline copy → replicate changes → validate → freeze → drain → switch authority |
| Validate | Counts, chunk checksums, invariants, samples, lag |
| Cut over | Commander, scribe, go/no-go points, freeze, hypercare |
| Roll back | Easy before the authority switch; needs reverse replication after |
| Decommission | Zero use confirmed, data archived, access and identity removed, billing stopped |

| Quick math | Value |
|---|---|
| 1 Gbit/s at 60% efficiency | ≈ 270 GB/hour ≈ 6.5 TB/day |
| 10 Gbit/s at 60% efficiency | ≈ 2.7 TB/hour ≈ 65 TB/day |

## References

- [AWS Prescriptive Guidance: migration strategies](https://docs.aws.amazon.com/prescriptive-guidance/latest/large-migration-guide/migration-strategies.html)
- [Microsoft Cloud Adoption Framework: migrate](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/migrate/)
- [Google Cloud: migrate to Google Cloud, get started](https://docs.cloud.google.com/architecture/migration-to-gcp-getting-started)
- [Azure Architecture Center: strangler fig pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig)
- [Martin Fowler: branch by abstraction](https://martinfowler.com/bliki/BranchByAbstraction.html)
- [PostgreSQL: logical replication](https://www.postgresql.org/docs/current/logical-replication.html)
- [PostgreSQL: logical replication restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html)
- [Debezium documentation](https://debezium.io/documentation/)
- [The Twelve-Factor App](https://12factor.net/)

---

[Index](../../README.md) · [← 41 AI-assisted operations](../41-ai-assisted-operations/README.md) · [43 Principal engineering →](../43-principal-engineering/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

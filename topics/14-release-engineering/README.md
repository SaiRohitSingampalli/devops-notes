# 14 · Release engineering, progressive delivery, and migrations

[Index](../../README.md) · [← 13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [15 GitOps →](../15-gitops/README.md)

> **In short:** Release engineering is how you get new versions in front of users without breaking things. This chapter explains deployment strategies (rolling, blue/green, canary, feature flags), automated canary analysis, rollback versus roll-forward, safe database migrations with expand and contract, version compatibility, connection draining, and the practices large organizations use to make releases routine.

**Before you start:** CI/CD design (chapter 11), Kubernetes Deployments and probes (chapter 08), and basic SQL for the migration sections.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [15 GitOps](../15-gitops/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [32 Databases and caching](../32-databases-data-reliability/README.md) · [38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Versioning, canaries, feature flags, and database migrations |
| SRE | Core | Progressive delivery and rollback as reliability tools |
| Platform engineer | Core | Release automation offered to every team |

## Contents

- [1. Deployment versus release](#1-deployment-versus-release)
- [2. Release strategies at a glance](#2-release-strategies-at-a-glance)
- [3. Rolling updates in practice](#3-rolling-updates-in-practice)
- [4. Blue/green deployments](#4-bluegreen-deployments)
- [5. Canary releases](#5-canary-releases)
- [6. Automating canaries with Argo Rollouts](#6-automating-canaries-with-argo-rollouts)
- [7. Feature flags](#7-feature-flags)
- [8. Rollback or roll forward?](#8-rollback-or-roll-forward)
- [9. Database changes: expand and contract](#9-database-changes-expand-and-contract)
- [10. Compatibility across versions](#10-compatibility-across-versions)
- [11. Draining connections during releases](#11-draining-connections-during-releases)
- [12. Release safety at scale (advanced)](#12-release-safety-at-scale-advanced)
- [13. Canary analysis done right (advanced)](#13-canary-analysis-done-right-advanced)
- [14. Versions, release notes, and changelogs](#14-versions-release-notes-and-changelogs)
- [15. Release governance (for senior engineers)](#15-release-governance-for-senior-engineers)
- [16. Troubleshooting guide](#16-troubleshooting-guide)
- [17. Practice labs](#17-practice-labs)
- [18. Interview questions](#18-interview-questions)
- [19. Cheat sheet](#19-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–8 cover the release strategies and when to use each. Sections 9–11 are about data, compatibility, and draining: the parts that actually cause release outages. Sections 12–14 go deeper into safety at scale, canary statistics, and versioning. Section 15 is for senior engineers who set release policy. Sections 16–19 are for practice.

## 1. Deployment versus release

- **Deployment**: installing a new version of software in an environment.
- **Release**: exposing new behavior to users.

They can be separated. With **feature flags**, you can deploy code on Tuesday and release the feature to 1% of users on Thursday, or never. With **dark launches**, new code runs in production without users seeing its results.

**Why separate them?** Deployment becomes a low-risk technical event done many times a day, and release becomes a controlled business decision that can be reversed instantly with a flag. Every release should still answer: which artifact and configuration, which data or schema assumptions, which audience, how long to observe, what success looks like, and how to recover.

## 2. Release strategies at a glance

| Strategy | How it works | Strength | Main risk | Extra capacity |
|---|---|---|---|---|
| **Recreate** | Stop all old, start all new | Simple; no version mixing | Downtime | None |
| **Rolling update** | Replace instances a few at a time | No downtime; little extra capacity | Old and new versions run together | Small (surge) |
| **Blue/green** | Run the new version (green) beside the old (blue), then switch all traffic | Fast switch and switch-back | Shared database and state; double capacity | Up to 100% |
| **Canary** | Send a small share of traffic to the new version, watch, then increase | Limits blast radius; real evidence | Needs good metrics and enough traffic | Small |
| **A/B test** | Show variants to user segments to compare business outcomes | Product learning | Not a safety mechanism by itself | Small |
| **Shadow (mirroring)** | Copy live requests to the new version, discard its responses | Tests with real traffic and no user impact | Side effects (writes, emails) must be disabled | Variable |
| **Feature flag** | Code is deployed but hidden behind a runtime switch | Instant on/off without deploying | Flag sprawl and untested combinations | None |
| **Rings / waves** | Release to internal users, then a region, then everyone | Broad safety for large systems | Slower | Varies |

Most teams combine them: a rolling or canary **deployment**, plus feature flags for **release**.

## 3. Rolling updates in practice

Kubernetes Deployments use rolling updates by default (chapter 08):

```yaml
spec:
  replicas: 6
  minReadySeconds: 10            # a new pod must stay ready 10 s before it counts
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 2                # up to 8 pods during the update
      maxUnavailable: 0          # never below 6 ready pods
```

What makes rolling updates safe:
- **Readiness probes** that reflect real readiness, so traffic reaches only pods that can serve.
- **Graceful shutdown** of old pods (section 11).
- **Compatibility between versions**, because for a while some requests hit the old version and some the new (section 10).
- **A rollout deadline** (`progressDeadlineSeconds`) and monitoring, so a stuck rollout is noticed.

A plain rolling update gives no automated judgment: if the new version returns errors but passes readiness, the rollout continues to 100%. That is what canary analysis adds.

## 4. Blue/green deployments

```mermaid
flowchart LR
  U[Users] --> R[Router: load balancer, Service, or DNS]
  R -->|100% before switch| B[Blue: version 1.4]
  R -.->|100% after switch| G[Green: version 1.5]
  B --> D[(Shared database)]
  G --> D
```

**Steps:**
1. Deploy green (new version) alongside blue; green gets no user traffic.
2. Test green directly: smoke tests, health checks, internal users.
3. Switch the router to green (a Kubernetes Service selector change, a load balancer target change, or DNS).
4. Watch closely. If something is wrong, switch back to blue.
5. After a safe period, retire blue (or keep it as the next deployment's standby).

A Kubernetes version of the switch:

```bash
kubectl apply -f web-green-deployment.yaml          # labels: app=web, color=green
kubectl rollout status deploy/web-green
kubectl patch service web -p '{"spec":{"selector":{"app":"web","color":"green"}}}'
# switch back if needed:
kubectl patch service web -p '{"spec":{"selector":{"app":"web","color":"blue"}}}'
```

**"Blue/green makes rollback instant" is only partly true.** Switching back is instant for stateless code, but:
- both versions share the **database**: a schema change green needed may break blue;
- **messages** green published or **cache entries** it wrote may be in a new format blue cannot read;
- **external side effects** (emails sent, payments taken) cannot be switched back;
- **DNS caching and long-lived connections** keep some clients on the old target for minutes.

## 5. Canary releases

**The idea.** Send a small share of real traffic to the new version (the canary), compare its behavior with the current version, and increase the share step by step only while it looks healthy.

```mermaid
flowchart LR
  A[Deploy canary] --> B[5% traffic]
  B --> C{Metrics OK?}
  C -->|yes| D[25%] --> E{OK?}
  E -->|yes| F[100%]
  C -->|no| X[Abort: all traffic to stable]
  E -->|no| X
```

**Two ways to split traffic:**

| Method | How | Precision |
|---|---|---|
| Replica ratio | 1 canary pod next to 9 stable pods behind one Service | Roughly 10%, coarse and dependent on load balancing |
| Weighted routing | A service mesh, Gateway API route weights, or a cloud load balancer sends exactly N% | Precise, and can route by header or user |

**What to watch:** error rate, latency (p95 and p99), saturation (CPU, memory), business signals (checkouts completed, logins succeeded), and logs for new error types. Health checks alone are not enough: a service can be "healthy" while returning wrong answers.

**Abort rules matter as much as promotion rules.** Missing data must count as failure, not success: if the telemetry pipeline breaks during a canary, the canary must not pass by default.

## 6. Automating canaries with Argo Rollouts

Argo Rollouts (a Kubernetes controller) replaces a Deployment with a `Rollout` that knows canary and blue/green steps and can query metrics to decide automatically. Flagger is a similar tool.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: web
spec:
  replicas: 5
  selector:
    matchLabels: { app: web }
  template:
    metadata:
      labels: { app: web }
    spec:
      containers:
        - name: web
          image: registry.example.com/web:1.5.0
          ports: [{ containerPort: 8080 }]
  strategy:
    canary:
      steps:
        - setWeight: 20
        - pause: { duration: 5m }
        - analysis:
            templates:
              - templateName: success-rate
            args:
              - name: service
                value: web
        - setWeight: 50
        - pause: { duration: 10m }
        - setWeight: 100
```

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: success-rate
spec:
  args:
    - name: service
  metrics:
    - name: success-rate
      interval: 1m
      count: 5
      failureLimit: 1
      successCondition: result[0] >= 0.99
      provider:
        prometheus:
          address: http://prometheus.monitoring:9090
          query: |
            sum(rate(http_requests_total{service="{{args.service}}",status!~"5.."}[2m]))
            /
            sum(rate(http_requests_total{service="{{args.service}}"}[2m]))
```

Without a traffic router configured, Argo Rollouts approximates weights with replica counts; with one (a service mesh, a Gateway API plugin, or a supported cloud load balancer) it sets exact weights. If the analysis fails, the rollout aborts and traffic returns to the stable version automatically.

```bash
kubectl argo rollouts get rollout web --watch
kubectl argo rollouts promote web        # skip a pause manually
kubectl argo rollouts abort web
```

## 7. Feature flags

**Types of flags:**

| Type | Purpose | Lifetime |
|---|---|---|
| Release flag | Hide unfinished or not-yet-launched features | Days to weeks; remove after launch |
| Experiment flag | A/B tests | Until the experiment ends |
| Operational flag (kill switch) | Turn off an expensive or risky feature during incidents | Long-lived, documented |
| Permission flag | Features for specific customers or plans | Long-lived |

**Percentage rollouts must be consistent:** a user who sees the feature at 10% should still see it at 20%. Hash the flag name and user ID into a stable bucket:

```python
import hashlib

def in_rollout(flag: str, user_id: str, percent: int) -> bool:
    """Deterministic: the same user always lands in the same bucket from 0 to 99."""
    digest = hashlib.sha256(f"{flag}:{user_id}".encode()).hexdigest()
    return int(digest[:8], 16) % 100 < percent

print(in_rollout("new-checkout", "user-42", 10))
```

Because a bucket below 10 is also below 20, everyone in the rollout stays in as the percentage grows. Including the flag name means different flags pick different users.

**Use a flag service or a standard API.** OpenFeature is a vendor-neutral specification and set of SDKs: your code calls one API (`client.get_boolean_value("new-checkout", False, context)`), and a provider plugs in the actual flag system (a commercial service, an open-source server such as Unleash or flagd, or a config file).

**Flag hygiene:**
- Every flag has an **owner** and an **expiry date** at creation.
- **Default to the safe behavior** if the flag service is unreachable.
- **Remove release flags** promptly after launch. Each forgotten flag is an untested code path and a combination problem: 10 boolean flags make 1,024 possible combinations.
- **Audit flag changes**: flipping a flag in production is a change like a deployment, and should be logged and visible on dashboards.

## 8. Rollback or roll forward?

| Roll back (return to the previous version) when | Roll forward (ship a fix) when |
|---|---|
| The previous version is known good and compatible with current data | Rolling back is unsafe: a migration or data format cannot be reversed |
| The cause is unknown and users are hurting now | The fix is small, obvious, and can ship quickly through the normal pipeline |
| Rolling back is fast and automated | The previous version has its own serious problem (for example a security fix) |

**Default during an incident: restore service first.** If a compatible rollback exists, use it, then investigate (chapter 29). Design releases so that rollback is almost always possible: that is what expand-and-contract migrations (section 9) and version compatibility (section 10) are for.

"Rolling back" code does not roll back data. If version 1.5 wrote records that 1.4 cannot read, rolling back can make things worse.

## 9. Database changes: expand and contract

Database migrations cause more release outages than code. The core technique is to never make a change that the currently running version cannot handle. **Expand** (add new things alongside old), migrate, then **contract** (remove old things) in a later release.

### Worked example: rename `users.fullname` to `users.display_name`

A direct `ALTER TABLE users RENAME COLUMN fullname TO display_name` breaks every running instance of the old version the moment it runs. Instead:

| Release | Database change | Application behavior |
|---|---|---|
| 1. Expand | `ALTER TABLE users ADD COLUMN display_name text;` | Writes **both** columns; reads `fullname` |
| 2. Backfill | Copy old values in small batches (below) | Unchanged |
| 3. Switch reads | None | Reads `display_name` (behind a flag), still writes both |
| 4. Stop old writes | None | Writes only `display_name` (after old versions are gone and the rollback window has passed) |
| 5. Contract | `ALTER TABLE users DROP COLUMN fullname;` | Unchanged |

At every step, the version before and the version after can run against the same schema, so rolling updates and rollbacks stay safe.

**A safe backfill** runs in small batches, can be stopped and restarted, and does not hold long locks:

```sql
-- PostgreSQL: run repeatedly for consecutive id ranges until no rows remain
SET lock_timeout = '3s';
SET statement_timeout = '30s';
UPDATE users
   SET display_name = fullname
 WHERE id >= 100000 AND id < 110000
   AND display_name IS NULL;
```

Sleep between batches, watch replication lag and database load, and record progress so the job can resume (chapter 05).

### Operations that lock tables

| Change | Risk | Safer approach (PostgreSQL) |
|---|---|---|
| Add an index | `CREATE INDEX` blocks writes for the whole build | `CREATE INDEX CONCURRENTLY` (outside a transaction) |
| Add `NOT NULL` to a big table | Scans the table while holding a strong lock | Add `CHECK (col IS NOT NULL) NOT VALID`, then `VALIDATE CONSTRAINT` separately |
| Add a foreign key | Validates every row under lock | `NOT VALID`, then `VALIDATE CONSTRAINT` |
| Change a column type | Often rewrites the whole table | New column, backfill, switch (expand/contract) |
| Any `ALTER TABLE` on a busy table | Waits for a lock, and **blocks every query queued behind it** while waiting | Always set `lock_timeout` and retry |

For MySQL, use the online DDL algorithms (`ALGORITHM=INSTANT` or `INPLACE` where supported) or tools that copy the table in the background, such as gh-ost and pt-online-schema-change. Behavior varies by engine and version: test on a production-sized copy.

**Migration tooling** (Flyway, Liquibase, Alembic, Django and Rails migrations, Atlas) versions your schema changes. Run migrations as a separate, explicit pipeline step or Job, never in every pod at startup (chapter 11).

## 10. Compatibility across versions

During every rolling deployment, canary, or blue/green switch, **two versions run at the same time**, and every piece of shared state must work with both:

| Shared thing | Rule |
|---|---|
| Database schema | Expand and contract (section 9) |
| APIs between services | Only add optional fields and endpoints; never remove or repurpose in one step (chapter 48) |
| Messages and events | Consumers ignore unknown fields; use a schema registry with compatibility rules (chapter 33) |
| Cache entries | Version the cache key or format (`user:v2:42`), so old and new versions do not read each other's entries |
| Sessions and tokens | Both versions must accept sessions created by the other |
| Files and serialized data | Readers tolerate both formats during the transition |
| Configuration | New settings optional with safe defaults |
| Clients you do not control (mobile apps, partner integrations) | Support old client versions for months; measure who still uses them before removing anything |

The usual rule: **version N must work with N−1 and N+1** of everything it talks to.

## 11. Draining connections during releases

A version change that drops in-flight requests is still an outage, even if it lasts a second. For each instance being removed:

1. **Stop sending it new work.** In Kubernetes, the pod is removed from Service endpoints; behind a cloud load balancer, the target is deregistered (load balancers keep a deregistration delay, often minutes by default, during which existing connections may finish).
2. **Wait for traffic to actually stop** arriving (a preStop delay, chapter 08).
3. **Finish in-flight requests**, then close idle keep-alive connections (for example by responding with `Connection: close`).
4. **Long-lived connections** (WebSockets, gRPC streams) need a graceful close message; clients should reconnect with random jitter so they do not all reconnect at once.
5. **Background workers** stop fetching new jobs, finish or checkpoint current ones, and release their leases.

Test it: run a load test during a deployment and confirm zero failed requests.

## 12. Release safety at scale (advanced)

Large operators follow a common pattern (described, for example, in AWS's Builders' Library article on safe hands-off deployments):

- **Deploy in waves of increasing size**: a single instance ("one box"), then one availability zone, then one region, then several regions, so that a bad change hits a small blast radius first.
- **Bake time**: wait at each wave long enough for slow problems to appear (memory leaks, daily jobs, cache expiry), not only for instant errors.
- **Automatic rollback** when alarms fire during or after a wave, without waiting for a human.
- **Cells**: independent copies of the service, each serving a subset of customers; release cell by cell (chapter 30).
- **Configuration is code.** Many large outages came from configuration or feature-flag changes pushed everywhere at once. Give configuration changes the same review, gradual rollout, and rollback as code.
- **Deploy when people can respond**: business hours with the owning team available, outside known peak events.
- **Annotate every deployment and flag change** on dashboards and in incident tools, so "what changed?" is answered in seconds.

## 13. Canary analysis done right (advanced)

- **Compare against a fair baseline.** Old instances have warm caches, longer-lived connections, and different load. Comparing a fresh canary to the whole old fleet can hide or invent differences. Better: start a fresh **baseline** instance of the old version at the same time and size as the canary, and compare the two.
- **Get enough traffic.** A canary that sees a few hundred requests cannot reliably detect a small increase in error rate; the difference is lost in random noise. Increase the traffic share, run longer, or add synthetic traffic for low-traffic services.
- **Choose a few meaningful metrics.** Error rate, latency percentiles, saturation, and one or two business metrics. Checking 50 metrics guarantees some will look different by chance.
- **Use statistics, not eyeballing.** Tools such as Kayenta compare metric distributions between canary and baseline with statistical tests and produce a score.
- **Treat "no data" as failure.**
- **Batch and asynchronous systems** have no request rate to compare: canary on job success rate, processing time, output correctness checks, and queue age.

## 14. Versions, release notes, and changelogs

- **Libraries and APIs** that others depend on use semantic versioning (chapter 06), with breaking changes only in major versions.
- **Continuously deployed services** are usually identified by commit and artifact digest, with human-readable release notes per user-visible change.
- **Automate versioning and changelogs** from commit messages or change files: semantic-release and release-please read Conventional Commits (chapter 04); Changesets suits JavaScript monorepos; GoReleaser builds and publishes Go binaries.
- Write release notes for their readers: users want "what changed for me", operators want "what to watch and how to roll back".

## 15. Release governance (for senior engineers)

| Practice | Guidance |
|---|---|
| Classify changes by risk | Consider blast radius, reversibility, novelty, and data impact; low-risk changes flow automatically, high-risk ones get extra review and slower rollout |
| Prefer gradual safety over freezes | Long freezes create a large risky batch afterward. Prefer "slow down" policies tied to error budgets (chapter 28) and peak-event calendars |
| Measure release health | Change fail rate, deployment rework rate, failed deployment recovery time (chapter 01); review every failed change |
| Make rollback a requirement | Every release states how to roll back or why it cannot, and expand/contract is the default for schema changes |
| Own flags | Inventory with owners and expiry dates; alert on stale flags |
| Link changes to incidents | Deployment IDs in telemetry; "what changed" tooling in incident response |
| Emergency changes | Allowed to skip some steps during incidents, but reviewed afterward and reconciled into the normal process |

## 16. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Canary passed but full rollout failed | Canary traffic was unrepresentative (one region, internal users), too little traffic, or a problem that appears only at scale | Representative traffic; longer bake; waves by region; capacity checks |
| Rollback did not fix the problem | Data or schema changed; cache or messages in a new format; external side effects | Expand/contract; versioned cache keys; compatible message schemas; fix forward |
| Outage after a flag change | Flag flipped for everyone at once; untested combination | Gradual flag rollouts; audit and alerts on flag changes; test key combinations |
| Rollout stuck at a partial state | New pods never become ready, or a quota or capacity limit | `kubectl rollout status`, pod events; fix or abort |
| Errors only during deploys | Requests dropped when old instances stop | Draining: readiness, preStop delay, graceful shutdown, deregistration delay |
| Errors between services during rollout | Old and new versions incompatible | N−1 compatibility; additive API changes |
| Users still on the old version after a blue/green switch | DNS caching, keep-alive connections, client-side caches | Drain connections; lower TTLs ahead of time; wait before retiring blue |
| Migration locked a table and took down the app | DDL waited on a lock and blocked queued queries | `lock_timeout`, concurrent index builds, `NOT VALID` constraints, batching |
| Canary judged healthy while telemetry was broken | Missing data treated as passing | Make "no data" fail the analysis |
| Deploy at peak caused overload | Surge capacity plus warm-up | Deploy outside peaks; ensure headroom for surge |

## 17. Practice labs

### Lab 1: a zero-downtime rolling update (basic)

Deploy the sample service from [Project 2](../../projects/02-kubernetes/README.md) with `maxUnavailable: 0` and a readiness probe. Run a loop of requests (`while true; do curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/work; sleep 0.1; done` through a port-forward to the Service), trigger a rollout with `kubectl rollout restart`, and count non-200 responses. Then remove the readiness probe and repeat.

### Lab 2: blue/green with a Service selector (intermediate)

Create two Deployments (`web-blue`, `web-green`) with labels `color: blue` and `color: green`, and one Service selecting blue. Switch to green with the `kubectl patch` command from section 4 while running the request loop, then switch back.

### Lab 3: an automated canary (intermediate)

Install Argo Rollouts in kind (follow its documentation), convert the sample Deployment into the `Rollout` from section 6 (use a simple `web` metric or the sample app's `field_guide_requests_total` with Prometheus from [Project 5](../../projects/05-observability/README.md)), and release a version with `FAIL_EVERY=2` so half of `/work` requests fail. Confirm the analysis aborts the rollout.

### Lab 4: consistent percentage rollout (intermediate)

Using `in_rollout` from section 7, compute which of 10,000 user IDs are enabled at 5%, 20%, and 50%. Confirm that every user enabled at 5% is still enabled at 20% and 50%, and that a different flag name selects a different set.

### Lab 5: expand and contract with SQLite (advanced)

```python
"""Simulate an expand/contract column rename on SQLite (3.35 or later for DROP COLUMN)."""
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, fullname TEXT)")
db.executemany("INSERT INTO users (fullname) VALUES (?)", [(f"User {i}",) for i in range(1, 2501)])

db.execute("ALTER TABLE users ADD COLUMN display_name TEXT")           # 1. expand
batch = 500
for start in range(1, 2501, batch):                                    # 2. backfill in batches
    db.execute("UPDATE users SET display_name = fullname WHERE id >= ? AND id < ? AND display_name IS NULL",
               (start, start + batch))
    db.commit()
missing = db.execute("SELECT COUNT(*) FROM users WHERE display_name IS NULL").fetchone()[0]
print("rows still missing display_name:", missing)                     # 3. verify before switching reads
assert missing == 0
db.execute("ALTER TABLE users DROP COLUMN fullname")                   # 5. contract (after the rollback window)
print(db.execute("SELECT id, display_name FROM users LIMIT 2").fetchall())
```

Explain at which step a rollback to the old application version stops being safe, and why.

### Lab 6: write a release plan (senior)

For a change that adds a required field to a public API and a new database column, write the release plan: the sequence of deployments and flag changes, the compatibility guarantees at each step, the canary metrics and thresholds, and the exact point after which rollback requires a data fix.

## 18. Interview questions

<details><summary><b>1. (Basic) What is the difference between deployment and release?</b></summary>

Deployment installs a new version in an environment; release exposes new behavior to users. Feature flags and dark launches separate them, so deployments become routine, low-risk events and releases become controlled, reversible decisions.

</details>

<details><summary><b>2. (Basic) Compare rolling, blue/green, and canary deployments.</b></summary>

Rolling replaces instances gradually with little extra capacity, but runs mixed versions and has no automatic judgment. Blue/green runs the full new version beside the old and switches traffic at once, with a fast switch-back but double capacity and shared-state risks. Canary sends a small share of traffic to the new version and increases it as metrics stay healthy, limiting blast radius but needing good metrics and enough traffic.

</details>

<details><summary><b>3. (Basic) What are feature flags used for, and what is their main risk?</b></summary>

Hiding unfinished features, gradual or targeted releases, experiments, and kill switches for incidents. The main risk is flag debt: forgotten flags create untested code paths and combinations. Give each flag an owner and an expiry date, and remove release flags after launch.

</details>

<details><summary><b>4. (Intermediate) "Blue/green makes rollback instant." Do you agree?</b></summary>

Only for stateless code. Both versions share the database, so schema changes can break the old version; messages and cache entries written in new formats may not be readable by the old version; external side effects cannot be undone; and DNS caching and long-lived connections delay the switch for some clients.

</details>

<details><summary><b>5. (Intermediate) How do you rename a database column without downtime?</b></summary>

Expand and contract: add the new column; deploy code that writes both and reads the old; backfill in batches; switch reads to the new column; stop writing the old one after old versions and the rollback window are gone; then drop the old column. At every step the previous and next versions work with the schema.

</details>

<details><summary><b>6. (Intermediate) What should a canary analysis check?</b></summary>

Error rates, latency percentiles, saturation, and a business metric, compared with a baseline of the old version under similar conditions, over enough traffic and time to be meaningful. Missing data must fail the analysis, and a failure must automatically return traffic to the stable version.

</details>

<details><summary><b>7. (Intermediate) How do you avoid dropping requests during a deployment?</b></summary>

Readiness probes so new pods get traffic only when ready; a preStop delay so traffic stops before shutdown begins; graceful SIGTERM handling that finishes in-flight requests; a long enough termination grace period; load balancer deregistration delays; and clean handling of keep-alive and long-lived connections.

</details>

<details><summary><b>8. (Advanced) When do you roll forward instead of rolling back?</b></summary>

When rolling back is unsafe (an irreversible migration or a data format the old version cannot read), when the previous version has its own serious problem, or when a small, obvious fix can ship quickly through the normal pipeline. Otherwise, if a compatible rollback exists and users are hurting, roll back first and investigate after.

</details>

<details><summary><b>9. (Advanced) Why can an <code>ALTER TABLE</code> take down an application even when it should be fast?</b></summary>

It needs a strong lock. If a long-running query holds a conflicting lock, the ALTER waits, and every new query on that table queues behind the waiting ALTER, so the application stalls. Always set `lock_timeout` and retry, and use concurrent or `NOT VALID` variants for expensive changes.

</details>

<details><summary><b>10. (Advanced) Why should canaries be compared with a fresh baseline instead of the existing fleet?</b></summary>

Existing instances differ in ways unrelated to the code: warm caches, long-lived connections, accumulated memory state, and uneven load. A freshly started baseline of the old version, deployed alongside the canary with the same size and traffic, isolates the effect of the new code.

</details>

<details><summary><b>11. (Advanced) What does "version N must work with N−1" mean in practice?</b></summary>

During any rollout, old and new versions run at the same time and share databases, caches, queues, sessions, and APIs. So changes must be additive and tolerant: new fields optional, readers accepting old and new formats, cache keys versioned, schema changes split into expand and contract. Breaking changes are spread across several releases.

</details>

<details><summary><b>12. (Advanced) How would you canary a batch job or queue consumer with no HTTP traffic?</b></summary>

Run the new version on a small share of jobs or partitions, and compare job success rate, processing time, resource use, output validation results, and queue age against the old version. Use synthetic or replayed inputs where possible, with side effects isolated, and roll back automatically on regressions.

</details>

<details><summary><b>13. (Senior) What release practices would you introduce for a large distributed system?</b></summary>

Waves of increasing blast radius (one box, zone, region), bake times, automatic rollback on alarms, cell-based release, configuration and flag changes treated like code, deployment annotations, expand/contract as policy for schema changes, release metrics such as change fail rate and rework, and reviews of every failed change.

</details>

<details><summary><b>14. (Senior) Is a change freeze a good idea?</b></summary>

Sometimes, for short peak events. Long freezes pile up changes into a large risky batch afterward and stop urgent fixes. Prefer slowing down based on error budgets and risk, limiting high-risk changes near peaks, and investing in gradual rollout and rollback so normal changes stay safe.

</details>

## 19. Cheat sheet

| Situation | Strategy |
|---|---|
| Downtime acceptable, versions cannot coexist | Recreate |
| Default for stateless services | Rolling update with readiness and `maxUnavailable: 0` |
| Need instant switch-back and can afford double capacity | Blue/green |
| Want evidence before full exposure | Canary with automated analysis |
| Separate code deployment from feature exposure | Feature flags |
| Test with real traffic, no user impact | Shadow traffic with side effects disabled |
| Very large systems | Waves by box, zone, region, cell, with bake time |

| Migration step | SQL pattern (PostgreSQL) |
|---|---|
| Fail fast on locks | `SET lock_timeout = '3s';` |
| Add nullable column | `ALTER TABLE t ADD COLUMN c type;` |
| Index without blocking writes | `CREATE INDEX CONCURRENTLY idx ON t (c);` |
| Constraint without a long lock | `ADD CONSTRAINT ... NOT VALID;` then `VALIDATE CONSTRAINT ...;` |
| Backfill | Batched `UPDATE ... WHERE id >= a AND id < b AND c IS NULL` |
| Contract | `DROP COLUMN` only after old versions and the rollback window are gone |

| Argo Rollouts | Command |
|---|---|
| Watch | `kubectl argo rollouts get rollout NAME --watch` |
| Promote / abort | `kubectl argo rollouts promote NAME` / `abort NAME` |

## References

- [Argo Rollouts concepts](https://argo-rollouts.readthedocs.io/en/stable/concepts/)
- [Argo Rollouts analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)
- [Flagger documentation](https://docs.flagger.app/)
- [Google SRE book: release engineering](https://sre.google/sre-book/release-engineering/)
- [Google SRE workbook: canarying releases](https://sre.google/workbook/canarying-releases/)
- [AWS Builders' Library: automating safe, hands-off deployments](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments)
- [OpenFeature specification](https://openfeature.dev/specification/)
- [Martin Fowler: feature toggles](https://martinfowler.com/articles/feature-toggles.html)
- [PostgreSQL: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)
- [PostgreSQL: building indexes concurrently](https://www.postgresql.org/docs/current/sql-createindex.html#SQL-CREATEINDEX-CONCURRENTLY)
- [gh-ost online schema migration](https://github.com/github/gh-ost)

---

[Index](../../README.md) · [← 13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [15 GitOps →](../15-gitops/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

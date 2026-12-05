# 30 · Resilience, disaster recovery, and chaos engineering

[Index](../../README.md) · [← 29 Incidents and on-call](../29-incidents-oncall/README.md) · [31 Performance and capacity →](../31-performance-capacity/README.md)

> **In short:** Resilience is a system's ability to keep serving users through failures, and to recover when it cannot. This chapter teaches failure domains and blast radius, resilience patterns in code (timeouts, retries, circuit breakers, bulkheads, load shedding, graceful degradation), cascading failures, high availability and safe failover, disaster recovery with RTO and RPO, dependency-aware recovery plans, backups that restore, chaos engineering and game days, and running a resilience program.

**Before you start:** Cloud foundations (chapter 18), Kubernetes basics (chapter 08), and SLOs (chapter 28). The labs use Python, the sample projects, and optionally a kind cluster.  
**Related topics:** [18 Cloud foundations](../18-cloud-architecture/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [32 Databases and caching](../32-databases-data-reliability/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Backups and tested recovery plans |
| SRE | Core | Disaster recovery design, chaos engineering, and game days |
| Platform engineer | Useful | Resilient shared infrastructure |

## Contents

- [1. The vocabulary](#1-the-vocabulary)
- [2. How systems fail](#2-how-systems-fail)
- [3. Resilience patterns in applications](#3-resilience-patterns-in-applications)
- [4. Health checks that help instead of hurt](#4-health-checks-that-help-instead-of-hurt)
- [5. Overload and cascading failures](#5-overload-and-cascading-failures)
- [6. High availability and failover](#6-high-availability-and-failover)
- [7. Disaster recovery: RTO and RPO](#7-disaster-recovery-rto-and-rpo)
- [8. Dependency-aware recovery](#8-dependency-aware-recovery)
- [9. Backups that actually restore](#9-backups-that-actually-restore)
- [10. Chaos engineering and game days](#10-chaos-engineering-and-game-days)
- [11. Graceful degradation](#11-graceful-degradation)
- [12. People and business continuity](#12-people-and-business-continuity)
- [13. Running a resilience program (for senior engineers)](#13-running-a-resilience-program-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain the vocabulary and how systems fail. Sections 3–5 cover resilience inside applications and against overload. Section 6 covers high availability and failover. Sections 7–9 cover disaster recovery, dependencies, and backups. Sections 10–11 cover chaos engineering and graceful degradation. Section 12 covers people and continuity. Section 13 is for senior engineers. Sections 14–17 are for practice.

## 1. The vocabulary

| Term | Meaning |
|---|---|
| **Resilience** | Keeping useful service through disruptions, and recovering when service is lost |
| **High availability (HA)** | Redundancy and automatic failover for common failures (a server, a zone) during normal operation |
| **Fault tolerance** | Continuing without visible impact when a component fails |
| **Disaster recovery (DR)** | Restoring service after a large loss: a region, a provider, a data center, or the data itself |
| **Backup** | A retained copy of data you can restore from, including from before a mistake |
| **Business continuity** | Keeping the business running, including people, processes, and communication, not only systems |

**Availability is not recoverability.** A database replicated across three zones is highly available, but if someone deletes a table, the deletion replicates everywhere within seconds. Only a backup (a copy from **before** the mistake) recovers it. You need both.

### What protects against what

| Failure | Typical protection |
|---|---|
| A process crashes | Supervisor or orchestrator restarts it; several replicas |
| A server or node dies | Replicas on several nodes; health checks; autoscaling groups |
| A zone (data center) fails | Spread across zones with spare capacity (static stability, chapter 18) |
| A region fails | Multi-region DR or active-active (chapter 46) |
| A bad deployment | Progressive delivery and fast rollback (chapter 14) |
| Data corruption or accidental deletion | Point-in-time backups, versioning, delayed replicas |
| Credential compromise or ransomware | Immutable backups in a separate account with separate credentials |
| A provider-wide or SaaS outage | Fallbacks, alternative providers for critical paths, honest degradation |

## 2. How systems fail

### The most common causes

In practice, most outages come from **changes**: deployments, configuration edits, feature flags, certificate expiries, infrastructure modifications. Then come **overload** (traffic spikes, retry storms), **dependency failures**, and hardware and network faults. Designs that make change safe (small, gradual, reversible) prevent more incidents than designs for rare disasters.

### Failure domains and blast radius

A **failure domain** is a set of things that fail together: a host, a rack, a zone, a region, a Kubernetes cluster, a database, a configuration system, a deployment pipeline, a cloud account. The **blast radius** is how much a failure can affect.

Reduce blast radius by:
- Spreading replicas across failure domains.
- Rolling changes out gradually (one cell, zone, or region at a time).
- Splitting large shared systems into **cells**: independent copies of the stack, each serving a subset of customers, so a failure affects only one cell (chapter 46).
- Avoiding **global** single points of failure: one global configuration push, one shared database for everything, one identity provider with no break-glass path.

### Correlated failures

Redundancy only helps if copies fail **independently**. Three replicas running the same buggy version, reading the same bad configuration, or depending on the same DNS provider will fail together. Diversity in time (staggered rollouts) and in dependencies matters as much as the number of copies.

## 3. Resilience patterns in applications

| Pattern | What it does | Key rules |
|---|---|---|
| **Timeouts** | Stop waiting for a dependency that will not answer | Every network call has one; shorter than the caller's own deadline; propagate remaining time (deadlines) |
| **Retries** | Repeat a call that failed for a transient reason | Only for retryable errors; exponential backoff with **jitter**; a limit; only for idempotent operations or with idempotency keys |
| **Retry budgets** | Cap retries to a share of normal traffic (for example 10%) | Prevents retries from multiplying load during outages |
| **Circuit breaker** | After repeated failures, fail fast for a while instead of calling a broken dependency | Gives the dependency room to recover; try again carefully (half-open) |
| **Bulkheads** | Separate resource pools (threads, connections) per dependency or workload | One slow dependency cannot exhaust everything |
| **Load shedding** | Reject excess work early (HTTP 503 or 429) when overloaded | Shed the least important work first; reject cheaply |
| **Rate limiting** | Limit requests per client or tenant | Protects against noisy neighbors and abuse |
| **Backpressure** | Slow producers when consumers cannot keep up | Bounded queues; never unbounded buffers |
| **Queue-based leveling** | Absorb spikes in a queue and process at a steady rate | Monitor queue age; make consumers idempotent |
| **Graceful degradation** | Serve a reduced but correct experience when parts fail | Fallbacks must be correct, have capacity, and be visible (section 11) |
| **Idempotency** | Repeating a request has the same effect as doing it once | Idempotency keys for payments and orders; makes retries safe |

### Retries with backoff, jitter, and a deadline

```python
"""Retries with exponential backoff, full jitter, a deadline, and a simple circuit breaker."""
import random, time

class TransientError(Exception):
    pass

def call_with_retries(operation, *, attempts=5, base=0.05, cap=1.0, deadline_s=2.0):
    """Retry transient failures. Stop at the attempt limit or the deadline, whichever comes first."""
    start = time.monotonic()
    for attempt in range(1, attempts + 1):
        try:
            return operation()
        except TransientError as err:
            if attempt == attempts:
                raise
            sleep = random.uniform(0, min(cap, base * 2 ** attempt))      # "full jitter"
            if time.monotonic() - start + sleep > deadline_s:
                raise TimeoutError(f"deadline reached after {attempt} attempts") from err
            print(f"  attempt {attempt} failed ({err}); retrying in {sleep * 1000:.0f} ms")
            time.sleep(sleep)

class CircuitBreaker:
    """Open after `threshold` consecutive failures; allow one trial call after `reset_s` (half-open)."""
    def __init__(self, threshold=3, reset_s=1.0):
        self.threshold, self.reset_s = threshold, reset_s
        self.failures, self.opened_at = 0, None

    def call(self, operation):
        if self.opened_at is not None:
            if time.monotonic() - self.opened_at < self.reset_s:
                raise RuntimeError("circuit open: failing fast without calling the dependency")
            self.opened_at = None                                            # half-open: one trial call
        try:
            result = operation()
        except Exception:
            self.failures += 1
            if self.failures >= self.threshold:
                self.opened_at = time.monotonic()
            raise
        self.failures = 0
        return result

random.seed(3)
flaky_calls = iter([TransientError("503"), TransientError("timeout"), "order created"])
def flaky():
    outcome = next(flaky_calls)
    if isinstance(outcome, Exception):
        raise outcome
    return outcome

print("Retry demo:")
print("  result:", call_with_retries(flaky))

print("Circuit breaker demo:")
breaker = CircuitBreaker(threshold=3, reset_s=0.5)
def broken_dependency():
    raise ConnectionError("database unreachable")
for i in range(5):
    try:
        breaker.call(broken_dependency)
    except Exception as err:
        print(f"  call {i + 1}: {type(err).__name__}: {err}")
time.sleep(0.6)
try:
    breaker.call(lambda: "recovered")
    print("  after reset period: trial call succeeded, circuit closed")
except Exception as err:
    print("  trial call failed:", err)
```

**Why jitter?** Without randomness, every client that failed at the same moment retries at the same moment, creating waves of load (a "thundering herd"). Random delays spread retries out.

**Retry at one layer only.** If the browser retries 3 times, the gateway 3 times, and the service 3 times, one user action can become 27 calls to the database during an outage. Decide which layer retries; the others pass errors up quickly.

Libraries and service meshes implement these patterns (resilience4j, Polly, Envoy and Istio retry and outlier detection policies, gRPC retry policies). Configure them deliberately; defaults are rarely right for your service (chapters 38 and 48).

## 4. Health checks that help instead of hurt

| Check | Should verify | Should not |
|---|---|---|
| Liveness | The process can make progress (not deadlocked) | Check dependencies: a database outage would restart every pod, making things worse |
| Readiness | The instance can serve traffic now (warmed up, connected to required local resources) | Flip all instances to not-ready at once because a shared dependency is slow, removing all capacity |
| Deep or synthetic checks | A full user path works end to end | Run so often or so heavily that they load the system |

Load balancers and orchestrators act on health checks automatically, so a badly designed check can turn a partial problem into a full outage (chapters 08 and 55).

## 5. Overload and cascading failures

**A cascading failure** spreads: one component slows down, its callers pile up requests and time out, they retry, the extra load slows other components, and so on until everything fails.

| Trigger | How it cascades | Defense |
|---|---|---|
| A dependency slows down | Callers hold threads and connections waiting; pools exhaust | Timeouts, bulkheads, circuit breakers |
| Retries | Failed calls multiply load exactly when the system is weakest | Backoff, jitter, retry budgets, one retrying layer |
| A cold cache | All requests hit the database at once after a restart or flush | Cache warming, request coalescing, rate limits |
| Lost capacity | Remaining instances get more load and fail in turn | Spare capacity per failure domain, load shedding |
| A big client | One tenant's spike starves others | Per-tenant rate limits and quotas |

**Metastable failures** are a nasty kind: after the trigger is gone (the spike ended, the dependency recovered), the system **stays** broken because a feedback loop (retries, timeouts, cache misses) keeps it overloaded. Recovery often needs a deliberate action to break the loop: shed load, stop retries, warm the cache, or restart traffic gradually.

**Design rule:** under overload, a service should serve as much as it can and reject the rest **quickly**, not slow down for everyone until it falls over.

## 6. High availability and failover

### Stateless versus stateful

- **Stateless** services (no data kept between requests) are easy: run several replicas across zones behind a load balancer.
- **Stateful** systems (databases, queues, caches with data) need **replication**:

| Replication | Behavior | Trade-off |
|---|---|---|
| Synchronous | A write is confirmed only after replicas have it | No data loss on failover; slower writes; replicas must be close |
| Asynchronous | Replicas catch up shortly after | Fast writes; failover can lose the most recent writes (replication lag = your RPO) |
| Quorum-based (Raft, Paxos) | A majority must agree | Survives a minority of failures; needs an odd number of members (3, 5) |

### Failover safely

- **Split brain**: two nodes both believe they are the primary and accept writes, corrupting data. Prevent it with **fencing** (making sure the old primary can no longer write: revoke its access, power it off, or use a lease) and quorum-based leader election.
- **Automatic failover** is fast but can trigger on false alarms (a network blip); manual failover is safer for rare, large decisions (region failover) but slower. Many teams automate zone-level failover and keep region-level failover as a deliberate, practiced decision.
- **Test failover regularly**, including the application's reconnection behavior. A database that fails over in 30 seconds is useless if clients cache the old address for an hour.

## 7. Disaster recovery: RTO and RPO

| Term | Question | Example |
|---|---|---|
| **RTO** (recovery time objective) | How long may the service be unavailable? | 4 hours |
| **RPO** (recovery point objective) | How much data (measured in time) may be lost? | 15 minutes of orders |

```mermaid
flowchart LR
  LB[Last good recovery point] -->|RPO: data written here may be lost| D[Disaster]
  D -->|RTO: detect, decide, provision, restore, validate, return traffic| R[Service restored]
```

**Measure RTO end to end**: detection, the decision to fail over, provisioning, restoring data, validating it, starting applications, and moving traffic back. Teams often measure only "restore the database" and discover the real recovery takes three times longer.

### Tier your services

Not everything needs the same protection. A business impact analysis assigns tiers:

| Tier | Examples | Typical RTO / RPO |
|---|---|---|
| 0 | Identity, DNS, networking foundations | Minutes / near zero (everything else depends on them) |
| 1 | Checkout, payments, core customer API | Under an hour / minutes |
| 2 | Search, recommendations, internal tools used daily | Hours / an hour |
| 3 | Reporting, batch analytics, archives | A day or more / a day |

### DR strategies

| Strategy | What exists in the recovery location | Typical RTO / RPO | Cost |
|---|---|---|---|
| Backup and restore | Backups only | Hours to days / hours | Lowest |
| Pilot light | Data replicated; minimal core infrastructure | Hours / minutes | Low |
| Warm standby | A scaled-down working copy | Minutes to an hour / minutes | Medium |
| Active/passive (hot standby) | A full copy ready to take traffic | Minutes / seconds to minutes | High |
| Active/active | Both locations serve traffic | Near zero / near zero for well-designed data | Highest, plus data consistency complexity |

These ranges are patterns, not promises: data volume, quotas, keys, access, and dependencies decide the real numbers, which you only know after **testing**.

## 8. Dependency-aware recovery

A recovery plan fails when it quietly depends on the thing that failed. Inventory everything recovery needs:

| Dependency | Question |
|---|---|
| DNS and traffic management | Can you change records and routing if the primary region or provider is down? |
| Identity | Can responders sign in if single sign-on is down? (break-glass accounts) |
| Keys and secrets | Are encryption keys and secrets available in the recovery location? |
| Artifacts | Are container images and packages replicated to the recovery region? |
| Infrastructure code and state | Are Terraform state and modules reachable? (chapter 16) |
| Source code and CI/CD | Can you build and deploy if the CI system is in the failed region? |
| Telemetry | Will you be able to see what is happening in the recovery location? |
| External services | Payment providers, email, and partners: are they reachable and configured for the recovery location? |
| Quotas and capacity | Can the recovery region run the full load? |
| People and documentation | Do responders have access, runbooks, and offline copies of critical procedures? |

### Write ownership and failback

- **Decide who is the writer** before failing over, and fence the old primary, so two sites never accept writes for the same data.
- **Failback** (returning to the original site) is its own procedure: reconcile data written during the failover, validate the original site, switch authority, and monitor. It is not just reverting a DNS change.

## 9. Backups that actually restore

Chapter 47 covers storage and backup design in depth. The essentials for resilience:

| Rule | Meaning |
|---|---|
| **3-2-1-1-0** | 3 copies, 2 different media or services, 1 off-site (another region or account), 1 immutable or offline, 0 errors in restore tests |
| Immutability | Object Lock, backup vault locks, write-once storage: backups that cannot be deleted even with administrator credentials |
| Separate credentials | Backups in a separate account; workload administrators cannot delete them |
| Point-in-time recovery | Restore to just before the mistake, not only last night |
| Back up more than data | Configuration, infrastructure state, secrets (securely), and the knowledge of how to restore |
| Keys | An encrypted backup is useless without its key in the recovery location (chapter 22) |
| **Restore tests** | Restore into an isolated environment on a schedule, validate data and application behavior, and measure the time |

A completed backup job proves that a job completed. Only a restore test proves you can recover. Test different loss scenarios: a deleted table, a corrupted database, a lost zone, a lost region, a compromised administrator account.

## 10. Chaos engineering and game days

**What it is.** Running controlled experiments that inject failures to learn how the system really behaves, and to find weaknesses before real incidents do.

### Principles

1. Define **steady state**: the user-visible metrics that show the system is healthy (the SLIs).
2. **Hypothesize** that steady state continues during the failure ("if one pod is killed, checkout success stays above 99.9%").
3. Inject **realistic** failures: instance loss, latency, dependency errors, resource exhaustion, zone loss.
4. **Minimize blast radius**: start in staging, then small and short in production, with **abort conditions** and a person who can stop it.
5. Learn and **fix**, then automate the experiment so the weakness does not return.

Random destruction without a hypothesis produces risk without learning.

### An experiment template

| Field | Example |
|---|---|
| Hypothesis | Killing one `shop-api` pod does not reduce checkout success below 99.9% |
| Steady state | Checkout success ratio and p99 latency from the SLO dashboard |
| Injection | Kill one pod every 2 minutes for 10 minutes |
| Blast radius | One namespace in staging, then 1 of 30 pods in production |
| Abort conditions | Success below 99.5% for 2 minutes, or any page |
| Rollback | Stop the experiment; scale up if needed |
| Owner and communication | Named owner; on-call informed; announced in the channel |

### Tools

| Tool | Injects |
|---|---|
| Chaos Mesh, LitmusChaos | Kubernetes faults: pod kills, network delay and loss, stress, time skew, I/O faults |
| AWS Fault Injection Service, Azure Chaos Studio | Cloud faults: instance stops, zone impairment, API errors |
| Gremlin and other commercial tools | Many fault types with safety controls |
| Toxiproxy | Latency, errors, and connection resets between an app and a dependency (great in tests) |
| `tc netem` on Linux | Network delay, loss, and reordering on an interface |

```yaml
apiVersion: chaos-mesh.org/v1alpha1
kind: NetworkChaos
metadata:
  name: slow-database
  namespace: shop
spec:
  action: delay
  mode: all
  selector:
    namespaces: [shop]
    labelSelectors:
      app: shop-api
  direction: to
  target:
    mode: all
    selector:
      namespaces: [shop]
      labelSelectors:
        app: postgres
  delay:
    latency: "200ms"
    jitter: "50ms"
  duration: "5m"
```

```bash
sudo tc qdisc add dev eth0 root netem delay 200ms 50ms     # add latency on a test machine
sudo tc qdisc del dev eth0 root                            # remove it
```

### Game days

A **game day** is a scheduled exercise where a team runs one or more failure scenarios together: regional failover, restoring a database from backup, losing the CI system, the identity provider being down. Plan the scenario, success criteria, roles, and abort conditions; run it; write down what surprised you; turn findings into actions. Practice the rare, high-stakes procedures most, because nobody remembers them otherwise.

## 11. Graceful degradation

Decide in advance **what the system does when parts fail**:

| Failure | Degraded behavior |
|---|---|
| Recommendation service down | Show popular items instead of personalized ones |
| Search slow | Shorter timeout, simplified results, or a "try again" message |
| Payment provider down | Accept the order and charge later (only if the business accepts the risk), or show a clear error |
| Overload | Turn off expensive optional features (a **brownout**) to keep the core path fast |
| Configuration service unreachable | Keep using the last known good configuration |

**Rules:** fallbacks must be **correct** (never turn a failed payment into an apparent success), must have their own capacity (a fallback that overloads another system is not a fallback), must be **visible** in metrics, and must be **tested**, because rarely used paths break silently.

## 12. People and business continuity

- **Access**: break-glass accounts that work when single sign-on or the primary region is down, tested regularly (chapter 22).
- **Communication**: a backup communication channel if the main chat tool is down; contact lists available offline.
- **Runbooks**: DR runbooks stored where they are reachable during the disaster (not only on the wiki in the failed region).
- **Training**: more than one person can run each critical recovery procedure.
- **Vendors**: support contacts, contract terms, and escalation paths for critical providers.

## 13. Running a resilience program (for senior engineers)

| Topic | Guidance |
|---|---|
| Tiering | Every service has a tier with agreed RTO and RPO, owned by the business, recorded in the service catalog |
| Standards per tier | Required patterns per tier: zones, backups and restore-test frequency, DR strategy, chaos experiments |
| Testing schedule | Restore tests monthly for critical data; DR tabletop quarterly; technical failover at least yearly for tier 0 and 1 |
| Architecture | Cells and static stability for critical systems; no hidden global single points of failure; dependency maps |
| Measurement | Measured RTO and RPO versus targets, restore-test success rate, share of services meeting their tier's standard, findings from game days and their completion |
| Regulation | Some sectors require resilience testing and reporting (for example the EU Digital Operational Resilience Act for financial entities); align the program with those obligations |
| Culture | Reward finding weaknesses; treat failed tests as successes of the testing program |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| An outage got worse after the dependency recovered | Retry storm or metastable failure | Retry budgets, backoff with jitter, shed load, restore traffic gradually |
| All pods restarted when the database failed | Liveness probe checks the database | Liveness checks only the process; handle dependency failures in readiness and code |
| Failover worked, but the app stayed down | Clients cached the old endpoint; connection pools never refreshed | Short DNS TTLs, reconnect logic, pool refresh; test failover with the app |
| Two primaries after a network partition | No fencing or quorum | Quorum-based election; fence the old primary before promoting |
| Restore took far longer than the RTO | RTO measured for one step, not end to end; large data; missing quotas | Measure the full recovery in tests; pre-provision; parallelize restores |
| Backups could not be decrypted | Keys not available in the recovery location | Multi-region keys; test restores with the real keys and identities |
| DR plan failed because CI or images were in the failed region | Hidden dependencies | Dependency inventory; replicate artifacts; practice from the recovery region |
| A chaos experiment caused a real outage | No blast-radius limit or abort conditions | Start small; automatic abort on SLO burn; stop button |
| Fallback overloaded another system | Fallback without capacity planning | Capacity for fallback paths; rate-limit them |

## 15. Practice labs

### Lab 1: prove a restore (basic)

Run [Project 7](../../projects/07-backup-restore/README.md): `python3 projects/07-backup-restore/restore_lab.py`. Explain each check it performs. Then answer the project's "extend the reasoning" questions in writing, especially what changes if the backup is encrypted and the key is unavailable.

### Lab 2: retries, jitter, and circuit breakers (basic)

Run the example from section 3. Change it so the dependency fails seven times and watch the deadline stop the retries. Then simulate 100 clients failing at the same moment and print the retry times with and without jitter (a histogram of seconds). Explain the thundering herd from your output.

### Lab 3: a recovery plan (intermediate)

Write a DR plan for the sample service plus a PostgreSQL database with a 4-hour RTO and a 15-minute RPO: chosen strategy, dependency inventory (section 8), the recovery steps with estimated times, who decides to fail over, fencing, validation, and failback. Identify the slowest step and redesign around it.

### Lab 4: kill pods and watch the SLI (intermediate)

In a kind cluster, deploy [Project 2](../../projects/02-kubernetes/README.md) with 3 replicas and a pod disruption budget. Send steady traffic in a loop and record the success rate. Delete one pod at a time (or install Chaos Mesh and apply a `PodChaos` with `action: pod-kill` and `mode: one`). Then reduce to 1 replica and repeat. Write the hypothesis before each run and compare.

### Lab 5: inject latency into a dependency (intermediate)

Put Toxiproxy between a small client script and a dependency (for example the sample service), add 1 second of latency, and observe what happens with no timeout, with a 300 ms timeout, and with retries without jitter. Measure the total load the dependency receives in each case.

### Lab 6: a game day (advanced)

Plan and run a 90-minute game day for a team: scenario (for example "the primary database is lost and must be restored from backup"), success criteria (data verified, RTO measured), roles, abort conditions, and communications. Afterward, write the findings and action items.

### Lab 7: design graceful degradation (advanced)

For an online shop (catalog, search, recommendations, cart, checkout, payments, reviews), decide what happens when each dependency fails, which features are dropped first under overload, which fallbacks are not acceptable, and how each degradation is made visible in metrics. Present it as a table.

### Lab 8: a resilience program (senior)

For 60 services, define tiers with RTO and RPO, the required standards per tier, a testing calendar (restore tests, tabletops, failovers, chaos experiments), the metrics you report quarterly, and how findings feed the roadmap. Include how you would get the business to agree on tiers.

## 16. Interview questions

<details><summary><b>1. (Basic) What is the difference between high availability and disaster recovery?</b></summary>

High availability uses redundancy and automatic failover to survive common failures (servers, zones) with little or no interruption. Disaster recovery restores service after large losses (a region, a provider, or data itself), usually with some downtime and data loss defined by RTO and RPO.

</details>

<details><summary><b>2. (Basic) What are RTO and RPO?</b></summary>

RTO is the maximum acceptable time to restore service; RPO is the maximum acceptable data loss, measured in time. Both are business decisions, and RTO must be measured end to end: detection, decision, provisioning, restore, validation, and traffic return.

</details>

<details><summary><b>3. (Basic) We have multi-region replication, so we do not need backups. True?</b></summary>

No. Replication copies deletions, corruption, and ransomware encryption to every replica quickly. Backups provide history: recovery points from before the mistake. Replication gives availability; backups give recoverability. Immutable backups with separate credentials also protect against compromised accounts.

</details>

<details><summary><b>4. (Intermediate) How should retries be designed?</b></summary>

Retry only transient errors, with exponential backoff and jitter, a maximum number of attempts, and a deadline; only for idempotent operations or with idempotency keys; at one layer of the stack; and within a retry budget so retries cannot multiply load during an outage.

</details>

<details><summary><b>5. (Intermediate) What does a circuit breaker do?</b></summary>

After repeated failures it stops calling the failing dependency for a period and fails fast, protecting the caller's resources and giving the dependency time to recover. After the period, it allows trial calls (half-open) and closes again if they succeed.

</details>

<details><summary><b>6. (Intermediate) Why should liveness probes not check the database?</b></summary>

If the database fails, every pod's liveness check fails and the orchestrator restarts all of them, adding load and losing warm state without fixing anything. Liveness should only detect a stuck process; dependency problems belong in readiness logic and in the code's error handling.

</details>

<details><summary><b>7. (Intermediate) What is chaos engineering?</b></summary>

Controlled experiments that inject realistic failures to test a hypothesis about steady-state behavior, with minimal blast radius, abort conditions, and an owner who can stop them. The goal is to find weaknesses and fix them before real incidents expose them.

</details>

<details><summary><b>8. (Advanced) What is a cascading failure, and how do you prevent one?</b></summary>

A failure that spreads as overloaded callers pile up, retry, and overload other components. Prevent it with timeouts, bulkheads, circuit breakers, retry budgets with jitter, load shedding, spare capacity per failure domain, and per-tenant limits, and recover with deliberate load reduction.

</details>

<details><summary><b>9. (Advanced) What is split brain, and how do you prevent it?</b></summary>

Two nodes both act as primary and accept writes, so data diverges and can be corrupted. Prevent it with quorum-based leader election and fencing: make sure the old primary cannot write (revoke access, power it off, or rely on expiring leases) before promoting a new one.

</details>

<details><summary><b>10. (Advanced) Your DR plan says 2 hours, but the last test took 9. Where do you look?</b></summary>

Measure each step: detection and decision time, provisioning and quota limits, data volume and restore throughput, key and access problems, hidden dependencies (images, CI, DNS, identity in the failed region), application startup and validation. Then pre-provision, parallelize, replicate dependencies, automate, and retest.

</details>

<details><summary><b>11. (Advanced) What makes a good fallback?</b></summary>

It is correct (never reports success for something that failed), has enough capacity, is visible in metrics and logs, is tested regularly, and is agreed with the business, for example showing popular items when recommendations fail, but never silently skipping a payment.

</details>

<details><summary><b>12. (Senior) How do you decide how much resilience a service needs?</b></summary>

Through a business impact analysis: what does an hour of downtime or lost data cost, who depends on it, and what do regulations require? Assign a tier with RTO and RPO, choose the cheapest strategy that meets it, and verify with tests. Spending on resilience the business does not need is waste; missing resilience it needs is risk.

</details>

<details><summary><b>13. (Senior) How would you introduce chaos engineering safely?</b></summary>

Start with game days and tabletops, then automated experiments in staging with clear hypotheses tied to SLIs, then small production experiments with abort conditions linked to SLO burn, an owner, and announcements. Fix findings, automate the experiments that pass, and report learning rather than "number of experiments".

</details>

## 17. Cheat sheet

| Pattern | Rule of thumb |
|---|---|
| Timeout | Every network call; shorter than the caller's deadline |
| Retry | Transient errors only; backoff plus jitter; limited; one layer; idempotent |
| Circuit breaker | Fail fast after repeated failures; half-open trial |
| Bulkhead | Separate pools per dependency |
| Load shedding | Reject early and cheaply; shed least important work first |
| Health checks | Liveness = process; readiness = can serve now; no dependency checks in liveness |

| DR strategy | RTO / RPO (typical) |
|---|---|
| Backup and restore | Hours–days / hours |
| Pilot light | Hours / minutes |
| Warm standby | Minutes–1 hour / minutes |
| Active/passive | Minutes / seconds–minutes |
| Active/active | Near zero / near zero (with careful data design) |

| Remember | Detail |
|---|---|
| Availability ≠ recoverability | Replication copies mistakes; backups keep history |
| Measure RTO end to end | From detection to traffic back |
| Dependencies | Recovery must not depend on what failed |
| Backups | 3-2-1-1-0; immutable; separate credentials; restore-tested |
| Chaos | Hypothesis, small blast radius, abort conditions, fix findings |
| Fallbacks | Correct, with capacity, visible, tested |

## References

- [AWS: disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [Google Cloud: disaster recovery planning guide](https://cloud.google.com/architecture/dr-scenarios-planning-guide)
- [Azure Well-Architected Framework: reliability](https://learn.microsoft.com/en-us/azure/well-architected/reliability/)
- [Amazon Builders' Library: timeouts, retries, and backoff with jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)
- [Google SRE book: addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)
- [Google SRE book: testing for reliability](https://sre.google/sre-book/testing-reliability/)
- [Metastable failures in distributed systems (HotOS 2021)](https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf)
- [Principles of Chaos Engineering](https://principlesofchaos.org/)
- [Chaos Mesh documentation](https://chaos-mesh.org/docs/)
- [LitmusChaos documentation](https://docs.litmuschaos.io/)
- [AWS Fault Injection Service](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html)
- [Azure Chaos Studio](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview)

---

[Index](../../README.md) · [← 29 Incidents and on-call](../29-incidents-oncall/README.md) · [31 Performance and capacity →](../31-performance-capacity/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

# 44 · Troubleshooting methodology and diagnostic reasoning

[Index](../../README.md) · [← 43 Principal engineering](../43-principal-engineering/README.md) · [45 Developer experience →](../45-developer-experience/README.md)

> **In short:** Troubleshooting is a skill you can learn: a repeatable way to go from a symptom to a verified cause and a safe fix, even in systems you do not know well. This chapter covers the first minutes of an investigation, the hypothesis loop, proven methods (USE, RED, follow the request, what changed, differential diagnosis, bisection), a layer-by-layer map with commands, playbooks for common symptoms, reading evidence correctly, cognitive traps, safe changes, teamwork, and building systems that are easy to debug.

**Before you start:** Linux basics (chapter 02), networking (chapter 03), and observability basics (chapters 25–27). Kubernetes (chapter 08) for the Kubernetes playbooks.  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [27 Logging, tracing, profiling](../27-logging-tracing-profiling/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [59 Linux performance](../59-linux-performance-tuning/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | A repeatable way to debug anything |
| SRE | Core | Diagnosis under pressure: the core SRE skill |
| Platform engineer | Core | Debugging shared systems for many teams |

## Contents

- [1. Troubleshooting is a method, not a talent](#1-troubleshooting-is-a-method-not-a-talent)
- [2. The first minutes](#2-the-first-minutes)
- [3. The hypothesis loop](#3-the-hypothesis-loop)
- [4. Methods that work](#4-methods-that-work)
- [5. The layer map](#5-the-layer-map)
- [6. Playbooks for common symptoms](#6-playbooks-for-common-symptoms)
- [7. Reading evidence correctly](#7-reading-evidence-correctly)
- [8. Cognitive traps](#8-cognitive-traps)
- [9. Safe changes during diagnosis](#9-safe-changes-during-diagnosis)
- [10. Troubleshooting as a team](#10-troubleshooting-as-a-team)
- [11. Building systems that are easy to debug (for senior engineers)](#11-building-systems-that-are-easy-to-debug-for-senior-engineers)
- [12. Troubleshooting the troubleshooting](#12-troubleshooting-the-troubleshooting)
- [13. Practice labs](#13-practice-labs)
- [14. Interview questions](#14-interview-questions)
- [15. Cheat sheet](#15-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 cover the mindset, the first minutes, and the hypothesis loop. Sections 4–5 cover methods and the layer map. Section 6 has playbooks for common symptoms. Sections 7–9 cover evidence, traps, and safe changes. Sections 10–11 cover teamwork and debuggable systems. Sections 12–15 are for practice.

## 1. Troubleshooting is a method, not a talent

**What it is.** Diagnosis is a sequence of **testable guesses** (hypotheses) checked against **evidence**. Experienced engineers seem to have intuition, but mostly they have a method plus a library of patterns they have seen before. Both can be learned.

**Two rules that matter most:**

1. **Separate observation from interpretation.** "Requests take more than 10 seconds" is an observation. "The database is broken" is a hypothesis until evidence connects it to the symptom.
2. **A tool is useful when its output can tell hypotheses apart**, not because it produces a lot of text.

**Mitigation comes before diagnosis when users are hurting.** If a deployment 20 minutes ago is the likely trigger, roll it back first and investigate afterward (chapter 29). Diagnosis can continue with the evidence you preserved.

## 2. The first minutes

Ask these before running commands:

| Question | Why |
|---|---|
| What exactly is the symptom, from the user's point of view? | "Checkout returns 502 for some users" is actionable; "the site is weird" is not |
| How big is the impact? Who is affected? | Decides urgency and whether to declare an incident |
| What is the scope? All users or some? One region, zone, tenant, device, version? | The boundary between affected and unaffected is the best clue you have |
| When did it start? Suddenly or gradually? | Sudden points to a change or failure; gradual points to growth, leaks, or exhaustion |
| What changed around that time? | Deployments, configuration, feature flags, traffic, certificates, dependencies, infrastructure |
| Is it still happening? Getting worse? | Decides how much time you have |
| What does "normal" look like? | Without a baseline you cannot recognize abnormal |

A strong first answer to "what would you do first?" establishes impact, scope, timing, and changes, then picks a **safe** diagnostic step. An immediate restart or destructive command shows confidence without context, and destroys evidence.

## 3. The hypothesis loop

```mermaid
flowchart TD
  S[Symptom, scope, timing, changes] --> H[List hypotheses: leading one and alternatives]
  H --> O[Pick the smallest safe observation that tells them apart]
  O --> C[Collect evidence: right time, place, identity, namespace]
  C --> U[Update confidence; write down contradictions]
  U -->|cause not yet clear| H
  U -->|cause supported| A[Make one bounded change with a predicted effect]
  A --> V[Verify user impact recovered; keep the evidence]
```

1. **State hypotheses**, including at least one alternative to your favorite.
2. **Predict**: "If it is the connection pool, I expect active connections at the maximum and wait time rising." If you cannot predict what you would see, the hypothesis is too vague.
3. **Choose the cheapest discriminating check**: one query that supports one hypothesis and rejects another beats ten that fit everything.
4. **Collect evidence from the right place and time**: the affected pod, zone, and time window, not a healthy one, and not "now" when the problem was an hour ago.
5. **Update and record**: keep notes with timestamps (they become the incident timeline).
6. **Change one thing at a time**, with a predicted effect, then verify.

## 4. Methods that work

| Method | How | Best for |
|---|---|---|
| **USE** (Utilization, Saturation, Errors) | For every resource (CPU, memory, disk, network, file descriptors, connection pools), check how busy it is, whether work is queueing, and whether errors occur | Host and resource bottlenecks (chapter 59) |
| **RED** (Rate, Errors, Duration) | For every service, check request rate, error rate, and latency distribution | Services and dependencies (chapter 26) |
| **Follow the request** | Trace one failing request hop by hop: client, DNS, load balancer, proxy, service, dependencies | Errors and latency in distributed systems (chapter 25) |
| **What changed?** | Line up the symptom's start time with deployments, config changes, flags, traffic, and infrastructure events | Sudden onset |
| **Differential diagnosis** | Compare good and bad: hosts, zones, versions, tenants, request types; what is different about the bad ones? | Partial failures |
| **Bisection** (divide and conquer) | Halve the search space each step: commits (`git bisect`), configuration changes, network path segments, data ranges | Regressions, long paths, many changes |
| **Reproduce** | Make the failure happen on purpose in a safe place | Fixing with confidence; writing a regression test |

### Bisection in practice

`git bisect` finds the commit that introduced a bug by binary search: 1,000 commits need about 10 checks.

```bash
#!/usr/bin/env bash
# Create a throwaway Git repository with 40 commits where one commit introduces a bug,
# then let `git bisect run` find it automatically. Safe: works only in a new temp directory.
set -euo pipefail

workdir="$(mktemp -d)"
cd "$workdir"
git init -q repo
cd repo
git config user.email "lab@example.com"
git config user.name "Lab"

printf 'def price_with_tax(cents):\n    return cents * 120 // 100\n' > pricing.py
printf 'from pricing import price_with_tax\nassert price_with_tax(1000) == 1200, "tax is wrong"\n' > check.py
git add . && git commit -q -m "commit 1: initial pricing"

for i in $(seq 2 40); do
  echo "# change $i" >> notes.txt
  if [ "$i" -eq 27 ]; then
    sed -i 's/120/112/' pricing.py          # the bug: someone changed the tax rate
  fi
  git add . && git commit -q -m "commit $i"
done

# Bad = newest commit, good = first commit. Run the check without bytecode caches:
# a stale cache from another checkout would make bisect blame the wrong commit.
git bisect start HEAD HEAD~39 > /dev/null
git bisect run python3 -B check.py > ../bisect.log 2>&1 || true
git bisect reset > /dev/null 2>&1

grep -A 5 "is the first bad commit" ../bisect.log | grep -E "^ +commit [0-9]+" || true
echo "checks run: $(grep -c '^running' ../bisect.log) for 40 commits (log2(40) is about 5.3)"
echo "files left in $workdir for inspection"
```

The script finds `commit 27` after 5 checks. Note the `-B` flag: while testing this lab, a stale Python bytecode cache made bisect blame the wrong commit. **Any check used for bisection must be deterministic and free of leftover state**, which is a lesson that applies to every investigation.

The same idea works without Git: disable half of the recent configuration changes, test half of a network path (is the packet reaching the load balancer?), or check half of a data range.

## 5. The layer map

Investigate from **both sides**: from the caller and from the service. A successful `curl` inside the pod does not prove the public request path works; a healthy host does not prove the process is healthy.

| Layer | Questions | Useful commands and signals |
|---|---|---|
| Client | Right URL, credentials, timeout, proxy settings? Same from other clients? | `curl -v`, browser developer tools, client logs |
| DNS | Does the name resolve, to the right addresses, from where the client is? | `dig NAME`, `dig @SERVER NAME`, `getent hosts NAME` |
| Network path | Route, firewall, security groups, NetworkPolicy, NAT, MTU? | `ping`, `traceroute`/`mtr`, `nc -vz HOST PORT`, flow logs |
| TLS | Valid, unexpired certificate with the right name and chain? | `openssl s_client -connect HOST:443 -servername HOST` |
| Load balancer and proxy | Healthy targets? Which backend got the request? Proxy response flags? | Target health, access logs, Envoy flags (chapter 38) |
| Application | Version, configuration, errors, thread and connection pool states? | Logs by request ID, metrics, traces, `/healthz` and `/readyz` |
| Runtime | Garbage collection pauses, event loop lag, thread exhaustion? | Runtime metrics, profilers (chapter 27) |
| Host and container | CPU, memory, disk, file descriptors, limits, throttling, OOM kills? | `top`, `vmstat 1`, `iostat -x 1`, `df -h`, `df -i`, `dmesg -T`, PSI (chapter 59) |
| Dependencies | Database locks, slow queries, pool exhaustion, upstream errors, quotas? | Database views, dependency RED metrics, provider status pages |
| Control systems | Deployments, autoscaling, reconciliation loops, identity and permission changes? | `kubectl get events`, rollout history, audit logs, GitOps sync status |

## 6. Playbooks for common symptoms

### High latency

1. Check **which percentile** moved (p50 versus p99) and **for whom** (one endpoint, tenant, zone, version).
2. Split **queueing from execution**: is time spent waiting (thread pools, connection pools, queues) or working?
3. Look at the **trace critical path** for slow requests: which span grew?
4. Check **saturation** (USE): CPU throttling, memory pressure, disk latency, connection pool waits.
5. Check **dependencies**: database slow queries and locks, cache hit ratio, downstream latency.
6. Check **load**: did traffic or request mix change? Retries amplifying (chapter 30)?

### Errors after a deployment

1. Confirm the timing and that errors come from **new instances** (compare versions).
2. Compare **artifact and configuration** between old and new (image digest, environment variables, flags).
3. Check **startup and readiness**: did new pods become ready too early or not at all?
4. Check **compatibility**: schema migrations, API or event contract changes, removed endpoints.
5. **Roll back** if impact continues; investigate with the evidence afterward.

### Intermittent failures

1. Find what failing requests have in common: one backend, zone, node, client, address family (IPv4 versus IPv6), or time pattern.
2. Check **DNS** answers over time and from different places; TTLs and caching.
3. Check **connection reuse**: idle timeouts that differ between client and server cause resets on reused connections (chapter 55).
4. Check **resource limits**: NAT port exhaustion, conntrack table full, ephemeral ports, file descriptors.
5. Check **asymmetry**: one bad instance behind a load balancer fails 1 in N requests.

### Resource exhaustion

| Symptom | Check | Typical cause |
|---|---|---|
| CPU at 100% or throttled | `top`, per-container throttling metrics | Hot loop, traffic growth, CPU limits too low |
| Memory growing until OOM kill | `dmesg -T`, container `OOMKilled` reason, heap metrics | Leak, unbounded cache, large requests |
| Disk full | `df -h`, then `du -xh --max-depth=1 /var` | Logs, core dumps, temp files, deleted files still held open (`lsof +L1`) |
| Inodes exhausted | `df -i` | Millions of small files |
| "Too many open files" | `ls /proc/PID/fd \| wc -l`, `ulimit -n` | Connection or file handle leaks; low limits |
| Cannot open connections | `ss -s`, conntrack counts | Port or conntrack exhaustion, connection churn |

### Kubernetes workloads

| Status | First checks |
|---|---|
| `Pending` | `kubectl describe pod`: insufficient resources, node selectors, taints, PVC binding, quota |
| `ImagePullBackOff` | Image name and tag, registry credentials, network to registry, rate limits |
| `CrashLoopBackOff` | `kubectl logs POD --previous`, exit code, configuration and secrets, dependencies at startup |
| `OOMKilled` | Memory limit versus real usage; leaks; JVM or runtime memory settings |
| Running but not ready | Readiness probe path, port, timing; dependency checks inside the probe |
| Service gets no traffic | `kubectl get endpointslices -l kubernetes.io/service-name=NAME`: selector and labels, target port, readiness |
| Works by pod IP, not by name | DNS (CoreDNS), Service definition, NetworkPolicy (chapter 51) |

### Data mismatch

1. Identify the **authoritative record** (which system is the source of truth?).
2. Check **read consistency**: replicas and replication lag, caches and their TTLs.
3. Check **duplicate or lost processing**: retries without idempotency, consumer offsets (chapter 33).
4. Check **time**: time zones, clock skew between systems.
5. Check **incomplete migrations** or backfills (chapter 42).

## 7. Reading evidence correctly

| Evidence | Pitfalls |
|---|---|
| Logs | Different time zones; sampling or rate limiting dropped lines; the logging pipeline itself may be broken; search by request ID, not by text guesses |
| Metrics | Averages hide tails; aggregates hide one failing zone or tenant; `rate()` windows smooth spikes; scrape gaps look like drops (chapter 26) |
| Traces | Sampling may have dropped the interesting requests; missing context propagation splits traces (chapter 25) |
| Kubernetes events | Kept for a short time by default (often one hour); collect them centrally |
| Dashboards | Show what someone decided to show; check the query behind a surprising panel |
| Status pages | Providers often update them late; trust your own measurements |
| Clocks | Clock skew between machines reorders events; check NTP or chrony status |

**Negative evidence needs care.** "No errors in the logs" proves nothing unless you know the logs would have contained the error. Before declaring a cause absent, confirm the tool would have detected it (for example, inject a known error and see it appear).

## 8. Cognitive traps

| Trap | What it looks like | Countermeasure |
|---|---|---|
| Anchoring | Sticking with the first idea despite contradicting evidence | Write down alternatives; look for evidence that would **disprove** your favorite |
| Confirmation bias | Collecting only evidence that fits | Ask "what would I expect to see if I am wrong?" and check that |
| Recency | "The last deployment did it", without evidence | A recent change is a strong lead, not proof; verify the mechanism |
| Correlation as cause | Two metrics moved together | Look for a common cause; test the mechanism |
| Aggregation blindness | Global error rate looks fine | Break down by zone, version, tenant, endpoint |
| Fixation on tools | Running every tool you know | Pick checks that separate hypotheses |
| Sunk cost | An hour on one theory makes it hard to drop | Time-box; ask a colleague for a fresh look |
| Fatigue | Mistakes late at night | Hand over with notes; take breaks; the incident commander rotates people (chapter 29) |

## 9. Safe changes during diagnosis

- **Preserve evidence before destroying it**: capture logs, `kubectl describe` output, thread dumps, heap dumps, and core files before restarting; cordon a bad node instead of deleting it; take a pod out of the Service (change its labels) instead of killing it.
- **Prefer reversible actions**: scale out, shift traffic, toggle a feature flag, roll back.
- **One change at a time**, with a predicted effect, a timestamp, and an announcement in the incident channel.
- **Verify against the user-facing symptom**, not just the metric you touched.
- **Debug containers** (`kubectl debug -it POD --image=busybox --target=CONTAINER`) give you tools without changing the running image.
- A restart that "fixes" the problem hides it: capture evidence first, and treat the recurrence risk as open.

## 10. Troubleshooting as a team

| Practice | Why |
|---|---|
| One incident commander, clear roles | Coordination and decisions stay in one place (chapter 29) |
| Shared, timestamped notes | Everyone sees hypotheses, evidence, and changes; becomes the timeline |
| Announce experiments before running them | One person's change can invalidate another's observations |
| Split work by hypothesis | Parallel investigation without duplicated effort |
| Clear handoffs | Current hypotheses, ruled-out causes, open questions, changes made |
| Ask for help early | Specialists and fresh eyes shorten investigations |

## 11. Building systems that are easy to debug (for senior engineers)

| Practice | Effect |
|---|---|
| Request IDs and trace context everywhere | Follow any request across services (chapter 25) |
| Structured logs with version, region, and tenant fields | Fast filtering and comparison (chapter 27) |
| RED and USE metrics by default from the platform | Every service starts observable (chapter 34) |
| Change events on dashboards | Deployments, flag changes, and config changes visible next to metrics |
| Build info endpoints and metrics | Instantly see which version runs where |
| Debug endpoints with access control | Inspect pools, queues, and caches without redeploying |
| Runbooks linked from alerts | Start from known steps (chapter 29) |
| Practice | Game days and "wheel of misfortune" exercises where engineers diagnose recorded or injected incidents |
| Review diagnosis time in postmortems | Ask "what would have made this faster to find?" and fund the answers |

## 12. Troubleshooting the troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Hours pass with no progress | No written hypotheses; checks that cannot discriminate | Write hypotheses and predictions; pick discriminating checks; ask for fresh eyes |
| Everyone investigates the same thing | No coordination | Commander assigns hypotheses to people |
| The fix worked, then the problem returned | Treated a symptom (restart) instead of the cause | Keep the incident open for cause analysis; capture evidence next time |
| Cannot reproduce | Missing conditions: data, load, timing, version | Compare environments; capture production request examples safely; add telemetry |
| Contradictory evidence | Wrong time window, wrong instance, broken tool, or two problems at once | Re-check where and when data came from; consider two independent issues |
| Investigation caused an outage | Risky commands during diagnosis | Read-only checks first; announce and review risky actions |

## 13. Practice labs

### Lab 1: bisection (basic)

Run the bisect script in section 4. Then change the bug so it appears only for some inputs, write a check that catches it, and bisect again. Explain why a flaky check breaks bisection.

### Lab 2: hypotheses before commands (basic)

Start the sample service with `LATENCY_MS=300`. Write three hypotheses for "requests to /work are slow" and, for each, the observation that would support or reject it. Then run only the checks you planned and record the results.

### Lab 3: differential diagnosis (intermediate)

Run two copies of the sample service, one with `FAIL_EVERY=5`, behind a simple round-robin proxy. Users report "about 10% of requests fail". Use access logs and per-backend metrics to find the bad instance without looking at its configuration first.

### Lab 4: resource exhaustion (intermediate)

In a disposable VM or container: fill a disk with a log file, then delete the file while a process still holds it open. Show that `df` reports the space as used, find the culprit with `lsof +L1`, and free the space correctly.

### Lab 5: Kubernetes fault cards (intermediate)

In a kind cluster, create each fault and diagnose it from symptoms only: a wrong image tag, a missing Secret, a readiness probe on the wrong port, a Service selector typo, a memory limit that causes OOM kills, and a NetworkPolicy that blocks DNS.

### Lab 6: intermittent DNS (advanced)

Configure a test client with two DNS servers where one returns a wrong address for a name. Observe intermittent failures, then prove the cause with `dig @SERVER` against each server and fix it.

### Lab 7: a wheel of misfortune (advanced)

With a partner, take turns as "game master" and "on-call": the game master picks a past incident or invents one with prepared evidence (graphs, logs, events) and reveals evidence only when asked for it. Review how quickly the on-call engineer narrowed the scope and which questions helped most.

### Lab 8: make a system debuggable (senior)

Review a real service against section 11. List the five changes that would most reduce diagnosis time for its last three incidents, estimate their effort, and write the proposal.

## 14. Interview questions

<details><summary><b>1. (Basic) A user says the site is slow. What do you do first?</b></summary>

Establish the symptom and impact precisely (which pages, how slow, since when), the scope (all users or some region, device, or tenant), and recent changes. Check user-facing latency metrics and compare with the baseline before touching anything, then pick a safe check that separates the main hypotheses.

</details>

<details><summary><b>2. (Basic) What are the USE and RED methods?</b></summary>

USE checks every resource for utilization, saturation, and errors, which is good for finding resource bottlenecks. RED checks every service for request rate, errors, and duration, which is good for request-driven services. Together they cover infrastructure and services.

</details>

<details><summary><b>3. (Basic) Why not restart the service immediately?</b></summary>

A restart may hide the symptom temporarily and destroy the evidence needed to find the cause (memory state, thread dumps, connections). Capture evidence first, and prefer reversible mitigations such as removing the instance from traffic. If users are badly affected, mitigate, but keep the cause investigation open.

</details>

<details><summary><b>4. (Intermediate) How do you troubleshoot an intermittent failure?</b></summary>

Find what the failing cases have in common: instance, zone, node, client, address family, time pattern. Check DNS answers over time, connection reuse and idle timeouts, resource limits such as NAT ports and conntrack, and one bad backend behind a load balancer. Differential diagnosis between good and bad cases is the key technique.

</details>

<details><summary><b>5. (Intermediate) Errors started after a deployment. How do you investigate?</b></summary>

Confirm errors come from the new version, compare artifact and configuration with the old version, check startup and readiness behavior, and check compatibility (schema, API, events). Roll back if impact continues, then investigate with preserved evidence.

</details>

<details><summary><b>6. (Intermediate) What is negative evidence, and why be careful with it?</b></summary>

Concluding that something did not happen because you found no trace of it. It is only valid if the tool would have shown it: logs may be sampled, dropped, or broken, and metrics may be aggregated away. Verify the detection path before trusting an absence.

</details>

<details><summary><b>7. (Advanced) How does `git bisect` help, and what can go wrong?</b></summary>

It binary-searches the commit history, so finding the commit that introduced a regression takes about log2(N) checks. It fails when the check is flaky or affected by leftover state (caches, data), when several commits contribute, or when old commits cannot be built; make the check deterministic and isolated.

</details>

<details><summary><b>8. (Advanced) Name common cognitive traps in troubleshooting and how to avoid them.</b></summary>

Anchoring on the first idea, confirmation bias, blaming the most recent change without a mechanism, treating correlation as causation, missing a partial failure hidden in aggregates, and sunk cost. Write hypotheses with predictions, look for disconfirming evidence, break down aggregates, time-box, and get fresh eyes.

</details>

<details><summary><b>9. (Senior) How do you make an organization better at troubleshooting?</b></summary>

Build debuggable systems by default (request IDs, structured logs, RED and USE metrics, change events, runbooks), practice with game days and wheel-of-misfortune exercises, coordinate investigations with incident roles, and review diagnosis time in postmortems, funding the improvements that would have shortened it.

</details>

## 15. Cheat sheet

| Step | Remember |
|---|---|
| First minutes | Symptom, impact, scope, start time, what changed, baseline |
| Users hurting? | Mitigate first (rollback, shift traffic, flag off), keep evidence |
| Loop | Hypotheses → predictions → discriminating check → update → one change → verify |
| Methods | USE, RED, follow the request, what changed, compare good and bad, bisect |
| Evidence | Right time window, right instance; beware aggregates, sampling, clocks, broken pipelines |
| Traps | Anchoring, confirmation, recency, correlation, aggregation, sunk cost |
| Changes | Preserve evidence, reversible first, one at a time, announce, verify user impact |

| Quick command | Purpose |
|---|---|
| `dig NAME` / `dig @SERVER NAME` | DNS answers, from a specific server |
| `curl -v https://HOST/path` | Full request with TLS and headers |
| `openssl s_client -connect HOST:443 -servername HOST` | Certificate and chain |
| `ss -tanp` / `ss -s` | Connections and their states |
| `vmstat 1`, `iostat -x 1`, `top` | CPU, memory, I/O pressure |
| `df -h`, `df -i`, `lsof +L1` | Disk space, inodes, deleted-but-open files |
| `dmesg -T` | Kernel messages: OOM kills, disk and network errors |
| `kubectl describe pod POD` | Events, reasons, probes |
| `kubectl logs POD --previous` | Logs from the crashed container |
| `kubectl debug -it POD --image=busybox --target=CONTAINER` | Debug tools without changing the image |
| `git bisect run CHECK` | Find the commit that introduced a regression |

## References

- [Google SRE book: effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)
- [Brendan Gregg: the USE method](https://www.brendangregg.com/usemethod.html)
- [Kubernetes: troubleshooting applications](https://kubernetes.io/docs/tasks/debug/debug-application/)
- [Kubernetes: debug running pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/)
- [Git: git-bisect documentation](https://git-scm.com/docs/git-bisect)
- [Linux kernel: pressure stall information](https://docs.kernel.org/accounting/psi.html)
- [Google SRE workbook: incident response](https://sre.google/workbook/incident-response/)

---

[Index](../../README.md) · [← 43 Principal engineering](../43-principal-engineering/README.md) · [45 Developer experience →](../45-developer-experience/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

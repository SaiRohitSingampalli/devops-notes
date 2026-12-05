# 31 · Performance engineering, load testing, and capacity planning

[Index](../../README.md) · [← 30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [32 Databases and caching →](../32-databases-data-reliability/README.md)

> **In short:** Performance engineering finds out how fast and how much a system can serve, why it slows down, and how to make it efficient; capacity planning makes sure there is enough for tomorrow's peak. This chapter teaches latency distributions and tail latency, queueing and Little's Law, finding bottlenecks with USE and RED, designing honest load tests, capacity models with failure headroom, autoscaling as a control loop, an optimization workflow, performance in containers, and running a capacity program.

**Before you start:** Metrics and PromQL (chapter 26), profiling (chapter 27), and Linux basics (chapter 02). The labs use Python, the sample service, and optionally k6 and Docker.  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [27 Logging, tracing, profiling](../27-logging-tracing-profiling/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [53 Autoscaling](../53-autoscaling/README.md) · [59 Linux performance](../59-linux-performance-tuning/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Load tests in pipelines |
| SRE | Core | Capacity planning and performance debugging |
| Platform engineer | Useful | Capacity of shared clusters and services |

## Contents

- [1. What "performance" means](#1-what-performance-means)
- [2. Queueing: why systems slow down suddenly](#2-queueing-why-systems-slow-down-suddenly)
- [3. Throughput, concurrency, and limits](#3-throughput-concurrency-and-limits)
- [4. Finding the bottleneck](#4-finding-the-bottleneck)
- [5. Load testing](#5-load-testing)
- [6. Load tests you can trust](#6-load-tests-you-can-trust)
- [7. Capacity planning](#7-capacity-planning)
- [8. Autoscaling as a control loop](#8-autoscaling-as-a-control-loop)
- [9. Optimizing](#9-optimizing)
- [10. Performance in containers and Kubernetes](#10-performance-in-containers-and-kubernetes)
- [11. Running a capacity and performance program (for senior engineers)](#11-running-a-capacity-and-performance-program-for-senior-engineers)
- [12. Troubleshooting guide](#12-troubleshooting-guide)
- [13. Practice labs](#13-practice-labs)
- [14. Interview questions](#14-interview-questions)
- [15. Cheat sheet](#15-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 explain what to measure and the queueing ideas behind slowdowns. Section 4 shows how to find bottlenecks. Sections 5–6 cover load testing. Sections 7–8 cover capacity planning and autoscaling. Sections 9–10 cover optimizing and performance inside containers. Section 11 is for senior engineers. Sections 12–15 are for practice.

## 1. What "performance" means

| Measure | Question | Watch out for |
|---|---|---|
| **Latency** | How long does a request take? | Averages hide slow requests; report percentiles (p50, p95, p99) and the share under a threshold |
| **Throughput** | How much work per second? | Only meaningful together with latency and errors at that rate |
| **Errors under load** | Does it stay correct when busy? | Timeouts and rejections often appear before obvious slowness |
| **Utilization and saturation** | How busy are resources, and is work waiting? | 100% CPU is not always bad; queues growing always is |
| **Efficiency** | How much does each request cost (CPU, memory, money)? | Faster at twice the cost may be the wrong trade |

**A performance number without its conditions is useless.** Always state the workload: arrival rate, request mix, data sizes, cache state (warm or cold), concurrency, duration, and environment. "10,000 requests per second" means nothing without "at p99 under 200 ms, with this mix, on this hardware".

### Tail latency matters more than it seems

The slowest requests (p99, p99.9) matter because:
- Your most valuable users often have the biggest carts, histories, or data, and hit the slow paths.
- **Fan-out amplifies tails**: if a page calls 100 backends and each is slow 1% of the time, about 63% of page loads hit at least one slow call (1 − 0.99¹⁰⁰ ≈ 0.63).

Separate where time goes: client and network, waiting in queues, service time, and dependency time (chapter 27).

## 2. Queueing: why systems slow down suddenly

When requests arrive faster than they are served, they wait. Waiting time grows **slowly at first, then explosively** as a resource approaches full utilization. For a simple single-server queue, average time in the system is roughly:

```text
time in system ≈ service time ÷ (1 − utilization)
```

| Utilization | Average time (10 ms service) | Compared with idle |
|---|---|---|
| 50% | 20 ms | 2× |
| 80% | 50 ms | 5× |
| 90% | 100 ms | 10× |
| 95% | 200 ms | 20× |

Tail latency grows even faster. This is why services fall over "suddenly": the jump from 80% to 95% busy multiplies latency four times.

**Lessons:**
- Keep **headroom**: plan to run busy resources well below 100% (often 60–75% at peak).
- **Bound queues** and concurrency: an unbounded queue turns overload into huge latency and memory use; reject excess quickly instead (chapter 30).
- Adding replicas of a service does not help if the **shared bottleneck** (a database, a lock) is the saturated resource; it can make it worse.

### Little's Law

For a stable system, on average:

```text
L = λ × W
work in progress = arrival rate × time in the system
```

At 200 requests per second with 0.25 seconds each, about 50 requests are in progress at any moment. Use it to size thread pools, connection pools, and concurrency limits: if each request holds a database connection for 50 ms and you serve 400 requests per second, you need about 20 connections in use on average, plus headroom for bursts. It describes averages in a steady state; it does not predict p99 or overloaded systems.

## 3. Throughput, concurrency, and limits

- **Amdahl's law**: speeding up part of the work only helps as much as that part's share. If 20% of each request is serialized (a global lock), no amount of parallelism makes the service more than 5× faster.
- **Contention**: shared locks, connection pools, and single-threaded components limit throughput long before CPU does.
- **Concurrency limits**: set limits per service and per dependency (maximum in-flight requests, pool sizes) based on Little's Law and measured capacity; adaptive concurrency limiters adjust them automatically.

## 4. Finding the bottleneck

### Two complementary methods

| Method | Apply to | Check |
|---|---|---|
| **USE** (Brendan Gregg) | Every **resource**: CPUs, memory, disks, network, and software resources | **U**tilization, **S**aturation (work waiting), **E**rrors |
| **RED** | Every **service** | **R**ate, **E**rrors, **D**uration |

Resources to include beyond hardware: thread pools, connection pools, file descriptors, ephemeral ports, locks, queues, rate limits of dependencies, and cloud quotas.

### Where to look

| Signal | Tool |
|---|---|
| Where requests spend time | Traces (chapter 27) |
| Which code uses CPU | Profiles and flame graphs (chapter 27) |
| Host and container resources | Metrics; `top`, `vmstat`, `iostat`, `ss`, `pidstat` (chapters 02 and 59) |
| CPU throttling in containers | `container_cpu_cfs_throttled_periods_total` (chapter 26) |
| Waiting for CPU, disk, or network | eBPF tools: `runqlat`, `biolatency`, `tcpretrans` (chapter 27) |

### "CPU is 30%, but requests queue"

Low average CPU does not mean spare capacity. Check:
- **One saturated core**: a single-threaded component (an event loop, the Python GIL, a single consumer) at 100% of one core shows as low total CPU.
- **CPU limits and throttling**: a container limited to 1 CPU is throttled in bursts even if the node is idle.
- **Lock contention** and **pool exhaustion**: threads wait for a lock, a database connection, or a worker slot.
- **I/O waits**: disk or network latency.
- **Downstream limits**: a dependency is slow or rate-limiting you.
- **Client behavior**: few connections reused heavily, or a load balancer distributing unevenly.

## 5. Load testing

### Kinds of tests

| Test | Question it answers |
|---|---|
| Baseline | How does the system behave at normal load? |
| **Step or ramp** | At what load does it stop meeting its SLO (the "knee")? |
| **Spike** | Can it handle a sudden jump (admission control, autoscaling speed)? |
| **Soak** (endurance) | Do memory leaks, fragmentation, or slow degradation appear over hours? |
| Stress | What breaks first beyond capacity, and does it fail gracefully? |
| Failure under load | Does the remaining capacity hold when a zone or instance is lost? |
| Recovery | Does it return to normal after overload, or stay broken (metastable)? |

### Open versus closed load models

| Model | How load is generated | Real-world match |
|---|---|---|
| **Closed** | A fixed number of virtual users; each waits for a response before sending the next request | Internal systems with a fixed number of clients |
| **Open** | Requests arrive at a set rate regardless of how fast responses come | Public services: users do not wait for each other |

A closed-model test **hides overload**: when the system slows down, virtual users send fewer requests, so the load drops exactly when it should stress the system. Measurements also suffer from **coordinated omission**: the delays of requests that were never sent are not counted, so latency looks better than reality. For internet-facing services, use an open model (fixed arrival rate).

### Tools

| Tool | Notes |
|---|---|
| **k6** | JavaScript scripts, both open and closed models, thresholds for CI |
| Gatling, JMeter, Locust | Popular alternatives (Scala/Java, Java, Python) |
| wrk2, vegeta | Constant-rate HTTP load from the command line |
| hey, ab | Quick checks only (closed model) |

An open-model k6 test with pass/fail thresholds:

```javascript
import http from 'k6/http';
import { check } from 'k6';

export const options = {
  scenarios: {
    steady: {
      executor: 'constant-arrival-rate',   // open model: requests arrive at a fixed rate
      rate: 50,
      timeUnit: '1s',
      duration: '5m',
      preAllocatedVUs: 50,
      maxVUs: 200,
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<300', 'p(99)<1000'],
  },
};

export default function () {
  const res = http.get(`${__ENV.BASE_URL}/work`);
  check(res, { 'status is 200': (r) => r.status === 200 });
}
```

```bash
k6 run -e BASE_URL=http://127.0.0.1:8080 load-test.js
```

## 6. Load tests you can trust

| Practice | Why |
|---|---|
| **Realistic workload** | Production-like request mix, data volumes, payload sizes, and user behavior (think times, sessions) |
| **Realistic environment** | Same instance types, limits, and configuration; or carefully scaled; note every difference |
| **Warm and cold runs** | Caches, JIT compilers, and connection pools behave differently cold |
| **Watch the load generator** | A saturated generator reports false latency; monitor its CPU and network, and distribute it if needed |
| **Measure server-side too** | Compare client-observed latency with server metrics and traces |
| **Run long enough** | Minutes for a step; hours for soak tests |
| **Find the knee** | Increase load in steps until the SLO breaks; capacity is the last step that met the SLO, not the highest load survived |
| **Safety** | Only test systems you are authorized to test; warn owners of shared dependencies; never load-test third-party APIs without permission; clean up test data |
| **Automate regressions** | Short load tests in CI with thresholds catch performance regressions before release |

## 7. Capacity planning

### The ingredients

| Input | Source |
|---|---|
| Current peak demand | Busiest minute or hour from metrics, per service |
| Growth | Business forecasts, historical trends |
| Events | Seasonal peaks, marketing campaigns, launches, batch windows |
| Cost per unit | Resources per request, measured in load tests at the SLO |
| Target utilization | Headroom for spikes and scaling delay |
| **Failure headroom** | Capacity left after losing the largest planned failure domain (a zone) |
| Scaling delay | How long new capacity takes to become useful |
| **Non-compute limits** | Database connections and IOPS, cache memory, queue throughput, network bandwidth, cloud quotas, third-party rate limits, licenses |

### A worked plan

```python
"""A simple capacity plan: how many instances for next year's peak, surviving the loss of one zone?"""
import math

current_peak_rps = 1_800          # measured busiest minute, requests per second
growth = 0.40                     # expected traffic growth over the planning horizon
event_multiplier = 1.5            # seasonal event on top (for example a sale)
rps_per_instance = 120            # measured in a load test at the latency SLO
target_utilization = 0.70         # leave room for spikes and scaling delay
zones = 3                         # must survive losing one zone without scaling

peak = current_peak_rps * (1 + growth) * event_multiplier
needed = math.ceil(peak / (rps_per_instance * target_utilization))
per_zone = math.ceil(needed / (zones - 1))     # the remaining zones must carry everything
total = per_zone * zones

print(f"planned peak:                  {peak:,.0f} req/s")
print(f"instances needed at {target_utilization:.0%} use:     {needed}")
print(f"per zone (survive 1 zone loss): {per_zone}")
print(f"total to run at peak:          {total} instances")
print(f"steady-state utilization at peak with all zones up: {peak / (total * rps_per_instance):.0%}")
print("Also check: database connections, IOPS, cache memory, quotas, and third-party rate limits at this peak.")
```

The result: 3,780 requests per second at the planned peak needs 45 instances at 70% utilization; to survive losing one of three zones, each zone needs 23, so 69 in total, running at about 46% when all zones are healthy. That is the real price of zone resilience: about a third more capacity.

**Capacity reviews**: revisit plans quarterly and before big events; compare forecasts with reality; track **lead times** (quota increases, reserved capacity, hardware purchases) so they are requested in time.

## 8. Autoscaling as a control loop

Autoscaling (chapter 53) measures a signal, compares it with a target, and changes capacity. Like any control loop, it can be slow, unstable, or wrong.

| Concern | Guidance |
|---|---|
| The metric | Must track demand and respond to more replicas: CPU for CPU-bound services; concurrency, requests per replica, or **queue age** for others |
| Delay | Detection + decision + provisioning + startup + warm-up. If a spike outruns it, you need headroom, faster startup, or scheduled scaling |
| Oscillation | Scale-up and scale-down fighting each other; use stabilization windows and cooldowns |
| Limits | Maximum replicas must respect downstream capacity (a database cannot take 10× the connections) |
| Minimums | Keep enough replicas for zone loss and sudden spikes |
| Scale-down safety | Drain connections, finish work, respect disruption budgets |
| Known events | Pre-scale (scheduled or predictive scaling) instead of hoping the autoscaler reacts in time |

## 9. Optimizing

### A disciplined workflow

1. Establish a **reproducible baseline** and a **target** (from the SLO or cost goal).
2. **Locate** the limiting resource or the serialized operation (section 4).
3. Form a **specific hypothesis** from traces, profiles, and resource data.
4. Change **one** significant factor.
5. **Re-test** with the same workload; check **correctness** as well as speed.
6. Record the result, the cost, and any operational consequences.

### Common improvements and their trade-offs

| Improvement | Typical gain | Trade-off |
|---|---|---|
| Fix N+1 queries; add indexes | Large, for database-heavy paths | Indexes slow writes and use space |
| Caching (in-process, shared, CDN) | Large for repeated reads | Staleness, invalidation, cache stampedes, memory |
| Batching | Fewer round trips | Higher latency for individual items |
| Connection reuse (keep-alive, pooling) | Removes handshake costs | Pool sizing and stale connections |
| Asynchronous processing (queues) | Fast responses for slow work | Eventual consistency, more moving parts |
| Smaller payloads, compression | Less network time | CPU for compression |
| Better algorithms and data structures | Can be dramatic (chapter 27's profile example) | Engineering time |
| Concurrency tuning (worker counts, pool sizes) | Better use of resources | Too much concurrency increases contention |
| Right-sized instances, newer CPU generations | Often cheaper per request | Migration and testing effort |
| Removing CPU limits on latency-sensitive services, or raising them | Fewer throttling spikes | Less protection against noisy neighbors |

Caching, indexing, batching, and connection reuse often beat bigger machines, but each changes failure and consistency behavior: a cache that fails cold can overload the database (chapter 32).

### Front-end and edge performance

For web products, user-perceived speed also depends on the browser side: content delivery networks, HTTP/2 and HTTP/3, compression, image sizes, and the **Core Web Vitals** (Largest Contentful Paint, Interaction to Next Paint, Cumulative Layout Shift). Operations teams usually own the CDN and protocol settings (chapters 46 and 55).

## 10. Performance in containers and Kubernetes

| Issue | What happens | What to do |
|---|---|---|
| **CPU limits and CFS throttling** | A container that uses its CPU quota early in a 100 ms period is paused until the next one: latency spikes even when average CPU looks low | Watch throttling metrics; set limits deliberately or remove them for latency-sensitive services (keep requests accurate) |
| Memory limits | The kernel kills the process at the limit (OOMKilled); garbage-collected runtimes may not know the limit | Configure runtimes for containers (JVM container support, Go memory limit), leave headroom |
| Runtime thread counts | Runtimes that size thread pools from the host's CPU count oversubscribe a small container | Recent runtimes respect cgroup limits (for example the JVM, and Go since 1.25 for `GOMAXPROCS`); check older ones and set worker counts explicitly |
| Requests too low | Pods packed too densely compete for CPU | Set requests from measurements (chapter 09) |
| Noisy neighbors | Other pods on the node use shared disk, network, or memory bandwidth | Separate node pools for critical services; quality-of-service classes |
| Cold starts | New pods are slow (JIT, caches, connections) | Readiness after warm-up; minimum replicas; startup optimization |

## 11. Running a capacity and performance program (for senior engineers)

| Topic | Guidance |
|---|---|
| Ownership | Each service owns its capacity model, inputs, and test results; a central team provides tools, forecasts, and reviews |
| SLO-driven capacity | Capacity is "enough to meet the SLO at the planned peak after losing a failure domain", not a CPU percentage |
| Peak-event readiness | For big events: forecast, load test at the forecast plus margin, pre-scale, freeze risky changes, prepare runbooks and degradation switches, staff on-call |
| Performance budgets | Latency and cost budgets per service, with regression tests in CI |
| Load-testing platform | Shared tooling, safe test environments, production-like data sets, results history |
| Efficiency | Partner with FinOps (chapter 36): cost per request, rightsizing, architecture changes for efficiency |
| Measures | Forecast accuracy, headroom at peak, SLO attainment during peaks, capacity-related incidents, cost per unit of business |

## 12. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Latency rises sharply at moderate traffic | A resource near saturation (queueing knee), often a shared dependency | USE method across resources; add capacity to the bottleneck, not elsewhere |
| p99 spikes while average CPU is low | CPU throttling, garbage collection pauses, lock contention, a saturated single thread | Throttling metrics, profiles, off-CPU analysis |
| Load test results look great, production is slow | Closed-model test hiding overload, unrealistic data or cache state, generator bottleneck | Open model, production-like data, monitor the generator, compare server metrics |
| More replicas made it slower | Shared bottleneck (database, lock) got more contention | Fix or scale the bottleneck; limit concurrency |
| Memory grows until restart | A leak or unbounded cache or queue | Soak test, heap profile, bound caches and queues |
| Autoscaler oscillates | Short windows, wrong metric, slow startup | Stabilization windows, better metric, faster startup, minimum replicas |
| Capacity plan was wrong at the event | Missing non-compute limits or growth assumptions | Include databases, quotas, and third parties; compare forecasts with actuals |
| Latency high only for some users | Large accounts, specific regions, specific data shapes | Segment metrics and traces by tenant, region, and payload size |

## 13. Practice labs

### Lab 1: watch queueing in action (basic)

```python
"""Why latency explodes near full utilization: a single-server queue simulation (M/M/1)."""
import random

def simulate(utilization, service_ms=10.0, requests=200_000, seed=1):
    rng = random.Random(seed)
    arrival_rate = utilization / service_ms            # requests per ms
    clock = server_free_at = 0.0
    latencies = []
    for _ in range(requests):
        clock += rng.expovariate(arrival_rate)          # next arrival
        start = max(clock, server_free_at)              # wait if the server is busy
        server_free_at = start + rng.expovariate(1 / service_ms)
        latencies.append(server_free_at - clock)        # waiting time + service time
    latencies.sort()
    pick = lambda q: latencies[int(q * (len(latencies) - 1))]
    return sum(latencies) / len(latencies), pick(0.5), pick(0.99)

print("service time 10 ms; latency includes queueing")
print(f"{'utilization':>11} {'mean ms':>8} {'p50 ms':>8} {'p99 ms':>8}  theory mean = S/(1-u)")
for u in (0.5, 0.7, 0.8, 0.9, 0.95):
    mean, p50, p99 = simulate(u)
    print(f"{u:>11.0%} {mean:8.1f} {p50:8.1f} {p99:8.1f}  {10 / (1 - u):8.1f}")

# Little's Law: work in the system = arrival rate x time in the system
rate_per_s, time_s = 200, 0.25
print(f"\nLittle's Law: {rate_per_s} req/s x {time_s} s = {rate_per_s * time_s:.0f} requests in flight on average")
```

Run it: the mean grows from 20 ms at 50% utilization to about 200 ms at 95%, and p99 from about 90 ms to over a second. Explain why a service at 90% "only" CPU is already in trouble, and what target utilization you would pick for an SLO of p99 under 300 ms.

### Lab 2: closed-loop load against the sample service (basic)

Start the sample service from [Project 1](../../projects/01-local-service/README.md) with `LATENCY_MS=50`, then run its load generator with 1, 4, and 16 workers (`python3 projects/01-local-service/load.py --requests 400 --workers N`). Record elapsed time and p95 for each. Explain why throughput stops growing and how this closed-loop generator understates latency under overload.

### Lab 3: find the knee with an open-model test (intermediate)

Install k6 and run the script from section 5 against the sample service, increasing `rate` in steps (25, 50, 100, 200 per second) with `LATENCY_MS=20`. Plot p95 and error rate against the arrival rate and mark the knee. What is the service's capacity at your latency threshold?

### Lab 4: a capacity plan (intermediate)

Run the capacity script from section 7. Change it for four zones, a 25% growth forecast, and a 2× event, and compare totals. Then add a database constraint: each instance holds 10 database connections and the database allows 600; how many instances can you actually run, and what must change?

### Lab 5: see CPU throttling (advanced)

Run the sample service in Docker twice, once with `--cpus=0.5` and once without a CPU limit. Load it with the same arrival rate and compare p99 latency. Inside the limited container, read `/sys/fs/cgroup/cpu.stat` before and after and look at `nr_throttled` and `throttled_usec`.

### Lab 6: a soak test for leaks (advanced)

Write a small service with a deliberate leak (an unbounded dictionary of request IDs). Run a constant-rate load test for 30 minutes and graph memory. Then bound the cache (for example with `functools.lru_cache` or a size limit) and repeat. Describe how you would detect this in production before an OOM kill.

### Lab 7: optimize with evidence (advanced)

Take a slow endpoint (or the `slow_dedupe` function from chapter 27 behind an HTTP handler). Measure a baseline under load, profile it, form a hypothesis, change one thing, and re-measure with the same test. Write a short report: baseline, change, new result, cost and risk.

### Lab 8: peak-event readiness (senior)

Your shop expects 5× normal traffic for a one-day sale in six weeks. Write the readiness plan: forecast and capacity model, load tests (which, when, at what rate), non-compute limits to check, pre-scaling and quota requests, degradation switches, change freeze rules, on-call staffing, and the go/no-go criteria.

## 14. Interview questions

<details><summary><b>1. (Basic) Why are percentiles better than averages for latency?</b></summary>

Averages hide the slow tail: a few very slow requests barely move the mean while hurting real users. Percentiles (p95, p99) and the share of requests under a threshold show what most users and the worst-affected users experience.

</details>

<details><summary><b>2. (Basic) What is Little's Law?</b></summary>

In a stable system, average work in progress equals arrival rate times average time in the system (L = λW). At 200 requests per second and 0.25 seconds each, about 50 are in flight. It is useful for sizing pools and concurrency limits, but describes averages, not tails.

</details>

<details><summary><b>3. (Basic) What is the difference between a load test, a stress test, and a soak test?</b></summary>

A load test checks behavior at expected load (and where the SLO breaks); a stress test goes beyond capacity to see what fails and whether it fails gracefully; a soak test runs at normal load for hours to reveal leaks and slow degradation.

</details>

<details><summary><b>4. (Intermediate) Why does latency rise so sharply near full utilization?</b></summary>

Queueing: as utilization approaches 100%, the chance that a request must wait, and the length of the wait, grows non-linearly (roughly service time divided by one minus utilization). Going from 80% to 95% busy multiplies average latency about four times, and tails grow even faster.

</details>

<details><summary><b>5. (Intermediate) What is the difference between open and closed load models?</b></summary>

Closed models use a fixed number of users who wait for each response, so load falls when the system slows, hiding overload. Open models send requests at a fixed arrival rate regardless of responses, like real internet traffic. Closed models also suffer from coordinated omission, understating latency.

</details>

<details><summary><b>6. (Intermediate) CPU is 30%, but requests queue. What could be happening?</b></summary>

One saturated core (single-threaded component), CPU throttling from container limits, lock contention, exhausted thread or connection pools, I/O waits, a slow or rate-limiting dependency, or uneven load balancing. Check per-core usage, throttling metrics, pool metrics, traces, and off-CPU profiles.

</details>

<details><summary><b>7. (Intermediate) What is the USE method?</b></summary>

For every resource (CPU, memory, disk, network, and software resources like pools and locks), check utilization, saturation (work waiting), and errors. It systematically finds the resource that limits performance.

</details>

<details><summary><b>8. (Advanced) How do you plan capacity for a service?</b></summary>

Measure the current peak and per-unit resource cost at the SLO (from load tests), forecast growth and events, apply a target utilization for headroom, add failure headroom so the system survives losing a zone, account for scaling delay, and check non-compute limits: databases, caches, quotas, and third parties. Review regularly against actuals.

</details>

<details><summary><b>9. (Advanced) Adding replicas made the service slower. Why?</b></summary>

The bottleneck is shared: a database, a lock, or a downstream service. More replicas add more contention and connections to it. Find and scale or fix the bottleneck, limit concurrency per replica, and add caching or batching.

</details>

<details><summary><b>10. (Advanced) How do CPU limits affect latency in Kubernetes?</b></summary>

CPU limits are enforced in short periods (CFS quota): a container that uses its quota early is paused until the next period, causing latency spikes even when average CPU is low. Monitor throttling; set accurate requests; set limits carefully or remove them for latency-sensitive services where policy allows.

</details>

<details><summary><b>11. (Senior) How would you prepare for a 5× traffic event?</b></summary>

Forecast with the business, model capacity including failure headroom and non-compute limits, load test with an open model at the forecast plus margin, fix bottlenecks, request quotas and pre-scale, prepare degradation switches and runbooks, freeze risky changes, staff on-call, define go/no-go criteria, and review results afterward.

</details>

<details><summary><b>12. (Senior) How do you make performance part of everyday engineering?</b></summary>

Performance budgets per service, short load tests and benchmarks in CI with thresholds, continuous profiling, capacity models owned by teams and reviewed quarterly, dashboards of cost per request, and performance findings treated like reliability findings in planning.

</details>

## 15. Cheat sheet

| Formula | Meaning |
|---|---|
| Time ≈ service time ÷ (1 − utilization) | Queueing delay grows sharply near 100% |
| L = λ × W | Work in progress = arrival rate × time |
| 1 − (1 − p)ⁿ | Chance that a fan-out of n calls hits at least one slow call |
| Instances = peak ÷ (capacity per instance × target utilization) | Before failure headroom |
| Per zone = instances ÷ (zones − 1) | Survive one zone loss |

| Remember | Detail |
|---|---|
| State the workload | Rate, mix, data, cache state, environment |
| Percentiles | Plus the share under a threshold |
| Headroom | 60–75% at peak for busy resources |
| Open model | For internet-facing load tests |
| Capacity | Is the last load that met the SLO |
| Bottleneck | Scale the bottleneck, not everything else |
| Containers | Watch CPU throttling and runtime awareness of limits |

## References

- [Google SRE book: handling overload](https://sre.google/sre-book/handling-overload/)
- [SRE workbook: managing load](https://sre.google/workbook/managing-load/)
- [The Tail at Scale (Dean and Barroso)](https://research.google/pubs/the-tail-at-scale/)
- [Brendan Gregg: the USE method](https://www.brendangregg.com/usemethod.html)
- [k6 documentation](https://grafana.com/docs/k6/latest/)
- [k6: open and closed models](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/)
- [wrk2 and coordinated omission](https://github.com/giltene/wrk2)
- [AWS Well-Architected: performance efficiency](https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/welcome.html)
- [Kubernetes: resource management for pods and containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Core Web Vitals](https://web.dev/articles/vitals)

---

[Index](../../README.md) · [← 30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [32 Databases and caching →](../32-databases-data-reliability/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

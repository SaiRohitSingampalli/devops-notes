# Performance engineering, load testing, and capacity planning

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Metrics, resource management, and basic statistics.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Measure the workload, not only the machine

Performance includes throughput, latency distribution, error behavior, and resource efficiency under a specified workload. Report arrival rate, concurrency, request mix, data size, cache state, test duration, and environment. An impressive requests-per-second number without those conditions is hard to use.

Average latency hides tail behavior. A system can have a low median while a critical user cohort experiences severe delay. Separate queueing time, service time, dependency time, and client-side time.

## Queueing intuition

For a stable system, Little's Law relates average work in the system to arrival rate and average time: `L = λW`. If 200 requests arrive per second and average time in the system is 0.25 seconds, average concurrent work is about 50. This relationship uses consistent boundaries and averages; it is not a formula for p99 or overloaded unstable queues.

As utilization approaches a bottleneck's capacity, queueing and tail latency can rise sharply. More application replicas can make a shared database bottleneck worse. Bound concurrency and shed excess load before queues consume all memory.

## Load-test design

| Test | Question |
|---|---|
| Baseline | What does normal traffic look like? |
| Step/ramp | Where does the system stop meeting objectives? |
| Spike | Can admission and scaling handle sudden demand? |
| Soak | Do leaks, fragmentation, or slow degradation appear? |
| Failure under load | Does remaining capacity sustain a lost component? |
| Recovery | Does the system return to normal after overload? |

Open-loop generators model arrivals independently of response time. Closed-loop generators often slow their requests when the system slows, potentially hiding overload. Understand coordinated omission and the load generator's own limits. Test only authorized systems with bounded traffic and cleanup.

## Capacity model

Estimate peak demand, growth, seasonal events, per-unit resource use, failure headroom, and scaling delay. Include databases, queues, network, storage IOPS, quotas, and third-party limits. Measure reserve capacity after losing the largest planned failure domain.

Autoscaling is a control loop. A useful metric should correlate with demand and respond predictably to replica count. Queue age or concurrency can be more useful than CPU for some workloads. Test scale-up speed, scale-down safety, cold starts, and oscillation.

## Optimization workflow

1. Establish a reproducible baseline and target.
2. Locate the limiting resource or serialized operation.
3. Form a specific hypothesis using traces, profiles, and resource data.
4. Change one material factor.
5. Re-test equivalent workloads and inspect correctness as well as speed.
6. Document cost and operational consequences.

Caching, indexing, batching, connection reuse, and algorithm changes often outperform larger machines, but each changes failure or consistency behavior.

## Practice and interview

Use the bounded load generator in the local project and compare one client with several clients. Explain why the teaching HTTP server is not a benchmark for production frameworks.

**Interview:** “CPU is 30%, but requests queue.” Consider lock contention, thread/connection pools, I/O, CPU limits, a single saturated core, downstream limits, and client connection behavior.

## Official references and further study

- [Google SRE: handling overload](https://sre.google/sre-book/handling-overload/)
- [Google SRE: distributed periodic scheduling](https://sre.google/sre-book/distributed-periodic-scheduling/)
- [Grafana k6 open and closed models](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/)
- [AWS retries and jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

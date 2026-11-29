# Observability architecture and OpenTelemetry

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Application requests, networking, and basic statistics.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Start from questions you need to answer

Observability is the ability to explain system behavior using emitted evidence. Monitoring checks known conditions; investigation also needs to answer questions that were not encoded in a dashboard. Begin with user journeys, service boundaries, and likely failure hypotheses.

Metrics summarize measurements over time. Logs record events. Traces connect work across boundaries. Profiles show where CPU time, allocation, or other resources are spent. No single signal replaces the others, and more data does not automatically produce better diagnosis.

## OpenTelemetry's role

OpenTelemetry provides APIs, SDKs, semantic conventions, protocols, instrumentation, and collectors. It is not itself a complete long-term storage and query backend. Automatic instrumentation accelerates basic coverage; application-specific spans and business events still need deliberate design.

Use stable service identity and deployment metadata. Propagate trace context through HTTP, RPC, and messaging where supported. Treat baggage as potentially sensitive and untrusted; do not propagate secrets or arbitrary user attributes across every boundary.

Signal maturity is component-specific. The reviewed specification status lists tracing, metrics, and logging stability separately and profiling protocol development separately. Check the language SDK, collector component, and semantic convention you actually use instead of calling the entire ecosystem “stable.”

## Collector architecture

A collector pipeline receives, processes, and exports telemetry. Agents can collect near workloads; gateways can centralize policy and export. Choose a topology around network reachability, tenancy, resilience, and operational ownership.

```mermaid
flowchart TD
  A[Applications] --> B[Local collectors]
  B --> C[Gateway collectors]
  C --> D[Metrics backend]
  C --> E[Logs and traces backend]
  F[Collector health checks] --> C
```

Batching improves efficiency but adds delay and buffered data. Queues and retries tolerate temporary failures, while bounded limits prevent telemetry from consuming all resources. Persistent queues can survive some restarts, but disk failure, exhausted capacity, or prolonged outages can still lose data.

## Sampling and cost

Head sampling decides early and is relatively inexpensive. Tail sampling can use completed trace properties but requires buffering and coherent routing of trace spans. Sampling biases what you can infer; keep unsampled aggregate metrics for SLO calculations when possible.

Define budgets for cardinality, ingestion, retention, and query cost. Remove unnecessary sensitive fields before export. Control access to telemetry, since logs and traces can reveal customer data, topology, and credentials.

## Operate the observer

Monitor dropped telemetry, exporter failures, queue occupancy, collector memory, scrape failures, clock quality, and end-to-end delay. A quiet dashboard can mean a healthy service or a broken measurement path. Test backend unavailability and ensure telemetry failure does not block the application indefinitely.

Document signal ownership and conventions so a new service can emit useful data without inventing its own naming system.

## Practice and interview

Trace one request through an API and worker. Identify where context is lost, what metadata is necessary, and which attributes should be removed. Design a telemetry-outage alarm independent of the failing pipeline where feasible.

**Interview:** “We have dashboards, so why was diagnosis slow?” Discuss missing dimensions, broken correlation, sampling bias, stale data, unclear ownership, and dashboards optimized for infrastructure rather than user journeys.

## Official references and further study

- [OpenTelemetry concepts](https://opentelemetry.io/docs/concepts/)
- [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/)
- [Collector resilience](https://opentelemetry.io/docs/collector/resiliency/)
- [Specification status](https://opentelemetry.io/docs/specs/status/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

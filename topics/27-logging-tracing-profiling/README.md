# Logging, tracing, profiling, and eBPF

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Observability, processes, and request flows.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Logs should preserve useful events

Prefer structured records with timestamp, severity, service, environment, event type, trace/request correlation, and a concise message. Use UTC or explicit offsets and synchronize clocks. Preserve error classes and important context without dumping secrets, authorization headers, or entire customer payloads.

Define levels by operational use. Repeated expected conditions should not drown out actionable events. Rate limiting and aggregation can control storms, but preserve counts so suppression does not hide scale.

## Log pipeline design

Applications write events; agents collect; processors parse and redact; backends index and retain. Every stage has buffering, backpressure, failure, and cost behavior. A multiline exception parsed as unrelated events can destroy diagnostic value.

Choose indexing deliberately. Indexing every field increases cost; indexing too little makes investigation slow. Define retention tiers and deletion behavior according to data sensitivity and operational needs. Archive storage and searchable retention are different capabilities.

## Tracing

A trace contains spans representing operations and relationships. Instrument meaningful boundaries: inbound request, dependency call, database operation, queue publish, and consumer processing. Include errors and bounded attributes, while avoiding high-cost payload capture.

Propagate context across asynchronous boundaries where the system supports it. A message may create a new trace linked to an earlier one rather than fit one simple parent-child tree. Retries, fan-out, batch consumption, and long delays complicate interpretation.

Use sampling intentionally. Head sampling can miss rare failures; tail sampling can retain selected failures but requires resources and coherent span routing. Traces are sampled evidence, not automatically a complete request ledger.

## Profiling and eBPF

CPU profiles identify where execution time is spent; allocation/heap profiles help distinguish churn from retained memory; lock and off-CPU profiles expose waiting. A flame graph's width represents aggregated samples, not a chronological timeline.

eBPF can observe kernel and application-adjacent behavior with useful visibility, but it is not a universal zero-cost tool. Kernel support, privileges, symbol availability, runtime behavior, data exposure, and probe overhead matter. Validate agents and access paths like any other privileged component.

## Investigation example

A p99 latency regression appears after deployment while CPU averages remain low:

1. Confirm the affected route, region, cohort, and time window.
2. Compare traces for slow and ordinary requests.
3. Identify whether time is in execution, locks, queues, network, or a dependency.
4. Use the appropriate profile or system evidence to test that hypothesis.
5. Change one factor and compare equivalent traffic before and after.

Do not assume the longest visible span is the root cause; missing instrumentation can shift apparent blame.

## Practice and interview

Add a structured event to the sample application without logging user input. Explain how you would correlate it with a trace and a deployment. Design a redaction test using synthetic sensitive values.

**Interview:** “Logs show no errors, but users report failures.” Inspect client-side failure, dropped logs, sampling, severity filtering, timeout before application execution, and incorrect success logging. Absence of evidence is meaningful only after validating the observation path.

## Official references and further study

- [OpenTelemetry logs](https://opentelemetry.io/docs/concepts/signals/logs/)
- [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/)
- [OpenTelemetry sampling](https://opentelemetry.io/docs/concepts/sampling/)
- [Linux BPF documentation](https://docs.kernel.org/bpf/)
- [Fluent Bit documentation](https://docs.fluentbit.io/manual/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

# Serverless and event-driven operations

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Messaging, identity, deadlines, and cloud foundations.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Servers remain; the operating contract changes

Serverless services reduce direct server management and expose execution, concurrency, duration, networking, and billing contracts. They can fit bursty or event-driven work well, but suitability depends on workload shape, dependency capacity, latency, and data requirements.

Learn synchronous invocation, asynchronous invocation, event-source polling, acknowledgment, retry policy, dead-letter handling, and maximum execution time for the selected product. Different event sources can have different semantics within the same cloud.

## Correctness under retries

Assume a business operation may be attempted again unless the complete end-to-end contract proves otherwise. Use an idempotency key tied to the operation, persist its result safely, and return a consistent outcome for repeats. A random ID generated on each retry defeats deduplication.

If a handler updates a database and then fails before acknowledgment, a retry may repeat the update. Coordinate state changes transactionally or use an outbox/inbox pattern. External side effects need their own idempotency or reconciliation strategy.

## Concurrency and downstream protection

A rapidly scaling function fleet can exhaust database connections or overwhelm an API. Bound concurrency and use appropriate pooling, queues, or admission control. Evaluate whether a queue absorbs a temporary burst or merely postpones an impossible amount of work.

Cold starts, runtime initialization, package size, network setup, and model loading can affect latency. Warm capacity or minimum instances trade cost for startup behavior. Measure the selected configuration under realistic arrival patterns.

## Operations

| Signal | Why it matters |
|---|---|
| Invocation errors and timeouts | Execution failures visible to callers or event sources |
| Throttling/concurrency | Admission limits and downstream protection |
| Queue age and retries | Delayed useful work and growing recovery burden |
| Dead-letter volume | Permanently failing or incompatible events |
| Duration and memory | Cost and resource-fit evidence |
| Business completion | Whether the intended result actually happened |

Version event schemas and maintain compatibility across producers and consumers. Record deployment and configuration identity. Make replay a controlled operation with a known scope and a plan for previously completed effects.

## Workflow orchestration

A durable workflow engine can manage long-running steps, retries, timers, and state. It does not eliminate the need for idempotent activities or data reconciliation. Define cancellation, compensation, timeout, and manual intervention for partial completion.

Avoid chaining many synchronous functions without budgeting total latency and failure probability. Sometimes a simpler service with a worker queue is easier to operate.

## Practice and interview

Design an image-processing flow: upload event, validation, transformation, metadata update, and completion notification. Handle duplicates, oversized files, unsupported formats, poison messages, and replay without processing customer data in the exercise.

**Interview:** “The function succeeded, but the job is missing.” Distinguish platform execution success from durable business completion; inspect asynchronous handoff, acknowledgments, transaction commit, and telemetry correlation.

## Official references and further study

- [AWS Lambda best practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)
- [Azure Functions reliable event processing](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reliable-event-processing)
- [Cloud Run concurrency](https://cloud.google.com/run/docs/about-concurrency)
- [Temporal durable execution](https://docs.temporal.io/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

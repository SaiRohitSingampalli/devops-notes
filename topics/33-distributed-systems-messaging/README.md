# Distributed systems, queues, streams, and consistency

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Transactions, networking, and failure handling.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Partial failure is normal

In a distributed system, a remote operation can succeed while its response is lost. A timeout means the caller lacks a timely answer; it does not prove the operation never happened. This is why deadlines, idempotency, durable state, and reconciliation are central design tools.

Learn replication, consensus, leader election, quorums, leases, logical clocks, partitioning, and consistency models. CAP concerns the consistency/availability tradeoff under network partitions; it is not a rule to casually “choose any two” properties in all operating conditions.

## Messaging models

Queues distribute work; publish/subscribe fans events to interested consumers; durable logs preserve ordered records within a defined partitioning model. Products overlap, so inspect retention, acknowledgment, ordering, replay, and failure semantics.

| Concern | Design question |
|---|---|
| Delivery | Can messages be lost or delivered more than once under the configured failure model? |
| Ordering | Global, per partition, per key, or none? |
| Acknowledgment | Before or after durable business effects? |
| Replay | Is old data compatible with current consumers? |
| Poison messages | How are failures isolated, inspected, and retried? |
| Backpressure | What happens when consumers cannot keep up? |

## Exactly-once claims need a boundary

A broker or stream processor may provide exactly-once semantics within a defined transaction boundary. An external database write or payment call needs compatible coordination or deduplication. Do not extend a product guarantee beyond its documented scope.

Use stable business-operation IDs. For a database update plus event publication, a transactional outbox can store the event with the business change, then publish asynchronously. Consumers still need duplicate handling because publication or acknowledgment can repeat.

## Operational reliability

Monitor queue age, backlog growth, processing latency, retry rate, dead-letter volume, partition skew, broker health, and consumer rebalancing. Queue depth alone is ambiguous: ten large jobs can represent more work than ten thousand small ones.

Set retention long enough for realistic recovery, and verify that consumers can catch up after an outage. Scaling consumers beyond the useful parallelism of partitions or a shared database can add cost without throughput.

For Kafka, learn partition keys, replication, acknowledgment configuration, consumer groups, offsets, transactions, and the current controller architecture. Do not build a new operational plan around a legacy version's coordination system without checking supported migration guidance.

## Failure patterns

Retries at multiple layers multiply load. A retry storm can turn a slow dependency into a broader outage. Apply deadlines, retry budgets, exponential backoff with jitter, and circuit-breaking or load-shedding where appropriate. A circuit breaker needs sensible recovery probes and cannot repair the dependency.

## Practice and interview

Sketch a worker that writes an order result and crashes before acknowledging the message. Show how the next delivery avoids repeating the business effect. Then handle a permanently invalid message without blocking all later work.

**Interview:** “Can we solve duplicate processing with a distributed lock?” Discuss lock expiry, process pauses, fencing tokens, transaction boundaries, and durable deduplication. A lock alone does not establish exactly-once business effects.

## Official references and further study

- [Apache Kafka documentation](https://kafka.apache.org/documentation/)
- [Kafka delivery design](https://kafka.apache.org/20/design/design/)
- [RabbitMQ reliability](https://www.rabbitmq.com/docs/reliability)
- [AWS transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

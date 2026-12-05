# 33 · Distributed systems, queues, streams, and consistency

[Index](../../README.md) · [← 32 Databases and caching](../32-databases-data-reliability/README.md) · [34 Platform engineering →](../34-platform-engineering/README.md)

> **In short:** As soon as a system runs on more than one machine, partial failures, delays, and duplicates become normal. This chapter teaches the core ideas of distributed systems for operators: partial failure and timeouts, time and ordering, replication and consistency models, consensus and coordination, partitioning, messaging models and delivery guarantees, idempotent consumers, the transactional outbox and sagas, Kafka and RabbitMQ essentials, and operating message-driven systems reliably.

**Before you start:** Networking (chapter 03), databases (chapter 32), and resilience patterns (chapter 30). The labs use Python and optionally Docker.  
**Related topics:** [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [32 Databases and caching](../32-databases-data-reliability/README.md) · [37 Serverless](../37-serverless-event-driven/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md) · [49 DataOps](../49-dataops-pipelines/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Queues and events in the systems you deploy |
| SRE | Core | Failure modes of distributed systems |
| Platform engineer | Useful | Messaging platforms for teams |

## Contents

- [1. Partial failure is normal](#1-partial-failure-is-normal)
- [2. Time and ordering](#2-time-and-ordering)
- [3. Replication and consistency models](#3-replication-and-consistency-models)
- [4. Consensus and coordination](#4-consensus-and-coordination)
- [5. Partitioning (sharding)](#5-partitioning-sharding)
- [6. Messaging models](#6-messaging-models)
- [7. Delivery guarantees](#7-delivery-guarantees)
- [8. Idempotent consumers](#8-idempotent-consumers)
- [9. Keeping data and events consistent](#9-keeping-data-and-events-consistent)
- [10. Apache Kafka essentials](#10-apache-kafka-essentials)
- [11. RabbitMQ essentials](#11-rabbitmq-essentials)
- [12. Operating message-driven systems](#12-operating-message-driven-systems)
- [13. Event-driven architecture at scale (for senior engineers)](#13-event-driven-architecture-at-scale-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain why distributed systems are hard: partial failure and time. Sections 3–5 cover replication and consistency, consensus, and partitioning. Sections 6–9 cover messaging: models, guarantees, idempotent consumers, and multi-step workflows. Sections 10–12 cover Kafka, RabbitMQ, and operating messaging. Section 13 is for senior engineers. Sections 14–17 are for practice.

## 1. Partial failure is normal

In one process, a function call either returns or the whole program crashes. Across a network, a call can:
- succeed, but the response is lost;
- fail before doing anything;
- be delayed for an unknown time;
- be delivered twice by a retry.

**A timeout tells you only that you did not get an answer in time.** It does not tell you whether the operation happened. If a payment call times out, the card may or may not have been charged. Every design decision below follows from this.

### The fallacies of distributed computing

| Common assumption | Reality |
|---|---|
| The network is reliable | Packets are lost, connections reset, partitions happen |
| Latency is zero | Every hop adds delay; tails are long |
| Bandwidth is infinite | Large payloads and fan-out saturate links |
| The network is secure | Traffic must be authenticated and encrypted |
| Topology does not change | Nodes and addresses come and go constantly |
| There is one administrator | Many teams and providers change things independently |
| Transport cost is zero | Data transfer costs money and CPU |
| The network is homogeneous | Different hardware, protocols, and versions coexist |

**Design consequences:** deadlines on every call, retries only with idempotency (chapter 30), durable state for anything important, and **reconciliation**: periodically comparing systems (orders versus payments) to find and fix inconsistencies that slipped through.

## 2. Time and ordering

- **Clocks drift.** Even with NTP or chrony, machines disagree by milliseconds (or much more when synchronization breaks). Never decide the order of events on different machines by comparing their wall-clock timestamps alone.
- **Use monotonic clocks** to measure durations within one process; wall clocks can jump backward and forward.
- **Logical clocks** order events without synchronized time: a **Lamport clock** is a counter each process increments and includes in messages, giving an order consistent with cause and effect; **vector clocks** can also detect concurrent events. Hybrid logical clocks combine physical time and counters (used by several distributed databases).
- **Leases and locks** that expire based on time are only as safe as the clocks and pause behavior behind them (section 4).

## 3. Replication and consistency models

### Replication styles

| Style | How | Example systems | Trade-off |
|---|---|---|---|
| Single leader | All writes go to one leader, replicated to followers | PostgreSQL, MySQL, most databases | Simple; the leader is a bottleneck and a failover point |
| Multi-leader | Several nodes accept writes and sync with each other | Multi-region active-active setups | Conflicts must be resolved |
| Leaderless (quorum) | Clients write to and read from several replicas | Cassandra, DynamoDB-style stores | Tunable consistency; conflict handling |

**Quorums:** with N replicas, writing to W and reading from R, a read is guaranteed to overlap the latest write when **W + R > N** (for example N = 3, W = 2, R = 2). Lower W or R trades consistency for latency and availability.

### Consistency models users can feel

| Model | Guarantee | User-visible example |
|---|---|---|
| **Linearizable** (strong) | Every read sees the latest completed write, as if there were one copy | A bank balance is never stale |
| Sequential | All observers see operations in the same order | Everyone sees chat messages in the same order |
| Causal | Effects are seen after their causes | A reply never appears before the message it answers |
| **Read-your-writes** | A client always sees its own updates | After saving a profile, you see the new name |
| Monotonic reads | You never see older data after newer data | The comment count never goes backward on refresh |
| **Eventual** | Replicas converge if writes stop | A "like" counter catches up within seconds |

### CAP and PACELC

**CAP**: during a **network partition**, a system must choose between **consistency** (refuse some requests) and **availability** (answer with possibly stale data). It is not "pick any two" in normal operation; it describes behavior when the network splits. **PACELC** adds: else (no partition), choose between **latency** and **consistency**. Many systems let you tune this per operation.

## 4. Consensus and coordination

**Consensus** lets a group of machines agree on a value or an order of operations, even when some fail. **Raft** (used by etcd, Consul, and many databases) works like this:
- Nodes elect a **leader** for a numbered **term**.
- The leader appends commands to a log and replicates them; a command is **committed** once a **majority** stores it.
- If the leader fails, a new election starts; only nodes with up-to-date logs can win.

| Cluster size | Tolerates failures of | Why odd numbers |
|---|---|---|
| 3 | 1 | A 4th node does not tolerate more failures (majority of 4 is 3) |
| 5 | 2 | Common for critical control planes |
| 7 | 3 | Rarely needed; more nodes slow down writes |

**If a majority is lost, the cluster stops accepting writes** to stay consistent. That is correct behavior, but it means the Kubernetes control plane (etcd) stops when two of three members are down (chapter 09).

**Coordination services** (etcd, ZooKeeper, Consul) provide configuration storage, leader election, service discovery, and locks for other systems. In Kubernetes, applications elect leaders with `Lease` objects.

### Distributed locks are not enough

**"Can we prevent duplicate processing with a distributed lock?"** Not by itself. A process can pause (garbage collection, a slow disk, a VM migration) long enough for its lock to **expire**; another process takes the lock; then the first wakes up and still believes it holds the lock. Both act. Remedies:
- **Fencing tokens**: each lock grant comes with an increasing number; the storage system rejects writes with an older token.
- **Durable deduplication** at the point of effect (section 8).
- Transactions in the system of record.

## 5. Partitioning (sharding)

Large data sets and high traffic are split across machines by a **partition key**.

| Method | How | Watch out for |
|---|---|---|
| Hash partitioning | Hash the key to choose a partition | Range queries touch every partition |
| Range partitioning | Keys in sorted ranges per partition | Hotspots when new keys are always at the end (timestamps) |
| Consistent hashing | Keys and nodes on a ring; adding a node moves only some keys | Uneven load without virtual nodes |

**Hot partitions** (one celebrity user, one big tenant) limit throughput no matter how many partitions exist (chapter 19, DynamoDB). Choose keys with many distinct, evenly used values, and plan for rebalancing.

## 6. Messaging models

| Model | What happens to a message | Typical use | Examples |
|---|---|---|---|
| **Queue** | One consumer processes each message, then it is removed | Distributing work (send emails, resize images) | Amazon SQS, RabbitMQ queues, Azure Service Bus queues |
| **Publish/subscribe** | Every subscriber gets a copy | Fan-out notifications (order created → billing, shipping, analytics) | SNS, Google Pub/Sub, RabbitMQ exchanges, Service Bus topics |
| **Log / stream** | Messages are stored in order for a retention period; consumers track their own position and can **replay** | Event streaming, change data capture, analytics pipelines | Apache Kafka, Amazon Kinesis, Azure Event Hubs, Apache Pulsar, Redis Streams, NATS JetStream |

Products overlap (Kafka can act like a queue; RabbitMQ has streams), so check each product's retention, acknowledgment, ordering, replay, and failure behavior rather than relying on the label.

### Questions to answer for every message flow

| Concern | Question |
|---|---|
| Delivery | Can messages be lost or delivered more than once under the configured failure model? |
| Ordering | Global, per partition, per key, or none? |
| Acknowledgment | Is the message acknowledged before or after the business effect is durable? |
| Replay | Can old messages be reprocessed, and do current consumers understand them? |
| Poison messages | How are messages that always fail isolated, inspected, and retried? |
| Backpressure | What happens when consumers cannot keep up? |
| Schema | How do message formats evolve without breaking consumers? |

## 7. Delivery guarantees

| Guarantee | Meaning | How |
|---|---|---|
| At most once | Never duplicated, may be lost | Acknowledge before processing |
| **At least once** | Never lost (within the system's limits), may be duplicated | Acknowledge after processing; redeliver on failure |
| Exactly once | Processed effectively once | Only within a defined boundary (for example Kafka transactions between Kafka topics), or by **idempotent processing** |

**Most systems deliver at least once.** Consumers must therefore handle duplicates. "Exactly-once" product features apply within their documented boundary: a Kafka transaction does not make your email provider's API or your database write happen exactly once. Extending a product guarantee beyond its scope is a classic source of double charges and duplicate emails.

## 8. Idempotent consumers

**The pattern:** record that a message (or business operation) was processed **in the same transaction** as the business effect. On redelivery, the record already exists, so the effect is skipped.

```python
"""At-least-once delivery made safe: an idempotent consumer and a transactional outbox, with SQLite."""
import json, sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders   (order_id TEXT PRIMARY KEY, amount_cents INTEGER NOT NULL);
CREATE TABLE processed_messages (message_id TEXT PRIMARY KEY);              -- the inbox / dedupe table
CREATE TABLE outbox   (id INTEGER PRIMARY KEY, topic TEXT, payload TEXT, published INTEGER DEFAULT 0);
""")

def handle(message, crash_before_ack=False):
    """Apply the business effect, record the message ID, and queue an event: all in ONE transaction."""
    try:
        with db:                                                    # commit all or nothing
            db.execute("INSERT INTO processed_messages VALUES (?)", (message["id"],))
            db.execute("INSERT INTO orders VALUES (?, ?)", (message["order_id"], message["amount_cents"]))
            db.execute("INSERT INTO outbox (topic, payload) VALUES (?, ?)",
                       ("order.created", json.dumps({"order_id": message["order_id"]})))
    except sqlite3.IntegrityError:
        print(f"  duplicate delivery of {message['id']}: already processed, acknowledging without side effects")
        return "ack"
    if crash_before_ack:
        print(f"  processed {message['id']} but crashed before acknowledging: the broker will redeliver it")
        return "no-ack"
    print(f"  processed {message['id']} and acknowledged")
    return "ack"

def relay_outbox():
    """A separate publisher sends queued events; if it crashes after sending, it may send again (consumers dedupe)."""
    rows = db.execute("SELECT id, topic, payload FROM outbox WHERE published = 0 ORDER BY id").fetchall()
    for row_id, topic, payload in rows:
        print(f"  publish {topic} {payload}")
        with db:
            db.execute("UPDATE outbox SET published = 1 WHERE id = ?", (row_id,))

message = {"id": "msg-001", "order_id": "A1B2", "amount_cents": 4999}
print("first delivery:")
handle(message, crash_before_ack=True)
print("redelivery after the crash:")
handle(message)
print("outbox relay:")
relay_outbox()
print("orders:", db.execute("SELECT * FROM orders").fetchall())
```

**Other idempotency techniques:**
- **Natural keys and upserts**: "set order A1B2's status to paid" is safe to repeat; "add 10 to the balance" is not.
- **Idempotency keys** for external APIs: send the same key with every retry of a payment request; the provider performs it once.
- **Stable business-operation IDs** created at the edge (when the user clicks "buy"), carried through every message.

### Poison messages and dead-letter queues

A message that always fails (bad data, a bug) must not block everything behind it or retry forever:
- Retry with backoff a limited number of times.
- Then move it to a **dead-letter queue** (or topic) with the error details.
- **Alert** on dead-letter volume and age; give someone the job of inspecting and replaying (after fixing the cause).
- For ordered streams, decide whether a poison message may be skipped (parked) or must stop its partition.

## 9. Keeping data and events consistent

### The dual-write problem

Writing to the database and then publishing an event (or the reverse) can half-fail: the order is saved but the event is never sent, or the event is sent but the transaction rolls back.

**Transactional outbox:** store the event in an `outbox` table **in the same transaction** as the business change (as in the example above). A separate relay publishes outbox rows, by polling or through **change data capture** (for example Debezium reading the database log). Publication can repeat after a crash, so consumers still deduplicate (the **inbox** pattern).

### Sagas for multi-step business processes

A process across services (reserve stock → charge payment → create shipment) cannot use one database transaction. A **saga** runs each step as a local transaction and, if a later step fails, runs **compensating actions** (release the stock, refund the payment).

| Style | How | Trade-off |
|---|---|---|
| Orchestration | A coordinator (for example a workflow engine such as Temporal or AWS Step Functions) tells each service what to do | Easy to see and change the flow; the coordinator is a central component |
| Choreography | Each service reacts to events from others | Loose coupling; the overall flow is hard to see and debug |

Avoid two-phase commit across services: it couples availability and is rarely supported by modern infrastructure.

## 10. Apache Kafka essentials

| Concept | Meaning |
|---|---|
| Topic, partition | A topic is split into partitions; order is guaranteed **within** a partition only |
| Key | Messages with the same key go to the same partition (per-key ordering) |
| Replication factor, ISR | Each partition is copied to several brokers; the in-sync replicas (ISR) are those caught up |
| `acks=all` + `min.insync.replicas` | A write is confirmed only after enough in-sync replicas have it (for example replication factor 3, `min.insync.replicas=2`) |
| Idempotent producer | Producer retries do not create duplicates in the log (on by default in modern clients) |
| Consumer group | Partitions are divided among the group's consumers; at most one consumer per partition per group |
| Offsets | Each group's position per partition; committed after processing for at-least-once |
| Retention and compaction | Delete messages after a time or size, or keep the latest value per key (compacted topics) |
| KRaft | Kafka's built-in consensus for metadata; ZooKeeper was removed in Kafka 4.0 |

**Durable producer settings** (Java client property names):

```text
acks=all
enable.idempotence=true
retries=2147483647
delivery.timeout.ms=120000
```

**Operating Kafka:**
- **Partitions limit parallelism**: a group cannot have more active consumers than partitions; more consumers than partitions sit idle.
- **Consumer lag** (how far behind the group is) and its growth are the key health signals; express lag as **time** where possible.
- **Rebalances** pause consumption; frequent rebalances (slow processing exceeding poll intervals, unstable pods) hurt throughput. Use cooperative rebalancing and static membership where available.
- **Under-replicated partitions** and offline partitions mean data is at risk: alert on them.
- **Schemas**: a schema registry with compatibility rules prevents producers from breaking consumers.

```bash
kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic orders
kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group order-workers
kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group order-workers --reset-offsets \
  --topic orders --to-datetime 2026-11-29T10:00:00.000 --dry-run      # plan a replay; --execute to apply (group stopped)
```

## 11. RabbitMQ essentials

| Concept | Meaning |
|---|---|
| Exchange, binding, queue | Producers publish to exchanges; bindings route messages to queues (direct, topic, fanout, headers exchanges) |
| **Quorum queues** | Replicated queues based on Raft; the recommended choice for durability (classic mirrored queues were removed in RabbitMQ 4.0) |
| Publisher confirms | The broker confirms a message is stored; producers retry otherwise |
| Consumer acknowledgments | Messages are removed only after the consumer acknowledges |
| Prefetch (QoS) | Limits unacknowledged messages per consumer, providing backpressure |
| Dead-letter exchanges | Rejected or expired messages are routed for inspection |
| Streams | An append-only log with replay, similar to Kafka partitions |

## 12. Operating message-driven systems

| Signal | Why it matters |
|---|---|
| **Age of the oldest message** | The user-visible delay; better than depth, because ten huge jobs may be more work than ten thousand tiny ones |
| Backlog growth rate | Consumers cannot keep up |
| Processing latency and throughput | Consumer health |
| Retry rate and dead-letter volume | Failing messages; poison messages |
| Partition skew | One hot key or partition limiting throughput |
| Consumer rebalances and restarts | Instability in the consumer group |
| Broker disk, replication, under-replicated partitions | Data safety and capacity |

**Practices:**
- Alert on message **age** against the business expectation (for example "orders must be processed within 5 minutes").
- **Retention** must be longer than your longest realistic outage plus recovery, or messages are lost before consumers catch up.
- After an outage, check that consumers can **catch up** (throughput above the arrival rate) without overloading downstream systems.
- Scale consumers with demand (KEDA, chapter 53), within partition counts and downstream limits.
- Carry **trace context** in message headers (chapter 25) so one request can be followed through queues.

## 13. Event-driven architecture at scale (for senior engineers)

| Topic | Guidance |
|---|---|
| Sync or async | Use synchronous calls when the caller needs the answer now; events for decoupling, buffering, and fan-out. Do not make everything asynchronous: it moves complexity into consistency and debugging |
| Contracts | Events are public APIs: schemas in a registry, compatibility checks in CI, versioning rules, an owner per topic (chapter 49) |
| Consistency budgets | State per flow how stale data may be and how inconsistencies are detected (reconciliation jobs) and repaired |
| Platform offering | Managed Kafka or cloud messaging as a self-service product with quotas, standard monitoring, retention defaults, and access control per topic |
| Observability | Lag-as-time dashboards, end-to-end latency from producer to effect, trace propagation through messages |
| Failure practice | Game days for broker failures, consumer bugs (replay), and poison messages |
| Data governance | Personal data in events, retention, deletion obligations, and access control |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Customers charged twice | Retries or redelivery without idempotency | Idempotency keys for external calls; dedupe table in the same transaction |
| Orders saved but no confirmation event | Dual write without an outbox | Transactional outbox and a relay |
| Consumer lag grows steadily | Consumers slower than producers, a hot partition, or a slow dependency | Profile consumers, add partitions and consumers, fix the key, protect the dependency |
| Adding consumers does not help | More consumers than partitions, or a shared bottleneck downstream | Increase partitions; scale the bottleneck |
| Frequent consumer group rebalances | Processing exceeds poll intervals, pods restarting, unstable networking | Smaller batches, longer intervals, cooperative rebalancing, stable membership |
| A partition stops progressing | A poison message blocking an ordered partition | Parking or dead-letter strategy; fix the consumer |
| Messages lost after an outage | Retention shorter than the outage and catch-up time | Longer retention, faster catch-up, alerts on lag versus retention |
| Out-of-order processing | Ordering only per partition or key; retries reorder | Use the entity as the key; version numbers and "last write wins" checks |
| Writes rejected with not-enough-replicas errors | `min.insync.replicas` not met because brokers are down or lagging | Restore brokers; check replication; do not lower safety settings in panic |
| Two workers both think they hold a lock | Lock expired during a pause | Fencing tokens; idempotent effects |

## 15. Practice labs

### Lab 1: timeouts and uncertainty (basic)

Write down, for a "charge card" call that times out after 3 seconds, every possible state of the world (not sent, sent and failed, sent and succeeded with lost response, still in progress). For each, what does a retry do with and without an idempotency key? Then describe how a nightly reconciliation job would detect each leftover inconsistency.

### Lab 2: idempotent consumer and outbox (basic)

Run the example from section 8. Then change it: remove the `processed_messages` insert and run it again to see the duplicate effect (it fails on the order's primary key; now change the order insert to use a generated ID instead of the order number and watch a real duplicate appear). Restore the dedupe and explain why it must be in the same transaction as the effect.

### Lab 3: quorum arithmetic (intermediate)

For N = 3 and N = 5, list every (W, R) combination and mark which guarantee overlapping reads and writes (W + R > N), how many node failures writes and reads each tolerate, and what latency you expect when one replica is slow. Which setting would you choose for a shopping cart, and which for an account balance?

### Lab 4: Kafka consumer groups (intermediate)

Start Kafka locally (`docker run -d --name kafka -p 9092:9092 apache/kafka:4.3.1`, or the current version). Create a topic with 3 partitions (`docker exec kafka /opt/kafka/bin/kafka-topics.sh --create --topic orders --partitions 3 --bootstrap-server localhost:9092`). Produce keyed messages, start two console consumers in the same group, and describe the group to see partition assignment and lag. Stop one consumer and watch the rebalance. Then start a fourth consumer in a three-partition group and explain why it is idle.

### Lab 5: dead letters (intermediate)

With RabbitMQ in Docker (or SQS with a redrive policy in a sandbox), configure a queue with a dead-letter exchange (or queue) and a maximum number of deliveries. Write a consumer that rejects messages containing `"poison"`. Send ten messages including two poison ones and confirm the others are processed while the poison ones end up in the dead-letter queue. Write the runbook for replaying them after a fix.

### Lab 6: replay safely (advanced)

In the Kafka lab, process a topic with a consumer that writes to a SQLite table using the dedupe pattern. Reset the group's offsets to an earlier time (`--reset-offsets --to-datetime ... --execute` with the consumer stopped) and replay. Prove that the replay did not duplicate effects, and list what would break if the message schema had changed since then.

### Lab 7: design a saga (advanced)

Design the order saga (reserve stock, authorize payment, create shipment, send confirmation): the steps, compensations, timeouts, which steps are retried and with what keys, where state is stored, how a stuck saga is detected, and how support staff can see and repair one. Compare orchestration and choreography for this case.

### Lab 8: an event platform design (senior)

Design the messaging platform for 50 teams: which products you offer and why, topic and schema governance, access control, quotas and retention defaults, standard dashboards and alerts (lag as time, dead letters), disaster recovery for the brokers, and the guidance you give teams on idempotency and ordering.

## 16. Interview questions

<details><summary><b>1. (Basic) What does a timeout tell you about a remote operation?</b></summary>

Only that no answer arrived in time. The operation may have failed, may have succeeded with the response lost, or may still be running. That is why retries need idempotency and why systems need reconciliation.

</details>

<details><summary><b>2. (Basic) Queue, publish/subscribe, or log?</b></summary>

A queue gives each message to one consumer for work distribution; publish/subscribe gives every subscriber a copy for fan-out; a log stores ordered messages for a retention period so consumers can track positions and replay. Products blend these, so check their actual semantics.

</details>

<details><summary><b>3. (Basic) What is an idempotent consumer?</b></summary>

One that produces the same result whether a message is processed once or several times, usually by recording processed message or business IDs in the same transaction as the effect, or by using upserts and natural keys. It makes at-least-once delivery safe.

</details>

<details><summary><b>4. (Intermediate) Explain CAP correctly.</b></summary>

During a network partition, a distributed system must choose between consistency (rejecting some requests to avoid stale or conflicting data) and availability (answering everything, possibly with stale data). It is about behavior during partitions, not choosing any two properties at all times; PACELC adds the latency versus consistency trade-off in normal operation.

</details>

<details><summary><b>5. (Intermediate) Why do Raft clusters use odd numbers of nodes?</b></summary>

Decisions need a majority. Three nodes tolerate one failure and four nodes also tolerate only one, so the extra node adds cost and write latency without more fault tolerance. Losing a majority stops writes to preserve consistency.

</details>

<details><summary><b>6. (Intermediate) Can we solve duplicate processing with a distributed lock?</b></summary>

Not alone. A lock holder can pause past the lock's expiry while another process acquires it, and both act. Use fencing tokens checked by the storage system, transactions at the system of record, and durable deduplication of business effects.

</details>

<details><summary><b>7. (Intermediate) What is the transactional outbox pattern?</b></summary>

Writing the event into an outbox table in the same database transaction as the business change, then publishing it asynchronously from the outbox (polling or change data capture). It avoids the dual-write problem; consumers still deduplicate because publication can repeat.

</details>

<details><summary><b>8. (Advanced) What does "exactly once" mean in Kafka, and where does it stop?</b></summary>

With idempotent producers and transactions, Kafka can atomically read from topics, process, and write to topics, with consumers reading only committed data. The guarantee covers Kafka topics and offsets within that transaction; side effects in external databases or APIs still need idempotency or coordinated transactions.

</details>

<details><summary><b>9. (Advanced) Consumer lag keeps growing. How do you investigate?</b></summary>

Check whether processing per message got slower (a slow dependency, a bug), whether one partition is hot (key skew), whether rebalances are pausing consumption, whether there are fewer consumers than partitions, and whether downstream systems throttle. Measure lag as time, compare arrival and processing rates, and scale or fix the bottleneck.

</details>

<details><summary><b>10. (Advanced) How do you handle poison messages in an ordered stream?</b></summary>

Retry a bounded number of times, then park the message in a dead-letter topic with error context so the partition can continue, if the business allows skipping; otherwise stop that partition and alert. Fix the cause, then replay parked messages, ensuring consumers are idempotent and handle ordering.

</details>

<details><summary><b>11. (Senior) When would you choose events over synchronous calls?</b></summary>

When the caller does not need the result immediately, when you need buffering for spikes, fan-out to many consumers, or decoupled release cycles. Keep synchronous calls when the user needs an answer now and strong consistency matters. Events move complexity into consistency, ordering, idempotency, and debugging, so use them deliberately.

</details>

<details><summary><b>12. (Senior) How do you keep event contracts from breaking consumers?</b></summary>

Treat events as public APIs: schemas in a registry with compatibility rules enforced in CI, additive changes by default, versioned topics or fields for breaking changes, owners for each topic, consumer-driven contract tests, and deprecation periods announced to consumers.

</details>

## 17. Cheat sheet

| Idea | Remember |
|---|---|
| Timeouts | Unknown outcome; retries need idempotency |
| Clocks | Do not order cross-machine events by wall-clock time alone |
| Quorum | W + R > N for overlapping reads and writes |
| Consensus | Majority needed; odd cluster sizes; no majority, no writes |
| Locks | Expire during pauses; use fencing tokens |
| Delivery | Assume at-least-once; dedupe in the same transaction as the effect |
| Exactly once | Only inside a documented boundary |
| Outbox | Event row in the same transaction; relay publishes; consumers dedupe |
| Sagas | Local transactions plus compensations |
| Kafka | Order per partition; consumers ≤ partitions; `acks=all` with `min.insync.replicas` |
| Health | Message age, backlog growth, dead letters, partition skew |

## References

- [Apache Kafka documentation](https://kafka.apache.org/documentation/)
- [Apache Kafka Docker quickstart](https://kafka.apache.org/43/getting-started/docker/)
- [RabbitMQ reliability guide](https://www.rabbitmq.com/docs/reliability)
- [RabbitMQ quorum queues](https://www.rabbitmq.com/docs/quorum-queues)
- [AWS prescriptive guidance: transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
- [AWS prescriptive guidance: saga pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga.html)
- [The Raft consensus algorithm](https://raft.github.io/)
- [Martin Kleppmann: How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)
- [Jepsen: consistency models](https://jepsen.io/consistency)
- [Debezium documentation](https://debezium.io/documentation/)
- [Amazon Builders' Library: making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)

---

[Index](../../README.md) · [← 32 Databases and caching](../32-databases-data-reliability/README.md) · [34 Platform engineering →](../34-platform-engineering/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

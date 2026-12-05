# 37 · Serverless and event-driven operations

[Index](../../README.md) · [← 36 FinOps](../36-finops-sustainability/README.md) · [38 Gateway API and service mesh →](../38-gateway-service-mesh/README.md)

> **In short:** Serverless platforms run your code or containers without you managing servers, and event-driven designs connect services through events instead of direct calls. This chapter covers serverless offerings, the execution model (invocation types, cold starts, concurrency, limits), event delivery semantics and retries, idempotency and partial batch failures, protecting downstream systems, event-driven patterns and schemas, workflows and durable execution, deployment, observability, security, cost, and serverless on Kubernetes.

**Before you start:** Distributed systems and messaging (chapter 33). Cloud basics (chapter 18).  
**Related topics:** [13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [14 Release engineering](../14-release-engineering/README.md) · [25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md) · [53 Autoscaling](../53-autoscaling/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Deploying and operating functions and event pipelines |
| SRE | Useful | Limits and failure modes of serverless |
| Platform engineer | Useful | Serverless offerings for teams |

## Contents

- [1. What serverless means](#1-what-serverless-means)
- [2. How functions execute](#2-how-functions-execute)
- [3. Events, delivery, and retries](#3-events-delivery-and-retries)
- [4. Correctness: idempotency and partial failures](#4-correctness-idempotency-and-partial-failures)
- [5. Protecting downstream systems](#5-protecting-downstream-systems)
- [6. Event-driven architecture patterns](#6-event-driven-architecture-patterns)
- [7. Workflows and durable execution](#7-workflows-and-durable-execution)
- [8. Deploying serverless applications](#8-deploying-serverless-applications)
- [9. Observability for serverless](#9-observability-for-serverless)
- [10. Security](#10-security)
- [11. Cost](#11-cost)
- [12. Serverless on Kubernetes](#12-serverless-on-kubernetes)
- [13. Serverless at scale (for senior engineers)](#13-serverless-at-scale-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain serverless and how functions execute. Sections 3–5 cover events, retries, correctness, and protecting dependencies. Sections 6–7 cover event-driven patterns and workflows. Sections 8–11 cover deployment, observability, security, and cost. Section 12 covers serverless on Kubernetes. Section 13 is for senior engineers. Sections 14–17 are for practice.

## 1. What serverless means

**What it is.** Serverless services run your code or containers on demand. The provider manages servers, operating systems, scaling, and availability; you pay for what you use and can often scale to zero.

**Why it matters.** It removes a lot of operational work for event-driven and spiky workloads. But servers still exist: you trade server management for a set of **platform contracts**: execution time limits, concurrency rules, cold starts, retry behavior, and pricing.

| Offering | What runs | Notes |
|---|---|---|
| AWS Lambda | Functions (code or container images) | Up to 15 minutes per invocation; one request per execution environment at a time |
| Azure Functions | Functions | Flex Consumption is the recommended serverless plan for new apps; the older Consumption plan is legacy |
| Google Cloud Run (services, functions, jobs) | Containers or functions | Each instance handles many concurrent requests (default 80); Cloud Functions are now Cloud Run functions |
| AWS Fargate, Azure Container Apps | Containers without managing nodes | Container Apps adds scale-to-zero and event-driven scaling (KEDA) |
| Edge functions (CDN providers) | Small functions near users | Very low latency; strict limits (chapter 46) |
| Managed services | Queues, event buses, workflows, API gateways, databases | Also "serverless": no capacity to manage, pay per use |
| Knative, KEDA on Kubernetes | Containers that scale on requests or events | Serverless model on your own clusters (section 12) |

### Good and poor fits

| Good fit | Poor fit |
|---|---|
| Event processing: files uploaded, messages, webhooks, schedules | Long-running, steady, high-volume services (often cheaper on containers) |
| Spiky or unpredictable traffic | Workloads needing very low, consistent latency without paying for warm capacity |
| Glue between managed services | Work longer than the platform's time limit (unless split into workflows) |
| Small teams that want minimal operations | Heavy local state, special hardware, or unusual networking |

## 2. How functions execute

### Invocation types

| Type | How it works | Who retries on failure |
|---|---|---|
| **Synchronous** | Caller waits for the response (HTTP API, direct invoke) | The caller |
| **Asynchronous** | The platform queues the event and invokes the function later | The platform (for example Lambda retries twice by default), then an on-failure destination or dead-letter queue |
| **Poll-based** (event source mapping) | The platform reads batches from a queue or stream and invokes the function | Depends on the source: queues redeliver; streams retry and can block a shard |

**Know which type each trigger uses**: the same function can behave very differently with an HTTP trigger and a queue trigger.

### The execution environment lifecycle

```mermaid
sequenceDiagram
  participant P as Platform
  participant E as Execution environment
  P->>E: Init: start runtime, load code, run code outside the handler
  Note over E: Cold start happens here
  P->>E: Invoke handler (event 1)
  P->>E: Invoke handler (event 2), environment reused: warm
  P->>E: Shutdown after idle time or platform decision
```

| Practice | Why |
|---|---|
| Create clients and connections **outside** the handler | Reused across warm invocations |
| Never assume an environment is reused | It may be a fresh one at any time |
| Do not keep request data in global variables | It leaks between invocations |
| Clean up `/tmp` usage | Temporary storage persists between warm invocations |

### Cold starts

A **cold start** happens when the platform creates a new environment: start the runtime, load the package, run initialization code. It adds latency to that request.

| Reduce cold start impact | Notes |
|---|---|
| Smaller packages and fewer dependencies | Less to load |
| Lazy-load rarely used libraries | Faster initialization |
| Faster runtimes and frameworks | Compiled languages and lightweight frameworks start faster; JVM benefits from snapshots |
| Snapshot-based startup (for example Lambda SnapStart for Java, Python, and .NET) | Restores an initialized snapshot instead of running init |
| Provisioned concurrency or minimum instances | Pre-warmed capacity; costs money even when idle |
| More memory (Lambda) | CPU scales with memory, so init and execution get faster |

Measure cold starts under **realistic traffic**: they matter most for low-traffic, latency-sensitive endpoints and during sudden scale-ups.

### Concurrency and limits

| Concept | Meaning |
|---|---|
| Concurrency | Number of requests being processed at the same moment ≈ requests per second × duration in seconds (Little's law, chapter 31) |
| Lambda model | One request per execution environment; account and Region concurrency quotas apply (adjustable) |
| Cloud Run and Azure Flex Consumption | Many concurrent requests per instance; configure per-instance concurrency |
| Throttling | Requests rejected or delayed when concurrency limits are reached |

| Limit to know (verify current values for your platform) | Example |
|---|---|
| Maximum execution time | Lambda: 15 minutes. Cloud Run request timeout: up to 60 minutes. Azure Flex Consumption: default 30 minutes, configurable |
| HTTP response time behind front ends | Azure Functions HTTP triggers must respond within about 230 seconds |
| Payload size | Lambda: 6 MB synchronous, 1 MB asynchronous |
| Memory and CPU | Lambda: 128 MB to 10,240 MB, CPU proportional to memory |
| Temporary disk | Lambda `/tmp`: 512 MB by default, configurable up to 10 GB |

## 3. Events, delivery, and retries

Most event sources deliver **at least once**: duplicates happen. Some deliver out of order. Failures cause retries, and repeated failures need somewhere to go.

| Source | Delivery and retry behavior | Where failures go |
|---|---|---|
| Lambda asynchronous invoke | Retries twice by default; events can wait up to 6 hours | On-failure destination or dead-letter queue |
| SQS queue → Lambda | Failed messages reappear after the visibility timeout | Queue's dead-letter queue after `maxReceiveCount` |
| Kinesis or DynamoDB streams → Lambda | Retries in order; a failing record **blocks its shard** until it succeeds or expires | Configure bisecting, maximum retries, maximum record age, and an on-failure destination |
| Amazon EventBridge | Retries for up to 24 hours by default | Dead-letter queue on the target |
| Google Pub/Sub (and Eventarc) | Redelivers until acknowledged within the deadline | Dead-letter topic after a maximum number of delivery attempts |
| Azure Event Grid | Retries with backoff for up to 24 hours by default | Dead-letter storage container |
| Azure Service Bus | Redelivers up to a maximum delivery count (default 10) | Dead-letter subqueue |
| Azure Storage queues → Functions | Retries up to a maximum dequeue count (default 5) | Poison queue |

### Rules for reliable event processing

1. **Assume duplicates**: make processing idempotent (section 4).
2. **Do not assume order** unless the source guarantees it for a key (a stream partition or a FIFO message group).
3. **Bound retries** and send repeated failures to a dead-letter queue (DLQ) with an alarm on its depth.
4. **Report partial batch failures** so one bad message does not force reprocessing of the whole batch.
5. **Separate retryable from non-retryable errors**: a timeout should retry; invalid data should go straight to the DLQ.
6. Set the queue **visibility timeout longer than processing time** (AWS recommends at least six times the function timeout for SQS triggers), or messages are delivered twice while still being processed.
7. Make **replay** a controlled operation: know the scope, and make sure reprocessing completed events is safe.

```hcl
resource "aws_sqs_queue" "orders_dlq" {
  name                      = "orders-dlq"
  message_retention_seconds = 1209600
}

resource "aws_sqs_queue" "orders" {
  name                       = "orders"
  visibility_timeout_seconds = 180 # function timeout is 30 seconds
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.orders_dlq.arn
    maxReceiveCount     = 5
  })
}

resource "aws_lambda_event_source_mapping" "orders" {
  event_source_arn        = aws_sqs_queue.orders.arn
  function_name           = aws_lambda_function.orders.arn
  batch_size              = 10
  function_response_types = ["ReportBatchItemFailures"]

  scaling_config {
    maximum_concurrency = 20
  }
}
```

## 4. Correctness: idempotency and partial failures

**What it is.** An idempotent handler produces the same result whether an event is processed once or many times.

**How to do it.**

- Use an **idempotency key** that belongs to the business operation: an order ID, a payment request ID, or the CloudEvents `source` plus `id`. A random ID generated on each retry defeats deduplication.
- **Record the key in the same transaction as the effect**, so a crash cannot leave one without the other.
- For external side effects (payments, emails), pass the idempotency key to the external API if it supports one, or record "sent" state and reconcile.
- If a handler writes to a database and publishes an event, use the **transactional outbox** (chapter 33).
- Libraries help: for example Powertools for AWS Lambda includes an idempotency utility.

The lab below simulates an at-least-once queue with a duplicate and a poison message:

```python
"""Simulate an at-least-once queue feeding a function: duplicates, a poison message,
partial batch failures, and a dead-letter queue. Standard library only."""
import json
import sqlite3

MAX_RECEIVES = 3                         # like maxReceiveCount on the queue's redrive policy

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE processed (idempotency_key TEXT PRIMARY KEY, result TEXT)")
db.execute("CREATE TABLE orders (order_id TEXT PRIMARY KEY, amount INTEGER)")


def process(message):
    """Business logic. Idempotent: the key is recorded in the same transaction as the effect."""
    body = json.loads(message["body"])
    if "amount" not in body:
        raise ValueError("missing amount")                     # a poison message: never succeeds
    with db:                                                   # one transaction
        seen = db.execute("SELECT result FROM processed WHERE idempotency_key = ?",
                          (body["order_id"],)).fetchone()
        if seen:
            return "duplicate, skipped"
        db.execute("INSERT INTO orders VALUES (?, ?)", (body["order_id"], body["amount"]))
        db.execute("INSERT INTO processed VALUES (?, ?)", (body["order_id"], "stored"))
    return "stored"


def handler(batch):
    """Return only the failed message IDs so the queue redelivers just those (partial batch response)."""
    failures = []
    for message in batch:
        try:
            print(f"  {message['messageId']}: {process(message)}")
        except Exception as error:                             # report, do not fail the whole batch
            print(f"  {message['messageId']}: failed ({error})")
            failures.append({"itemIdentifier": message["messageId"]})
    return {"batchItemFailures": failures}


queue = [
    {"messageId": "m1", "body": json.dumps({"order_id": "A-1", "amount": 30}), "receives": 0},
    {"messageId": "m2", "body": json.dumps({"order_id": "A-2", "amount": 45}), "receives": 0},
    {"messageId": "m3", "body": json.dumps({"order_id": "A-1", "amount": 30}), "receives": 0},  # duplicate
    {"messageId": "m4", "body": json.dumps({"order_id": "A-3"}), "receives": 0},                # poison
]
dead_letter = []
attempt = 0
while queue:
    attempt += 1
    batch, queue = queue, []
    for message in batch:
        message["receives"] += 1
    print(f"delivery round {attempt}:")
    failed_ids = {f["itemIdentifier"] for f in handler(batch)["batchItemFailures"]}
    for message in batch:
        if message["messageId"] in failed_ids:
            if message["receives"] >= MAX_RECEIVES:
                dead_letter.append(message)                    # stop retrying; alert on DLQ depth
            else:
                queue.append(message)                          # visible again after the timeout

print("orders table:", db.execute("SELECT * FROM orders ORDER BY order_id").fetchall())
print("dead-letter queue:", [m["messageId"] for m in dead_letter])
```

The duplicate `m3` is skipped, the good messages are stored once, and the poison message `m4` lands in the dead-letter queue after three receives instead of blocking the others. In production, a poison message that is invalid data should go to the DLQ on the first attempt.

## 5. Protecting downstream systems

Functions scale fast. A burst of 5,000 events can start 5,000 concurrent executions, each opening a database connection, and take down a database built for 500.

| Control | How it helps |
|---|---|
| Concurrency limits | Reserved concurrency (Lambda), maximum instances (Cloud Run, Azure), maximum concurrency on queue triggers |
| A queue in front | Absorbs bursts; consumers process at a safe rate (queue-based load leveling) |
| Connection pooling | Database proxies (for example RDS Proxy) or poolers such as PgBouncer (chapter 32) |
| Rate limits and backoff | Respect downstream APIs' limits; retries with jitter (chapter 30) |
| Circuit breakers | Stop calling a failing dependency; fail fast or queue for later |

**A queue only buys time.** If work arrives faster than it can ever be processed, the queue grows forever. Watch **queue age** (how long the oldest message has waited), not just length, and decide in advance what to do when it grows: scale consumers, shed low-priority work, or alert.

## 6. Event-driven architecture patterns

| Pattern | Meaning | Watch out for |
|---|---|---|
| Event notification | "Order 42 was placed"; consumers fetch details if needed | Consumers calling back can overload the producer |
| Event-carried state transfer | The event contains the data consumers need | Larger events; schema changes affect many consumers |
| Event sourcing | State is the sequence of events (chapter 33) | Powerful but complex; plan for replay and snapshots |
| Fan-out | One event to many consumers (topics, event buses) | Each consumer needs its own retry and DLQ |
| Choreography | Services react to each other's events; no central coordinator | Hard to see the whole flow; trace it |
| Orchestration | A workflow coordinates the steps (section 7) | The orchestrator becomes critical infrastructure |

### Event schemas and contracts

- Use a standard envelope such as **CloudEvents** (`id`, `source`, `type`, `specversion`, `time`, `subject`, `data`): `source` plus `id` identifies an event uniquely, which helps deduplication.
- Version event types (`order.placed.v2`) or evolve schemas **compatibly**: add optional fields, never remove or change the meaning of existing ones (chapter 39 covers contract tests).
- Publish schemas in a registry (for example EventBridge schema registry, a Kafka schema registry) and validate in CI.
- Keep events about **facts that happened** ("payment captured"), not commands disguised as events.

```json
{
  "specversion": "1.0",
  "type": "com.example.order.placed.v1",
  "source": "/checkout/api",
  "id": "9f1c2a7e-0b4d-4c55-8d2e-6a1f0c3b9e21",
  "time": "2026-12-04T10:15:00Z",
  "subject": "order/A-1042",
  "datacontenttype": "application/json",
  "data": {"order_id": "A-1042", "customer_id": "C-77", "total": 129.5, "currency": "EUR"}
}
```

## 7. Workflows and durable execution

Chaining functions with direct calls makes failures hard to handle: if step 3 of 5 fails, what about steps 1 and 2? A workflow engine keeps the **state of a multi-step process** durably, with retries, timers, and compensation.

| Option | Notes |
|---|---|
| AWS Step Functions | State machines; Standard workflows (long-running, exactly-once step transitions) and Express workflows (high-volume, short) |
| AWS Lambda durable functions | Steps and waits written in function code; progress is checkpointed and executions can run for up to a year |
| Azure Durable Functions, Logic Apps | Orchestrations in code, or low-code workflows |
| Google Cloud Workflows | Managed orchestration of services and APIs |
| Temporal (open source or cloud) | Durable execution for code-defined workflows across languages |

### Designing workflows

- Each step (activity) must still be **idempotent**: engines retry steps.
- Define **timeouts** per step and for the whole workflow.
- Define **compensation** for partial completion (the saga pattern, chapter 33): refund the payment if shipping fails.
- Plan for **human intervention**: a way to inspect, retry, skip, or cancel stuck executions.
- Version workflows carefully: running executions may use the old definition.

```mermaid
stateDiagram-v2
  [*] --> ReserveStock
  ReserveStock --> ChargePayment: reserved
  ReserveStock --> Failed: out of stock
  ChargePayment --> CreateShipment: charged
  ChargePayment --> ReleaseStock: payment declined
  CreateShipment --> Completed: shipped
  CreateShipment --> RefundPayment: shipping failed
  RefundPayment --> ReleaseStock
  ReleaseStock --> Failed
  Completed --> [*]
  Failed --> [*]
```

## 8. Deploying serverless applications

| Practice | How |
|---|---|
| Infrastructure as code | AWS SAM, AWS CDK, Terraform or OpenTofu, Bicep, or the provider's CLI; the function, triggers, permissions, queues, and alarms together (chapter 16) |
| Immutable versions | Publish versions; point aliases or traffic splits at them |
| Progressive delivery | Lambda alias weighted routing or CodeDeploy canaries, Cloud Run revision traffic splitting, Azure deployment slots; roll back by shifting traffic (chapter 14) |
| Configuration | Environment variables for non-secret settings; secrets from a secrets manager at startup (chapter 22) |
| One role per function | Least privilege; never a shared "lambda-admin" role |
| Same artifact everywhere | Build once, promote through environments (chapter 13) |
| Local testing | Emulators and unit tests for handlers; integration tests in a real cloud test account, because emulators miss permissions, limits, and event formats |

## 9. Observability for serverless

| Signal | Why it matters |
|---|---|
| Invocations, errors, and timeouts | Basic health |
| Throttles and concurrent executions | Are limits being hit? |
| Duration (p50, p99) and init duration | Latency and cold starts; duration drives cost |
| Queue age, iterator age (streams), async event age | Is work falling behind? |
| Dead-letter queue depth | Permanently failing events: alert on any growth |
| Business completion | Did the order actually get stored and the email sent? |

- **Correlate across asynchronous hops**: put trace context (W3C `traceparent`) into message attributes and continue the trace in the consumer (chapter 25). Managed tracing (for example AWS X-Ray) and OpenTelemetry layers help.
- Log **structured JSON** with the request ID, event ID, idempotency key, and function version (chapter 27).
- Remember that "the function succeeded" does not mean "the job completed": measure the business outcome.

## 10. Security

| Area | Practice |
|---|---|
| Permissions | One execution role per function with only the actions and resources it needs |
| Who can invoke | Resource policies; authenticated function URLs and API gateways; private endpoints where possible |
| Event validation | Verify webhook signatures; validate event schemas; never trust event content blindly |
| Secrets | Secrets manager, not plain environment variables in templates or code |
| Dependencies | Scan packages and images; keep runtimes supported (deprecated runtimes stop receiving patches) |
| Network | Place functions in private networks only when they need private resources; control egress |
| Denial of wallet | Attackers can drive up costs by invoking public functions: use authentication, rate limits, WAF, and concurrency caps |

## 11. Cost

Function pricing usually has two parts: **requests** and **compute time** (GB-seconds: memory × duration). Containers and VMs charge for **provisioned time** whether busy or not.

```python
"""Compare monthly cost of a function versus always-on containers as traffic grows.
Unit prices below are invented for the arithmetic; use your provider's current prices."""
PRICE_PER_MILLION_REQUESTS = 0.20        # invented
PRICE_PER_GB_SECOND = 0.0000167          # invented
MEMORY_GB = 0.5
DURATION_S = 0.120                       # average billed duration per request
CONTAINER_PRICE_PER_HOUR = 0.05          # invented, one small always-on instance
REQUESTS_PER_CONTAINER_PER_S = 100       # measured capacity at the latency target
MIN_CONTAINERS = 2                       # redundancy across zones
SECONDS_PER_MONTH = 30 * 24 * 3600

print(f"{'avg req/s':>10} {'function':>10} {'containers':>11}  cheaper")
for rps in (0.1, 1, 5, 10, 25, 50, 100, 200):
    requests = rps * SECONDS_PER_MONTH
    function = requests / 1e6 * PRICE_PER_MILLION_REQUESTS + requests * DURATION_S * MEMORY_GB * PRICE_PER_GB_SECOND
    containers_needed = max(MIN_CONTAINERS, -(-rps // REQUESTS_PER_CONTAINER_PER_S))
    containers = containers_needed * CONTAINER_PRICE_PER_HOUR * 24 * 30
    print(f"{rps:>10} {function:>10.2f} {containers:>11.2f}  {'function' if function < containers else 'containers'}")
```

With these invented prices, the function is far cheaper below about 20 requests per second on average and more expensive above it. The crossover depends on duration, memory, and real prices, so run the numbers for your workload. Also count costs outside the function: API gateways, logs (often a large share), data transfer, provisioned concurrency, and NAT gateways for functions in private networks (chapter 36).

**Reduce function cost:** shorter duration (faster code, fewer calls), right-size memory (test several sizes; more memory can be cheaper if it finishes faster), batch processing for queues and streams, Arm-based runtimes where available, and log only what you need.

## 12. Serverless on Kubernetes

| Tool | What it does |
|---|---|
| **Knative Serving** | Request-driven containers with scale-to-zero, revisions, and traffic splitting |
| **Knative Eventing** | Event routing with brokers and triggers using CloudEvents |
| **KEDA** | Scales Deployments and Jobs on event sources (queue length, stream lag, schedules), including to zero (chapter 53) |

```yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: thumbnailer
spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/min-scale: "0"
        autoscaling.knative.dev/max-scale: "20"
        autoscaling.knative.dev/target: "10"
    spec:
      containerConcurrency: 20
      timeoutSeconds: 120
      containers:
        - image: registry.example.com/thumbnailer:1.4.2
          resources:
            requests:
              cpu: 500m
              memory: 256Mi
```

You get the serverless developer experience on your own clusters, but **you** now operate the platform: cluster capacity, upgrades, and the activator and autoscaler components.

## 13. Serverless at scale (for senior engineers)

| Topic | Guidance |
|---|---|
| Choosing the model | Decide per workload with the fit table (section 1) and a cost model; mixing functions, containers, and managed services is normal |
| Quotas and limits | Track account and Region quotas (concurrency, API rates) like capacity; request increases before launches; separate accounts isolate noisy workloads |
| Platform paved road | Templates with logging, tracing, alarms, DLQs, least-privilege roles, and deployment pipelines built in (chapter 34) |
| Event governance | Schema registry, ownership of event types, compatibility rules, and a catalog of who consumes what |
| Failure handling standards | Every asynchronous path has bounded retries, a DLQ with an alarm and an owner, and a documented replay procedure |
| Runtime lifecycle | Track runtime deprecation dates across all functions; upgrade before support ends |
| Vendor coupling | Accept it consciously for productivity, or isolate business logic from handlers so it can move; containers (Cloud Run, Container Apps, Knative) reduce coupling |
| Sprawl | Hundreds of small functions with unclear owners become hard to operate; inventory them with owners and tags |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| The same event processed twice | At-least-once delivery; visibility timeout shorter than processing; retries after a late failure | Idempotency keys; longer visibility timeout; record effect and key in one transaction |
| Messages land in the DLQ | Poison messages, bugs, downstream failures, timeouts | Inspect samples; fix the cause; replay carefully; alert on DLQ depth |
| Stream processing stopped (iterator age rising) | A failing record blocks the shard | Bisect on error, maximum retry attempts and record age, on-failure destination |
| Database "too many connections" during spikes | Function concurrency far above database capacity | Concurrency limits, a database proxy or pooler, a queue in front |
| Throttling errors | Concurrency quota or reserved concurrency reached | Raise quotas, set limits per function, smooth bursts with queues |
| Slow first requests | Cold starts | Smaller packages, snapshots, provisioned concurrency or minimum instances |
| Function times out | Slow dependency, timeouts not shorter than the function's limit, too much work per invocation | Client timeouts shorter than the function timeout; split work; workflows |
| "Function succeeded" but the job is missing | Asynchronous hand-off failed later; event never published; wrong acknowledgment | Trace across hops; measure business completion; outbox pattern |
| Bill jumped | Retry loop, recursive invocation (function triggers itself), logging volume, public endpoint abuse | Find the function by cost; recursion detection; log levels; authentication and rate limits |

## 15. Practice labs

### Lab 1: idempotent queue processing (basic)

Run the queue simulation in section 4. Then remove the idempotency check and run it again to see the duplicate order. Change the poison-message handling so invalid data goes to the dead-letter queue on the first attempt while a simulated timeout is retried.

### Lab 2: measure cold starts (basic)

Deploy a small function (or a Cloud Run service with minimum instances set to zero) in a test account. Invoke it after 30 minutes of idle time and then repeatedly. Compare the first and later latencies, then add a heavy dependency and compare again.

### Lab 3: queue trigger with a DLQ (intermediate)

Deploy the Terraform in section 3 (with a function in a test account). Send good messages, duplicates, and an invalid message. Confirm partial batch responses work, the invalid message reaches the DLQ after the configured receives, and an alarm fires on DLQ depth.

### Lab 4: protect a database (intermediate)

Point a function at a small test database and send a burst of events. Observe connection errors, then add maximum concurrency on the trigger and a connection pooler, and repeat. Record the throughput and error rate for each configuration.

### Lab 5: trace across an asynchronous hop (intermediate)

Instrument a producer function and a consumer function with OpenTelemetry. Put the `traceparent` into the message attributes and continue the trace in the consumer. Confirm that one trace shows both sides with the queue wait time visible.

### Lab 6: an image-processing workflow (advanced)

Design and build a flow: upload event, validation, thumbnail creation, metadata update, and completion notification. Handle duplicates, oversized files, unsupported formats, poison messages, and replay. Use a workflow engine for the multi-step part and draw its state machine. Use only generated test images.

### Lab 7: cost crossover (advanced)

Use the cost script in section 11 with your provider's current prices and your measured duration and memory. Find the crossover rate between functions and containers, then add API gateway, logging, and NAT costs and see how the crossover moves.

### Lab 8: a serverless platform standard (senior)

Write the standard for serverless workloads in your organization: when to use functions versus containers, required alarms and DLQs, tracing and logging, role and invocation policies, runtime upgrade policy, quotas management, and the event schema governance process.

## 16. Interview questions

<details><summary><b>1. (Basic) What does "serverless" actually mean?</b></summary>

The provider manages servers, scaling, and availability; you deploy code or containers, pay per use, and can often scale to zero. Servers still exist; you trade server management for platform limits, cold starts, and pricing models you must understand.

</details>

<details><summary><b>2. (Basic) What is a cold start, and how do you reduce it?</b></summary>

The extra latency when the platform creates a new execution environment: starting the runtime, loading code, and running initialization. Reduce it with smaller packages, lazy loading, faster runtimes, snapshot-based startup, or provisioned concurrency and minimum instances (which cost money).

</details>

<details><summary><b>3. (Basic) Why must event handlers be idempotent?</b></summary>

Most event sources deliver at least once, and retries after timeouts or partial failures cause duplicates. Without idempotency, duplicates cause double charges, duplicate orders, or repeated emails.

</details>

<details><summary><b>4. (Intermediate) How do you handle a poison message?</b></summary>

Bound retries and send it to a dead-letter queue after a maximum number of receives (or immediately if it is clearly invalid), report partial batch failures so other messages continue, alarm on DLQ depth, investigate, fix, and replay deliberately.

</details>

<details><summary><b>5. (Intermediate) Why can a function take down a database?</b></summary>

Functions scale out quickly, and each concurrent execution can open its own connection. A burst can exceed the database's connection and CPU limits. Use concurrency limits, a connection pooler or proxy, and a queue to smooth bursts.

</details>

<details><summary><b>6. (Intermediate) How does a stream trigger differ from a queue trigger on failure?</b></summary>

Queue messages are independent: a failed message is redelivered later while others continue. Stream records are processed in order per shard or partition, so a failing record blocks its shard until it succeeds, expires, or is sent elsewhere by configured bisecting, retry limits, and on-failure destinations.

</details>

<details><summary><b>7. (Advanced) "The function succeeded, but the job is missing." How do you investigate?</b></summary>

Separate execution success from business completion. Follow the event through every hop with trace and event IDs: was the follow-up event published (or lost between a database write and a publish), did the consumer receive and acknowledge it, did it go to a DLQ, did a transaction roll back? Fix with an outbox, end-to-end tracing, and business completion metrics.

</details>

<details><summary><b>8. (Advanced) When would you use a workflow engine instead of chained functions?</b></summary>

For multi-step processes that need durable state, retries, timeouts, waiting (including for humans), and compensation when a later step fails. Engines make progress visible and recoverable; chained calls lose state on failure and multiply latency and failure probability.

</details>

<details><summary><b>9. (Senior) When is serverless the wrong choice?</b></summary>

High, steady traffic where always-on containers are cheaper; strict low-latency requirements without paying for warm capacity; work longer than platform limits; special hardware or networking; or when platform coupling is unacceptable. Decide per workload with requirements and a cost model.

</details>

<details><summary><b>10. (Senior) What standards would you set for event-driven systems across many teams?</b></summary>

Standard envelopes and a schema registry with compatibility rules, owners for event types, idempotent consumers, bounded retries with DLQs that have alarms and owners, documented replay procedures, trace context propagation, quota management, and paved-road templates that include all of these by default.

</details>

## 17. Cheat sheet

| Topic | Remember |
|---|---|
| Invocation types | Synchronous (caller retries), asynchronous (platform retries), poll-based (source-specific) |
| Delivery | At least once; duplicates and reordering happen |
| Idempotency | Business key, recorded with the effect in one transaction |
| Failures | Bounded retries, DLQ with an alarm, partial batch responses |
| Visibility timeout | Longer than processing (AWS: at least six times the function timeout) |
| Downstreams | Concurrency limits, pooling, queues, backoff |
| Workflows | Durable state, idempotent steps, timeouts, compensation |
| Observability | Errors, throttles, duration, queue or iterator age, DLQ depth, business completion |
| Cost | Requests + GB-seconds; compare with containers at steady volume |

| Metric | Alert when |
|---|---|
| DLQ depth | Above zero (or above a small threshold) |
| Queue age / iterator age | Above the freshness objective |
| Throttles | Sustained, for critical functions |
| Error ratio | Burning the SLO error budget (chapter 28) |

## References

- [AWS Lambda developer guide: best practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)
- [AWS Lambda quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html)
- [AWS Lambda: using Lambda with Amazon SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html)
- [AWS Lambda durable functions](https://aws.amazon.com/lambda/lambda-durable-functions/)
- [Azure Functions hosting options](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale)
- [Azure Functions reliable event processing](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reliable-event-processing)
- [Cloud Run: concurrency](https://docs.cloud.google.com/run/docs/about-concurrency)
- [CloudEvents specification](https://cloudevents.io/)
- [Knative documentation](https://knative.dev/docs/)
- [KEDA documentation](https://keda.sh/docs/)
- [Temporal documentation](https://docs.temporal.io/)
- [Powertools for AWS Lambda (Python): idempotency](https://docs.powertools.aws.dev/lambda/python/latest/utilities/idempotency/)

---

[Index](../../README.md) · [← 36 FinOps](../36-finops-sustainability/README.md) · [38 Gateway API and service mesh →](../38-gateway-service-mesh/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

# Interview preparation: SRE, incidents, and data

[Interview index](../README.md) · [Home](../../README.md)

Questions 041–060: SLOs, alerting, observability, incidents, recovery, capacity, and data. Core for **SREs**, and asked of senior DevOps and platform engineers too. Answer in your own words, add an example, and use the **Read more** links to go deeper.

### 041. How do an SLI, an SLO, and an SLA differ?

The **SLI** is the measurement (for example, the share of requests that succeed quickly). The **SLO** is the internal target for it (99.9% over 28 days). The **SLA** is the external contract with penalties, normally looser than the SLO. Question 121 gives a full example.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md)

### 042. What is an error budget?

The amount of unreliability the SLO allows: 1 − SLO. With a 99.9% SLO and 1 million requests, 1,000 requests may fail. Teams use it to make decisions: while budget remains, they ship features and accept some risk; when it is spent, they focus on reliability.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md)

### 043. What is burn rate?

How fast the error budget is being used, compared with spending it evenly over the window. Burn rate = observed error rate ÷ allowed error rate. With a 99.9% SLO (0.1% allowed), a 1% error rate is a burn rate of 10: a 30-day budget would be gone in 3 days.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md)

### 044. Why use more than one alert window?

A long window on its own reacts slowly and keeps firing after recovery. A short window on its own is noisy. Requiring both (the long window shows enough budget is at stake, the short window shows the problem is still happening) gives alerts that are fast, reliable, and clear quickly. Fast burns page someone; slow burns open a ticket.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md)

### 045. Why not page on every high-CPU reading?

High CPU is not necessarily a problem for users; a batch job at 95% CPU may be working perfectly. Pages are for symptoms that hurt users and need a person now. Use CPU saturation for dashboards, capacity planning, and tickets, and page on SLO burn.

**Read more:** [26 · Prometheus and Grafana](../../topics/26-prometheus-grafana/README.md) · [28 · SLOs](../../topics/28-sre-slos-error-budgets/README.md)

### 046. Can you average p99 latency across instances?

No. Percentiles do not average: the mean of each instance's p99 is not the p99 of all requests. Add up the histogram buckets across instances first, then compute the percentile. In Prometheus: `histogram_quantile(0.99, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`.

**Read more:** [26 · Prometheus and Grafana](../../topics/26-prometheus-grafana/README.md)

### 047. Why does metric cardinality matter?

Every unique combination of a metric name and its label values is a separate time series. A label with unbounded values (user ID, request ID, full URL) can create millions of series, using memory, slowing queries, raising cost, and sometimes crashing the monitoring system. Keep labels bounded, and put high-cardinality details in logs and traces.

**Read more:** [26 · Prometheus and Grafana](../../topics/26-prometheus-grafana/README.md) · [25 · Observability](../../topics/25-observability-opentelemetry/README.md)

### 048. How do you tell "no errors" apart from "no data"?

A graph showing zero errors might mean all is well, or that the metric stopped arriving (a failed scrape, a stopped service, a renamed label). Alert on missing data (`absent()`, `up == 0`), show request volume next to error rates, and write SLI queries so they fail visibly when there are no valid events.

**Read more:** [26 · Prometheus and Grafana](../../topics/26-prometheus-grafana/README.md) · [25 · Observability](../../topics/25-observability-opentelemetry/README.md)

### 049. How do head sampling and tail sampling differ?

**Head sampling** decides at the start of a trace whether to keep it (for example, 10% of traces), and the decision travels with the request. It is cheap and simple, but cannot know in advance which traces will be slow or fail. **Tail sampling** buffers complete traces (usually in the OpenTelemetry Collector) and decides afterwards: keep every error and slow trace plus a sample of the rest. It keeps the useful traces but needs memory, a short wait, and all spans of a trace sent to the same collector.

**Read more:** [25 · Observability](../../topics/25-observability-opentelemetry/README.md) · [27 · Logging, tracing, and profiling](../../topics/27-logging-tracing-profiling/README.md)

### 050. What is the incident commander responsible for?

Coordinating, not fixing: setting the severity, assigning roles, keeping everyone focused on mitigation, making or approving key decisions, making sure updates go out on schedule, tracking the timeline, managing handoffs, and declaring the end. The commander stays out of hands-on debugging so that someone keeps the whole picture.

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md)

### 051. When should you mitigate before finding the root cause?

Almost always, when users are affected and a safe mitigation exists: roll back, fail over, turn off a feature, add capacity, or block bad traffic. Analysis continues once the impact has stopped. If it costs little time, capture evidence first (logs, a heap dump).

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md) · [44 · Troubleshooting](../../topics/44-troubleshooting-method/README.md)

### 052. What makes a postmortem useful?

It explains how the incident happened in a way others can learn from: impact, timeline, contributing factors, what helped and what hindered, and a few specific action items with owners that actually get done. It is blameless and widely shared. A postmortem that says only "human error" teaches nothing.

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md) · [Postmortem template](../../templates/postmortem.md)

### 053. How do RTO and RPO differ?

- **RTO (recovery time objective):** how long the service may be down before recovery must be complete.
- **RPO (recovery point objective):** how much data, measured in time, you can afford to lose.

Example: an RTO of 1 hour and an RPO of 5 minutes. RPO drives backup and replication frequency; RTO drives standby capacity and automation.

**Read more:** [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md) · [47 · Storage and backup](../../topics/47-storage-backup/README.md)

### 054. Why is replication not a backup?

Replication copies every change quickly, including mistakes: a dropped table, corrupted data, or files encrypted by ransomware. Backups are point-in-time copies kept separately, ideally immutable and in another account, so you can go back to before the mistake. You usually need both.

**Read more:** [47 · Storage and backup](../../topics/47-storage-backup/README.md) · [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md)

### 055. What does a successful restore test prove?

That you can really recover: the backup is complete and readable, the procedure and permissions work, how long recovery takes (your real RTO), how much data is lost (your real RPO), and that the restored data is correct (application checks, row counts, checksums). A backup job that reports success proves none of these.

**Read more:** [47 · Storage and backup](../../topics/47-storage-backup/README.md) · [Project 7](../../projects/07-backup-restore/README.md)

### 056. How does Little's law help with capacity planning?

Little's law: the average number of items in a system equals the arrival rate multiplied by the average time each item spends there. At 200 requests per second and 0.25 seconds each, about 50 requests are in flight, so you need at least 50 concurrent workers or connections. When latency rises, the concurrency you need rises with it, which is how a slow dependency exhausts connection pools.

**Read more:** [31 · Performance and capacity](../../topics/31-performance-capacity/README.md)

### 057. Why can adding application replicas make performance worse?

If the bottleneck is a shared resource (a database, a lock, or a rate-limited downstream API), more replicas add more contention: more connections, queries, lock waits, and retries. Find the bottleneck before scaling. Each new replica's connection pool also adds database connections (see the next question).

**Read more:** [31 · Performance and capacity](../../topics/31-performance-capacity/README.md) · [32 · Databases](../../topics/32-databases-data-reliability/README.md)

### 058. What is the danger of database connection-pool multiplication?

Each application instance has its own pool, so total connections = instances × pool size. Scaling from 10 to 50 pods with a pool of 20 means 1,000 connections, which can exceed the database's limit or slow it down. Size pools from what the database can handle, use a connection pooler such as PgBouncer, and include connection counts when setting autoscaling limits.

**Read more:** [32 · Databases](../../topics/32-databases-data-reliability/README.md) · [31 · Performance and capacity](../../topics/31-performance-capacity/README.md)

### 059. Does "exactly-once" messaging guarantee a customer is charged only once?

No. Exactly-once features apply only within a documented boundary, such as Kafka transactions between Kafka topics. A call to a payment API or a write to another database is outside that boundary, and a retry can repeat it. Use idempotency keys with the payment provider, and idempotent consumers that record which messages they have processed.

**Read more:** [33 · Distributed systems and messaging](../../topics/33-distributed-systems-messaging/README.md)

### 060. How does the transactional outbox pattern help?

The problem: updating a database and publishing an event are separate operations, and one can succeed while the other fails. The fix: in the **same** database transaction as the business change, insert the event into an outbox table. A separate relay reads the outbox, publishes the events, and marks them as sent. Events may be published more than once, so consumers must be idempotent.

**Read more:** [33 · Distributed systems and messaging](../../topics/33-distributed-systems-messaging/README.md)

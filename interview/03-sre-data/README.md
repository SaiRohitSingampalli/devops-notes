# Interview preparation — SRE, incidents, and data

[Interview index](../README.md) · [Topic index](../../README.md)

These are answer anchors, not scripts to memorize. Add an example, a failure mode, and a tradeoff. Consult the linked topic chapters and their official references for depth.

### 041. How do SLI, SLO, and SLA differ?

An SLI is a measurement; an SLO is its target over a defined window; an SLA is an agreement with specified consequences. Define eligibility, measurement point, and missing-data handling.

### 042. What is an error budget?

The permitted amount of bad service under an objective. For one million eligible requests at 99.9%, it is 1,000 bad requests. Time-based and request-based budgets are not interchangeable.

### 043. What is burn rate?

Observed bad-event fraction divided by the allowed bad fraction. It expresses how quickly the budget is consumed relative to the objective; specify the measurement window and traffic assumptions.

### 044. Why use multiple alert windows?

A longer window measures sustained budget consumption while a shorter one confirms it continues. Tune for traffic, response time, and impact rather than copying thresholds blindly.

### 045. Why not page on every high CPU observation?

A page should demand timely action. High CPU may be expected and harmless, while user failure can occur at low CPU. Combine user symptoms with capacity and diagnostic signals.

### 046. Can you average p99 values across instances?

No meaningful fleet p99 generally follows from averaging quantiles. Aggregate compatible distributions, then calculate the quantile. State histogram representation and approximation limits.

### 047. Why is metric cardinality important?

Every label combination creates series and cost. Unbounded identifiers can overwhelm collection, storage, and queries; use bounded dimensions and logs/traces for detailed correlation.

### 048. What distinguishes no errors from no data?

No errors requires valid observation of eligible work. Missing scrapes, dropped telemetry, absent series, and zero traffic need separate handling so measurement failure is not reported as health.

### 049. How do head and tail sampling differ?

Head sampling decides early; tail sampling can inspect completed trace properties but needs buffering and coherent routing. Both affect what conclusions can be drawn from retained traces.

### 050. What is the incident commander responsible for?

Coordination, priorities, roles, decision tracking, and communication cadence. They need not personally execute every technical action; uncontrolled parallel changes hinder recovery.

### 051. When should you mitigate before finding root cause?

When a bounded action can reduce user impact with acceptable risk. Preserve evidence and state the expected result; continue deeper investigation without delaying necessary recovery.

### 052. What makes a postmortem useful?

Clear impact and timeline, evidence, contributing conditions, and prioritized actions with owners and verification. Avoid blaming a person or producing a long unowned action list.

### 053. How do RTO and RPO differ?

RTO targets recovery time; RPO targets allowable data-loss interval. Include detection, decisions, keys, restore, validation, and traffic return in the measured recovery process.

### 054. Why is replication not backup?

Replication can propagate deletion or corruption and may share compromised credentials. Backups preserve selected recovery points with appropriate isolation, retention, and tested restoration.

### 055. What does a successful restore test verify?

Selected data can be recovered and used under tested conditions. Include integrity and business checks, keys, dependencies, and elapsed steps; do not extrapolate a tiny lab to production.

### 056. How does Little's Law help capacity reasoning?

For a stable system, average concurrency equals arrival rate times average time in the system. Keep boundaries and units consistent; it does not directly calculate tail latency or unstable overload.

### 057. Why can adding application replicas worsen performance?

They may increase pressure on a shared database, cache, network, or connection limit. Identify the bottleneck and bound concurrency before scaling callers.

### 058. What is the danger of database connection-pool multiplication?

Each process or replica may open its own pool, exceeding the database limit during scaling or rollout. Budget connections across the fleet, including overlap and administrative capacity.

### 059. Does exactly-once messaging guarantee one payment?

Only if the complete business side effect participates in compatible semantics. Broker/stream guarantees have boundaries; external effects need idempotency, transactions, or reconciliation.

### 060. How does a transactional outbox help?

It stores business state and an event record in one database transaction, then publishes asynchronously. Publication can repeat, so consumer deduplication and monitoring remain necessary.

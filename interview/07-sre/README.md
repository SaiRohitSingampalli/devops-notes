# Interview preparation: site reliability engineer (SRE)

[Interview index](../README.md) · [SRE path](../../LEARNING-PATH.md#sre-path) · [Home](../../README.md)

Questions 121–140. Each answer is an outline: say it in your own words, add an example from your own work or labs, and mention a trade-off. **Read more** links point to the chapter that teaches the topic in depth.

## How SRE interviews usually run

Companies differ, but most loops combine some of these stages:

| Stage | What happens | Prepare with |
|---|---|---|
| Fundamentals | Linux internals, networking, and how systems fail | Chapters [02](../../topics/02-linux-operating-systems/README.md), [03](../../topics/03-networking-dns-tls/README.md), [59](../../topics/59-linux-performance-tuning/README.md) |
| Coding | Scripting or a small program, often parsing logs or calling an API | [Chapter 05](../../topics/05-scripting-automation/README.md) |
| Troubleshooting | A live "the service is slow or down, what do you do?" exercise | Questions 124 and 133, [chapter 44](../../topics/44-troubleshooting-method/README.md), [scenario drills](../scenarios.md) |
| System design | Design or review a reliable service: failure modes, capacity, SLOs | Questions 128 and 135–138, chapters [30](../../topics/30-resilience-disaster-recovery/README.md) and [35](../../topics/35-system-design-architecture/README.md) |
| Behavioral | Incidents, on-call, and working with product teams | Questions 139–140 |

## Fundamentals and hands-on

### 121. What are SLIs, SLOs, and SLAs? Give an example for an API.

**What they are checking:** the core SRE vocabulary, used precisely.

- **SLI (service level indicator):** a measurement of user experience, usually good events divided by valid events. Example: the share of requests to the checkout API that succeed in under 300 ms, measured at the load balancer.
- **SLO (service level objective):** the target for that SLI over a time window. Example: 99.9% over 28 days.
- **SLA (service level agreement):** a contract with customers that has consequences, such as service credits. It is usually looser than the SLO, so you get a warning before you breach it.

**Good to mention:** what counts as a valid event (health checks excluded), where you measure, and the window.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md)

### 122. Your SLO is 99.9% of requests over 30 days. What is the error budget, and how do you alert on it?

**What they are checking:** the arithmetic, and alerting on budget consumption instead of raw errors.

- **Budget:** 0.1% of requests in the window. At 10 million requests a month, that is 10,000 failed requests. In time terms, 0.1% of 30 days is about 43 minutes of complete outage.
- **Burn rate:** how fast the budget is being used. A burn rate of 1 spends exactly the whole budget over the window.
- **Multiwindow alerts** for a 30-day SLO, a common starting point:

| Burn rate | Long window | Short window | Budget spent at alert | Action |
|---|---|---|---|---|
| 14.4 | 1 hour | 5 minutes | 2% | Page |
| 6 | 6 hours | 30 minutes | 5% | Page |
| 1 | 3 days | 6 hours | 10% | Ticket |

Both windows must exceed the threshold. The long window proves enough budget is at stake; the short window lets the alert clear soon after recovery.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md)

### 123. What makes a good page? How do you reduce alert fatigue?

**What they are checking:** protecting on-call engineers and focusing on users.

A page must be **urgent, actionable, and tied to user impact** (for example, SLO burn), with a runbook link. Everything else becomes a ticket or a dashboard.

To reduce fatigue:

- Review every page: was it actionable? Delete or downgrade the ones that were not.
- Replace cause-based alerts (high CPU) with symptom-based ones (users failing).
- Group and deduplicate related alerts, and suppress dependent alerts during a known outage.
- Track pages per shift and after-hours pages as a measure of team health.

**Read more:** [26 · Prometheus and Grafana](../../topics/26-prometheus-grafana/README.md) · [28 · SLOs](../../topics/28-sre-slos-error-budgets/README.md) · [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md)

### 124. p99 latency doubled, but average CPU is only 40%. Where do you look?

**What they are checking:** knowing that averages hide bottlenecks.

- **CPU throttling** from container CPU limits (check `container_cpu_cfs_throttled_periods_total`), or one saturated core.
- **Waiting, not computing:** an exhausted connection pool, lock contention, or garbage-collection pauses.
- **A slow dependency:** traces show which span grew.
- **Disk or network:** I/O wait, retransmissions.
- **A subset of traffic:** one endpoint, tenant, or region, or a drop in cache hit rate.

Method: RED metrics per endpoint, traces of slow requests, the USE method for each resource on the hosts, and a check of what changed (deployments, traffic mix).

**Read more:** [59 · Linux performance](../../topics/59-linux-performance-tuning/README.md) · [27 · Logging, tracing, and profiling](../../topics/27-logging-tracing-profiling/README.md) · [31 · Performance and capacity](../../topics/31-performance-capacity/README.md) · [44 · Troubleshooting](../../topics/44-troubleshooting-method/README.md)

### 125. How do you run an incident as the incident commander?

**What they are checking:** coordination, not heroics.

1. Declare the incident and its severity early, and open a dedicated channel.
2. Assign roles: incident commander (coordinates and does not debug), operations lead, communications lead, and scribe.
3. Focus on **mitigation** (roll back, fail over, shed load) before finding the root cause.
4. Keep a timeline and a decision log, and post status updates on a fixed schedule.
5. Manage people: keep the call small and hand off cleanly when someone is tired.
6. Declare the incident resolved using clear criteria, then schedule the postmortem.

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md) · [Incident response runbook](../../runbooks/incident-response.md)

### 126. How do you write a blameless postmortem and make sure the action items get done?

**What they are checking:** learning from incidents in a way that changes the system.

- **Content:** impact, timeline, detection, contributing factors (usually several, not a single root cause), what went well, where you got lucky, and action items.
- **Blameless** means asking how the system allowed the mistake, and assuming people acted reasonably with the information they had at the time.
- **Action items:** few and specific, each with an owner, a priority, and a due date, tracked in the normal backlog. Review completion regularly and report overdue items.

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md) · [Postmortem template](../../templates/postmortem.md)

### 127. How can retries make an outage worse, and what do you do about it?

**What they are checking:** understanding how failures spread between services.

When a dependency is overloaded, every retry adds more load. If three layers each try three times, one user request can become 27 calls at the bottom layer (**retry amplification**), which stops the dependency from recovering.

Controls:

- Retry only idempotent operations and transient failures, with exponential backoff and jitter.
- Use retry budgets (for example, at most 10% extra requests), and retry at only one layer.
- Keep timeouts shorter than the caller's deadline, and pass deadlines downstream.
- Use circuit breakers to stop calling a failing dependency, and load shedding on the server.

**Read more:** [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md) · [38 · Gateway API and service mesh](../../topics/38-gateway-service-mesh/README.md) · [48 · HTTP and API reliability](../../topics/48-http-api-reliability/README.md)

### 128. How would you plan capacity for a launch expecting three times the normal peak?

**What they are checking:** a method based on measurement, including dependencies.

1. **Baseline:** the current peak, and the capacity of one instance measured with a load test up to the point where the latency SLO breaks.
2. **Requirement:** three times the peak, plus headroom to survive losing a zone (N+1), plus a margin for forecast error.
3. **Dependencies:** databases, caches, third-party APIs, cloud quotas, and connection limits.
4. **Pre-scale:** autoscaling does not react in seconds, so add capacity before the launch.
5. **Load test** at the target level with a realistic mix of requests.
6. **Plan to degrade:** feature flags for expensive features, rate limits, load shedding, a runbook, and people ready.

**Read more:** [31 · Performance and capacity](../../topics/31-performance-capacity/README.md) · [53 · Autoscaling](../../topics/53-autoscaling/README.md)

### 129. What is toil, and how do you reduce it?

**What they are checking:** an engineering approach to operations work.

Toil is manual, repetitive, automatable work with no lasting value that grows as the service grows, such as restarting a stuck job by hand every week. Google's SRE guidance keeps it below 50% of an SRE's time.

To reduce it: measure where time goes, rank tasks by frequency multiplied by time, automate the largest, fix the underlying causes, and build self-service so other teams do not need to ask you.

**Read more:** [28 · SLOs and toil](../../topics/28-sre-slos-error-budgets/README.md) · [05 · Automation](../../topics/05-scripting-automation/README.md)

### 130. A database failed over to its replica and some recent writes are missing. Why, and how do you prevent it?

**What they are checking:** replication trade-offs and RPO.

With **asynchronous replication**, the primary confirms a write before the replica has it. When the primary failed, the writes that had not yet been copied were lost. The data lost equals the replication lag at that moment: your real RPO.

Prevention depends on the RPO you need:

- Synchronous or semi-synchronous replication, or quorum commit (each write waits longer).
- Monitor and alert on replication lag.
- Idempotent writes and reconciliation in the application.
- Fencing, so the old primary cannot accept writes after a failover.

**Read more:** [32 · Databases](../../topics/32-databases-data-reliability/README.md) · [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md)

### 131. How do you test disaster recovery?

**What they are checking:** evidence instead of assumptions.

- Agree on RTO and RPO for each service with the business.
- Restore from backups regularly into an isolated environment. Measure how long the restore takes and how much data is lost, and check that the data is correct, not only that the job succeeded.
- Practice failovers in game days, starting small and widening the scope.
- Include the easily forgotten dependencies: DNS, IAM, secrets, certificates, and access to the runbooks themselves.
- Record the results and fix the gaps.

A backup you have never restored is a hope, not a plan.

**Read more:** [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md) · [47 · Storage and backup](../../topics/47-storage-backup/README.md) · [Backup and restore runbook](../../runbooks/backup-restore.md)

### 132. Monitoring or observability: what signals would you collect for a new service?

**What they are checking:** a complete and cost-aware telemetry plan.

Monitoring answers questions you know in advance with predefined checks. Observability lets you ask new questions about behavior you did not predict.

For a new service, collect:

- RED metrics per endpoint: rate, errors, and duration (as histograms).
- SLIs that match the SLOs.
- USE metrics for its resources: utilization, saturation, and errors.
- Structured logs that include trace IDs.
- Distributed traces through OpenTelemetry.
- Deployment and configuration-change events.
- Profiles for performance work.

Watch the number of label combinations (cardinality), because it drives cost.

**Read more:** [25 · Observability and OpenTelemetry](../../topics/25-observability-opentelemetry/README.md) · [26 · Prometheus and Grafana](../../topics/26-prometheus-grafana/README.md) · [27 · Logging, tracing, and profiling](../../topics/27-logging-tracing-profiling/README.md)

### 133. Pods report intermittent DNS timeouts. How do you investigate?

**What they are checking:** Kubernetes networking depth.

- **CoreDNS:** pod health, latency, errors, and CPU throttling.
- **Search-path amplification:** with `ndots:5`, a lookup of an external name first tries several cluster suffixes, multiplying the queries. Use fully qualified names (with a trailing dot) or lower `ndots`.
- **conntrack races** with UDP on some kernels drop packets and cause 5-second delays; NodeLocal DNSCache helps.
- **Network policies** must allow UDP and TCP port 53 to the DNS pods.
- **Upstream resolver** limits.

Tools: `dig` from a debug pod, CoreDNS metrics and logs, and `tcpdump` on the node.

**Read more:** [51 · Kubernetes networking](../../topics/51-kubernetes-networking/README.md) · [03 · Networking, DNS, and TLS](../../topics/03-networking-dns-tls/README.md)

### 134. When will autoscaling not save you during a traffic spike?

**What they are checking:** realistic expectations of automation.

- When the spike is faster than the scaling loop: metric collection, the autoscaler's decision, image pulls, pod startup, and new nodes can add up to minutes.
- When the bottleneck is a shared dependency (a database or third-party API): more pods only add load to it.
- When the application needs to warm up (caches, just-in-time compilation) or holds state.

Better options: pre-scale for known events, keep headroom, absorb bursts with queues, and use rate limiting and load shedding.

**Read more:** [53 · Autoscaling](../../topics/53-autoscaling/README.md) · [31 · Performance and capacity](../../topics/31-performance-capacity/README.md)

## Design and senior questions

### 135. How would you introduce SLOs in an organization that has none?

**What they are checking:** change management as well as technique.

1. Start with one or two critical user journeys of one important service.
2. Measure SLIs from data you already have, such as load balancer logs and metrics.
3. Set the first SLO close to current performance, then adjust it with the product owner.
4. Agree an error budget policy in advance: what happens when the budget is spent.
5. Replace noisy alerts with burn-rate alerts.
6. Review monthly, and spread to other services using templates.

Success means SLOs change decisions about priorities, not just that dashboards exist.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md)

### 136. Design failover across regions for a stateful service. What are the hard parts?

**What they are checking:** awareness of the real failure modes.

- **Data:** asynchronous replication loses some data (RPO above zero); synchronous replication across regions slows every write.
- **The decision:** automatic failover risks flapping and split-brain; manual failover is slower. Use fencing so only one region accepts writes.
- **Traffic:** DNS TTLs and client caching delay the switch; global load balancers switch faster.
- **Capacity:** the surviving region must carry the full load, including cloud quotas.
- **Hidden regional dependencies:** identity, secrets, CI/CD, and control planes.
- **Failback**, and testing all of this regularly.

Active-active only makes sense when the data model handles writes in two places, through partitioning or conflict resolution.

**Read more:** [46 · Multi-region and edge](../../topics/46-multiregion-edge/README.md) · [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md) · [32 · Databases](../../topics/32-databases-data-reliability/README.md)

### 137. How do you balance feature work and reliability with product teams?

**What they are checking:** using agreed data instead of opinions.

Use the error budget as a shared rule agreed in advance. While budget remains, teams ship freely. When it is spent, the agreed policy shifts priority to reliability work until the service is back within its SLO. Support this with production readiness reviews for new services and reliability data in planning meetings. Arguments about opinions become decisions based on numbers both sides accepted.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md)

### 138. How would you reduce time to recover across many services?

**What they are checking:** a systematic approach to each part of recovery.

| Phase | Improvements |
|---|---|
| Detect | SLO-based alerts routed to the owning team |
| Diagnose | Consistent telemetry, a service catalog with owners and dependencies, runbooks, and traces |
| Mitigate | One-command rollback, feature flags, and failover automation |
| Practice | Game days and on-call training |

Look at the distribution of recovery times, not only the average, because a few long incidents dominate.

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md) · [44 · Troubleshooting](../../topics/44-troubleshooting-method/README.md) · [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md)

## Behavioral questions

### 139. Tell me about the hardest incident you were involved in.

**What they are checking:** your role, judgment under pressure, communication, and learning.

Describe the impact, your role, how you formed and tested hypotheses, the key decisions and trade-offs (for example, rolling back versus fixing forward), how you communicated, and what changed afterwards. Use a real incident, or a lab or game day clearly labeled as one.

### 140. How would you deal with on-call burnout in your team?

**What they are checking:** caring for people with data and engineering.

Measure the load: pages per shift, night pages, and time spent on interruptions. Remove noisy and non-actionable alerts, then fix the most common causes of pages. Make rotations fair and large enough (often six to eight people per rotation), with clean handoffs and follow-the-sun coverage where possible. Give recovery time after bad nights, and use the error budget policy to send reliability work back to the teams that own the services.

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md)

## Practical exercises

| Exercise | A good result shows | Practice with |
|---|---|---|
| Write SLIs, SLOs, and burn-rate alerts for a service | Clear definitions of good and valid events, correct arithmetic, tested alert rules | [Project 6](../../projects/06-slo-incident/README.md); [chapter 28](../../topics/28-sre-slos-error-budgets/README.md) labs 1–4 |
| Diagnose a slow host from command output | USE method, PSI, and a conclusion backed by numbers | [Chapter 59](../../topics/59-linux-performance-tuning/README.md) labs 1–4 |
| Lead an incident simulation as commander | Roles, regular updates, mitigation first, a decision log | [Scenario drills](../scenarios.md); [chapter 29](../../topics/29-incidents-oncall/README.md) labs 2 and 7 |
| Estimate capacity from load-test data | The knee of the latency curve, headroom for failure, dependency limits | [Chapter 31](../../topics/31-performance-capacity/README.md) labs 3–4 |
| Restore a backup and measure RTO and RPO | A verified restore with measured time and data loss | [Project 7](../../projects/07-backup-restore/README.md) |
| Write a postmortem from a timeline | Blameless language, contributing factors, specific owned actions | [Postmortem template](../../templates/postmortem.md); [chapter 29](../../topics/29-incidents-oncall/README.md) lab 5 |

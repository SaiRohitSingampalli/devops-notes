# Resilience, disaster recovery, and chaos engineering

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Failure domains, data ownership, and incident response.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Define recovery in business terms

Resilience is the ability to continue or recover useful service under disruption. High availability addresses some failures during normal operation. Disaster recovery addresses larger loss scenarios. Backups preserve recoverable data. These overlap but are not substitutes.

**RTO** is the targeted time to restore the required service level. **RPO** is the targeted maximum data-loss interval. Measure them from agreed business boundaries, including detection, decision, provisioning, restoration, validation, and traffic return.

## Recovery strategies

| Strategy | Typical tradeoff |
|---|---|
| Backup and restore | Lower standing cost, more recovery work and time |
| Pilot light | Core recovery components retained; remaining capacity must be created |
| Warm standby | Reduced but usable alternate environment; scaling still required |
| Active/passive | Standby ready for failover with controlled writer ownership |
| Active/active | More traffic capacity and complexity, especially for writes |

These are patterns, not guaranteed recovery times. Data volume, quotas, keys, operator access, and dependency recovery determine the actual result.

## Dependency-aware recovery

Inventory DNS, identity, keys, artifact registry, IaC state, source repositories, telemetry, external APIs, and network connectivity. A recovery environment that depends entirely on the failed region may exist only on paper.

Define write ownership and fencing before failover. Two writers believing they are primary can corrupt business state. Failback deserves its own procedure: reconcile data, validate the recovered site, switch authority, and monitor. It is not simply reversing a DNS record.

## Backup verification

A completed backup job is evidence that a job completed. A restore test provides stronger evidence of recoverability. Restore into an isolated environment, validate data and application behavior, measure time, and confirm key access. Protect backups against unauthorized deletion and include retention and recovery obligations in the design.

Test different loss modes: instance loss, zone loss, region loss, accidental deletion, corrupted data, compromised credentials, and unavailable control plane. Replication can propagate corruption, so it cannot replace retained recovery points.

## Chaos engineering

Start with a hypothesis about steady-state behavior, a small blast radius, explicit abort conditions, and an owner able to stop the experiment. Inject one bounded failure in a disposable environment before considering controlled production experiments.

Examples include terminating one replica, adding dependency latency, exhausting a small quota, or making a telemetry backend unavailable. Observe user outcomes and recovery mechanisms. Random destruction without a hypothesis produces risk without clear learning.

## Graceful degradation

Decide which functions can be disabled or served with stale data while preserving critical work. Use bulkheads, bounded queues, deadlines, load shedding, and dependency isolation. A fallback must itself have capacity and correct semantics; it should not silently convert failed payments into apparent success.

## Practice and interview

Write a recovery plan for a service and database with a four-hour RTO and fifteen-minute RPO. Then identify the slowest dependency and revise the plan using measured restore evidence.

**Interview:** “We have multi-region replication, so we do not need backups.” Explain replicated deletion/corruption, historical recovery, identity compromise, and the difference between availability and recoverability.

## Official references and further study

- [AWS disaster-recovery guidance](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [Google SRE: testing for reliability](https://sre.google/sre-book/testing-reliability/)
- [Principles of Chaos Engineering](https://principlesofchaos.org/)
- [Google Cloud disaster recovery planning](https://cloud.google.com/architecture/dr-scenarios-planning-guide)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

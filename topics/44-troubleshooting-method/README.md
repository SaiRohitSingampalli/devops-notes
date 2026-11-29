# Troubleshooting methodology and diagnostic reasoning

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Linux, networking, observability, and application behavior.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Diagnosis is a sequence of falsifiable hypotheses

Start with the user-visible symptom, scope, time, and expected behavior. Compare affected and unaffected cases. Establish a baseline and recent changes. A tool is useful when its output can distinguish hypotheses, not because it produces an impressive amount of text.

Separate observation from interpretation. “Requests exceed ten seconds” is an observation. “The database is broken” is a hypothesis until supporting evidence connects it to the symptom.

## A repeatable loop

1. State the current leading hypothesis and alternatives.
2. Choose the smallest safe observation that separates them.
3. Collect evidence from the correct time, identity, namespace, and network location.
4. Update confidence and record contradictions.
5. Apply a bounded change only when it has a predicted effect.
6. Verify user impact and preserve the resulting evidence.

Maintain a timeline of changes. Parallel investigations need coordination so one person's experiment does not invalidate another's observations.

## Diagnostic layers

| Layer | Questions |
|---|---|
| Client | Correct endpoint, DNS, credentials, timeout, proxy? |
| Edge/network | Route, TLS, load balancing, policy, connection state? |
| Application | Version, config, threads, exceptions, queues? |
| Runtime/host | CPU, memory, disk, file descriptors, limits? |
| Dependency | Database locks, pool, upstream errors, quotas? |
| Control system | Deployment, autoscaling, identity, reconciliation? |

Investigate from the caller and from the service. A successful check inside the Pod does not prove the public request path works. A healthy host does not prove the process is healthy.

## Common symptom branches

**High latency:** separate queueing from execution, inspect percentiles and cohorts, compare dependencies, check resource limits and connection pools.

**Errors after deployment:** compare artifact/config identity, schema compatibility, startup/readiness, changed dependency behavior, and rollout distribution.

**Intermittent network failures:** inspect DNS answers, address family, NAT/port limits, connection reuse, route symmetry, and endpoint differences.

**Data mismatch:** identify the authoritative record, read consistency, replication lag, cache state, duplicate processing, and incomplete migration.

## Cognitive traps

A recent change is a strong lead, not proof. Correlation across metrics may reflect a common cause. Restarting can remove symptoms temporarily while destroying evidence. A dashboard's aggregation may hide one failing tenant or zone. Lack of logs may reflect a broken logging path.

Use negative evidence carefully: prove the diagnostic tool would have detected the condition before declaring it absent.

## Practice and interview

Choose a fault card from the interview scenarios. Spend five minutes asking questions before proposing a change. For each command, state what result would support or reject your hypothesis.

**Interview:** “What would you do first?” A strong answer usually establishes impact, scope, and evidence, then selects a safe diagnostic step. An immediate destructive command demonstrates confidence without enough context.

## Official references and further study

- [Google SRE: effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)
- [Kubernetes troubleshooting applications](https://kubernetes.io/docs/tasks/debug/debug-application/)
- [Linux pressure stall information](https://docs.kernel.org/accounting/psi.html)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

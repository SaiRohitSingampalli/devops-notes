# Migration, modernization, and decommissioning

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Architecture, data compatibility, deployment, and recovery.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Migration is a sequence of controlled state transitions

Begin with inventory, dependency discovery, business deadlines, data constraints, and operating ownership. Classify workloads by whether to retain, retire, rehost, replatform, refactor, or replace. These are options, not a mandatory maturity ladder.

A migration should have measurable success criteria: user behavior, performance, reliability, cost, access, data integrity, and supportability. “It runs in the new environment” is only one criterion.

## Plan by dependency and risk

Build a migration graph that includes data, identity, DNS, certificates, queues, batch jobs, vendor integrations, and deployment pipelines. Choose a pilot that is representative enough to teach useful lessons but small enough to recover safely.

Preserve a reversible path while uncertainty is high. Avoid combining a cloud move, language rewrite, database replacement, and organizational reorganization in one cutover unless constraints force it and the risk is explicitly managed.

## Data migration

1. Establish source of truth and consistency requirements.
2. Copy baseline data and verify schema/format compatibility.
3. Capture subsequent changes through a supported mechanism.
4. Compare counts, checksums, business invariants, and lag.
5. Define the write-freeze or authority-switch procedure.
6. Cut over, validate, and retain the agreed recovery window.
7. Reconcile residual changes and decommission safely.

Dual writes can fail independently. Change-data capture can lag or omit unsupported changes. A rollback after new writes may require reverse replication or reconciliation; switching traffic alone does not restore consistency.

## Application migration patterns

A strangler approach moves selected capabilities behind a stable interface over time. Compatibility adapters can reduce immediate coupling but should have ownership and retirement criteria. Shadow traffic helps compare behavior only when side effects and sensitive data are controlled.

Document version skew and mixed-environment operation. Test old and new clients, queue schemas, sessions, caches, and long-running jobs during overlap.

## Cutover and retirement

| Phase | Required evidence |
|---|---|
| Before | Capacity, access, backups, monitoring, rollback decision point |
| During | Named commander, change log, validation checkpoints |
| After | User metrics, data reconciliation, cost and support review |
| Retirement | No remaining dependencies, retention preserved, access revoked |

Decommission DNS entries, secrets, images, scheduled jobs, firewall rules, accounts, and billing resources deliberately. An unused system can still be an attack surface or a recurring bill.

## Practice and interview

Plan a database-backed service migration with a fifteen-minute cutover window. Identify which preparation must happen days earlier and the exact point after which rollback requires data reconciliation.

**Interview:** “We can migrate over the weekend.” Ask for dependency inventory, data volume, transfer rate, rehearsal results, staffing, validation, and business acceptance. Time on the calendar is not a migration plan.

## Official references and further study

- [Azure cloud migration guidance](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/migrate/)
- [AWS migration strategy guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/large-migration-guide/migration-strategies.html)
- [Azure strangler fig pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig)
- [Debezium documentation](https://debezium.io/documentation/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

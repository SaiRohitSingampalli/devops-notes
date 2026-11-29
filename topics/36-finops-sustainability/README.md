# FinOps, unit economics, and efficient engineering

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Cloud billing dimensions, capacity, and service ownership.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Cost is an engineering signal

FinOps connects technology spending to ownership and business value. A lower bill is not automatically a better outcome if revenue, reliability, or delivery suffers. A growing bill can be healthy when useful work grows faster than cost.

Start with allocation: account/project/subscription, team, product, environment, and shared services. Use tags and billing metadata, but account for untaggable charges and shared infrastructure. Explain allocation rules so teams can influence the costs assigned to them.

## Unit economics

A useful business unit might be a completed order, active tenant, exported report, or resolved support case. Define whether the numerator includes compute, data transfer, storage, telemetry, support, and shared platform costs. Keep the denominator's definition stable enough to compare over time.

Example: if a service costs 12,000 currency units per month and completes three million useful jobs, direct cost is 0.004 per job. This is an invented arithmetic example, not a price quote. Failed and retried work may consume cost without increasing useful output.

## Optimization order

1. Remove abandoned resources and obvious waste with owner confirmation.
2. Right-size using representative demand and failure headroom.
3. Improve application efficiency, caching, storage lifecycle, and data movement.
4. Adjust execution schedules and autoscaling where appropriate.
5. Consider pricing commitments only after demand and ownership are understood.

Buying commitments for waste can make it cheaper but harder to remove. Interruptible capacity fits workloads that tolerate interruption, checkpoint, and reschedule; it is not a free substitute for reliable capacity.

## Hidden costs and controls

| Cost source | Investigation |
|---|---|
| Cross-zone/region traffic | Chatty dependencies, replication, placement |
| Logging and metrics | Cardinality, debug storms, retention, indexing |
| Idle environments | Expiry, schedules, orphaned volumes and addresses |
| Managed databases | Instance sizing, storage, backups, replicas, I/O model |
| Build infrastructure | Queueing, caching, idle workers, duplicate pipelines |
| AI workloads | Tokens, retries, model choice, GPU utilization, data transfer |

Budgets and anomaly detection provide feedback. Verify whether any enforcement action actually exists; an alert is not inherently a hard spending limit. Cleanup automation needs identity, ownership, age checks, and protection for retained data.

## Sustainability

Resource efficiency can reduce energy use, but cost and carbon are not identical. Consider hardware utilization, workload timing, data movement, embodied impacts, and provider measurement methods. Do not claim a carbon reduction from a cost reduction alone.

Regional placement must still satisfy latency, data, reliability, and contractual requirements. Use measurements and clearly stated estimation boundaries for sustainability claims.

## Practice and interview

Create a cost model for the capstone with low, expected, and peak demand. List the largest uncertain inputs and re-check current regional pricing before provisioning.

**Interview:** “Cut infrastructure cost by 30% next month.” Establish baseline, owners, unit economics, commitments, and reliability constraints. Propose ranked changes with expected savings, validation, and rollback rather than indiscriminate resource reduction.

## Official references and further study

- [FinOps Framework](https://www.finops.org/framework/)
- [FinOps unit economics](https://www.finops.org/framework/capabilities/unit-economics/)
- [FinOps allocation](https://framework.finops.org/framework/capabilities/allocation/)
- [Green Software Foundation SCI specification](https://sci.greensoftware.foundation/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

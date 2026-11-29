# DataOps, ETL/ELT, orchestration, and data contracts

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Databases, messaging, testing, and service objectives.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Treat data products as operated systems

Data pipelines ingest, transform, validate, and publish information for applications, analytics, or models. Their reliability depends on freshness, completeness, correctness, lineage, and access—not simply whether a scheduled job exited successfully.

ETL transforms before loading into a target; ELT loads before transforming there. Batch and streaming pipelines have different time, state, and replay models. Choose based on latency needs, data volume, cost, and operating capability.

## Orchestration and task design

An orchestrator such as Airflow schedules and tracks dependencies; it is not automatically the compute engine for every transformation. Define task inputs and outputs explicitly. Prefer repeatable operations over reading “whatever is latest” during a retry.

Use a stable data interval or partition identifier. Publish completed output atomically where possible. A task that writes half a partition and fails should not leave downstream consumers believing the partition is complete. Make backfills and normal runs coexist without duplicate or conflicting output.

## Data contracts and testing

| Property | Example check |
|---|---|
| Schema | Required columns, types, permitted evolution |
| Uniqueness | Business key occurs at most once where required |
| Completeness | Expected partitions and required fields exist |
| Referential integrity | Relationships point to valid records |
| Freshness | Latest usable data is within the agreed delay |
| Business correctness | Totals and domain invariants reconcile |

Tools such as dbt support transformation and data-testing workflows. A passing test suite only covers declared assertions. Add checks for real business invariants and suspicious distribution changes, with owners for investigation.

## Streaming semantics

Distinguish event time from processing time. Late and out-of-order events require a windowing and correction policy. Watermarks are progress estimates within a system's model, not proof that no late data can arrive.

Stateful stream processors need checkpoints, compatible state evolution, replay strategy, and capacity to catch up. An exactly-once processing claim still has a defined source/sink boundary.

## Operations and governance

Monitor freshness, failed partitions, backlog, retry volume, data-quality failures, scheduler health, and cost. Preserve lineage connecting source version, transformation version, run, and output. Apply least-privilege access and deletion/retention policies through derived datasets, not only the original source.

Backfills can overload databases or produce large bills. Bound concurrency, estimate volume, isolate workload where possible, and verify output incrementally. Treat a major backfill like a production change.

## Practice and interview

Design a daily revenue pipeline that handles late refunds and corrected orders. Define the business date, correction window, reconciliation, replay, and freshness SLO.

**Interview:** “All DAG tasks are green, but the report is wrong.” Inspect source freshness, wrong partitions, schema drift, silent filtering, duplicate inputs, business logic, and whether the success criteria measure usable data.

## Official references and further study

- [Airflow best practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html)
- [dbt data tests](https://docs.getdbt.com/docs/build/data-tests)
- [Apache Flink concepts](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/overview/)
- [OpenLineage documentation](https://openlineage.io/docs/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

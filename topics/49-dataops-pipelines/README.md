# 49 · DataOps, ETL/ELT, orchestration, and data contracts

[Index](../../README.md) · [← 48 HTTP and APIs](../48-http-api-reliability/README.md) · [50 On-prem, virtualization, Windows →](../50-onprem-virtualization-windows/README.md)

> **In short:** Data pipelines move and transform data for analytics, applications, and machine learning, and they fail in quieter ways than services: everything is green while the numbers are wrong. This chapter covers data reliability dimensions, pipeline architectures (ETL, ELT, batch, streaming, lakehouses), orchestration, idempotent tasks and backfills, data quality tests and data contracts, streaming time semantics, observability and data SLOs, running data infrastructure, CI/CD for data, governance and privacy, and data incidents.

**Before you start:** Databases (chapter 32) and distributed messaging (chapter 33). Python and SQL basics (chapter 05).  
**Related topics:** [13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [32 Databases and caching](../32-databases-data-reliability/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [39 Testing](../39-testing-quality/README.md) · [40 MLOps and LLMOps](../40-mlops-llmops-gpu/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [58 Compliance](../58-compliance-audit-evidence/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Optional | Deploying data pipelines |
| SRE | Optional | Data pipeline reliability and freshness |
| Platform engineer | Useful | Data platform tooling |

## Contents

- [1. Data pipelines are operated systems](#1-data-pipelines-are-operated-systems)
- [2. Pipeline architectures](#2-pipeline-architectures)
- [3. Orchestration](#3-orchestration)
- [4. Idempotent tasks, atomic publishing, and backfills](#4-idempotent-tasks-atomic-publishing-and-backfills)
- [5. Data quality tests](#5-data-quality-tests)
- [6. Data contracts](#6-data-contracts)
- [7. Streaming: time, lateness, and state](#7-streaming-time-lateness-and-state)
- [8. Observability and data SLOs](#8-observability-and-data-slos)
- [9. Running data infrastructure](#9-running-data-infrastructure)
- [10. CI/CD for data](#10-cicd-for-data)
- [11. Governance and privacy](#11-governance-and-privacy)
- [12. Data platforms and data incidents (for senior engineers)](#12-data-platforms-and-data-incidents-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain data reliability and architectures. Sections 3–4 cover orchestration, idempotency, and backfills. Sections 5–6 cover data quality and contracts. Section 7 covers streaming. Sections 8–11 cover observability, infrastructure, CI/CD, and governance. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. Data pipelines are operated systems

**What they are.** Pipelines ingest data from sources (application databases, events, files, third-party APIs), transform it, check it, and publish it for consumers: dashboards, finance reports, machine learning features, and applications.

**Why they fail quietly.** A service outage is loud. A pipeline that loads yesterday's file twice, filters out a new product category, or misses a late batch produces **wrong numbers with every job green**. Reliability must be measured on the data, not just the jobs.

| Dimension | Question | Example signal |
|---|---|---|
| Freshness | Is the latest data recent enough? | Newest partition or event time versus now |
| Completeness | Is all expected data there? | Row counts versus source, missing partitions |
| Correctness | Are values right? | Business invariants, reconciliations, test results |
| Consistency | Do related datasets agree? | Totals match across tables |
| Uniqueness | No duplicates? | Duplicate business keys |
| Lineage | Where did it come from and what uses it? | Lineage graph per dataset |
| Access | Can the right people use it, and only them? | Permissions, masking |

## 2. Pipeline architectures

| Pattern | How | Good for |
|---|---|---|
| **ETL** (extract, transform, load) | Transform before loading into the target | Strict target schemas, sensitive data that must be cleaned before landing |
| **ELT** (extract, load, transform) | Load raw data, transform inside the warehouse with SQL | Modern cloud warehouses; flexible reprocessing from raw data |
| **Batch** | Process data in scheduled chunks (hourly, daily partitions) | Reporting, finance, most analytics |
| **Streaming** | Process events continuously as they arrive | Low-latency features, fraud detection, live dashboards |
| **Change data capture (CDC)** | Stream database changes from transaction logs (chapter 42) | Keeping analytics copies in sync without heavy queries on production |

### A typical modern data platform

```mermaid
flowchart LR
  S1[(App databases)] -->|CDC| I[Ingestion]
  S2[Event streams] --> I
  S3[SaaS APIs and files] --> I
  I --> RAW[(Raw zone: object storage or warehouse)]
  RAW --> T[Transformations: SQL models, Spark jobs]
  T --> CUR[(Curated tables: tested, documented)]
  CUR --> BI[Dashboards and reports]
  CUR --> ML[ML features]
  CUR --> APP[Applications via reverse ETL or APIs]
```

| Layer | Examples |
|---|---|
| Ingestion | Kafka Connect, Debezium, Airbyte, Fivetran, cloud data transfer services |
| Storage | Warehouses (BigQuery, Snowflake, Redshift, Azure Synapse or Fabric) or lakehouses: open table formats (Apache Iceberg, Delta Lake) on object storage |
| Processing | SQL in the warehouse, dbt, Apache Spark, Apache Flink for streams |
| Orchestration | Apache Airflow, Dagster, Prefect, Argo Workflows, managed services (section 3) |
| Quality and metadata | dbt tests, Great Expectations, Soda; catalogs and lineage (OpenLineage, DataHub, OpenMetadata) |

**Open table formats** (Iceberg, Delta Lake) add transactions, schema evolution, and time travel (reading a table as of an earlier version) to files in object storage. Time travel is valuable for debugging and recovery, within its retention settings.

## 3. Orchestration

An orchestrator schedules tasks, tracks dependencies, retries failures, and records history. It is **not** the compute engine for every transformation: heavy work runs in the warehouse, Spark, or containers, and the orchestrator coordinates.

| Concept | Meaning |
|---|---|
| DAG | A directed acyclic graph of tasks with dependencies |
| Logical date or data interval | The period of data a run is responsible for (for example "orders of 2026-12-01"), distinct from when it actually runs |
| Schedule | When runs are created (cron or data-driven triggers) |
| Catchup and backfill | Creating runs for past intervals |
| Retries | Automatic re-execution of failed tasks: tasks must be idempotent (section 4) |
| Concurrency limits | Pools and maximum active runs, protecting sources and warehouses |
| Sensors and data-aware triggers | Wait for or react to upstream data becoming available |

| Tool | Notes |
|---|---|
| Apache Airflow | Most widely used; Python DAGs; Airflow 3 (2025) added data assets, DAG versioning, and a new task execution interface; managed as Cloud Composer, Amazon MWAA, and others |
| Dagster | Asset-centric: you define data assets and their dependencies |
| Prefect | Python-native flows with a managed control plane option |
| Argo Workflows | Kubernetes-native workflows of containers |
| Cloud services | AWS Step Functions, Azure Data Factory, Google Cloud Workflows |

```python
"""Daily revenue pipeline (Airflow 3 Task SDK; Airflow 2 uses `from airflow.decorators import dag, task`)."""
from datetime import datetime, timedelta

from airflow.sdk import dag, task


@dag(
    schedule="0 3 * * *",                 # 03:00 UTC, after the source's nightly export
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=10)},
    tags=["finance", "tier-1"],
)
def daily_revenue():
    @task
    def extract(ds=None):
        # Read exactly the source partition for the logical date, never "whatever is latest".
        return f"s3://raw/orders/dt={ds}/"

    @task
    def load_partition(path: str, ds=None):
        # Replace the partition for ds in one transaction (see the idempotency lab).
        ...

    @task
    def check_quality(ds=None):
        # Fail the run if row counts, uniqueness, or totals look wrong; nothing is published.
        ...

    @task
    def publish(ds=None):
        # Swap the checked partition into the table consumers read (write-audit-publish).
        ...

    path = extract()
    load_partition(path) >> check_quality() >> publish()


daily_revenue()
```

## 4. Idempotent tasks, atomic publishing, and backfills

### Idempotency

A task is idempotent when running it twice for the same interval gives the same result. Retries, reruns, and backfills all depend on it.

```python
"""Why pipeline tasks must be idempotent: rerunning a day's load must not duplicate data.

The append version adds rows every time it runs. The idempotent version replaces the
whole partition for the run's logical date inside one transaction, so reruns and
backfills give the same result. SQLite stands in for the warehouse.
"""
import sqlite3

SOURCE = {  # orders by business date, as the source system reports them
    "2026-12-01": [("A-1", 30), ("A-2", 45)],
    "2026-12-02": [("A-3", 20), ("A-4", 15), ("A-5", 50)],
}

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE daily_orders (ds TEXT, order_id TEXT, amount INTEGER)")


def load_append(ds):
    db.executemany("INSERT INTO daily_orders VALUES (?, ?, ?)",
                   [(ds, oid, amt) for oid, amt in SOURCE[ds]])
    db.commit()


def load_idempotent(ds):
    with db:  # one transaction: readers never see a half-written partition
        db.execute("DELETE FROM daily_orders WHERE ds = ?", (ds,))
        db.executemany("INSERT INTO daily_orders VALUES (?, ?, ?)",
                       [(ds, oid, amt) for oid, amt in SOURCE[ds]])


def revenue():
    return dict(db.execute("SELECT ds, SUM(amount) FROM daily_orders GROUP BY ds ORDER BY ds"))


for name, load in (("append", load_append), ("idempotent", load_idempotent)):
    db.execute("DELETE FROM daily_orders")
    load("2026-12-01")
    load("2026-12-02")
    load("2026-12-02")              # a retry after a timeout, or a backfill of the same day
    print(f"{name:<11} revenue per day: {revenue()}")
```

The append version reports 170 for December 2 after a retry (double counting); the idempotent version reports the correct 85.

| Practice | Why |
|---|---|
| Process a fixed **data interval** or partition | Reruns read the same input, not "latest" |
| **Replace** the output partition (overwrite, `MERGE`, delete and insert in one transaction) | No duplicates on rerun |
| Deterministic transformations | Same input, same output; no `now()` inside the logic |
| Record the source version or snapshot used | Reproducibility and debugging |

### Write, audit, publish

Write new data to a staging location, **audit** it with quality checks, and only then **publish** it atomically (swap a partition, fast-forward a branch in Iceberg, rename a table). Consumers never see half-written or failed data.

### Backfills are production changes

Reprocessing months of data can overload source databases, saturate the warehouse, cost a lot, and overwrite good data with bad if the logic is wrong.

- Estimate volume and cost first (chapter 36); bound concurrency.
- Run on isolated compute or off-peak.
- Backfill a small range first and compare with the existing output.
- Keep the previous output (time travel or a copy) until the new output is verified.
- Announce it to consumers; numbers may change.

## 5. Data quality tests

| Property | Example check |
|---|---|
| Schema | Required columns exist with expected types |
| Uniqueness | `order_id` appears once |
| Not null | Required fields are present |
| Accepted values | `status` is one of a known set |
| Referential integrity | Every `customer_id` exists in the customers table |
| Completeness | All expected partitions exist; row count within the expected range versus the source |
| Freshness | Newest record younger than the agreed delay |
| Business invariants | Order totals equal the sum of line items; daily revenue reconciles with the payments system |
| Distribution | Sudden shifts in volume, null rates, or value distributions |

```yaml
# dbt tests on a model (data_tests is the current key; check your dbt version's syntax)
version: 2
models:
  - name: fct_orders
    description: One row per completed order
    columns:
      - name: order_id
        data_tests:
          - unique
          - not_null
      - name: status
        data_tests:
          - accepted_values:
              values: ['completed', 'refunded', 'partially_refunded']
      - name: customer_id
        data_tests:
          - relationships:
              to: ref('dim_customers')
              field: customer_id
```

**Tests only cover what you declare.** Add checks for real business invariants and reconciliations with source systems, give each test an owner, and decide which failures **block publishing** (section 4) and which only warn.

## 6. Data contracts

A **data contract** is an agreement between a data producer (often an application team) and its consumers about a dataset or event stream.

| Contract element | Example |
|---|---|
| Schema | Fields, types, required or optional |
| Semantics | "`amount` is in minor units (cents), including tax" |
| Quality guarantees | No duplicate `order_id`; `status` values from a known set |
| Freshness and availability | "Available by 04:00 UTC daily"; events within 5 minutes |
| Change policy | Compatible changes allowed; breaking changes need a new version and notice (chapter 39) |
| Ownership | Producing team, contact, and support hours |
| Classification | Contains personal data? Retention and access rules |

**Enforce contracts in CI and at ingestion:** schema compatibility checks on producer pull requests, schema registries for events (chapter 33), and contract enforcement in transformation tools (for example dbt model contracts). Most data incidents start with an **upstream change the producer did not know mattered**; contracts make that dependency visible.

## 7. Streaming: time, lateness, and state

| Concept | Meaning |
|---|---|
| Event time | When the thing happened (the order was placed) |
| Processing time | When the pipeline saw it |
| Windows | Tumbling (fixed, non-overlapping), sliding (overlapping), session (activity-based) |
| Watermark | The system's estimate that all events up to time T have arrived: a heuristic, not a guarantee |
| Allowed lateness | How long after the watermark passes a window it still accepts late events |
| State and checkpoints | Stream processors keep state (counts, joins) and checkpoint it to recover after failures |

```python
"""Event time versus processing time: counting orders per minute when events arrive late.

A watermark says "we believe all events up to time T have arrived". Windows close when
the watermark passes their end plus the allowed lateness; events arriving after that
are late and must go to a correction path, not be silently dropped.
"""
from collections import defaultdict

ALLOWED_LATENESS_S = 30
# (event_time_s, arrival_time_s): when the order happened vs when the pipeline saw it
EVENTS = [(5, 6), (20, 21), (58, 61), (65, 66), (70, 72), (40, 75), (110, 111), (50, 130), (125, 126)]

counts = defaultdict(int)
closed = set()
corrections = []
watermark = 0
for event_time, arrival in sorted(EVENTS, key=lambda e: e[1]):     # processing order = arrival
    watermark = max(watermark, arrival - 10)                        # assume up to 10 s of delay
    window = event_time // 60 * 60
    if window in closed:
        corrections.append((window, event_time, arrival))           # too late: send to corrections
    else:
        counts[window] += 1
    for start in list(counts):
        if start not in closed and watermark >= start + 60 + ALLOWED_LATENESS_S:
            closed.add(start)
            print(f"window {start:>3}-{start + 59:<3}s closed at watermark {watermark:>3}s "
                  f"with {counts[start]} orders")

print("windows still open (waiting for the watermark):",
      {start: n for start, n in counts.items() if start not in closed})
print("late events routed to the correction path:", corrections)
print("processing-time counts would have put the 40 s and 50 s orders in later minutes")
```

The first minute closes with 4 orders, including one that arrived 35 seconds late but within the allowed lateness; the order from second 50 that arrived at second 130 is too late and goes to the correction path. **Decide a policy for late data** (drop with a metric, update earlier results, or publish corrections in a later batch) and document it in the data contract.

**Exactly-once** claims in stream processing hold within a defined boundary (for example Kafka with transactions and a transactional or idempotent sink). Outside that boundary, design idempotent sinks (chapter 33).

## 8. Observability and data SLOs

| Signal | Example |
|---|---|
| Freshness | Age of the newest usable data per table; alert when beyond the contract |
| Volume | Rows per partition versus history; sudden drops or spikes |
| Quality test results | Failures per dataset, by severity |
| Schema changes | Unexpected columns added, removed, or retyped upstream |
| Pipeline health | Task failures, retries, durations, queue time in the orchestrator |
| Streaming lag | Consumer lag in time, not just messages (chapter 33) |
| Cost | Warehouse spend per pipeline and per consumer (chapter 36) |

**Data SLOs** turn these into promises consumers can rely on (chapter 28):

```text
SLO: finance.daily_revenue for day D is published and passes all blocking tests by 06:00 UTC on D+1,
     on at least 99% of days in a quarter.
SLI: fraction of days where the partition was published and tests passed before 06:00 UTC.
```

**Lineage** (for example OpenLineage events collected by Marquez, DataHub, or OpenMetadata) answers "which dashboards break if this table is late?" and "which source caused this bad number?" during incidents.

## 9. Running data infrastructure

| Component | Operational concerns |
|---|---|
| Orchestrator (for example Airflow) | Scheduler high availability, metadata database backups and maintenance, worker scaling (Kubernetes or Celery executors), secrets backends, upgrades |
| Spark and Flink on Kubernetes | Operators, resource requests, spot capacity with checkpoints, shuffle storage |
| Warehouses | Workload isolation (separate compute for ETL, BI, and ad hoc queries), auto-suspend, query cost controls, slot or credit budgets |
| Object storage lakes | Small-file problems (compaction), table maintenance (expiring snapshots, removing orphan files), lifecycle rules (chapter 47) |
| Streaming platforms | Partition planning, retention, consumer lag, broker upgrades (chapter 33) |

## 10. CI/CD for data

| Practice | How |
|---|---|
| Version everything | SQL models, DAGs, schemas, and tests in Git (chapter 04) |
| Test in CI | Compile and run changed models and their tests against a development dataset; "slim CI" builds only what changed and its dependents |
| Data diffs | Compare the output of the changed model with production before merging |
| Separate environments | Development and CI write to their own schemas; zero-copy clones in some warehouses make this cheap |
| Deploy like code | Pull request review, automated deployment of DAGs and models, rollback by reverting (chapter 13) |
| Protect production data | CI and developers cannot write to production schemas |

## 11. Governance and privacy

| Area | Practice |
|---|---|
| Classification | Tag columns with personal or sensitive data; propagate tags through lineage |
| Access control | Role-based access, row-level and column-level security, masking for sensitive fields |
| Retention and deletion | Apply retention and deletion requests to **derived datasets too**, not just the source (chapter 47) |
| Audit | Log who accessed sensitive data |
| Minimization | Do not copy personal data into analytics unless needed; aggregate or pseudonymize |
| Residency | Pipelines must keep data in permitted regions, including temporary and staging locations (chapter 46) |

## 12. Data platforms and data incidents (for senior engineers)

| Topic | Guidance |
|---|---|
| Ownership | Every dataset has an owner; producers own their published data products and contracts |
| Platform | A paved road for pipelines: orchestration, templates with tests and lineage, CI for data, catalogs, and access management (chapter 34) |
| Tiering | Tier-1 datasets (finance, regulatory, customer-facing) get contracts, SLOs, blocking tests, and on-call; others get lighter controls |
| Data incidents | Treat wrong published data like an outage: declare, contain (stop publishing, flag dashboards), notify consumers, fix, backfill, and run a postmortem (chapter 29) |
| Change management | Upstream schema changes go through contracts and compatibility checks, so producers know who depends on them |
| Cost governance | Cost per pipeline and per consumer; budgets and anomaly alerts for warehouse spend |
| Data mesh ideas | Domain teams own data products with platform support and federated governance; adopt the ideas that fit your size |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| All tasks green, report wrong | Wrong partition read, upstream schema change, silent filtering, duplicate input, changed business logic | Check freshness and row counts per partition, lineage to the source, recent changes; add invariant tests |
| Duplicated rows after a retry | Non-idempotent appends | Replace partitions; `MERGE` on business keys |
| Dashboard shows yesterday's data | Pipeline late or failed; dashboard cache | Freshness alerts; check the orchestrator and upstream arrival |
| Sudden drop in row counts | Source outage, filter change, schema change, late upstream delivery | Compare with source counts; volume anomaly checks; contracts with producers |
| Backfill overloaded the source database | Unbounded concurrency on production sources | Read from replicas or CDC copies; concurrency limits; off-peak scheduling |
| Streaming counts differ from batch counts | Late events, processing-time windows, duplicates | Event-time windows, lateness policy, reconciliation jobs |
| Warehouse bill spiked | Full scans, a backfill, runaway ad hoc queries, missing partition filters | Query cost monitoring, partitioning and clustering, budgets and limits |
| Scheduler slow or tasks stuck queued | Metadata database overloaded, too many DAGs or tasks, worker shortage | Database maintenance, scheduler tuning, executor scaling |

## 14. Practice labs

### Lab 1: idempotent loads (basic)

Run the idempotency script in section 4. Add a corrected order for December 1 to the source (an amount change), rerun only December 1, and verify the result. Then implement the same load with a `MERGE`-style upsert on `order_id` and compare.

### Lab 2: late data (basic)

Run the streaming script in section 7. Change the allowed lateness to 90 seconds and see which events are counted on time, then design a correction job that updates closed windows from the correction path.

### Lab 3: an Airflow pipeline (intermediate)

Run Airflow locally (the official Docker Compose setup or a standalone install) and implement the daily revenue DAG from section 3 with SQLite or PostgreSQL. Trigger a backfill for three days, rerun one day, and confirm no duplicates.

### Lab 4: dbt tests (intermediate)

Create a small dbt project on DuckDB or PostgreSQL with `stg_orders`, `dim_customers`, and `fct_orders`. Add the tests from section 5 plus one custom business invariant test, break the data in three ways, and confirm each break is caught.

### Lab 5: write-audit-publish (intermediate)

Implement write-audit-publish with two tables: load into a staging table, run checks, and swap into the published table only if checks pass. Show that a failed check leaves consumers seeing the previous good data.

### Lab 6: freshness SLO (advanced)

Define a freshness SLO for a daily table, emit a metric with the age of the newest partition, and create a Prometheus alert and dashboard (chapters 26 and 28). Simulate a late run and watch the alert fire.

### Lab 7: a data contract in CI (advanced)

Write a contract (schema, semantics, freshness) for an `orders` event, and a CI check in the producer repository that fails when a pull request makes a breaking change to the event schema (chapter 39's compatibility checker is a starting point).

### Lab 8: a data incident playbook (senior)

Write the incident playbook for "a tier-1 finance table published wrong numbers": detection signals, severity levels, containment, consumer communication, correction and backfill, verification, and postmortem questions.

## 15. Interview questions

<details><summary><b>1. (Basic) What is the difference between ETL and ELT?</b></summary>

ETL transforms data before loading it into the target; ELT loads raw data first and transforms it inside the warehouse. ELT is common with cloud warehouses because raw data stays available for reprocessing; ETL suits strict targets or data that must be cleaned before landing.

</details>

<details><summary><b>2. (Basic) All DAG tasks are green, but the report is wrong. Where do you look?</b></summary>

Source freshness and completeness, the partition each task actually read, upstream schema changes, silent filtering, duplicated input after retries, and changed business logic. Then add checks that measure usable data rather than task success.

</details>

<details><summary><b>3. (Intermediate) Why must pipeline tasks be idempotent?</b></summary>

Retries, reruns, and backfills run tasks again for the same interval. Appending creates duplicates; replacing the partition for the run's data interval (or merging on business keys) in one transaction gives the same result every time.

</details>

<details><summary><b>4. (Intermediate) What is a data contract?</b></summary>

An agreement between a data producer and consumers on schema, semantics, quality guarantees, freshness, change policy, ownership, and classification, enforced through compatibility checks in CI, schema registries, and validation at ingestion.

</details>

<details><summary><b>5. (Intermediate) What is the difference between event time and processing time?</b></summary>

Event time is when something happened; processing time is when the pipeline handled it. Windowing by processing time misplaces late or delayed events; event-time windows with watermarks and an explicit lateness policy give correct results.

</details>

<details><summary><b>6. (Advanced) How do you run a large backfill safely?</b></summary>

Estimate volume and cost, bound concurrency, read from replicas or copies rather than production sources, start with a small range and compare outputs, keep previous outputs until verified, run off-peak or on isolated compute, and tell consumers.

</details>

<details><summary><b>7. (Advanced) How would you define an SLO for a data pipeline?</b></summary>

Pick a consumer-facing promise such as "day D's revenue table is published and passes blocking tests by 06:00 UTC on D+1 on 99% of days", measure it with a freshness and quality SLI, alert on violations, and use the error budget to prioritize reliability work.

</details>

<details><summary><b>8. (Senior) How should an organization handle data incidents?</b></summary>

Like service incidents: clear severity levels, owners, detection through freshness, volume, and quality signals, containment by stopping publication or flagging affected dashboards, communication with consumers, correction and backfill, verification, and blameless postmortems that fix contracts and tests.

</details>

## 16. Cheat sheet

| Topic | Remember |
|---|---|
| Reliability | Freshness, completeness, correctness, consistency, uniqueness, lineage, access |
| Tasks | Fixed data interval, replace output, deterministic logic |
| Publishing | Write → audit → publish atomically |
| Backfills | Estimate, bound, isolate, verify, keep previous output |
| Quality | Schema, unique, not null, accepted values, relationships, freshness, invariants, distributions |
| Contracts | Schema, semantics, guarantees, freshness, change policy, owner, classification |
| Streaming | Event time, watermarks, allowed lateness, correction path, checkpoints |
| SLOs | Freshness + passing tests by a deadline |
| Governance | Classification, access, masking, deletion through derived data |

## References

- [Apache Airflow: best practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html)
- [dbt: data tests](https://docs.getdbt.com/docs/build/data-tests)
- [dbt: model contracts](https://docs.getdbt.com/docs/mesh/govern/model-contracts)
- [Apache Flink: timely stream processing](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/)
- [Apache Iceberg documentation](https://iceberg.apache.org/docs/latest/)
- [OpenLineage documentation](https://openlineage.io/docs/)
- [Google SRE workbook: data processing pipelines](https://sre.google/workbook/data-processing/)

---

[Index](../../README.md) · [← 48 HTTP and APIs](../48-http-api-reliability/README.md) · [50 On-prem, virtualization, Windows →](../50-onprem-virtualization-windows/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

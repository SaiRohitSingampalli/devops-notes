# 32 · Databases, caching, and data reliability

[Index](../../README.md) · [← 31 Performance and capacity](../31-performance-capacity/README.md) · [33 Distributed systems and messaging →](../33-distributed-systems-messaging/README.md)

> **In short:** Data outlives every deployment, so databases need more care than stateless services. This chapter teaches how to choose a data store, the relational concepts operators need (indexes, query plans, transactions, isolation, MVCC, locks, constraints), connection management, monitoring databases, replication and failover, backups and point-in-time recovery, safe schema migrations, caching patterns and their failure modes, running Redis or Valkey, databases on Kubernetes, and offering data services to many teams.

**Before you start:** Linux basics (chapter 02), SQL basics, and resilience concepts (chapter 30). The labs use Python's built-in SQLite and optionally PostgreSQL in Docker.  
**Related topics:** [14 Release engineering](../14-release-engineering/README.md) · [19 AWS](../19-aws/README.md) · [20 Azure](../20-azure/README.md) · [21 Google Cloud](../21-google-cloud/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [49 DataOps](../49-dataops-pipelines/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Running managed databases and schema migrations |
| SRE | Core | Replication, failover, and data reliability |
| Platform engineer | Useful | Database and cache offerings for teams |

## Contents

- [1. Why data is different, and choosing a store](#1-why-data-is-different-and-choosing-a-store)
- [2. Relational essentials for operators](#2-relational-essentials-for-operators)
- [3. Connections](#3-connections)
- [4. Monitoring databases](#4-monitoring-databases)
- [5. Replication and failover](#5-replication-and-failover)
- [6. Backups and point-in-time recovery](#6-backups-and-point-in-time-recovery)
- [7. Safe schema migrations](#7-safe-schema-migrations)
- [8. Caching](#8-caching)
- [9. Running Redis or Valkey](#9-running-redis-or-valkey)
- [10. Databases on Kubernetes](#10-databases-on-kubernetes)
- [11. Data services for many teams (for senior engineers)](#11-data-services-for-many-teams-for-senior-engineers)
- [12. Troubleshooting guide](#12-troubleshooting-guide)
- [13. Practice labs](#13-practice-labs)
- [14. Interview questions](#14-interview-questions)
- [15. Cheat sheet](#15-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 explains why data is different and how to choose a store. Sections 2–4 teach the relational essentials, connections, and monitoring. Sections 5–7 cover replication, backups, and migrations. Sections 8–9 cover caching and Redis or Valkey. Section 10 covers databases on Kubernetes. Section 11 is for senior engineers. Sections 12–15 are for practice. PostgreSQL is used for examples; the ideas apply to other databases.

## 1. Why data is different, and choosing a store

A stateless service can be replaced in seconds. A database carries **correctness** (no lost or duplicated orders), **compatibility** (every running version of the application must understand the schema), **retention** (legal and business rules), and **recovery** (you must be able to restore it). Mistakes are often permanent.

### Kinds of data stores

| Type | Examples | Good for | Operational notes |
|---|---|---|---|
| Relational (SQL) | PostgreSQL, MySQL, SQL Server, Oracle | Transactions, relationships, flexible queries | Schema migrations, connection limits, vacuum and statistics |
| Distributed SQL | Spanner, CockroachDB, YugabyteDB, Aurora DSQL | Horizontal scale with SQL and strong consistency | Key design to avoid hotspots; cross-region latency |
| Key-value | DynamoDB, Redis/Valkey, etcd | Simple lookups at scale; caches; configuration | Access patterns designed up front |
| Document | MongoDB, Firestore, Cosmos DB | Flexible JSON documents per entity | Indexes and consistency settings per query |
| Wide-column | Cassandra, Bigtable, ScyllaDB | Huge write volumes, time-ordered data | Partition key design; tunable consistency |
| Time series | Prometheus, InfluxDB, TimescaleDB | Metrics and sensor data | Retention and downsampling |
| Search | Elasticsearch, OpenSearch | Full-text search and log analytics | Shard sizing; index lifecycle |
| Analytics (columnar) | BigQuery, Snowflake, ClickHouse, Redshift | Aggregations over huge data sets | Cost per query; not for transactions |

**"NoSQL" does not describe one behavior**: consistency, durability, and failure handling differ between products and even between settings of one product. Read the guarantees of the exact product and configuration you use.

**Managed or self-hosted?** Managed databases (RDS, Cloud SQL, Azure Database, Aurora, AlloyDB) handle patching, backups, and failover to a defined level; self-hosting gives control but requires deep expertise for replication, backups, upgrades, and tuning. Default to managed unless you have a reason and the people (chapter 18).

## 2. Relational essentials for operators

### Indexes and query plans

An **index** lets the database find rows without reading the whole table, at the cost of slower writes and extra storage. The **query plan** shows how the database will execute a query; `EXPLAIN ANALYZE` runs it and shows real timings.

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT count(*), sum(amount_cents)
FROM orders
WHERE customer_id = 123;
```

| In the plan | Meaning |
|---|---|
| `Seq Scan` | Reads the whole table: fine for small tables or most rows, slow for selective queries on big tables |
| `Index Scan` / `Index Only Scan` | Uses an index (only-scan answers from the index alone) |
| `Rows Removed by Filter` large | The query reads many rows to return few: a missing or unusable index |
| Estimated rows far from actual rows | Outdated statistics (`ANALYZE`) or skewed data |
| Nested loop over many rows | Often fine for few rows, slow for many: check join indexes |

Common reasons an index is not used: a function or type mismatch on the column (`lower(email)` without an expression index), a leading wildcard (`LIKE '%abc'`), low selectivity (the index would not help), or stale statistics.

### Transactions and isolation

**ACID**: Atomicity (all or nothing), Consistency (constraints hold), Isolation (concurrent transactions do not see each other's partial work, to a degree), Durability (committed data survives crashes).

| Isolation level | Prevents | Still allows | Default in |
|---|---|---|---|
| Read committed | Dirty reads | Non-repeatable reads, phantoms, lost updates in read-modify-write code | PostgreSQL, SQL Server, Oracle |
| Repeatable read | Non-repeatable reads (and phantoms in PostgreSQL) | Write skew | MySQL InnoDB |
| Serializable | All of the above | Transactions may fail and must be retried | Opt-in |

Isolation levels are implemented differently per database; read your database's documentation for exact behavior.

**Enforce invariants in the database.** "Check whether the email exists, then insert" in application code races when two requests arrive together. A `UNIQUE` constraint (or a check constraint, a foreign key, or a serializable transaction) makes the database enforce it. Retry a failed transaction only when the error is retryable (a serialization failure or deadlock) and the operation is idempotent.

### MVCC, vacuum, and bloat (PostgreSQL)

PostgreSQL keeps old row versions so readers do not block writers (multi-version concurrency control). **Autovacuum** cleans dead versions later. Long-running transactions prevent cleanup, causing **bloat** (tables and indexes larger than their data) and, in extreme neglect, transaction ID wraparound protection that stops writes. Watch dead tuples, autovacuum activity, and the oldest open transaction.

### Locks

Writes take row locks; some schema changes take table locks. A long transaction holding a lock blocks others; worse, a migration **waiting** for a table lock blocks every query queued behind it. Find who blocks whom:

```sql
SELECT pid,
       pg_blocking_pids(pid) AS blocked_by,
       now() - xact_start AS transaction_age,
       state,
       left(query, 60) AS query
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0;
```

## 3. Connections

Every database connection costs memory and a process or thread on the server, and databases have a maximum. Applications use **connection pools**.

**Size pools on purpose:** total connections = application replicas × pool size per replica (+ background jobs, migrations, administrators). With autoscaling, the maximum replica count matters: 40 pods × 20 connections = 800, which may exceed the database limit. Many fast queries need only a few connections (Little's Law, chapter 31).

| Tool | Purpose |
|---|---|
| Application pools (HikariCP, SQLAlchemy pool, pgx pool) | Reuse connections inside a process |
| **PgBouncer** (PostgreSQL), ProxySQL (MySQL), RDS Proxy | Shared pooling in front of the database; transaction pooling lets thousands of clients share a few server connections (with limits on session features) |

**Timeouts protect the database:**

```sql
SET statement_timeout = '5s';                    -- cancel runaway queries
SET lock_timeout = '3s';                         -- give up instead of queueing behind a lock
SET idle_in_transaction_session_timeout = '60s'; -- close sessions that hold a transaction open
```

Set them per role or per application in configuration, not only in one session.

## 4. Monitoring databases

| Signal | Possible meaning |
|---|---|
| Connections near the maximum | Pool sizing, leaks, autoscaling multiplying connections |
| Lock waits growing | Long transactions, conflicting updates, a migration waiting for a lock |
| Replication lag | Stale reads on replicas; data-loss window on failover |
| Write-ahead log (WAL) or archive backlog | Recovery point at risk; disk filling |
| Query latency change | Plan regression, missing index, data growth or skew, I/O limits |
| Storage growth | Retention not applied, bloat, unexpected write patterns |
| Cache hit ratio dropping | Working set outgrew memory |
| CPU, IOPS, or throughput at the limit | Instance or storage tier too small, or inefficient queries |

**PostgreSQL views worth knowing:**

```sql
-- What is running now, oldest transactions first
SELECT pid, now() - xact_start AS xact_age, state, wait_event_type, wait_event, left(query, 80)
FROM pg_stat_activity
WHERE state <> 'idle'
ORDER BY xact_age DESC NULLS LAST
LIMIT 10;
```

```sql
-- The queries using the most total time (requires the pg_stat_statements extension)
SELECT calls, round(total_exec_time) AS total_ms, round(mean_exec_time, 1) AS mean_ms, left(query, 80)
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;
```

```sql
-- Replication lag per replica, seen from the primary
SELECT application_name, state, replay_lag, write_lag, flush_lag
FROM pg_stat_replication;
```

```sql
-- Tables with many dead rows and when autovacuum last ran
SELECT relname, n_live_tup, n_dead_tup, last_autovacuum
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC
LIMIT 10;
```

A slow query is not always inefficient: it may be **waiting** on a lock held by another transaction. Check `wait_event_type` before tuning. Protect sensitive values when collecting query texts and plans.

## 5. Replication and failover

| Kind | How | Used for |
|---|---|---|
| Physical (streaming) replication | Replicas replay the primary's write-ahead log | High availability, read replicas |
| Logical replication | Row changes are published and applied selectively | Upgrades between major versions, partial copies, migrations |
| Synchronous | Commits wait for a replica to confirm | No acknowledged data lost on failover; higher write latency |
| Asynchronous | Replicas trail slightly | Fast writes; the lag is your potential data loss on failover |

### Read replicas and consistency

**"Read replicas make the system strongly consistent and faster."** Not quite: asynchronous replicas lag, so a user who just saved something may not see it if the next read goes to a replica (**read-after-write** inconsistency). Route reads that need fresh data to the primary (or wait until the replica has caught up), keep reads of stale-tolerant data on replicas, and remember that replicas do not add **write** capacity: the primary stays the write bottleneck.

### Failover

- Managed databases fail over automatically within their availability design (chapters 19–21). Self-hosted PostgreSQL commonly uses **Patroni** (or a Kubernetes operator) for leader election and failover.
- **Fence** the old primary so it cannot accept writes (chapter 30).
- **Clients must reconnect**: short DNS TTLs, connection pools that detect failures and refresh, retries for idempotent operations.
- **Test failover** regularly and measure how long the application is impaired, not only the database.

## 6. Backups and point-in-time recovery

| Backup type | How | Strengths | Limits |
|---|---|---|---|
| Logical (`pg_dump`, `mysqldump`) | SQL or archive of the data | Portable across versions; restore single tables | Slow for large databases; a point in time only |
| Physical (`pg_basebackup`, snapshots) | Copies of the data files | Fast restores of whole clusters | Same major version; whole-cluster |
| **Point-in-time recovery (PITR)** | A base backup plus continuous archiving of the write-ahead log | Restore to any moment (just before the bad `DELETE`) | Needs every log segment since the base backup |
| Managed service backups | Automatic snapshots and logs | Simple | Understand retention, cross-region copies, and what deleting the instance does to them |

```bash
pg_dump --format=custom --file=shop.dump shop                     # logical backup of one database
pg_restore --dbname=shop_restore --jobs=4 shop.dump               # restore into a new database
pg_basebackup -D /backup/base -Ft -z -P -X stream                 # physical base backup including WAL
```

**PITR in PostgreSQL, in outline:** restore the base backup into an empty data directory, configure `restore_command` to fetch archived WAL and `recovery_target_time` to the moment before the mistake, create a `recovery.signal` file, and start the server; it replays logs up to the target. Tools such as **pgBackRest**, **Barman**, and **WAL-G** automate backups, archiving, retention, and restores.

**Prove it works:**
- Restore into a separate environment on a schedule (chapter 30, Project 7).
- Verify **meaning**, not only "the restore finished": row counts, totals, recent records, application smoke tests.
- Watch the **archive lag**: missing log segments break PITR silently; it is your real RPO.
- Copy backups to another account and region, with immutability and separate credentials (chapter 47).

## 7. Safe schema migrations

Schema changes must work with **both** the old and the new application version during a rollout (chapter 14): **expand** (add new things), **migrate** (backfill, dual-write), **contract** (remove old things later).

**PostgreSQL-specific safety:**

```sql
SET lock_timeout = '3s';     -- fail fast instead of blocking every query behind the migration

-- Add an index without blocking writes (cannot run inside a transaction block)
CREATE INDEX CONCURRENTLY idx_orders_customer ON orders (customer_id);

-- Add a constraint without a long lock: first for new rows only, then check existing rows
ALTER TABLE orders ADD CONSTRAINT orders_amount_positive CHECK (amount_cents > 0) NOT VALID;
ALTER TABLE orders VALIDATE CONSTRAINT orders_amount_positive;
```

| Operation | Risk | Safer approach |
|---|---|---|
| Adding an index | Blocks writes during the build | `CREATE INDEX CONCURRENTLY` |
| Adding a column with a default | Fast in modern PostgreSQL; may rewrite tables in older versions or other databases | Check your version's behavior |
| Adding `NOT NULL` or constraints | Full table scan under a lock | `NOT VALID`, then `VALIDATE` |
| Changing a column type | Rewrites the table | Add a new column, backfill, switch, drop later |
| Renaming a column or table | Breaks the running version | Expand/contract with both names during the transition |
| Large backfills | Long transactions, replication lag, bloat | Batches with pauses, checkpoints, and progress tracking |

For MySQL, online schema change tools (gh-ost, pt-online-schema-change) copy tables in the background. Migration frameworks (Flyway, Liquibase, Alembic, Atlas, sqitch) version and order the changes. **Test migrations on production-sized data** before running them in production.

## 8. Caching

A cache stores the results of expensive work (database queries, API calls, rendered pages) in fast storage.

### Patterns

| Pattern | How | Notes |
|---|---|---|
| **Cache-aside** (lazy loading) | The application reads the cache; on a miss it reads the database and fills the cache | The most common; the application controls everything |
| Read-through | The cache loads from the database itself on a miss | Simpler application code |
| Write-through | Writes go to the cache and the database together | Fresh cache; slower writes |
| Write-behind | Writes go to the cache and later to the database | Fast; risk of losing writes |
| Refresh-ahead | Popular entries are refreshed before they expire | Avoids misses for hot keys |

### Decide these explicitly

- **Expiry (TTL)** and **invalidation**: how stale may data be? Invalidate on writes where staleness is not acceptable.
- **Eviction** when memory is full (LRU, LFU; Redis `maxmemory-policy`).
- **Keys**: include tenant and authorization context, or one user may see another's data.
- **Negative caching**: cache "not found" briefly to protect against repeated lookups of missing keys.
- **Failure behavior**: if the cache is down, the database receives all the traffic. Can it survive? Limit the fallback rate, or degrade.

### Cache stampedes

When a popular key expires, hundreds of requests miss at the same moment and all query the database: a **stampede** (also called dog-piling). Defenses:
- **Request coalescing** ("single flight"): one request reloads the key; the others wait for its result.
- **TTL jitter**: randomize expiry times so keys do not expire together.
- **Early refresh** or stale-while-revalidate: serve the old value while one request refreshes it.
- **Warm caches** after deploys and restarts, and scale application replicas gradually: many new replicas with empty local caches multiply database load.

## 9. Running Redis or Valkey

Redis and **Valkey** (a Linux Foundation fork created after Redis changed its license in 2024; Redis has since added an open-source license option again) are in-memory data stores used for caches, sessions, rate limits, queues, and leaderboards.

| Topic | What to know |
|---|---|
| Persistence | **RDB** snapshots (periodic) and **AOF** (append-only log of writes); a pure cache may need none, a data store needs both considered |
| High availability | Replicas with Sentinel for failover, or **Cluster** mode for sharding plus failover; managed services handle this |
| Memory | Set `maxmemory` and an eviction policy; watch fragmentation and big keys |
| Dangerous commands | `KEYS *` blocks the server on large data sets: use `SCAN`; disable or rename dangerous commands in production |
| Latency | Single-threaded command execution per instance: one slow command (large `DEL`, big Lua script) delays everything; check `SLOWLOG` and `LATENCY` |
| Security | Authentication (ACLs), TLS, no exposure to the internet |

```bash
redis-cli INFO memory | grep -E 'used_memory_human|maxmemory_human|mem_fragmentation_ratio'
redis-cli --bigkeys                    # sample the largest keys
redis-cli SLOWLOG GET 10               # slowest recent commands
redis-cli --scan --pattern 'session:*' | head
```

## 10. Databases on Kubernetes

Running databases on Kubernetes is possible and increasingly common with **operators** (CloudNativePG, Zalando and Crunchy PostgreSQL operators, Percona operators, Vitess for MySQL) that handle replication, failover, backups, and upgrades. Requirements:

- **Storage** with the right performance and availability (zonal persistent volumes, snapshots).
- **Pod disruption budgets** and anti-affinity so replicas are spread and node drains do not take down the cluster.
- **Backups to object storage** and tested restores.
- Operators are critical software: test their upgrades, failure handling, and your knowledge of operating them during incidents.

For most teams, a managed cloud database remains simpler; choose Kubernetes-hosted databases deliberately (portability, cost, on-premises needs).

## 11. Data services for many teams (for senior engineers)

| Topic | Guidance |
|---|---|
| Offering | A small catalog of supported data stores (for example PostgreSQL, Redis or Valkey, one document store) offered as self-service with secure defaults |
| Standards | Encryption, private networking, least-privilege roles, PITR with tested restores, monitoring and alerts, connection pooling, maintenance windows |
| Capacity | Forecast storage, IOPS, and connections; alert well before limits; plan instance class changes |
| Upgrades | Track end-of-life for engine versions; rehearse major upgrades (blue/green or logical replication); schedule them as routine work |
| Migrations | A migration review process and tooling for large tables; production-scale test data |
| Reliability | Database SLOs (availability, latency, replication lag), restore tests reported per database, failover drills |
| Ownership | Clear split: platform owns the service and its operation; product teams own schemas, queries, and data |
| Cost | Right-size instances, storage tiers, reserved capacity, and retention policies |

## 12. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `too many connections` | Pools × replicas exceed the limit, leaked connections | Size pools, add a pooler (PgBouncer, RDS Proxy), cap autoscaling, fix leaks |
| A query suddenly slow after a release or data growth | Plan change, missing index, stale statistics | `EXPLAIN ANALYZE`, `ANALYZE`, add the right index, check parameter types |
| Everything hangs during a migration | The migration waits for a lock and queues all other queries | `lock_timeout`, concurrent operations, run in quiet periods |
| Database disk filling fast | WAL retained (failed archiving, inactive replication slot), bloat, logs | Fix archiving, drop abandoned replication slots, vacuum, retention |
| Users do not see their own updates | Reads from a lagging replica | Route read-after-write to the primary; monitor lag |
| Long transactions and bloat | Application holds transactions open (idle in transaction) | `idle_in_transaction_session_timeout`, fix the code |
| Failover worked, but the app errored for minutes | Clients cached DNS or held dead connections | Short TTLs, pool health checks, reconnect logic |
| Restore failed or missed recent data | Missing WAL segments, untested backups, wrong recovery target | Monitor archiving, test PITR regularly |
| Database overloaded after a cache restart | Cold cache stampede | Coalescing, TTL jitter, warm-up, gradual rollout |
| Redis latency spikes | Slow commands (`KEYS`, big deletes), memory swapping, persistence fork | `SLOWLOG`, `SCAN`, `UNLINK` instead of `DEL`, memory headroom |

## 13. Practice labs

### Lab 1: restore and verify (basic)

Run [Project 7](../../projects/07-backup-restore/README.md) and read its code: where is the backup made consistent, and which checks prove the restored data is meaningful? List three checks you would add for a real orders database.

### Lab 2: indexes and query plans (basic)

```python
"""Indexes and query plans with SQLite (built into Python): see the plan change and the time drop."""
import random, sqlite3, time

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount_cents INTEGER, created_at TEXT)")
rng = random.Random(42)
db.executemany("INSERT INTO orders (customer_id, amount_cents, created_at) VALUES (?, ?, ?)",
               ((rng.randrange(50_000), rng.randrange(100, 50_000), f"2026-11-{rng.randrange(1, 29):02d}")
                for _ in range(500_000)))

query = "SELECT count(*), sum(amount_cents) FROM orders WHERE customer_id = ?"

def run(label):
    plan = db.execute("EXPLAIN QUERY PLAN " + query, (123,)).fetchall()
    start = time.perf_counter()
    for customer in range(200):
        db.execute(query, (customer,)).fetchone()
    print(f"{label}: plan = {plan[0][-1]!r}; 200 lookups in {time.perf_counter() - start:.3f} s")

run("without index")
db.execute("CREATE INDEX idx_orders_customer ON orders (customer_id)")
run("with index   ")

# Constraints enforce invariants even when two writers race; application checks alone do not
db.execute("CREATE TABLE users (email TEXT NOT NULL UNIQUE)")
db.execute("INSERT INTO users VALUES ('ana@example.com')")
try:
    db.execute("INSERT INTO users VALUES ('ana@example.com')")
except sqlite3.IntegrityError as err:
    print("duplicate rejected by the database:", err)
```

The plan changes from `SCAN orders` to `SEARCH orders USING INDEX`, and the lookups become about a thousand times faster. Then measure the cost: time inserting another 100,000 rows with and without the index.

### Lab 3: locks and blocking in PostgreSQL (intermediate)

Start PostgreSQL in Docker (`docker run --rm -e POSTGRES_PASSWORD=lab -p 5432:5432 postgres:17`) and open three `psql` sessions. In session 1: `BEGIN; UPDATE orders SET amount_cents = amount_cents WHERE id = 1;` (leave it open). In session 2: `ALTER TABLE orders ADD COLUMN note text;` (it waits). In session 3: a simple `SELECT` on `orders` (it waits too). Use the blocking query from section 2 to see the chain, then retry with `SET lock_timeout = '3s'` in session 2.

### Lab 4: logical backup and restore (intermediate)

In the Docker PostgreSQL, create a database with a few tables and rows, back it up with `pg_dump --format=custom`, drop a table, restore into a new database with `pg_restore`, and verify row counts and a business total. Time each step and note what would change for a 500 GB database.

### Lab 5: cache stampede protection (intermediate)

```python
"""Cache-aside with stampede protection: when a hot key expires, only one caller reloads it."""
import threading, time

db_calls = 0
db_lock = threading.Lock()

def load_from_database(key):
    global db_calls
    with db_lock:
        db_calls += 1
    time.sleep(0.2)                         # a slow query
    return f"value-for-{key}"

class Cache:
    def __init__(self, ttl_s, coalesce):
        self.ttl_s, self.coalesce = ttl_s, coalesce
        self.data, self.inflight, self.lock = {}, {}, threading.Lock()

    def get(self, key):
        with self.lock:
            hit = self.data.get(key)
            if hit and hit[1] > time.monotonic():
                return hit[0]                                    # fresh hit
            if self.coalesce and key in self.inflight:
                event = self.inflight[key]                       # someone is already loading it
                leader = False
            else:
                event = self.inflight.setdefault(key, threading.Event())
                leader = True
        if not leader:
            event.wait()
            return self.data[key][0]
        value = load_from_database(key)                          # only the leader hits the database
        with self.lock:
            self.data[key] = (value, time.monotonic() + self.ttl_s)
            self.inflight.pop(key, None)
        event.set()
        return value

for coalesce in (False, True):
    db_calls = 0
    cache = Cache(ttl_s=30, coalesce=coalesce)
    threads = [threading.Thread(target=cache.get, args=("popular-product",)) for _ in range(50)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"coalescing={'on ' if coalesce else 'off'}: 50 concurrent misses caused {db_calls} database queries")
```

Expected: 50 database queries without coalescing, 1 with it. Then add TTL jitter (a random 0–10% added to each TTL) and explain which problem it solves that coalescing does not.

### Lab 6: point-in-time recovery (advanced)

Configure WAL archiving in a Docker PostgreSQL (`archive_mode = on` and an `archive_command` copying to a mounted directory), take a base backup, insert rows over several minutes, note a timestamp, then run a "bad" `DELETE`. Restore the base backup into a new container with `restore_command` and `recovery_target_time` set to before the delete, and verify the rows are back. Write down every step that could fail in a real incident.

### Lab 7: a zero-downtime migration rehearsal (advanced)

Rename a column with expand/contract while a script continuously reads and writes the table: add the new column, dual-write, backfill in batches with progress output, switch reads, stop writing the old column, and drop it. Prove that no request failed and no data was lost.

### Lab 8: a database-as-a-service design (senior)

Design the managed PostgreSQL offering for 40 teams: provisioning (self-service request to ready database), defaults (sizes, encryption, network, pooling, monitoring, alerts), backup and restore-test policy, upgrade policy, migration review process, the division of responsibility between the platform and product teams, and the SLOs you would publish for the service.

## 14. Interview questions

<details><summary><b>1. (Basic) What does an index do, and what does it cost?</b></summary>

It lets the database find matching rows without scanning the whole table, making selective reads much faster. It costs extra storage and slower writes, since every insert, update, and delete must maintain the index too.

</details>

<details><summary><b>2. (Basic) Is replication a backup?</b></summary>

No. Replication copies changes, including mistakes and corruption, to replicas within seconds. Backups (especially point-in-time recovery) let you restore to a moment before the mistake. You need both.

</details>

<details><summary><b>3. (Basic) Why use connection pools?</b></summary>

Opening database connections is expensive and databases have a connection limit. Pools reuse a bounded set of connections. Size them so that replicas × pool size stays within the database limit, and use a shared pooler when there are many clients.

</details>

<details><summary><b>4. (Intermediate) Read replicas make the system strongly consistent and faster. True?</b></summary>

No. Asynchronous replicas lag, so reads can be stale, breaking read-after-write expectations unless those reads go to the primary. Replicas add read capacity only; the primary remains the write bottleneck.

</details>

<details><summary><b>5. (Intermediate) A query got slow after a deployment. How do you investigate?</b></summary>

Check whether it is executing slowly or waiting (wait events, locks). Run `EXPLAIN ANALYZE` and compare with the previous plan: missing or unused indexes, stale statistics, parameter type changes, or data growth. Look at `pg_stat_statements` for changes in call counts (an N+1 pattern from the new code).

</details>

<details><summary><b>6. (Intermediate) How do you add an index to a large, busy PostgreSQL table?</b></summary>

With `CREATE INDEX CONCURRENTLY` (outside a transaction block), which avoids blocking writes, plus `lock_timeout` so it does not queue behind long transactions. Monitor progress and check for an invalid index if it fails.

</details>

<details><summary><b>7. (Intermediate) What is a cache stampede, and how do you prevent it?</b></summary>

When a popular cache entry expires and many requests miss at once, all hitting the database. Prevent it with request coalescing (one reload, others wait), TTL jitter, early refresh or stale-while-revalidate, and warming caches after restarts.

</details>

<details><summary><b>8. (Advanced) Explain point-in-time recovery.</b></summary>

A base backup plus a continuous archive of the write-ahead log. To recover, restore the base backup and replay logs up to a chosen target time, just before the mistake. It depends on an unbroken log archive; monitoring archive lag and testing restores regularly is essential.

</details>

<details><summary><b>9. (Advanced) Why can a migration that only adds a column take down a busy database?</b></summary>

Even a fast schema change needs a brief exclusive lock. If a long transaction holds a conflicting lock, the migration waits, and every new query queues behind the waiting migration. Use `lock_timeout` and retries, avoid long transactions, and check whether the change rewrites the table in your version.

</details>

<details><summary><b>10. (Advanced) Why might application checks fail to prevent duplicate records?</b></summary>

"Check, then insert" races when two requests run concurrently: both check, both find nothing, both insert. The database must enforce the invariant with a unique constraint (or serializable transactions), and the application should handle the constraint error.

</details>

<details><summary><b>11. (Senior) Should we run our databases on Kubernetes?</b></summary>

It can work well with mature operators, suitable storage, disruption budgets, and tested backups, and it helps portability and on-premises setups. But it shifts responsibility for replication, failover, upgrades, and recovery to your team. Choose it deliberately; managed databases remain simpler for most teams.

</details>

<details><summary><b>12. (Senior) What standards would you set for every production database?</b></summary>

Private networking and encryption, least-privilege roles, connection pooling, timeouts, PITR with regularly tested restores and off-account copies, monitoring of connections, lag, locks, storage, and slow queries with alerts, a migration review process, version lifecycle tracking, and clear ownership between platform and product teams.

</details>

## 15. Cheat sheet

| Task | Command |
|---|---|
| Show a plan with timings | `EXPLAIN (ANALYZE, BUFFERS) SELECT ...` |
| Running queries | `SELECT ... FROM pg_stat_activity WHERE state <> 'idle'` |
| Who blocks whom | `pg_blocking_pids(pid)` in `pg_stat_activity` |
| Top queries | `pg_stat_statements` ordered by `total_exec_time` |
| Replication lag | `SELECT ... FROM pg_stat_replication` |
| Logical backup / restore | `pg_dump --format=custom ...` / `pg_restore --jobs=4 ...` |
| Index without blocking writes | `CREATE INDEX CONCURRENTLY ...` |
| Constraint without long lock | `ADD CONSTRAINT ... NOT VALID`, then `VALIDATE CONSTRAINT` |
| Redis memory / big keys / slow commands | `redis-cli INFO memory`, `--bigkeys`, `SLOWLOG GET 10` |

| Remember | Detail |
|---|---|
| Invariants | In the database (constraints), not only in code |
| Pools | Replicas × pool size ≤ database limit |
| Timeouts | `statement_timeout`, `lock_timeout`, `idle_in_transaction_session_timeout` |
| Replicas | Lag; read-after-write; no extra write capacity |
| Backups | PITR, archive lag, tested restores, off-account copies |
| Migrations | Expand/contract, concurrent operations, batches |
| Caches | TTL, invalidation, tenant-safe keys, stampede protection, failure plan |

## References

- [PostgreSQL: concurrency control (MVCC)](https://www.postgresql.org/docs/current/mvcc.html)
- [PostgreSQL: using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- [PostgreSQL: the statistics collector and monitoring views](https://www.postgresql.org/docs/current/monitoring-stats.html)
- [PostgreSQL: routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html)
- [PostgreSQL: backup and restore](https://www.postgresql.org/docs/current/backup.html)
- [PostgreSQL: continuous archiving and PITR](https://www.postgresql.org/docs/current/continuous-archiving.html)
- [MySQL: InnoDB transaction isolation levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
- [PgBouncer](https://www.pgbouncer.org/)
- [Patroni](https://patroni.readthedocs.io/)
- [CloudNativePG](https://cloudnative-pg.io/documentation/current/)
- [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)
- [Valkey documentation](https://valkey.io/docs/)
- [Use the Index, Luke](https://use-the-index-luke.com/)
- [Jepsen analyses of distributed databases](https://jepsen.io/analyses)

---

[Index](../../README.md) · [← 31 Performance and capacity](../31-performance-capacity/README.md) · [33 Distributed systems and messaging →](../33-distributed-systems-messaging/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

# Databases, caching, and data reliability

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Storage, networking, concurrency, and recovery objectives.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Data changes the operating problem

Stateless processes can often be replaced freely. Persistent data carries correctness, compatibility, retention, and recovery obligations across deployments. Understand the database's transaction model, replication, durability settings, failure behavior, and administrative authority.

Learn indexes, query plans, locks, isolation levels, transactions, connection pools, write-ahead logging, replication lag, schema migration, and backup types. “NoSQL” does not define one consistency or durability model; evaluate the selected product and operation.

## Transactions and concurrency

Atomicity, consistency, isolation, and durability describe different properties. Isolation levels permit different anomalies and vary in implementation. Application invariants may require constraints, locks, serializable transactions, or explicit conflict handling.

Use database constraints to enforce invariants where appropriate, rather than relying only on a pre-insert application check vulnerable to races. Retry a transaction only when the operation and error semantics permit it, with bounded attempts and preserved idempotency.

## Operational signals

| Signal | Possible implication |
|---|---|
| Connection saturation | Pool sizing, leaks, scaling multiplied connections |
| Lock wait growth | Long transactions, conflicting updates, migration contention |
| Replication lag | Read staleness, failover data-loss risk |
| WAL/archive backlog | Recovery-point risk, disk exhaustion |
| Query latency change | Plan regression, missing index, data distribution, I/O |
| Storage growth | Retention, bloat, indexes, unexpected write patterns |

Collect the query shape and plan with sensitive values protected. A slow query may be waiting on another transaction rather than executing inefficiently.

## Backups and failover

Logical dumps and physical backups solve different recovery and portability needs. PostgreSQL point-in-time recovery combines a suitable base backup with the required WAL history. Test the chain and selected recovery target; missing log segments can make an otherwise successful backup insufficient.

Replication is not backup. Automated failover needs fencing, client reconnection, health decisions, and a clear recovery policy. Synchronous replication trades latency and availability behavior for stronger acknowledged-write guarantees; asynchronous replication has a lag-dependent loss window.

## Caching

Choose cache-aside, write-through, or another pattern deliberately. Define TTL, invalidation, eviction, stampede protection, and behavior when the cache fails. A cache key must preserve tenant and authorization boundaries. Cache availability should not silently override data correctness requirements.

Use request coalescing, TTL jitter, and bounded fallbacks when hot keys expire. Scaling application replicas can multiply cache misses and database load during recovery.

## Migrations

Prefer backward-compatible expand/contract changes, bounded backfills, progress checkpoints, and verified constraints. A schema change can lock a large table depending on engine, version, operation, and data. Test representative scale and read the exact database documentation.

## Practice and interview

Use [Project 7](../../projects/07-backup-restore/README.md) for a local backup/restore and integrity exercise. Then explain what it does not test about a distributed production database.

**Interview:** “Read replicas make the system strongly consistent and faster.” Clarify read-after-write needs, replication mode, lag, routing, query workload, and whether the primary remains the write bottleneck.

## Official references and further study

- [PostgreSQL concurrency control](https://www.postgresql.org/docs/current/mvcc.html)
- [PostgreSQL backup and restore](https://www.postgresql.org/docs/current/backup.html)
- [PostgreSQL continuous archiving](https://www.postgresql.org/docs/current/continuous-archiving.html)
- [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

# Multi-region architecture, CDNs, and edge delivery

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** DNS, caching, databases, and disaster recovery.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Begin with a specific reason

Multi-region systems may address latency, regional failure, data placement, or business requirements. These goals can conflict. Adding regions increases data, identity, routing, deployment, and operational complexity; the design should explain which failure or constraint justifies that cost.

A CDN caches or processes content near users. An edge runtime executes selected logic near network entry points. Neither automatically makes the origin or database region-independent.

## Traffic and state

Choose active/passive or active/active traffic behavior separately from write ownership. A service can accept requests in several regions while routing writes to one authority. Define read-after-write behavior, conflict resolution, and failure handling explicitly.

DNS failover depends on resolver/client caching and existing connections. Global load balancing can offer other routing mechanisms, but health checks must reflect useful service and avoid moving traffic into an overloaded destination.

## Data options

| Pattern | Consequence |
|---|---|
| Single writer | Simpler ordering; writer location affects latency and failover |
| Asynchronous replication | Lower write latency; lag and potential loss at failover |
| Synchronous cross-region coordination | Stronger acknowledged-write behavior; network latency and partition tradeoffs |
| Partitioned regional ownership | Locality and scale; cross-partition workflows become harder |
| Conflict-tolerant multi-writer | Availability flexibility; application-specific merge semantics |

Do not use “eventual consistency” as a complete user contract. State what may be stale, for how long under normal conditions, and how users observe or resolve conflicts.

## CDN correctness

Define cache keys, cacheability, TTLs, invalidation, stale serving, and origin authorization. Include the correct host, path, query, content negotiation, and tenant dimensions. Accidentally caching an authenticated response under a shared key can expose data.

Test purge propagation and origin failure. Avoid a cache-miss surge overwhelming the origin after a broad invalidation. Rate limiting and WAF rules need false-positive review and a controlled rollback.

## Operations

Maintain per-region and global SLIs. Global averages can hide a regional outage. Test failover with realistic traffic and verify spare capacity, database access, key availability, and external dependencies in the receiving region.

Deploy progressively across regions to reduce correlated change failure. A single global configuration push can defeat infrastructure redundancy. Exercise failback and reconcile state before restoring normal write ownership.

## Practice and interview

Design a global read-heavy catalog with regional writes. Explain cache staleness, write routing, region loss, and the recovery of a region that returns with old data.

**Interview:** “We can fail over in thirty seconds because the DNS TTL is thirty.” Discuss cached answers, client behavior, connections, health detection, data promotion, and validation. DNS TTL is only one part of recovery time.

## Official references and further study

- [Google Cloud infrastructure reliability](https://docs.cloud.google.com/architecture/infra-reliability-guide)
- [AWS multi-region fundamentals](https://docs.aws.amazon.com/whitepapers/latest/aws-multi-region-fundamentals/aws-multi-region-fundamentals.html)
- [HTTP caching RFC 9111](https://www.rfc-editor.org/rfc/rfc9111)
- [Azure deployment stamps pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/deployment-stamp)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

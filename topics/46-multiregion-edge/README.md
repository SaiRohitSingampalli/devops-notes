# 46 · Multi-region architecture, CDNs, and edge delivery

[Index](../../README.md) · [← 45 Developer experience](../45-developer-experience/README.md) · [47 Storage and backup →](../47-storage-backup/README.md)

> **In short:** Running in several regions and delivering content from the edge can lower latency, survive regional failures, and keep data where it must stay, at a real cost in complexity. This chapter covers when multi-region is worth it, active-passive and active-active topologies, global traffic routing and health checks, data across regions and the physics of latency, cells and deployment stamps, regional failover and failback, CDNs and HTTP caching, edge compute, edge security, data residency, and operating multi-region systems safely.

**Before you start:** Cloud foundations (chapter 18), resilience and disaster recovery (chapter 30), and databases (chapter 32). DNS and HTTP basics (chapters 03 and 48).  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [32 Databases and caching](../32-databases-data-reliability/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [35 System design](../35-system-design-architecture/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md) · [55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [56 Network security](../56-network-security-zero-trust/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | CDNs and multi-region deployments |
| SRE | Core | Multi-region failover and data consistency |
| Platform engineer | Useful | Multi-region platform design |

## Contents

- [1. Why go multi-region, and why not](#1-why-go-multi-region-and-why-not)
- [2. Topologies](#2-topologies)
- [3. Global traffic routing](#3-global-traffic-routing)
- [4. Data across regions](#4-data-across-regions)
- [5. Cells and deployment stamps](#5-cells-and-deployment-stamps)
- [6. Regional failover and failback](#6-regional-failover-and-failback)
- [7. CDNs and HTTP caching](#7-cdns-and-http-caching)
- [8. Edge compute](#8-edge-compute)
- [9. Security at the edge](#9-security-at-the-edge)
- [10. Data residency and sovereignty](#10-data-residency-and-sovereignty)
- [11. Operating multi-region systems](#11-operating-multi-region-systems)
- [12. Designing for regional resilience (for senior engineers)](#12-designing-for-regional-resilience-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 explains why and when to go multi-region. Sections 2–3 cover topologies and global routing. Sections 4–5 cover data and cells. Section 6 covers failover and failback. Sections 7–9 cover CDNs, edge compute, and edge security. Sections 10–11 cover data residency and operations. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. Why go multi-region, and why not

**Start with a specific reason.** Multi-region designs address different goals, and those goals can conflict:

| Goal | What it requires |
|---|---|
| Lower latency for distant users | Serve reads (and maybe writes) near users; CDNs often solve most of this cheaply |
| Survive a regional outage | Capacity, data, and dependencies in another region, plus a tested failover |
| Data residency and sovereignty | Keep specific data in specific places, including logs and backups |
| Business or regulatory requirements | Contractual availability, separate jurisdictions |

**Costs:** duplicate infrastructure, cross-region data transfer, harder data consistency, more complex deployments, identity and secrets in every region, and more failure modes to test.

**Multi-zone first.** Most availability needs are met by spreading across **zones within one region** (chapter 18). Go multi-region when the business impact of a full regional outage, or a latency or residency requirement, justifies the cost and complexity.

## 2. Topologies

| Topology | How it works | Typical RTO / RPO | Cost |
|---|---|---|---|
| Backup and restore | Backups copied to another region; rebuild there when needed | Hours / hours | Low |
| Pilot light | Data replicated; minimal core services running; scale up during failover | Tens of minutes / minutes | Low to medium |
| Warm standby | A scaled-down full copy running in the second region | Minutes / seconds to minutes | Medium |
| Active-passive (hot standby) | Full capacity ready; traffic in one region | Minutes / seconds | High |
| Active-active, single writer | Both regions serve reads; writes go to one authoritative region | Reads unaffected; writes need promotion | High |
| Active-active, partitioned | Each user or tenant has a home region that owns their data | Only the failed region's users affected | High; cross-partition work is harder |
| Active-active, multi-writer | Writes accepted everywhere; conflicts resolved | Near zero, with conflict rules | Highest complexity |

**Traffic behavior and write ownership are separate decisions.** A system can accept requests in several regions while routing all writes to one authority. Decide both explicitly.

## 3. Global traffic routing

| Mechanism | How it works | Notes |
|---|---|---|
| DNS routing (geo, latency, weighted, failover) | The DNS answer depends on the user's location, measured latency, weights, or health | Simple and universal; changes take effect only as caches expire, and some clients cache too long |
| Anycast global load balancers | One IP address announced from many locations; traffic enters the provider's network nearby and is routed to healthy backends | Fast failover without DNS changes (for example Google Cloud's global load balancers, AWS Global Accelerator, Azure Front Door) |
| CDN routing | The CDN chooses the origin per request | Good for HTTP; origin failover rules in the CDN |
| Client-side routing | Mobile apps or SDKs choose endpoints | Flexible but hard to change quickly |

### DNS failover in practice

```hcl
resource "aws_route53_health_check" "primary" {
  fqdn              = "api-eu.example.com"
  type              = "HTTPS"
  resource_path     = "/readyz"
  port              = 443
  request_interval  = 30
  failure_threshold = 3
}

resource "aws_route53_record" "api_primary" {
  zone_id         = var.zone_id
  name            = "api.example.com"
  type            = "CNAME"
  ttl             = 60
  records         = ["api-eu.example.com"]
  set_identifier  = "primary"
  health_check_id = aws_route53_health_check.primary.id

  failover_routing_policy {
    type = "PRIMARY"
  }
}

resource "aws_route53_record" "api_secondary" {
  zone_id        = var.zone_id
  name           = "api.example.com"
  type           = "CNAME"
  ttl            = 60
  records        = ["api-us.example.com"]
  set_identifier = "secondary"

  failover_routing_policy {
    type = "SECONDARY"
  }
}
```

### Health checks that route traffic

- Check what users need (a readiness endpoint that exercises critical dependencies lightly), not just "the load balancer answers".
- Avoid health checks that fail **everywhere at once** because of a shared dependency: you would fail over into another broken region, or flap. Some DNS services also **fail open** (return all records) when every endpoint is unhealthy.
- Make sure the receiving region has the **capacity** for the traffic you move to it, or failover becomes a second outage.
- Prefer **manual or semi-automatic** regional failover for stateful systems, where promoting data has consequences; automate the steps, keep the decision explicit.

### Failover time is a sum

```python
"""Two reality checks for multi-region designs.

1. Physics: light in optical fiber travels at roughly 200,000 km/s, so every
   1,000 km of fiber adds about 10 ms to a round trip. Real routes are longer
   than straight lines, so measured latency is higher.
2. Failover time is a sum of steps, not just the DNS TTL.
"""
FIBER_KM_PER_MS = 200          # one way
ROUTE_FACTOR = 1.5             # fiber paths are longer than great-circle distance

pairs = {                      # approximate great-circle distances in km
    "Frankfurt - Paris": 480,
    "Virginia - Oregon": 3_600,
    "Frankfurt - Virginia": 6_600,
    "Virginia - Singapore": 15_500,
}
print("Minimum round-trip time from physics (plus routing overhead):")
for name, km in pairs.items():
    rtt = 2 * km * ROUTE_FACTOR / FIBER_KM_PER_MS
    print(f"  {name:<22} ~{rtt:5.0f} ms; a synchronous cross-region write pays this at least once")

steps = [  # (step, seconds) for a DNS-based active-passive failover with a database promotion
    ("detect: 3 failed health checks, 30 s apart", 90),
    ("decide: page, confirm it is regional, approve failover", 600),
    ("promote the standby database and verify writes", 300),
    ("scale the passive region to full capacity", 420),
    ("switch DNS; wait out the 60 s TTL plus resolvers that cache longer", 300),
    ("clients reconnect; drain connections pinned to the old region", 120),
    ("validate: smoke tests, error rates, data checks", 300),
]
total = sum(seconds for _, seconds in steps)
print("\nFailover time budget:")
for step, seconds in steps:
    print(f"  {seconds / 60:5.1f} min  {step}")
print(f"  {total / 60:5.1f} min  total, while the DNS TTL alone is 1 minute")
```

Frankfurt to Virginia costs roughly 100 ms per round trip, so every synchronous cross-region write adds at least that. And a failover with a 60-second DNS TTL still takes about 35 minutes end to end in this example: detection, the human decision, database promotion, scaling, DNS caching, reconnection, and validation all add up. **"We fail over in 30 seconds because our TTL is 30" is never the whole story.**

## 4. Data across regions

| Pattern | Consequence |
|---|---|
| Single writer, asynchronous replicas | Simple ordering; low write latency; replicas lag; failover can lose the last seconds of writes (RPO > 0) |
| Synchronous replication across regions | No acknowledged write lost; every write pays cross-region latency; a network partition blocks writes |
| Distributed SQL with consensus (for example Spanner, CockroachDB, YugabyteDB, Aurora DSQL) | Strong consistency across regions at the cost of write latency; know the quorum placement |
| Partitioned ownership (home region per user or tenant) | Local latency and isolation; moving users and cross-partition queries are harder |
| Multi-writer with conflict resolution (for example DynamoDB global tables, Cosmos DB multi-region writes, CRDTs) | Writes everywhere; conflicts need rules such as last-writer-wins or application merges |

**"Eventual consistency" is not a user contract.** State what may be stale, for how long under normal conditions, what users see during failover, and how conflicts are resolved. For example: "A changed shipping address is visible in all regions within 5 seconds normally; during a regional failover up to 1 minute of address changes may need re-entry."

| Consistency need | Technique |
|---|---|
| Read your own writes | Route the user's reads to the writer, or wait for the replica to catch up to the write's position |
| Monotonic reads | Pin a session to one replica |
| No lost writes on failover | Synchronous replication or consensus, at a latency cost |
| Uniqueness across regions (usernames, inventory) | A single authority or a consensus store for that data |

**Other state also needs a plan:** caches (cold in the new region), queues and streams (unconsumed messages in the failed region), object storage replication, search indexes, secrets and keys (KMS keys are regional in most clouds), and scheduled jobs (must not run twice in two regions).

## 5. Cells and deployment stamps

A **cell** (or **stamp**) is a complete, independent copy of the application stack serving a subset of users or tenants. A thin routing layer sends each request to its cell.

```mermaid
flowchart TB
  R[Global routing layer: tenant to cell map] --> C1[Cell 1: region A]
  R --> C2[Cell 2: region A]
  R --> C3[Cell 3: region B]
  C1 --> D1[(Cell 1 data)]
  C2 --> D2[(Cell 2 data)]
  C3 --> D3[(Cell 3 data)]
```

| Benefit | Cost |
|---|---|
| A failure or bad deployment affects one cell's users only | The routing layer is critical and must be very simple and reliable |
| Scale by adding cells, each with known, tested limits | Cross-cell operations (global reports, moving tenants) are harder |
| Deploy cell by cell: natural progressive rollout | More copies of infrastructure to manage and pay for |

## 6. Regional failover and failback

### Prerequisites that are easy to forget

| Item | Question |
|---|---|
| Capacity | Can the surviving region carry all traffic? Quotas raised in advance? Pre-provisioned rather than relying on scaling during a crisis? |
| Data | Replicas current? Promotion procedure tested? Expected data loss known? |
| Dependencies | Do identity, DNS, secrets, KMS keys, container registries, CI/CD, and third-party integrations work from the surviving region? |
| Control plane independence | Can you fail over without the failed region's control plane (consoles, APIs) responding? |
| Configuration | Region-specific settings, allow-lists at partners, certificates for regional hostnames |
| People | Runbook, roles, decision authority, communication templates (chapter 29) |

Large provider incidents show how hidden dependencies break assumptions. In the October 2025 `us-east-1` outage, a race condition in DynamoDB's DNS automation left its regional endpoint with an empty DNS record, and the failure spread to other services that depended on it. Design for **static stability**: during a failure, the system should keep working with what is already provisioned, without needing new resources or control-plane calls.

### Failback

Failing back is often riskier than failing over: the old region returns with **stale data**.

1. Keep the old region out of traffic until it is repaired and verified.
2. Rebuild its data from the current authority (do not let old data win).
3. Reverse replication until it is caught up; validate (chapter 42, section 6).
4. Fail back in a planned window, gradually if possible.

### Practice

Regional failover that has never been exercised should be assumed not to work. Run game days (chapter 30): evacuate a region for real traffic at a quiet time, measure each step's duration, and fix what breaks.

## 7. CDNs and HTTP caching

**What a CDN does.** A content delivery network caches responses at points of presence (PoPs) near users, terminates TLS close to them, absorbs traffic spikes and attacks, and can run logic at the edge. It does **not** make your origin or database region-independent.

### Cache-Control in practice

```text
# Versioned static assets (file name contains a content hash): cache "forever"
Cache-Control: public, max-age=31536000, immutable

# HTML pages: shared caches keep 60 s, serve stale for 5 minutes while refreshing,
# and for a day if the origin is failing
Cache-Control: public, max-age=0, s-maxage=60, stale-while-revalidate=300, stale-if-error=86400

# Personalized or authenticated responses: never in shared caches
Cache-Control: private, no-store
```

| Directive | Meaning |
|---|---|
| `max-age` | How long any cache (browser or CDN) may reuse the response |
| `s-maxage` | Overrides `max-age` for shared caches (CDNs) |
| `public` / `private` | Whether shared caches may store it |
| `no-store` | Do not store at all |
| `no-cache` | Store, but revalidate with the origin before each use |
| `stale-while-revalidate` | Serve stale content while fetching a fresh copy in the background |
| `stale-if-error` | Serve stale content if the origin fails |
| `immutable` | The content will never change at this URL |
| `Vary` | Which request headers change the response (for example `Accept-Encoding`); each value becomes a separate cache entry |

### Cache keys and correctness

The **cache key** decides which requests share a cached response: typically host, path, and selected query parameters, plus any `Vary` headers.

| Mistake | Effect | Fix |
|---|---|---|
| Caching authenticated responses under a shared key | One user's data shown to others: a data leak | `private, no-store` on personalized responses; never cache when cookies or authorization headers are present unless deliberately designed |
| Ignoring query parameters that change the response | Wrong content served | Include them in the key |
| Including tracking parameters in the key | Low hit ratio | Strip irrelevant parameters from the key |
| Missing tenant or language dimension | Wrong tenant's or language's content | Add the dimension to the key or the URL |

### Invalidation and origin protection

- Prefer **versioned URLs** (`app.3f9c2a.js`) over purges: new content gets a new URL, and old caches simply age out.
- **Purges** are not instant everywhere; test propagation time. A broad purge sends a wave of misses to the origin: use origin shielding (a mid-tier cache), request coalescing, and `stale-while-revalidate` to protect it.
- **Protect the origin**: accept traffic only from the CDN (private connectivity, provider IP ranges, or a secret header verified by the origin) so attackers cannot bypass CDN protections.
- **Signed URLs or cookies** for private content delivered through the CDN.

```bash
# Inspect caching behavior from the outside
curl -sI https://www.example.com/app.3f9c2a.js | grep -iE 'cache-control|age|etag|x-cache|cf-cache-status'
```

## 8. Edge compute

Edge functions run small pieces of code at CDN locations.

| Good uses | Poor uses |
|---|---|
| Redirects and URL rewrites | Business logic that needs the database on every request |
| Header manipulation, security headers | Long-running or CPU-heavy work |
| Token validation before requests reach the origin | Anything needing strong consistency across locations |
| A/B test assignment, geolocation-based routing | Replacing a proper backend |
| Simple personalization with cached data | |

Edge runtimes have strict limits (CPU time, memory, APIs) and their own deployment and observability. Treat edge code like any production code: versioned, tested, progressively deployed.

## 9. Security at the edge

| Control | Purpose | Watch out for |
|---|---|---|
| DDoS protection | Absorb volumetric attacks (chapter 56) | Make sure origins cannot be reached directly |
| Web application firewall (WAF) | Block common attacks (injection, known exploits) | False positives blocking real users; test rules in log-only mode first |
| Bot management and rate limiting | Limit abuse and scraping | Legitimate high-volume clients (partners, monitoring) |
| TLS at the edge | Modern protocols and certificates near users | Certificate management for many hostnames |

**Edge configuration is a global change.** One WAF rule, CDN setting, or edge deployment can affect every user everywhere within seconds; providers' own public postmortems (for example Cloudflare in 2019 and Fastly in 2021) show configuration pushes causing global outages. Stage edge changes (a test property, a small share of traffic, region by region), have a fast rollback, and keep a documented way to bypass the CDN if it fails.

## 10. Data residency and sovereignty

- Identify which data must stay where (personal data, financial records, health data) and **all the places copies go**: replicas, backups, logs, traces, analytics, caches, support tools, AI services.
- Route each user to their **home region** for data that must stay local; keep global services free of residency-bound data.
- Check provider features and contracts for regional processing guarantees.
- Document data flows; legal and compliance teams need them (chapter 58).

## 11. Operating multi-region systems

| Practice | Why |
|---|---|
| Per-region SLIs and dashboards, plus a global view | Global averages hide a regional outage |
| Deploy region by region (waves), with bake time | One bad release does not reach every region at once (chapter 14) |
| Stage configuration and feature flag changes too | A global config push can defeat all infrastructure redundancy |
| Avoid global single points of failure | Shared control planes, a single DNS provider, one identity provider, one region hosting "global" services |
| Test failover and failback regularly | Untested failover does not work |
| Track cross-region data transfer costs | Replication and chatty cross-region calls get expensive (chapter 36) |
| Keep regions as similar as possible | Drift between regions causes surprises during failover; manage with IaC (chapter 16) |

## 12. Designing for regional resilience (for senior engineers)

| Topic | Guidance |
|---|---|
| Decide per service | Not every service needs multi-region: tier services by business impact and give each the topology it justifies |
| Static stability | Pre-provision capacity and avoid control-plane dependencies during recovery |
| Independence | Each region should run without calls to other regions on the request path, except deliberately (writes to a home region) |
| Data contracts | Written consistency and loss guarantees per data set, agreed with product owners |
| Blast radius | Cells and staged rollouts limit how much any single failure or change affects |
| Dependencies | Map third-party and provider dependencies per region; know which "global" services are actually hosted in one region |
| Exercises | Regular regional evacuations with measured RTO and RPO against targets |
| Cost governance | Explicit budget for redundancy; revisit as traffic and requirements change |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Some users still reach the failed region after DNS failover | Resolver and client caching beyond the TTL; long-lived connections | Lower TTLs in advance; connection draining; anycast load balancing; client retry logic |
| Failover made things worse | Receiving region lacked capacity or quotas; shared dependency also failing | Pre-provisioned capacity and quotas; dependency mapping; load tests of the failover state |
| Users see old data after writing | Reads served by lagging replicas | Read-your-writes routing; session pinning; monitor replication lag |
| Duplicate scheduled jobs | Jobs active in both regions | Leader election or a single active scheduler with failover |
| CDN serves the wrong user's page | Personalized response cached under a shared key | `private, no-store` for personalized content; purge; review cache key rules |
| Origin overloaded after a purge | Cache miss storm | Origin shield, request coalescing, stale-while-revalidate, versioned URLs instead of purges |
| WAF blocks real users | False positive rule | Log-only mode before blocking; fast rule rollback; exceptions with review |
| Cross-region bill keeps rising | Chatty cross-region calls, excessive replication | Keep request paths regional; replicate only what is needed |
| Failback lost data | Old region's stale data overwrote newer data | Rebuild the returning region from the current authority before reintroducing it |

## 14. Practice labs

### Lab 1: latency and failover budgets (basic)

Run the script in section 3. Replace the distances with region pairs you use and compare with real measured round-trip times. Then shorten the failover budget to 10 minutes and list what you would have to change (automation, pre-provisioning, decision authority).

### Lab 2: Cache-Control headers (basic)

Serve three paths from a small local web server: a versioned asset, an HTML page, and a personalized response. Set the headers from section 7 and verify them with `curl -I`. Explain what a CDN would do with each.

### Lab 3: DNS failover (intermediate)

In a test account, create the Route 53 records from section 3 (or your provider's equivalent) pointing at two small endpoints. Break the primary's readiness endpoint and measure how long until clients reach the secondary, with `dig` and a client loop. Compare with the TTL.

### Lab 4: read-your-writes (intermediate)

With a PostgreSQL primary and a replica (containers), add artificial replication delay. Write a value through the primary and read it from the replica to show stale reads, then implement routing that sends a user's reads to the primary for 10 seconds after they write.

### Lab 5: a cell router (advanced)

Write a tiny routing service that maps tenants to two cells (two copies of the sample service) from a configuration file. Break one cell and show that only its tenants are affected; then move one tenant to the other cell and describe the data steps that a real move would need.

### Lab 6: CDN cache key review (advanced)

Put a CDN (free tier or a local caching proxy) in front of a test application with logged-in pages. Prove that personalized responses are never shared between two test users, and that tracking query parameters do not fragment the cache.

### Lab 7: regional evacuation game day (advanced)

Plan and run (in a test environment) the evacuation of one region: prerequisites, runbook, roles, measurements per step, and failback with data rebuild. Compare measured RTO and RPO with targets and list fixes.

### Lab 8: multi-region strategy (senior)

For a product with users in Europe and North America and EU data residency requirements, propose the topology per service tier, data ownership and consistency contracts, routing, failover and failback procedures, exercises, and the cost compared with a single-region multi-zone design.

## 15. Interview questions

<details><summary><b>1. (Basic) Why not run everything in multiple regions?</b></summary>

It is expensive and complex: duplicate infrastructure, cross-region data transfer, harder consistency, more complex deployments and testing. Multi-zone designs cover most failures; multi-region should be justified by latency, regional-outage impact, or residency requirements.

</details>

<details><summary><b>2. (Basic) What is the difference between active-passive and active-active?</b></summary>

Active-passive serves traffic from one region with another ready to take over; active-active serves traffic from several regions at once. Write ownership is a separate decision: active-active systems often still route writes to one authority per data set.

</details>

<details><summary><b>3. (Intermediate) "We can fail over in 30 seconds because the DNS TTL is 30." What is missing?</b></summary>

Detection time, the decision, database promotion, capacity in the receiving region, resolvers and clients caching beyond the TTL, existing connections pinned to the old region, and validation. DNS TTL is one small part of recovery time.

</details>

<details><summary><b>4. (Intermediate) Why is synchronous replication across regions expensive?</b></summary>

Every write waits for at least one cross-region round trip, which physics puts at tens to hundreds of milliseconds, and a network partition can block writes. It buys zero data loss on failover; decide per data set whether that is worth the latency.

</details>

<details><summary><b>5. (Intermediate) How can a CDN leak user data?</b></summary>

By caching a personalized or authenticated response under a shared cache key and serving it to other users. Mark such responses `private, no-store`, never cache requests with credentials unless deliberately designed, and review cache key rules.

</details>

<details><summary><b>6. (Advanced) What should you check before relying on regional failover?</b></summary>

Capacity and quotas in the receiving region, data replication and the promotion procedure, dependencies that work from that region (identity, DNS, keys, registries, CI/CD, partners), independence from the failed region's control plane, configuration and certificates, and a practiced runbook with clear decision authority.

</details>

<details><summary><b>7. (Advanced) Why is failback risky?</b></summary>

The recovered region has stale data. If it rejoins naively, old data can overwrite newer writes. Rebuild it from the current authority, replicate until caught up, validate, then move traffic back in a planned, gradual way.

</details>

<details><summary><b>8. (Advanced) What are cells, and why use them?</b></summary>

Independent copies of the full stack, each serving a subset of tenants, behind a simple routing layer. They limit the blast radius of failures and bad deployments, scale by adding cells, and make progressive rollout natural, at the cost of a critical routing layer and harder cross-cell operations.

</details>

<details><summary><b>9. (Senior) How do you design a global read-heavy catalog with regional writes?</b></summary>

Serve reads from regional replicas and CDN caches with explicit staleness limits; route writes for each catalog partition to its owning region; propagate changes asynchronously with versioned updates; invalidate or version cached content; and define what happens when a region is lost (writes for its partitions fail over after promotion) and when it returns (rebuild from the current authority).

</details>

## 16. Cheat sheet

| Topic | Remember |
|---|---|
| Why | Latency, regional failure, residency, contracts; multi-zone first |
| Topologies | Backup/restore → pilot light → warm standby → active-passive → active-active |
| Writes | Decide ownership separately from traffic routing |
| Physics | ~10 ms of round trip per 1,000 km of fiber, more in practice |
| Failover | Detect + decide + promote + scale + DNS/caches + reconnect + validate |
| Data contracts | What is stale, for how long, what can be lost, how conflicts resolve |
| Cells | Blast-radius limits; simple, reliable routing layer |
| Failback | Rebuild from the current authority; never let stale data win |
| CDN | Versioned URLs, correct cache keys, `private, no-store` for personal data, origin protection |
| Edge changes | Global blast radius: stage, monitor, roll back fast |

## References

- [AWS whitepaper: multi-Region fundamentals](https://docs.aws.amazon.com/whitepapers/latest/aws-multi-region-fundamentals/aws-multi-region-fundamentals.html)
- [AWS: summary of the October 2025 DynamoDB service disruption in us-east-1](https://aws.amazon.com/message/101925/)
- [AWS Builder Center: static stability using Availability Zones](https://builder.aws.com/content/3K9SiqiJ369TGkkGzqPM95BuYWI/static-stability-using-availability-zones)
- [Google Cloud: infrastructure reliability guide](https://docs.cloud.google.com/architecture/infra-reliability-guide)
- [Azure Architecture Center: deployment stamps pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/deployment-stamp)
- [RFC 9111: HTTP caching](https://www.rfc-editor.org/rfc/rfc9111)
- [RFC 5861: stale-while-revalidate and stale-if-error](https://www.rfc-editor.org/rfc/rfc5861)
- [MDN: Cache-Control](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control)

---

[Index](../../README.md) · [← 45 Developer experience](../45-developer-experience/README.md) · [47 Storage and backup →](../47-storage-backup/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

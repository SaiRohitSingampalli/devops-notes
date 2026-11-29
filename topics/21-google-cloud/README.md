# Google Cloud operations and architecture

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Cloud foundations, IAM, networking, and IaC.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Understand scope before deployment

Learn organizations, folders, projects, billing accounts, IAM policies, service accounts, regions, and zones. Google Cloud VPC networks are global resources with regional subnets; individual products still have their own location and availability semantics. A global resource name does not mean every data path survives every regional failure.

Separate human identities from workload identities. Prefer federation where it fits the environment rather than distributing long-lived service-account keys. Inspect the complete principal and resource policy when diagnosing permission failures.

## Choose compute by workload

Compute Engine provides VM control and managed instance-group patterns. GKE offers Kubernetes with several operating choices and corresponding responsibilities. Cloud Run provides managed execution for supported container workloads. Functions and event services may fit event-driven tasks. Evaluate startup behavior, concurrency, duration, networking, portability, and cost for the actual workload.

For GKE, understand mode-specific behavior, workload identity, upgrades, network policy, persistent storage, and resource controls. Managed operations reduce some tasks while preserving your responsibility for application correctness and access.

## Data architecture

| Requirement | Questions before choosing a service |
|---|---|
| Relational transactions | Engine compatibility, scaling, HA, recovery, connection limits |
| Globally distributed data | Consistency, latency, residency, schema and cost |
| Object storage | Location, retention, lifecycle, access and restore behavior |
| Event distribution | Delivery guarantees, ordering scope, replay and dead-letter handling |
| Analytics | Data freshness, partitioning, query controls, governance |

Cloud SQL, Spanner, Cloud Storage, Pub/Sub, and BigQuery address different problems. Similar “managed” labels do not imply identical durability, consistency, or recovery contracts.

## Networking and operations

Understand firewall policies, routes, private access, Cloud NAT, load balancing, DNS, and hybrid connectivity. Diagnose from the actual caller's network and identity. Private access options differ by service and direction; do not assume one endpoint pattern fits every product.

```bash
gcloud auth list
gcloud config list
gcloud projects describe YOUR_PROJECT_ID
```

Replace the project ID and use an authorized account. Verify effective configuration before changes. Use Cloud Logging and Cloud Monitoring or your chosen telemetry platform with explicit retention and cost controls. Audit administrative changes and service-account use.

## Reliability engineering

Choose regional and zonal placement from a written failure model. Confirm quotas and allocation capacity for scaling or failover. Test backup recovery in an isolated project with the keys, identity, and network paths it actually needs.

Workload Identity Federation can grant external workloads access using federated credentials. Constrain issuer, audience, subject/attribute mappings, and resource grants. Federation removes one secret-management burden but can widen access if trust conditions are overly broad.

## Practice and interview

Design a Cloud Run or GKE service with a managed database and Pub/Sub worker. Explain deadlines, retries, idempotency, database connection limits, and how you would measure user-visible success.

**Interview:** “Pub/Sub delivered the same business event twice.” Explain the selected subscription's documented guarantees, application deduplication, transactional effects, and why a transport feature alone cannot ensure an external payment happens once.

## Official references and further study

- [Google Cloud architecture framework](https://cloud.google.com/architecture/framework)
- [Infrastructure reliability guide](https://docs.cloud.google.com/architecture/infra-reliability-guide)
- [Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation)
- [Google Cloud VPC overview](https://cloud.google.com/vpc/docs/vpc)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

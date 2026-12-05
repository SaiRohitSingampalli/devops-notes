# 21 · Google Cloud operations and architecture

[Index](../../README.md) · [← 20 Azure](../20-azure/README.md) · [22 IAM and secrets →](../22-iam-secrets/README.md)

> **In short:** Google Cloud is known for global networking, Kubernetes (GKE), serverless containers (Cloud Run), and data services such as BigQuery and Spanner. This chapter teaches what operations work on Google Cloud needs: the resource hierarchy and gcloud, IAM and service accounts, organization policies, global VPC networks and Shared VPC, load balancing, compute choices, storage, databases, Pub/Sub, logging and monitoring, security controls such as VPC Service Controls, reliability, cost, infrastructure as code, and running Google Cloud for a whole organization.

**Before you start:** Cloud foundations (chapter 18), networking (chapter 03), and identity basics (chapter 22). A Google Cloud project with billing and a budget alert is needed for most labs.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [19 AWS](../19-aws/README.md) · [20 Azure](../20-azure/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [49 DataOps](../49-dataops-pipelines/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core if you use Google Cloud | IAM, networking, Cloud Run, and GKE |
| SRE | Core if you use Google Cloud | Regional design, quotas, and failure modes |
| Platform engineer | Core if you use Google Cloud | Shared VPC, organization policies, and project factories |

## Contents

- [1. How Google Cloud is organized](#1-how-google-cloud-is-organized)
- [2. IAM: principals, roles, and policies](#2-iam-principals-roles-and-policies)
- [3. Organization policies and governance](#3-organization-policies-and-governance)
- [4. A note on the shape of a Google Cloud organization](#4-a-note-on-the-shape-of-a-google-cloud-organization)
- [5. Networking](#5-networking)
- [6. Load balancing and the edge](#6-load-balancing-and-the-edge)
- [7. Compute: choosing and running it](#7-compute-choosing-and-running-it)
- [8. Storage](#8-storage)
- [9. Databases and analytics](#9-databases-and-analytics)
- [10. Messaging and events](#10-messaging-and-events)
- [11. Observability and operations](#11-observability-and-operations)
- [12. Security services and controls](#12-security-services-and-controls)
- [13. Reliability and disaster recovery](#13-reliability-and-disaster-recovery)
- [14. Cost management](#14-cost-management)
- [15. Infrastructure as code](#15-infrastructure-as-code)
- [16. A reference architecture: a web service on Google Cloud](#16-a-reference-architecture-a-web-service-on-google-cloud)
- [17. Google Cloud at organization scale (for senior engineers)](#17-google-cloud-at-organization-scale-for-senior-engineers)
- [18. Troubleshooting guide](#18-troubleshooting-guide)
- [19. Practice labs](#19-practice-labs)
- [20. Interview questions](#20-interview-questions)
- [21. Cheat sheet](#21-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–4 cover how Google Cloud is organized, IAM and service accounts, and organization policies. Sections 5–10 cover the core services: networking, load balancing, compute, storage, databases, and messaging. Sections 11–16 cover operating it: observability, security, reliability, cost, infrastructure as code, and a reference architecture. Section 17 is for senior engineers. Sections 18–21 are for practice.

## 1. How Google Cloud is organized

```mermaid
flowchart TB
  O[Organization: example.com] --> F1[Folder: production]
  O --> F2[Folder: non-production]
  O --> F3[Folder: shared]
  F1 --> P1[Project: shop-prod]
  F2 --> P2[Project: shop-dev]
  F3 --> P3[Project: net-host-prod, Shared VPC host]
  P1 --> R[Resources: Cloud Run services, Cloud SQL, buckets]
  B[Billing account] -.pays for.-> P1
  B -.pays for.-> P2
```

| Level | What it is | Key facts |
|---|---|---|
| **Organization** | The root, tied to your Cloud Identity or Google Workspace domain | Org-wide IAM and organization policies live here |
| **Folder** | Groups projects (and other folders) | Usually by environment, business unit, or both |
| **Project** | The basic container for resources, APIs, IAM, quotas, and billing | Has a **project ID** (globally unique, permanent), a project number, and a display name |
| **Billing account** | Pays for linked projects | Separate from the hierarchy; permissions on it are separate too |

**Resource scope:** some resources are **global** (VPC networks, global load balancers, images, firewall policies), some **regional** (subnets, Cloud Run services, Cloud SQL instances, regional managed instance groups), and some **zonal** (VM instances, zonal disks). Note: a global resource name does not mean every data path survives every regional failure; check each product's location and failover behavior.

**APIs must be enabled per project** before use (`gcloud services enable run.googleapis.com`).

**Labels** (key-value metadata for cost and organization) and **tags** (governed key-value pairs that can drive IAM conditions, organization policies, and firewall policies) are different features.

### The gcloud CLI

```bash
gcloud init                                         # sign in and create a default configuration
gcloud config configurations create shop-dev        # one configuration per project or account
gcloud config set project shop-dev
gcloud config set run/region europe-west1
gcloud config list                                  # what will the next command use?
gcloud auth list                                    # which accounts are signed in
gcloud auth application-default login               # credentials for SDKs, Terraform, and client libraries
gcloud projects describe shop-dev --format="value(projectNumber)"
gcloud run services list --filter="metadata.name~shop" --format="table(metadata.name,status.url)"
```

**Two kinds of credentials on your machine:** `gcloud auth login` is for the `gcloud` tool itself; **Application Default Credentials** (ADC, from `gcloud auth application-default login`) are what SDKs and Terraform use. "It works in gcloud but not in Terraform" is often an ADC problem. In the cloud, ADC comes from the attached service account automatically.

## 2. IAM: principals, roles, and policies

### Principals

| Principal | Example |
|---|---|
| Google account (user) | `user:ana@example.com` |
| Google group | `group:shop-devs@example.com`. **Grant roles to groups**, not individuals |
| Service account | `serviceAccount:shop-api@shop-prod.iam.gserviceaccount.com` |
| Domain | `domain:example.com` (everyone in the domain; use rarely) |
| Federated identities | Workforce Identity Federation (people from another identity provider) and Workload Identity Federation (external workloads) |

### Roles

| Kind | Examples | Advice |
|---|---|---|
| Basic | Owner, Editor, Viewer | Avoid in production: they cover almost every service |
| Predefined | `roles/run.developer`, `roles/cloudsql.client`, `roles/storage.objectViewer` | The normal choice |
| Custom | Your own permission list | For specific needs; maintain them as permissions evolve |

### Allow policies and inheritance

An **allow policy** on a resource contains **bindings**: a role and the members who have it, optionally with a **condition**. Policies are **inherited**: a binding on a folder applies to every project and resource below it. Effective access is the **union** of all bindings from the resource up to the organization, so you cannot remove an inherited grant with an allow policy lower down. To block access, use **deny policies**, which take precedence over allow policies. **Principal access boundary** policies limit which resources a principal can access at all.

```bash
gcloud projects add-iam-policy-binding shop-prod \
  --member="group:shop-devs@example.com" --role="roles/run.viewer"

# Time-limited access with an IAM condition (for example during an incident)
gcloud projects add-iam-policy-binding shop-prod \
  --member="group:oncall@example.com" --role="roles/compute.instanceAdmin.v1" \
  --condition='expression=request.time < timestamp("2026-12-01T00:00:00Z"),title=temporary-incident-access'

gcloud projects get-iam-policy shop-prod --format=json
```

**Tools:** the **Policy Troubleshooter** explains why a principal has or lacks a permission; **IAM recommender** suggests removing unused permissions; **Policy Analyzer** answers "who can access this resource?"; **Privileged Access Manager** provides just-in-time, approved elevation.

### Service accounts

A service account is an identity for workloads. There are two ways to use one, and one way to avoid:

| Method | How | Notes |
|---|---|---|
| **Attach** it to a resource | A Cloud Run service, VM, or GKE workload runs as the service account; credentials come from the metadata server | The deployer needs `roles/iam.serviceAccountUser` on the service account ("act as") |
| **Impersonate** it | A person or system gets short-lived tokens for it (`--impersonate-service-account`) | Requires `roles/iam.serviceAccountTokenCreator`; good for admin tasks and Terraform |
| Service account **keys** | A downloaded JSON private key | **Avoid**: long-lived, easy to leak. Disable key creation with an organization policy |

Give each workload **its own** service account with only the roles it needs. In older projects, the **default compute service account** may have the Editor role; do not use it for workloads, and remove that grant. Organizations created since 2024 get secure-by-default organization policies that disable automatic Editor grants and service account key creation.

### Workload Identity Federation

External workloads (GitHub Actions, GitLab, AWS, Azure, any OIDC or SAML provider) exchange their own tokens for Google credentials, with no key:

```bash
gcloud iam workload-identity-pools create github --location=global --display-name="GitHub Actions"

gcloud iam workload-identity-pools providers create-oidc shop-repo \
  --location=global --workload-identity-pool=github \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.ref=assertion.ref" \
  --attribute-condition="assertion.repository == 'example-org/shop' && assertion.ref == 'refs/heads/main'"

gcloud projects add-iam-policy-binding shop-prod --role="roles/run.developer" \
  --member="principalSet://iam.googleapis.com/projects/PROJECT_NUMBER/locations/global/workloadIdentityPools/github/attribute.repository/example-org/shop"
```

**The risk:** federation removes key management, but loose trust settings can widen access. Always set an **attribute condition** (which repository, which branch or environment), and grant roles to specific attributes, never to the whole pool. For GKE, **Workload Identity Federation for GKE** maps Kubernetes service accounts to IAM in the same keyless way.

## 3. Organization policies and governance

**Organization policies** restrict *what configurations are allowed*, regardless of IAM permissions. They are set on the organization, folders, or projects and inherited.

| Constraint | Effect |
|---|---|
| `gcp.resourceLocations` | Resources only in approved locations |
| `iam.disableServiceAccountKeyCreation` | No downloadable service account keys |
| `iam.allowedPolicyMemberDomains` | IAM grants only to identities from your domains (blocks sharing with outsiders) |
| `compute.vmExternalIpAccess` | No (or only listed) VMs with external IPs |
| `storage.publicAccessPrevention` | Buckets can never be public |
| `compute.requireOsLogin` | SSH access to VMs through IAM (OS Login) |
| `sql.restrictPublicIp` | Cloud SQL instances without public IPs |
| `compute.skipDefaultNetworkCreation` | New projects do not get the permissive default network |

Policies are written as YAML and applied with `gcloud org-policies set-policy policy.yaml`:

```yaml
name: organizations/123456789012/policies/iam.disableServiceAccountKeyCreation
spec:
  rules:
    - enforce: true
```

```yaml
name: folders/987654321098/policies/gcp.resourceLocations
spec:
  rules:
    - values:
        allowedValues:
          - in:europe-west1-locations
          - in:europe-west4-locations
```

**Roll out safely** with a **dry-run** spec first (it logs what would be denied without blocking), then enforce on a test folder, then broadly. **Custom constraints** (written in CEL) cover rules the built-in ones do not.

**Finding things:** **Cloud Asset Inventory** searches every resource and IAM policy across the organization:

```bash
gcloud asset search-all-resources --scope=organizations/123456789012 \
  --asset-types=storage.googleapis.com/Bucket --format="table(name,location)"
gcloud asset search-all-iam-policies --scope=organizations/123456789012 \
  --query="policy:roles/owner" --format="table(resource,policy.bindings.members)"
```

## 4. A note on the shape of a Google Cloud organization

A common layout: folders for **production**, **non-production**, and **shared** (or per business unit, then per environment); one project per application per environment; **Shared VPC host projects** per environment owned by the network team (section 5); a **logging project** receiving aggregated log sinks; a **security project** for Security Command Center and key management. New projects are created by a **project factory** (Terraform) that applies labels, billing, IAM groups, enabled APIs, budgets, and network attachment. Google's enterprise foundations blueprint is a good reference design (chapter 18).

## 5. Networking

### Global VPC networks with regional subnets

A Google Cloud **VPC network is global**: one network can have subnets in many regions, and VMs in different regions talk over Google's backbone using internal IPs without peering. **Subnets are regional** (they span all zones in the region).

| Component | Behavior to know |
|---|---|
| Auto mode vs custom mode | Auto mode creates a subnet in every region with fixed ranges; use **custom mode** for real networks so you control address plans |
| Default network | Auto mode with permissive rules; delete it, or prevent it with an organization policy |
| VPC firewall rules | Stateful; priority 0–65535 (lower wins); target instances by **network tags** or (better) **service accounts**; implied rules deny all ingress and allow all egress |
| Hierarchical and network firewall policies | Firewall rules at the organization, folder, or network level; central teams enforce baselines that projects cannot override |
| Cloud NAT | Managed, regional outbound NAT for resources without external IPs (no NAT VMs) |
| Cloud Router | Dynamic routing (BGP) for VPN, Interconnect, and Cloud NAT |
| **Private Google Access** | VMs without external IPs can reach Google APIs (a per-subnet setting) |
| **Private Service Connect** | Private endpoints in your network for Google APIs and for services published by other projects or vendors |
| Private services access | VPC peering-based private connectivity for some managed services (for example Cloud SQL and Memorystore private IP) |
| **Shared VPC** | A **host project** owns the network; **service projects** attach and deploy into its subnets. The network team manages routing and firewalls centrally; application teams manage only their workloads |
| VPC Network Peering | Connects two networks; not transitive |
| Network Connectivity Center | Hub-and-spoke connectivity across VPCs, VPNs, and Interconnects |
| Cloud VPN (HA VPN) and Cloud Interconnect | Hybrid connectivity over the internet or dedicated links |
| Cloud DNS | Public and private zones, forwarding zones, DNS peering, and response policies |
| **Identity-Aware Proxy (IAP)** | SSH, RDP, and TCP forwarding to VMs without external IPs or VPNs, controlled by IAM; also protects web apps |
| Connectivity Tests | Analyze whether a path between two endpoints is allowed and why not |

```bash
gcloud compute networks create shop-vpc --subnet-mode=custom
gcloud compute networks subnets create shop-ew1 --network=shop-vpc --region=europe-west1 \
  --range=10.60.0.0/20 --enable-private-ip-google-access

# Allow Google load balancer health checks to reach the app
gcloud compute firewall-rules create allow-lb-health-checks \
  --network=shop-vpc --direction=INGRESS --action=ALLOW --rules=tcp:8080 \
  --source-ranges=35.191.0.0/16,130.211.0.0/22 --target-tags=shop-web

gcloud compute ssh shop-vm-01 --zone=europe-west1-b --tunnel-through-iap   # no external IP needed
```

## 6. Load balancing and the edge

**Cloud Load Balancing** is a family:

| Type | Use |
|---|---|
| Global external Application Load Balancer | HTTP(S) entry with a single anycast IP worldwide, routing to backends in many regions, with automatic failover between regions |
| Regional external and internal Application Load Balancers | HTTP(S) within one region, including private internal services |
| Proxy Network Load Balancers | TCP with TLS offload, global or regional |
| Passthrough Network Load Balancers | Layer-4 TCP/UDP, preserving client IPs, regional |

Concepts: a **forwarding rule** (IP and port) → **target proxy** → **URL map** (routing rules) → **backend services** (with **health checks**) → backends: instance groups, network endpoint groups (NEGs), or **serverless NEGs** for Cloud Run. Add **Cloud CDN** for caching and **Cloud Armor** for WAF rules and DDoS protection on backend services. **Certificate Manager** and Google-managed certificates handle TLS.

Health checks come from Google's ranges (`35.191.0.0/16` and `130.211.0.0/22`); firewall rules must allow them, or every backend is marked unhealthy.

## 7. Compute: choosing and running it

| Option | Choose when | Main questions |
|---|---|---|
| **Cloud Run** | HTTP services, workers, and jobs in containers; scale to zero; minimal operations | Request timeouts, concurrency, cold starts, networking to private resources |
| **GKE Autopilot** | Kubernetes with Google managing nodes; pay per pod resources | Fits Autopilot's constraints (no privileged pods, some node-level features limited)? |
| **GKE Standard** | Full Kubernetes control: special node types, daemons, custom node configuration | Can the team manage node pools, upgrades, and capacity? |
| **Compute Engine** | Full VM control, legacy software, special operating systems or licenses | Who patches, images, scales, and heals the VMs? |
| Cloud Run functions | Small event-driven code | Same platform limits as Cloud Run |

### Cloud Run essentials

- Your container must listen on the port in the `PORT` environment variable (8080 by default), on all interfaces.
- **Concurrency**: one instance handles many requests at once (default 80). Set it from the app's real capacity.
- **Scaling**: `--min-instances` keeps warm instances (no cold starts, costs money); `--max-instances` protects downstream systems such as databases.
- **Revisions and traffic**: every deployment creates a revision; split traffic for canaries; tags give each revision its own URL.
- **Identity**: run each service as its own service account; require authentication for internal services (`--no-allow-unauthenticated`), and allow callers with `roles/run.invoker`.
- **Networking**: Direct VPC egress (or a Serverless VPC Access connector) to reach private IPs; ingress settings to accept only internal or load-balancer traffic.
- **Jobs** run containers to completion (batch tasks, migrations).

```bash
gcloud run deploy shop-api \
  --image=europe-west1-docker.pkg.dev/shop-prod/apps/shop-api@sha256:REPLACE_WITH_DIGEST \
  --region=europe-west1 \
  --service-account=shop-api@shop-prod.iam.gserviceaccount.com \
  --no-allow-unauthenticated --min-instances=1 --max-instances=50 --concurrency=80 \
  --no-traffic --tag=canary                         # deploy without sending traffic yet
gcloud run services update-traffic shop-api --region=europe-west1 --to-tags=canary=10
gcloud run services update-traffic shop-api --region=europe-west1 --to-latest    # promote
```

### GKE essentials

| Topic | What to know |
|---|---|
| Modes | **Autopilot** (Google manages nodes, security defaults, per-pod billing) or **Standard** (you manage node pools) |
| Location | **Regional clusters** replicate the control plane and nodes across zones; zonal clusters have a single-zone control plane |
| Release channels | Rapid, Regular, Stable, and Extended control the upgrade pace; use **maintenance windows and exclusions** to control timing |
| Networking | VPC-native clusters use alias IP ranges for pods and services: plan secondary ranges large enough; GKE Dataplane V2 (eBPF) enforces network policies |
| Identity | Workload Identity Federation for GKE, so pods call Google APIs without keys |
| Supply chain | Artifact Registry with vulnerability scanning; Binary Authorization to allow only trusted images |
| Upgrades | Surge or blue-green node pool upgrades; pod disruption budgets (chapter 09) |
| Backup | Backup for GKE for workloads and persistent volumes |

### Compute Engine essentials

- **Machine families**: E2 (cost-optimized), N-series and C-series (general and compute-optimized), M (memory-optimized), A and G (GPUs), and Arm options (Tau T2A, Axion-based C4A). Custom machine types set exact CPU and memory.
- **Discounts**: sustained-use discounts apply automatically to some families; committed-use discounts for 1 or 3 years; **Spot VMs** for interruptible work.
- **Managed instance groups (MIGs)**: VMs from an **instance template**, zonal or **regional** (spread across zones), with autoscaling, **autohealing** (recreate VMs that fail a health check), and rolling updates.
- **Access**: OS Login (SSH permissions from IAM) and IAP tunnels instead of SSH keys in metadata and public IPs.
- **Maintenance**: VMs are usually **live-migrated** during host maintenance without reboot.

## 8. Storage

### Cloud Storage

| Topic | What to know |
|---|---|
| Location | Region, dual-region, or multi-region. Dual-region with **turbo replication** gives a 15-minute replication target |
| Storage classes | Standard, Nearline, Coldline, Archive (cheaper storage, retrieval fees, and minimum storage durations of 30, 90, and 365 days); **Autoclass** moves objects automatically |
| Access | **Uniform bucket-level access** (IAM only; recommended) instead of per-object ACLs; **public access prevention** |
| Protection | **Soft delete** (deleted objects recoverable for a retention window, 7 days by default), **object versioning**, **retention policies** and **Bucket Lock** (WORM), object retention lock |
| Lifecycle | Rules to change class or delete by age, version count, or other conditions |
| Sharing | **Signed URLs** for temporary access to one object |

```bash
gcloud storage buckets create gs://shop-prod-assets --location=europe-west1 \
  --uniform-bucket-level-access --public-access-prevention
gcloud storage cp -r ./public gs://shop-prod-assets/static/
gcloud storage buckets update gs://shop-prod-assets --versioning
gcloud storage ls --all-versions gs://shop-prod-assets/reports/
gcloud storage ls --soft-deleted gs://shop-prod-assets/reports/     # objects you can still restore
```

Use `gcloud storage` (the older `gsutil` tool is legacy).

### Other storage

| Service | Use |
|---|---|
| Persistent Disk and Hyperdisk | Block storage for VMs and GKE; zonal or regional (synchronously replicated across two zones) |
| Filestore | Managed NFS |
| Backup and DR Service | Centralized backups for VMs, databases, and more |

## 9. Databases and analytics

| Requirement | Service | Questions before choosing |
|---|---|---|
| Relational transactions, standard engines | **Cloud SQL** (PostgreSQL, MySQL, SQL Server) | Engine compatibility, high availability, connection limits, maintenance behavior |
| High-performance PostgreSQL | **AlloyDB** | Performance needs, analytics on operational data, cost |
| Globally distributed, strongly consistent relational | **Spanner** | Schema and key design, latency between regions, cost |
| Documents for apps | **Firestore** | Query model, consistency, data size |
| Huge-scale wide-column | **Bigtable** | Row key design, throughput, time-series access |
| Cache | **Memorystore** (Redis, Valkey, Memcached) | Failure behavior, eviction, persistence |
| Analytics warehouse | **BigQuery** | Partitioning, query costs, governance |

### Cloud SQL essentials

- **High availability**: a primary and a standby in another zone of the region, with synchronous replication; automatic failover (usually around a minute). The Enterprise Plus edition adds near-zero-downtime maintenance.
- **Read replicas**, including in other regions, for read scaling and disaster recovery.
- **Backups and point-in-time recovery**; test restores.
- **Connections**: use the **Cloud SQL Auth Proxy** or language connectors (encrypted, IAM-authorized; `roles/cloudsql.client`), and **IAM database authentication** where supported. Prefer **private IP**.
- **Connection limits**: with autoscaling clients, maximum instances × pool size per instance must stay below the database's connection limit. Size pools and cap Cloud Run `--max-instances` accordingly, or put a connection pooler in between.

### Spanner essentials

Spanner scales horizontally like NoSQL while offering SQL, schemas, and strongly consistent transactions, including across regions. Choose **primary keys** that spread writes (avoid monotonically increasing keys, which create hotspots), and choose regional or multi-region configurations by latency and availability needs.

### BigQuery cost basics

You pay for storage and for queries (bytes scanned on on-demand pricing, or reserved capacity). Control costs by selecting only needed columns (not `SELECT *`), partitioning and clustering tables, requiring partition filters, and checking the cost before running:

```bash
bq query --use_legacy_sql=false --dry_run \
  'SELECT word, word_count FROM `bigquery-public-data.samples.shakespeare` WHERE corpus = "hamlet"'
bq query --use_legacy_sql=false --maximum_bytes_billed=1000000000 'SELECT ...'   # fail if > ~1 GB
```

## 10. Messaging and events

| Service | Use |
|---|---|
| **Pub/Sub** | Global publish/subscribe messaging; push, pull, and export subscriptions (to BigQuery or Cloud Storage) |
| Eventarc | Routes events from Google Cloud services and Pub/Sub to Cloud Run and other targets |
| Cloud Tasks | Task queues with rate limits and scheduled delivery to HTTP targets |
| Cloud Scheduler | Cron-style schedules |
| Workflows | Orchestrates calls to services and APIs with retries and state |

### Pub/Sub essentials

- Delivery is **at least once** by default: a message can arrive more than once (for example after an acknowledgment deadline expires). **Exactly-once delivery** can be enabled for pull subscriptions (within a region), but your *business effects* (charging a card, sending an email) still need idempotency.
- **Acknowledgment deadline**: if a subscriber does not ack in time, the message is redelivered. Set it above your processing time, or extend it while working.
- **Ordering keys** keep order per key (within a region), at some cost to throughput.
- **Dead-letter topics** catch messages that fail too many times; **retry policies** add backoff. The Pub/Sub service agent needs permission to publish to the dead-letter topic and to subscribe to the source subscription.
- **Retention and seek** let you replay messages (for example after fixing a bug).

```bash
gcloud pubsub topics create orders
gcloud pubsub topics create orders-dead-letter
gcloud pubsub subscriptions create orders-worker --topic=orders \
  --ack-deadline=60 --dead-letter-topic=orders-dead-letter --max-delivery-attempts=10 \
  --min-retry-delay=10s --max-retry-delay=600s
gcloud pubsub topics publish orders --message='{"order_id":"A1B2"}' --attribute=type=created
gcloud pubsub subscriptions pull orders-worker --limit=5          # without --auto-ack: will be redelivered
```

**"Pub/Sub delivered the same business event twice."** That is allowed by at-least-once delivery. Make the consumer idempotent: record processed message or business IDs in the same transaction as the effect, use idempotency keys with payment providers, and make writes upserts. A transport feature alone cannot guarantee that an external side effect happens exactly once.

## 11. Observability and operations

| Tool | Answers |
|---|---|
| **Cloud Logging** | Application and platform logs. Log buckets with retention, the Log Router with **sinks** (to other buckets, BigQuery, Pub/Sub, Cloud Storage), **exclusion filters** to drop noisy logs, and Log Analytics (SQL on logs) |
| **Cloud Monitoring** | Metrics, dashboards, **uptime checks**, alerting policies, and **SLO monitoring**; Managed Service for Prometheus and PromQL |
| Cloud Trace, Cloud Profiler, Error Reporting | Request latency breakdowns, continuous profiling, grouped exceptions |
| **Cloud Audit Logs** | Admin Activity (always on), Data Access (mostly off by default; can be costly), System Event, and Policy Denied logs |
| Personalized Service Health | Google Cloud incidents affecting your projects |
| Active Assist | Recommendations: idle resources, rightsizing, IAM |

```bash
gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="shop-api" AND severity>=ERROR' \
  --freshness=1h --limit=20 --format=json
gcloud logging read 'logName:"cloudaudit.googleapis.com%2Factivity" AND protoPayload.methodName:"SetIamPolicy"' \
  --freshness=1d --limit=20 --format="table(timestamp,protoPayload.authenticationInfo.principalEmail,resource.labels.project_id)"
```

**Organization-wide logging:** create **aggregated sinks** at the organization or folder level that send audit logs to a central logging project (and BigQuery for analysis), so evidence survives even if a project is deleted. Set log bucket retention deliberately; the default bucket keeps logs for 30 days.

## 12. Security services and controls

| Service | Purpose |
|---|---|
| **Cloud KMS** | Keys in key rings by location; automatic rotation; customer-managed encryption keys (CMEK) for many services; Cloud HSM and external key management for stricter needs |
| **Secret Manager** | Versioned secrets with IAM per secret, replication policies, and rotation notifications |
| **Security Command Center** | Posture findings, threats, and vulnerabilities across the organization |
| **VPC Service Controls** | **Service perimeters** around projects that stop data from leaving through Google APIs (for example, copying a bucket to an outside project), even with valid credentials |
| Identity-Aware Proxy | Access to apps and VMs based on identity and context instead of network location |
| Cloud Armor | WAF and DDoS protection on load balancers |
| Binary Authorization, Artifact Analysis | Allow only trusted, scanned container images |
| Sensitive Data Protection | Discover and de-identify sensitive data |

**VPC Service Controls** in practice: put data projects (BigQuery, Cloud Storage, Cloud SQL) inside a perimeter; define **access levels** (trusted networks and devices) and **ingress and egress rules** for legitimate cross-perimeter flows. Always start in **dry-run mode**, study the violation logs, add rules, then enforce. Errors mention "Request is prohibited by organization's policy" with a unique identifier you can search in the logs.

## 13. Reliability and disaster recovery

| Layer | Practice |
|---|---|
| Compute | Regional MIGs, regional GKE clusters, Cloud Run (regional by design) with enough max instances |
| Data | Cloud SQL HA plus cross-region replicas; Spanner multi-region configurations; dual- or multi-region Cloud Storage; regional persistent disks |
| Traffic | Global external Application Load Balancer with backends in several regions, failing over automatically on health checks |
| Backups | Backup and DR Service, Cloud SQL backups, Backup for GKE, bucket soft delete and retention; copies in another project with separate permissions |
| Capacity | Quotas and capacity in recovery regions; **reservations** for critical capacity |
| Testing | Restore drills in an isolated project with the keys, identities, and network paths the restore really needs |

A global VPC or a global load balancer does not make the application multi-region: the backends, databases, and their dependencies must exist and be tested in each region.

## 14. Cost management

- **Billing export to BigQuery** for detailed analysis; **budgets** with alerts (which can publish to Pub/Sub for automation); **labels** on every resource for allocation.
- **Discounts**: sustained-use discounts (automatic, some families), committed-use discounts (resource-based or spend-based), Spot VMs.
- **Watch for**: Cloud Run minimum instances and always-allocated CPU, BigQuery on-demand scans, logging ingestion (use exclusions and retention), network egress and inter-zone traffic, idle disks and IPs, oversized VMs (use rightsizing recommendations).
- **Network tiers**: Premium tier (Google's backbone, the default) or Standard tier (cheaper, uses the public internet more).

## 15. Infrastructure as code

| Tool | Notes |
|---|---|
| Terraform / OpenTofu (`google` and `google-beta` providers) | The most common choice; Google's Cloud Foundation Toolkit and the enterprise foundations blueprint provide modules |
| Infrastructure Manager | Google-managed Terraform runs |
| Config Connector | Manage Google Cloud resources as Kubernetes custom resources (fits GitOps, chapter 15) |
| Deployment Manager | Deprecated; migrate to Terraform or Infrastructure Manager |

## 16. A reference architecture: a web service on Google Cloud

```mermaid
flowchart TB
  U[Users] --> LB[Global external Application Load Balancer with Cloud Armor and Cloud CDN]
  LB --> NEG[Serverless NEG]
  NEG --> CR[Cloud Run service: shop-api, own service account]
  CR --> SQL[(Cloud SQL PostgreSQL, HA, private IP)]
  CR --> MS[(Memorystore)]
  CR --> PS[Pub/Sub topic: orders] --> WK[Cloud Run worker] --> SQL
  PS --> DL[Dead-letter topic]
  CR --> SMG[Secret Manager]
  CR --> GCS[Cloud Storage bucket]
  CR --> OBS[Cloud Logging, Monitoring, Trace]
  subgraph Perimeter[VPC Service Controls perimeter]
    SQL
    GCS
  end
```

| Choice | Reason |
|---|---|
| Projects per environment in folders; Shared VPC per environment | Isolation; central network control |
| Global load balancer with Cloud Armor | One IP, TLS, WAF, CDN, room to add regions |
| Cloud Run with dedicated service accounts, `--max-instances` sized to the database | Low operations; protects Cloud SQL connection limits |
| Cloud SQL HA with private IP and the Auth Proxy connector | Zone failure tolerance, no public database endpoint |
| Pub/Sub with dead-letter topic and idempotent worker | Absorbs spikes; safe redelivery |
| VPC Service Controls around data | Prevents data exfiltration through Google APIs |
| Alerting on SLOs (latency and error rate), oldest unacked message age, and dead-letter count | Symptom-based alerting (chapter 28) |

**Design questions to answer before launch:** request deadlines at each hop, retry policies and their budgets, idempotency of every consumer, database connection limits under maximum scale, and how you measure user-visible success (an SLO on the load balancer's request metrics).

## 17. Google Cloud at organization scale (for senior engineers)

| Topic | Guidance |
|---|---|
| Hierarchy and project factory | Folders by environment and business unit; projects created only through a Terraform project factory with labels, budgets, groups, APIs, and network attachment |
| Network | Shared VPC host projects per environment, hierarchical firewall policies for baselines, Cloud NAT and Private Service Connect, central Cloud DNS with forwarding to on-premises |
| IAM | Groups only, no basic roles in production, deny policies for high-risk permissions, principal access boundaries, Privileged Access Manager for elevation, regular IAM recommender reviews |
| Organization policies | The secure-by-default set plus location, external IP, public access, and domain-restricted sharing constraints; changes rolled out with dry-run |
| Data protection | VPC Service Controls perimeters with documented ingress and egress rules; CMEK where required; Sensitive Data Protection scans |
| Logging and security operations | Aggregated audit sinks to a central project and BigQuery; Security Command Center across the organization; alerting on IAM and policy changes (chapter 57) |
| GKE fleets | Release channels, maintenance windows, and exclusions managed centrally; fleet features for policy and configuration |
| Cost | Billing export dashboards per team, committed-use discount management, BigQuery reservations or cost controls |
| Support and quotas | Support level matched to criticality; quota and reservation planning, including recovery regions |

## 18. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `PERMISSION_DENIED: Permission 'x' denied on resource` | Missing role, a deny policy, a principal access boundary, or wrong identity | Policy Troubleshooter; check which identity is used (`gcloud auth list`, ADC, attached service account) |
| `SERVICE_DISABLED` or "API has not been used in project" | API not enabled | `gcloud services enable SERVICE.googleapis.com` |
| Works in gcloud, fails in Terraform or SDKs | Application Default Credentials missing or a different account | `gcloud auth application-default login`, or impersonation; check the quota project |
| `Constraint constraints/... violated` | An organization policy blocks the configuration | Comply, or request an exception at the right level |
| `QUOTA_EXCEEDED` or `ZONE_RESOURCE_POOL_EXHAUSTED` | Quota reached, or no capacity for that machine type in the zone | Request quota; try other zones or machine types; use reservations |
| VM without external IP cannot reach the internet | No Cloud NAT for the region | Add Cloud NAT on a Cloud Router |
| VM without external IP cannot reach Google APIs | Private Google Access off on the subnet, or DNS for private endpoints wrong | Enable Private Google Access, or configure Private Service Connect and DNS |
| Load balancer reports all backends unhealthy | Firewall blocks Google health check ranges, or wrong health check port or path | Allow `35.191.0.0/16` and `130.211.0.0/22`; fix the health check |
| Cloud Run: container failed to start and listen on the port | App listens on the wrong port or only on localhost | Listen on `0.0.0.0:$PORT` |
| Cloud Run returns 429 or 503 under load | Max instances reached, concurrency too high for the app, slow startup | Raise limits carefully; tune concurrency; min instances; faster startup |
| Cloud SQL `too many connections` | Autoscaled clients times pool size exceeds the limit | Lower pool sizes and max instances; use a pooler; larger tier |
| GKE pods get `403` calling Google APIs | Workload Identity Federation for GKE not configured for that Kubernetes service account | Grant IAM roles to the Kubernetes service account principal (or bind it to a service account) |
| GKE cannot schedule pods: IP exhaustion | Pod secondary range too small | Add ranges (discontiguous multi-pod CIDR) or plan larger ranges for new clusters |
| `Request is prohibited by organization's policy` with an identifier | VPC Service Controls perimeter | Search the identifier in audit logs; add an ingress or egress rule if legitimate |
| Messages redelivered repeatedly | Ack deadline shorter than processing time, or the handler crashes | Extend deadlines, fix the handler, use dead-letter topics, make processing idempotent |
| BigQuery bill spike | `SELECT *` on large tables, missing partition filters | Dry runs, require partition filters, maximum bytes billed, reservations |

## 19. Practice labs

### Lab 1: gcloud configurations and credentials (basic)

Install the CLI, run `gcloud init`, and create two configurations for two projects. Switch between them with `gcloud config configurations activate`. Run `gcloud auth list` and `gcloud auth application-default login`, and explain the difference. Create a budget with an alert for your lab project.

### Lab 2: who has access, and why? (basic)

Grant a test group `roles/viewer` on a folder (or project) and `roles/storage.objectViewer` on one bucket. Use the Policy Troubleshooter (`gcloud policy-intelligence troubleshoot-policy iam //cloudresourcemanager.googleapis.com/projects/PROJECT_ID --principal-email=USER --permission=storage.objects.get`) to explain an allowed and a denied permission. Then explain why you cannot remove the folder-level access by editing the project's policy, and what you would use instead.

### Lab 3: deploy and canary on Cloud Run (intermediate)

Build the sample application from [Project 1](../../projects/01-local-service/README.md), push it to Artifact Registry, and deploy it to Cloud Run with its own service account, `--no-allow-unauthenticated`, and `--set-env-vars=BIND=0.0.0.0` (the app listens on localhost by default). Call it with an identity token (`curl -H "Authorization: Bearer $(gcloud auth print-identity-token)" URL/healthz`). Deploy a second revision with `--no-traffic --tag=canary`, send 10% of traffic to it, then promote or roll back.

### Lab 4: redelivery and dead letters with Pub/Sub (intermediate)

Create the topics and subscription from section 10 with `--max-delivery-attempts=5`. Publish messages, pull them **without** acknowledging, wait past the ack deadline, and pull again: the same message IDs return. Keep not acknowledging until messages move to the dead-letter topic (remember the service agent permissions). Write down how you would make a consumer idempotent for "create order" messages.

### Lab 5: protect and restore objects (intermediate)

Create a bucket with uniform access and public access prevention. Upload a file, overwrite it, and delete it. List soft-deleted objects with `gcloud storage ls --soft-deleted` and restore the file with `gcloud storage restore`. Turn on versioning and repeat; compare the two protections. Add a lifecycle rule that deletes non-current versions after 30 days.

### Lab 6: keyless deployment from GitHub Actions (advanced)

Set up Workload Identity Federation for one repository and branch (section 2), grant only the roles needed to deploy one Cloud Run service, and deploy from a workflow using OIDC. Then try the same workflow from another branch and confirm it is refused by the attribute condition. Explain what would happen if the condition were missing.

### Lab 7: BigQuery cost awareness (advanced)

Choose a large public dataset. Run `--dry_run` for `SELECT *`, for a query selecting two columns, and for a query with a partition filter (on a partitioned table), and compare the bytes processed. Run one query with `--maximum_bytes_billed` set too low and read the error. Write two team rules that would prevent surprise bills.

### Lab 8: an organization design (senior)

Design the folder structure, Shared VPC layout, project factory inputs, organization policy baseline, IAM model (groups, deny policies, elevation), logging sinks, and a VPC Service Controls rollout plan (dry-run, violation analysis, enforcement) for a company with three product lines and strict data-exfiltration requirements.

## 20. Interview questions

<details><summary><b>1. (Basic) Explain organizations, folders, projects, and billing accounts.</b></summary>

The organization is the root tied to your domain; folders group projects by environment or business unit; projects contain resources, APIs, IAM, and quotas; billing accounts pay for linked projects and have their own permissions. IAM and organization policies are inherited down the hierarchy.

</details>

<details><summary><b>2. (Basic) Why avoid basic roles?</b></summary>

Owner, Editor, and Viewer cover almost every service in a project, so they grant far more than most people or workloads need. Predefined roles scoped to a service, or custom roles, follow least privilege and are easier to audit.

</details>

<details><summary><b>3. (Basic) How should workloads authenticate to Google Cloud?</b></summary>

With an attached service account per workload (on Cloud Run, Compute Engine, or GKE through Workload Identity Federation for GKE), or Workload Identity Federation for external systems. Avoid service account keys; disable their creation with an organization policy.

</details>

<details><summary><b>4. (Basic) What does it mean that a VPC network is global?</b></summary>

One network can have subnets in many regions, and resources communicate across regions with internal IPs over Google's backbone without peering. Subnets are regional, and each product's availability is still regional or zonal, so a global network alone does not make an application multi-region.

</details>

<details><summary><b>5. (Intermediate) How does IAM inheritance work, and how do you block an inherited grant?</b></summary>

Effective permissions are the union of allow policies from the resource up to the organization, so a lower-level allow policy cannot remove an inherited grant. Remove it where it was granted, or use a deny policy (or principal access boundary) to block specific permissions.

</details>

<details><summary><b>6. (Intermediate) What is Shared VPC and why use it?</b></summary>

A host project owns a VPC network and service projects deploy resources into its subnets. The network team centrally manages addressing, routing, firewalls, and hybrid connectivity, while application teams keep control of their workloads in their own projects with separate IAM and billing.

</details>

<details><summary><b>7. (Intermediate) Cloud Run, GKE Autopilot, GKE Standard, or Compute Engine?</b></summary>

Cloud Run for containerized HTTP services and jobs with minimal operations and scale to zero; GKE Autopilot for Kubernetes without node management; GKE Standard for full control over nodes and special configurations; Compute Engine for full VM control or legacy software. Weigh timeouts, concurrency, networking, portability, cost, and team skills.

</details>

<details><summary><b>8. (Intermediate) Cloud SQL, AlloyDB, Spanner, Firestore, or Bigtable?</b></summary>

Cloud SQL for standard relational engines at moderate scale; AlloyDB for demanding PostgreSQL workloads; Spanner for horizontally scalable, strongly consistent relational data across regions; Firestore for application documents; Bigtable for very high-throughput wide-column data such as time series. Decide by consistency, scale, query model, latency, and recovery needs.

</details>

<details><summary><b>9. (Intermediate) Private Google Access, Private Service Connect, or Cloud NAT?</b></summary>

Private Google Access lets VMs without external IPs reach Google APIs. Private Service Connect creates private endpoints in your network for Google APIs or published services. Cloud NAT gives private resources outbound internet access. They solve different problems and are often used together.

</details>

<details><summary><b>10. (Advanced) Pub/Sub delivered the same business event twice. Why, and what do you do?</b></summary>

Pub/Sub delivers at least once by default; redelivery happens when acknowledgments are late or lost. Even with exactly-once delivery on a subscription, external side effects can repeat. Make consumers idempotent: store processed IDs with the effect in one transaction, use idempotency keys with external systems, and design writes as upserts.

</details>

<details><summary><b>11. (Advanced) What are the risks of Workload Identity Federation?</b></summary>

If attribute mappings and conditions are too broad, any workload from the provider (for example any repository on GitHub) might obtain access. Restrict the issuer and audience, require attribute conditions on repository and branch or environment, grant roles to specific attributes rather than the whole pool, and grant least-privilege roles.

</details>

<details><summary><b>12. (Advanced) What are VPC Service Controls, and how do you roll them out?</b></summary>

Service perimeters around projects that block data movement through Google APIs across the perimeter boundary, even with valid credentials, reducing exfiltration risk. Roll out in dry-run mode, analyze violation logs, add access levels and ingress and egress rules for legitimate flows, then enforce, and keep rules documented and reviewed.

</details>

<details><summary><b>13. (Advanced) After a traffic spike, Cloud SQL reports too many connections from a Cloud Run service. What happened, and how do you fix it?</b></summary>

Cloud Run scaled out and each instance opened its own pool, so instances × pool size exceeded the database's limit. Cap max instances, size pools to fit, raise concurrency per instance so fewer instances are needed, add a connection pooler, or use a larger tier. Load-test the maximum scale.

</details>

<details><summary><b>14. (Senior) Design guardrails for a new Google Cloud organization.</b></summary>

Folders by environment and business unit, a Terraform project factory, Shared VPC per environment, groups-only IAM with no basic roles and Privileged Access Manager for elevation, the secure-by-default organization policies plus location, external IP, public access, and domain-restricted sharing constraints, aggregated audit log sinks, Security Command Center, and VPC Service Controls around sensitive data, each rolled out with dry-run first.

</details>

<details><summary><b>15. (Senior) BigQuery costs doubled this month. How do you investigate and prevent it?</b></summary>

Use the billing export and the `INFORMATION_SCHEMA` jobs views to find the users, queries, and tables responsible. Typical causes are full scans, missing partition filters, and scheduled queries or dashboards refreshing too often. Prevent with partitioning and clustering, required partition filters, maximum bytes billed, per-user or per-project quotas, reservations for predictable spend, and cost reviews with owners.

</details>

## 21. Cheat sheet

| Task | Command |
|---|---|
| Current configuration | `gcloud config list` |
| Switch configuration | `gcloud config configurations activate NAME` |
| Credentials for SDKs and Terraform | `gcloud auth application-default login` |
| Enable an API | `gcloud services enable SERVICE.googleapis.com` |
| Project IAM policy | `gcloud projects get-iam-policy PROJECT` |
| Why denied? | `gcloud policy-intelligence troubleshoot-policy iam RESOURCE --principal-email=E --permission=P` |
| Search resources org-wide | `gcloud asset search-all-resources --scope=organizations/ID` |
| SSH without an external IP | `gcloud compute ssh VM --tunnel-through-iap` |
| Deploy without traffic, then canary | `gcloud run deploy ... --no-traffic --tag=canary`, `gcloud run services update-traffic ... --to-tags=canary=10` |
| Read logs | `gcloud logging read 'FILTER' --freshness=1h` |
| Estimate a query | `bq query --dry_run 'SQL'` |
| Restore a soft-deleted object | `gcloud storage restore gs://BUCKET/OBJECT#GENERATION` |

| Remember | Detail |
|---|---|
| IAM is a union | Block inherited grants with deny policies |
| Service account keys | Avoid; attach, impersonate, or federate |
| Organization policies | Restrict configurations regardless of IAM; dry-run first |
| VPC | Global network, regional subnets |
| Health checks | Allow `35.191.0.0/16` and `130.211.0.0/22` |
| Cloud Run | Listen on `0.0.0.0:$PORT`; cap max instances for the database |
| Pub/Sub | At least once; consumers must be idempotent |
| VPC Service Controls | Prevents API-level exfiltration; dry-run, then enforce |

## References

- [Resource hierarchy](https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy)
- [gcloud CLI overview](https://docs.cloud.google.com/sdk/gcloud)
- [IAM overview](https://docs.cloud.google.com/iam/docs/overview)
- [Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation)
- [Organization Policy Service](https://docs.cloud.google.com/resource-manager/docs/organization-policy/overview)
- [VPC networks](https://docs.cloud.google.com/vpc/docs/vpc)
- [Shared VPC](https://docs.cloud.google.com/vpc/docs/shared-vpc)
- [VPC Service Controls](https://docs.cloud.google.com/vpc-service-controls/docs/overview)
- [Cloud Load Balancing overview](https://docs.cloud.google.com/load-balancing/docs/load-balancing-overview)
- [What is Cloud Run](https://docs.cloud.google.com/run/docs/overview/what-is-cloud-run)
- [GKE Autopilot overview](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/autopilot-overview)
- [Cloud Storage soft delete](https://docs.cloud.google.com/storage/docs/soft-delete)
- [Cloud SQL high availability](https://docs.cloud.google.com/sql/docs/postgres/high-availability)
- [Pub/Sub exactly-once delivery](https://docs.cloud.google.com/pubsub/docs/exactly-once-delivery)
- [Cloud Audit Logs](https://docs.cloud.google.com/logging/docs/audit)
- [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- [Infrastructure reliability guide](https://docs.cloud.google.com/architecture/infra-reliability-guide)

---

[Index](../../README.md) · [← 20 Azure](../20-azure/README.md) · [22 IAM and secrets →](../22-iam-secrets/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

# 18 · Cloud foundations, landing zones, and shared responsibility

[Index](../../README.md) · [← 17 Ansible and Packer](../17-ansible-packer/README.md) · [19 AWS →](../19-aws/README.md)

> **In short:** The cloud gives you computers, storage, networks, and managed services on demand, but you remain responsible for how you use them. This chapter explains the shared responsibility model, regions and zones, control and data planes, cloud networking, organizing accounts with landing zones and guardrails, designing for reliability, cost basics, a security baseline, choosing services, multi-cloud and hybrid trade-offs, and how to run cloud foundations for a whole organization.

**Before you start:** Networking basics (chapter 03), Linux basics (chapter 02), and the idea of infrastructure as code (chapter 16).  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [19 AWS](../19-aws/README.md) · [20 Azure](../20-azure/README.md) · [21 Google Cloud](../21-google-cloud/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Building on the cloud with shared responsibility in mind |
| SRE | Core | Failure domains, quotas, and multi-zone design |
| Platform engineer | Core | Landing zones, account vending, and guardrails |

## Contents

- [1. What cloud computing is](#1-what-cloud-computing-is)
- [2. The shared responsibility model](#2-the-shared-responsibility-model)
- [3. Regions, zones, and the edge](#3-regions-zones-and-the-edge)
- [4. Control plane and data plane](#4-control-plane-and-data-plane)
- [5. The building blocks](#5-the-building-blocks)
- [6. Cloud networking fundamentals](#6-cloud-networking-fundamentals)
- [7. Identity in the cloud](#7-identity-in-the-cloud)
- [8. Organizing accounts, subscriptions, and projects](#8-organizing-accounts-subscriptions-and-projects)
- [9. Landing zones](#9-landing-zones)
- [10. Guardrails: preventive, detective, and corrective](#10-guardrails-preventive-detective-and-corrective)
- [11. Designing for reliability in the cloud](#11-designing-for-reliability-in-the-cloud)
- [12. Cost fundamentals](#12-cost-fundamentals)
- [13. A security baseline for every cloud environment](#13-a-security-baseline-for-every-cloud-environment)
- [14. Choosing services](#14-choosing-services)
- [15. Multi-cloud and hybrid](#15-multi-cloud-and-hybrid)
- [16. Moving workloads to the cloud](#16-moving-workloads-to-the-cloud)
- [17. Running cloud foundations for an organization (for senior engineers)](#17-running-cloud-foundations-for-an-organization-for-senior-engineers)
- [18. Troubleshooting guide](#18-troubleshooting-guide)
- [19. Practice labs](#19-practice-labs)
- [20. Interview questions](#20-interview-questions)
- [21. Cheat sheet](#21-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–5 explain what the cloud is, who is responsible for what, and the physical and logical building blocks. Sections 6–10 cover the foundations every organization needs: networking, identity, account structure, landing zones, and guardrails. Sections 11–16 cover designing workloads: reliability, cost, security baseline, service choice, multi-cloud, and migration. Section 17 is for senior engineers who run cloud foundations. Sections 18–21 are for practice. Chapters 19, 20, and 21 apply these ideas to AWS, Azure, and Google Cloud.

## 1. What cloud computing is

**What it is.** Renting computing resources (servers, storage, networks, databases, and higher-level services) from a provider over the internet, created and released through an API, and paid for by usage.

The classic definition (NIST) lists five characteristics:

| Characteristic | Meaning in practice |
|---|---|
| On-demand self-service | You create a server with an API call; no ticket, no waiting for hardware |
| Broad network access | Everything is reachable over the network, by APIs and consoles |
| Resource pooling | Many customers share the provider's hardware, isolated from each other |
| Rapid elasticity | Capacity grows and shrinks quickly, even automatically |
| Measured service | You pay for what you use, measured per second, per request, or per gigabyte |

**Service models:**

| Model | You manage | Provider manages | Examples |
|---|---|---|---|
| IaaS (infrastructure) | Operating system, runtime, application, data | Hardware, virtualization, physical network | Virtual machines, block storage, virtual networks |
| CaaS (containers) | Containers, application, data, often the cluster configuration | Control plane, often nodes | Managed Kubernetes, container services |
| PaaS (platform) | Application code, configuration, data | Operating system, runtime, scaling | App hosting services, managed databases |
| Serverless / FaaS | Functions and configuration | Everything else, including scaling to zero | AWS Lambda, Azure Functions, Cloud Run functions |
| SaaS (software) | Your data, users, and settings | The whole application | Email, CRM, collaboration tools |

**Deployment models:** public cloud (shared provider infrastructure), private cloud (cloud-style automation on dedicated infrastructure, often on-premises), hybrid (both, connected), and multi-cloud (more than one public provider).

## 2. The shared responsibility model

**What it is.** The provider secures and operates the cloud itself; you secure and operate what you build in it. The dividing line moves with the service model.

| Responsibility | IaaS | Managed service (PaaS, managed database) | SaaS |
|---|---|---|---|
| Physical data centers, hardware, hypervisor | Provider | Provider | Provider |
| Operating system patches | **You** | Provider | Provider |
| Runtime and middleware | **You** | Provider (you choose versions) | Provider |
| Network configuration (firewalls, exposure) | **You** | **You** (provider gives the controls) | Mostly provider |
| Identity and access (who can do what) | **You** | **You** | **You** |
| Your data (classification, encryption choices, backups, retention) | **You** | **You** | **You** |
| Application code and its security | **You** | **You** | Provider |

**The parts that are always yours:** identities and permissions, data and who can reach it, configuration of every service (a storage bucket made public by mistake is your incident, not the provider's), and the behavior of your application.

**Common mistakes:**
- Assuming a managed service is backed up the way you need. Check the retention, restore time, and whether deleting the service deletes the backups too.
- Assuming "the provider handles security" for configuration choices, such as public endpoints or default network rules.
- Treating the provider's SLA as your availability. The SLA covers one service; your users experience the whole chain (section 11).

Google Cloud also uses the term **shared fate**: the provider offers secure defaults, blueprints, and guidance to help customers get their part right. The responsibility split stays the same.

## 3. Regions, zones, and the edge

| Concept | What it is | Why it matters |
|---|---|---|
| **Region** | A geographic area with several data centers (for example "Frankfurt") | Latency to users, data residency laws, service availability, and price differ by region |
| **Availability zone** | One or more data centers in a region with independent power, cooling, and networking, connected to the other zones with low-latency links | Spreading across zones protects against a data center failure |
| **Edge locations / points of presence** | Many smaller sites close to users | Content delivery networks, DNS, and edge security run here |
| **Local or extended zones** | Small extensions of a region placed in a city or on premises | Very low latency for specific workloads |

**Service scope.** Each cloud service is either:
- **Zonal**: lives in one zone (a virtual machine, a block storage disk). If the zone fails, it fails.
- **Regional**: spread across zones by the provider (object storage, many managed databases in multi-zone mode, regional load balancers).
- **Global**: spans regions (DNS, global load balancers, identity, CDN). Convenient, but a global service's failure or misconfiguration can affect everything.

**Choosing a region:** start with where your users and data must be (law, contracts), then check that every service you need exists there, then latency and price. Pick a second region for disaster recovery only after defining what you need to recover and how fast (section 11).

**Detail worth knowing.** On AWS, zone names such as `eu-west-1a` are mapped to physical zones differently for each account. To coordinate across accounts (for example, to place resources in the same physical zone), use zone IDs such as `euw1-az1`.

## 4. Control plane and data plane

- The **control plane** is the API that creates, changes, and deletes resources ("launch an instance", "change this load balancer rule").
- The **data plane** is the part that does the work ("the instance runs", "the load balancer forwards traffic").

**Why it matters.** Data planes are usually designed to be more available than control planes. During a regional incident, the API may be slow, throttled, or unavailable while existing resources keep running. Designs that **need the control plane during a failure** (for example, "when a zone fails, we will launch new instances in another zone") can fail exactly when needed.

**Static stability** is the principle of designing so that the system keeps working during a failure **without making changes**: pre-provision enough capacity in each remaining zone, keep DNS and failover configuration already in place, and avoid recovery plans that depend on creating many resources at once.

**API limits.** Control planes have rate limits and quotas. Automation that calls APIs in tight loops (deploy scripts, autoscalers, Terraform with high parallelism) can be throttled. Use retries with exponential backoff and jitter (chapter 05).

## 5. The building blocks

| Category | What it gives you | AWS | Azure | Google Cloud |
|---|---|---|---|---|
| Resource container | Boundary for billing, access, and quotas | Account | Subscription (and resource groups inside) | Project |
| Organization hierarchy | Group containers and apply policies | Organizations with organizational units | Management groups | Organization and folders |
| Virtual machines | General compute | EC2 | Virtual Machines | Compute Engine |
| Managed Kubernetes | Container orchestration | EKS | AKS | GKE |
| Serverless containers | Containers without managing servers | ECS on Fargate | Container Apps | Cloud Run |
| Functions | Event-driven code | Lambda | Functions | Cloud Run functions |
| Object storage | Files at any scale over HTTP | S3 | Blob Storage | Cloud Storage |
| Block storage | Disks for VMs | EBS | Managed Disks | Persistent Disk, Hyperdisk |
| File storage | Shared network file systems | EFS, FSx | Azure Files, NetApp Files | Filestore |
| Relational databases | Managed SQL databases | RDS, Aurora | Azure SQL, Database for PostgreSQL and MySQL | Cloud SQL, AlloyDB, Spanner |
| NoSQL | Key-value and document stores | DynamoDB | Cosmos DB | Firestore, Bigtable |
| Cache | Managed in-memory stores | ElastiCache, MemoryDB | Azure Managed Redis | Memorystore |
| Private network | Isolated virtual network | VPC | Virtual Network (VNet) | VPC |
| Load balancing | Distribute traffic | Elastic Load Balancing (ALB, NLB) | Load Balancer, Application Gateway, Front Door | Cloud Load Balancing |
| DNS | Name resolution | Route 53 | Azure DNS | Cloud DNS |
| CDN | Edge caching | CloudFront | Front Door | Cloud CDN |
| Messaging | Queues and topics | SQS, SNS, EventBridge | Service Bus, Event Grid | Pub/Sub |
| Streaming | Event streams | Kinesis, MSK | Event Hubs | Pub/Sub, Managed Service for Apache Kafka |
| Identity | Users, roles, federation | IAM, IAM Identity Center | Microsoft Entra ID, Azure RBAC | Cloud Identity, IAM |
| Secrets and keys | Secret and key storage | Secrets Manager, KMS | Key Vault | Secret Manager, Cloud KMS |
| Monitoring and logs | Metrics, logs, traces | CloudWatch, X-Ray | Azure Monitor, Log Analytics | Cloud Monitoring, Cloud Logging, Cloud Trace |
| Audit logs | Who did what through the API | CloudTrail | Activity Log, Entra audit logs | Cloud Audit Logs |

**Similar names do not mean identical behavior.** Services that look equivalent can differ in scope (zonal versus regional), failover behavior, limits, consistency, identity integration, and pricing. When moving a design between clouds, re-check each assumption instead of translating product names.

## 6. Cloud networking fundamentals

### Virtual networks and address planning

A **virtual network** (VPC or VNet) is your private network in the cloud, with an address range in CIDR notation (for example `10.40.0.0/16`, 65,536 addresses). You divide it into **subnets**, usually per zone and per tier.

**Plan addresses before you build:**
- Use private ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) and **never overlap** with other networks you may connect to: other virtual networks, offices, data centers, partners. Overlapping ranges cannot be routed together, and fixing them later means rebuilding networks.
- Leave room to grow: Kubernetes clusters can use many addresses (often one per pod).
- Keep a central address plan (an IP address management tool or a reviewed file in Git).
- Consider IPv6 for new networks; providers increasingly charge for public IPv4 addresses.

### Typical layout

```mermaid
flowchart TB
  Internet((Internet)) --> IGW[Internet gateway]
  subgraph VPC[Virtual network 10.40.0.0/16]
    subgraph Pub[Public subnets, one per zone]
      LB[Load balancer]
      NAT[NAT gateway]
    end
    subgraph Priv[Private subnets, one per zone]
      App[Application instances or pods]
    end
    subgraph Data[Data subnets, one per zone]
      DB[(Database)]
    end
  end
  IGW --> LB --> App --> DB
  App -->|outbound only| NAT --> IGW
  App -->|private endpoint| Svc[Provider services: storage, secrets]
```

| Component | Purpose |
|---|---|
| Public subnet | Has a route to the internet gateway; holds load balancers and NAT gateways, rarely servers |
| Private subnet | No direct inbound route from the internet; holds applications |
| Route table | Decides where traffic for each destination goes |
| Internet gateway | Connects the network to the internet |
| NAT gateway | Lets private resources make outbound connections without being reachable from outside. Charges per hour and per gigabyte processed: often a surprising cost |
| Security groups (AWS), network security groups (Azure), firewall rules (Google Cloud) | Allow or deny traffic to resources. AWS security groups are **stateful** (replies are allowed automatically) |
| Network ACLs (AWS) | Subnet-level **stateless** rules (replies must be allowed explicitly) |

### Connecting networks

| Need | Options |
|---|---|
| Two virtual networks | Peering (simple, not transitive: A–B and B–C does not give A–C) |
| Many virtual networks | A hub: AWS Transit Gateway or Cloud WAN, Azure Virtual WAN or a hub VNet, Google Cloud Network Connectivity Center or Shared VPC |
| Reach provider services privately | Private endpoints: AWS PrivateLink and VPC endpoints, Azure Private Endpoint, Google Private Service Connect. Requires private DNS so service names resolve to private addresses |
| On-premises data centers | Site-to-site VPN (quick, over the internet) or dedicated links: AWS Direct Connect, Azure ExpressRoute, Google Cloud Interconnect |
| Control outbound traffic | Central egress through firewalls or proxies with allowlists; DNS filtering |

**Private endpoints and DNS** are a frequent source of confusion: the endpoint works only if names such as the storage or database host resolve to the private address from where the client runs. Plan DNS (private zones, resolvers, forwarding to and from on-premises) as part of the network design.

## 7. Identity in the cloud

Identity is the real perimeter in the cloud. Chapter 22 covers it in depth; the foundation decisions are:

| Decision | Recommendation |
|---|---|
| How people sign in | Single sign-on from the company identity provider into every account, subscription, and project; MFA everywhere; no individual long-lived cloud users |
| How permissions are granted | Groups mapped to roles with least privilege; temporary elevation for powerful roles |
| How workloads authenticate | Workload identities (instance roles, managed identities, service accounts with federation), never long-lived keys in code |
| Root and global administrator accounts | Hardware MFA, no access keys, used only for break-glass, every use alerted |
| Break-glass access | Documented emergency accounts that work even if single sign-on is down; tested regularly; monitored |
| Organization-level permissions | Very few people; they can change guardrails for everyone |

## 8. Organizing accounts, subscriptions, and projects

**Why use many accounts?** An account (subscription, project) is the strongest isolation boundary most providers offer. Separate accounts give separate permissions, quotas, billing, and blast radius. A mistake or compromise in a development account cannot touch production.

**A typical structure (AWS names):**

```text
Organization (management account: billing and organization settings only)
├── Security OU
│   ├── log-archive          # immutable copies of audit and security logs
│   └── security-tooling     # threat detection, security administration
├── Infrastructure OU
│   ├── network-hub          # transit, shared egress, DNS
│   └── shared-services      # CI/CD runners, artifact registries
├── Workloads OU
│   ├── Production OU        # one account per application or team per environment
│   └── Non-production OU
├── Sandbox OU               # experiments, with budgets and automatic cleanup
├── Policy-staging OU        # test new guardrails here first
└── Suspended OU             # accounts being closed
```

| AWS | Azure | Google Cloud |
|---|---|---|
| Organization, organizational units (OUs), accounts | Tenant, management groups, subscriptions, resource groups | Organization, folders, projects |
| Service control policies (SCPs), resource control policies (RCPs) | Azure Policy, role assignments inherited down the hierarchy | Organization policies, IAM inherited down the hierarchy |

Azure's landing zone design groups subscriptions into **platform** (identity, management, connectivity) and **landing zones** (for example "corp" for internal workloads and "online" for internet-facing ones), plus sandbox and decommissioned groups. Google Cloud typically uses folders per environment or business unit with projects per application and environment.

**Common mistakes:**
- One giant account for everything: every engineer has some access to production, quotas are shared, and costs cannot be separated.
- Running workloads in the management account, which policies often do not restrict.
- Organizing by the company's org chart, which changes often, instead of by environment and policy needs, which change rarely.

## 9. Landing zones

**What it is.** A landing zone is a prepared multi-account environment with the foundations already in place, so teams can get a new, compliant account in minutes and start building.

| Component | What it provides |
|---|---|
| **Account vending** | New accounts created by automation from a request, already placed in the right OU with baseline settings |
| Identity | Single sign-on and standard roles in every account |
| Network | Address allocation, hub connectivity, egress, DNS |
| Logging and audit | Organization-wide audit logs, configuration history, and security findings sent to the log archive account |
| Security baseline | Threat detection, encryption defaults, public-access blocks, vulnerability scanning |
| Guardrails | Preventive and detective policies (section 10) |
| Cost management | Required tags or labels, budgets, cost reports per team |
| Backup | Backup policies by data classification |
| Exception process | A documented, time-limited way to get approval for something guardrails block |

```mermaid
flowchart LR
  R[Team requests an account: name, owner, environment, cost center] --> V[Vending pipeline]
  V --> A[Create account in the right OU]
  A --> B[Apply baseline: SSO roles, logging, security services, budgets]
  B --> N[Attach network: allocate CIDR, connect to hub, DNS]
  N --> H[Hand over: access for the team, documentation, support channel]
```

**Implementations:** AWS Control Tower (with Account Factory, including Account Factory for Terraform) or the Landing Zone Accelerator; Azure landing zones from the Cloud Adoption Framework with Bicep or Terraform accelerators; Google Cloud's enterprise foundations blueprint and Terraform-based foundation projects. Many organizations build their own on Terraform (chapter 16). Whatever you use, treat the landing zone as a **product**: versioned, documented, with an owner and a roadmap.

## 10. Guardrails: preventive, detective, and corrective

| Type | What it does | Examples |
|---|---|---|
| Preventive | Blocks the action | AWS SCPs and RCPs, Azure Policy with the deny effect, Google Cloud organization policy constraints |
| Detective | Finds non-compliant resources after the fact | AWS Config rules, Azure Policy audit, Google Cloud Security Command Center |
| Corrective | Fixes automatically | Remediation tasks, automation triggered by findings |

**Example: an AWS service control policy** that keeps workloads in approved regions, protects the audit trail, and stops accounts leaving the organization:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyOutsideApprovedRegions",
      "Effect": "Deny",
      "NotAction": [
        "iam:*",
        "organizations:*",
        "sts:*",
        "support:*",
        "cloudfront:*",
        "route53:*",
        "budgets:*",
        "ce:*",
        "health:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": ["eu-west-1", "eu-central-1"]
        }
      }
    },
    {
      "Sid": "ProtectAuditTrail",
      "Effect": "Deny",
      "Action": [
        "cloudtrail:StopLogging",
        "cloudtrail:DeleteTrail",
        "cloudtrail:UpdateTrail"
      ],
      "Resource": "*"
    },
    {
      "Sid": "StayInOrganization",
      "Effect": "Deny",
      "Action": "organizations:LeaveOrganization",
      "Resource": "*"
    }
  ]
}
```

**How SCPs work:** they set the **maximum** permissions for accounts in an OU; they grant nothing by themselves. An action must be allowed by an identity or resource policy **and** not denied by any SCP. SCPs do not apply to the management account, which is one more reason not to run workloads there. Global services (IAM, CloudFront, Route 53, and others) are exempted in the region rule because their API calls are made in a fixed region. Real policies often also exempt a specific break-glass role with a condition on `aws:PrincipalARN`.

**Rolling out guardrails safely:**
1. Start in **audit** mode (detective) to see what would be blocked.
2. Fix existing violations with the owners.
3. Apply to the policy-staging OU, then non-production, then production.
4. Provide a clear error message path: when engineers hit a deny, they should know which guardrail blocked them and how to request an exception.
5. Review exceptions on a schedule; every exception has an owner and an expiry date.

Chapter 24 covers policy as code in depth.

## 11. Designing for reliability in the cloud

### SLAs are not your availability

A provider SLA is a promise of service credits if one service misses a target. Your users experience the **composite** of every component in the request path:

| Arrangement | Formula | Example |
|---|---|---|
| Components in series (all needed) | Multiply availabilities | 99.99% × 99.99% × 99.95% = 99.93% (about 6 hours of downtime a year) |
| Redundant copies (any one is enough) | 1 − (1 − a)ⁿ | Two independent 99.9% copies: 99.9999% |

The redundancy formula assumes failures are independent. In reality, copies share code, configuration, deployments, and dependencies (identity, DNS), so correlated failures dominate. Redundancy helps most against hardware and zone failures, and least against bad deployments.

### Deployment patterns

| Pattern | Protects against | Typical recovery time | Relative cost |
|---|---|---|---|
| Single zone | Almost nothing beyond instance failure | Hours or more if the zone fails | Lowest |
| **Multi-zone in one region** | Data center (zone) failure | Seconds to minutes, automatic | Moderate. The usual baseline for production |
| Backup and restore to another region | Region loss, data corruption (if backups are protected) | Hours to days | Low |
| Pilot light (core data replicated, minimal compute) | Region loss | Tens of minutes to hours | Low to moderate |
| Warm standby (scaled-down full copy) | Region loss | Minutes | Moderate to high |
| Multi-region active-active | Region loss, with users served from several regions | Near zero, if designed for it | Highest; needs data consistency design (chapters 33 and 46) |

Choose by **RTO** (how long you may be down) and **RPO** (how much data you may lose), per service, and price each option. Zone redundancy does **not** give regional disaster recovery, and replication does **not** protect against corrupted or deleted data (it replicates the damage); you also need backups (chapter 47).

### Quotas and capacity

- Every service has **quotas** (instances per region, IP addresses, load balancers). Check them before launches and migrations; increases can take time.
- A specific instance type can be temporarily unavailable in a zone ("insufficient capacity"). Allow several instance types and zones, and reserve capacity for critical events.
- Disaster recovery plans must include quota and capacity in the recovery region: a plan that needs 500 instances in a region where your quota is 50 is not a plan.

## 12. Cost fundamentals

Chapter 36 covers FinOps. The foundation level needs:

| Pricing model | Trade-off |
|---|---|
| On-demand | Flexible, highest unit price |
| Commitments (reserved instances, savings plans, committed use discounts) | Large discounts for 1–3 year commitments; plan coverage carefully |
| Spot or preemptible capacity | Very cheap; can be taken back at short notice; good for stateless, fault-tolerant, batch work |

**Costs that surprise people:**
- **Data transfer**: internet egress, traffic between regions, and on some providers (for example AWS and Google Cloud) traffic between zones.
- **NAT gateways**: charged per hour and per gigabyte processed; a chatty service pulling images or calling APIs through NAT can cost more than its servers. Private endpoints for provider services often help.
- **Logs and metrics**: ingestion and retention of verbose logs and high-cardinality metrics.
- **Idle and forgotten resources**: unattached disks, old snapshots, idle load balancers, test environments left running, public IPv4 addresses.
- **Managed service minimums**: some services charge per hour even when idle.

**Controls:**
- Tag or label every resource with owner, environment, application, and cost center; enforce it with policy.
- Budgets and alerts per account and team. Budget alerts **notify**; they usually do not stop spending.
- Show each team its own costs, and track **unit cost** (cost per order, per customer, per request).

## 13. A security baseline for every cloud environment

| Area | Baseline |
|---|---|
| Top-level accounts | Root and global administrator protected with hardware MFA, no access keys, alerts on use |
| Sign-in | Single sign-on with MFA; no shared or individual long-lived cloud users |
| Audit logs | Organization-wide API audit logs (CloudTrail organization trail, Azure Activity and Entra logs, Google Cloud Audit Logs with aggregated sinks) delivered to a separate, write-protected log account |
| Threat detection | Provider services enabled everywhere (for example GuardDuty, Microsoft Defender for Cloud, Security Command Center) |
| Public exposure | Block public access to object storage at the organization level; review every public endpoint; no default networks with permissive rules |
| Encryption | Encryption at rest on by default; customer-managed keys where policy requires; TLS everywhere |
| Secrets | A secret manager, never secrets in code, images, or user data |
| Vulnerabilities | Scanning of images, instances, and dependencies |
| Backups | Policies by data class, with copies in a separate account or vault that workload administrators cannot delete |
| Incident readiness | Who is called for security findings, and a tested procedure to isolate an account or a workload (chapter 57) |

## 14. Choosing services

### A decision sequence

1. Define the requirements: users and geography, data classification, latency, RTO and RPO, expected load, budget, team skills.
2. Choose the **simplest** compute and data services that meet them.
3. Model dependencies and failure domains, including identity, DNS, and third-party APIs.
4. Design least-privilege access and private connectivity where needed.
5. Define backup and restore, deployment, telemetry, cost allocation, and ownership.
6. Test quotas, failure behavior, and recovery, including from outside the normal control path.

### Managed or self-hosted?

| | Managed service | Self-hosted on VMs or Kubernetes |
|---|---|---|
| Operations | Provider handles patching, failover, backups (to its defined level) | You handle everything: upgrades, scaling, failover, backups, security |
| Control | Limited to the options offered; versions and features follow the provider | Full control over versions, tuning, extensions |
| Failure modes | Sometimes opaque; you depend on provider status and support | Visible, but you must have the expertise |
| Portability | Lower; APIs and behavior are provider-specific | Higher, at the cost of operating effort |
| Cost | Higher unit price, lower staff cost | Lower unit price, higher staff and risk cost |

Default to managed services for undifferentiated work (databases, queues, load balancers) unless you have a specific reason and the team to run the alternative.

### Compute choice

| Option | Choose when | Watch out for |
|---|---|---|
| Functions | Event-driven, short tasks, spiky or low traffic | Execution time limits, cold starts, per-request cost at high volume (chapter 37) |
| Serverless containers | Web services and workers in containers without managing clusters | Platform limits; less control over networking and sidecars |
| Managed Kubernetes | Many services, need for portability and a rich ecosystem, a platform team | Operating effort and complexity (chapters 08 and 09) |
| Virtual machines | Legacy software, special operating system needs, licensed software, steady heavy workloads | You patch and manage everything (chapter 17) |

## 15. Multi-cloud and hybrid

**Reasons organizations use more than one cloud:** acquisitions, regulation or customer requirements, specific services (a data or AI platform), negotiation leverage, and sometimes resilience.

**Costs:** two sets of skills, tools, security models, and on-call knowledge; designs limited to the lowest common denominator; data transfer charges between clouds; identity and network complexity.

| Pattern | Description | Difficulty |
|---|---|---|
| Workload per cloud | Each application lives in one cloud, chosen per workload | Most common and most practical |
| Portable stack | Kubernetes, Terraform, and open-source data stores so workloads *could* move | Moderate; portability must be tested to be real |
| Active-active across clouds | One application serving from two clouds at once | Very hard: data replication, identity, traffic management, and doubled operations |

**"We need multi-cloud to avoid outages"**: ask which failure is being mitigated (one region? one provider's global service? a bad deployment?), how data and identity will work across both, who will operate both stacks, and whether multi-region in one provider gives most of the benefit at a fraction of the cost and risk.

**Hybrid** (cloud plus on-premises) needs reliable private connectivity, consistent identity, a shared address plan and DNS, and consistent monitoring. Providers offer tools to extend their management to other environments (for example Azure Arc, Google Distributed Cloud, AWS Outposts and EKS Anywhere). Chapter 50 covers on-premises operations.

## 16. Moving workloads to the cloud

Chapter 42 covers migration in depth. The common vocabulary is the "7 Rs":

| Strategy | Meaning | When |
|---|---|---|
| Retire | Switch it off | Nobody needs it |
| Retain | Leave it where it is for now | Not ready or not worth moving |
| Rehost ("lift and shift") | Move VMs as they are | Fast exit from a data center |
| Relocate | Move a whole platform (for example a VMware environment) to a hosted equivalent | Large estates, minimal change |
| Replatform ("lift and reshape") | Small changes to use managed services (managed database instead of self-run) | Quick wins in operating effort |
| Repurchase | Replace with SaaS | Commodity applications (email, CRM) |
| Refactor | Re-architect for cloud-native services | Strategic applications where the benefits justify the effort |

## 17. Running cloud foundations for an organization (for senior engineers)

| Topic | Guidance |
|---|---|
| Operating model | A cloud platform team (sometimes called a cloud center of excellence) owns the landing zone, guardrails, network, and identity integration as products; application teams own their accounts and workloads |
| Paved road | Account vending, templates, and modules make the compliant path the fastest path; exceptions are possible but visible |
| Guardrail lifecycle | Propose, audit, fix, enforce in stages, measure blocks and exceptions, retire guardrails that no longer earn their friction |
| Change safety for foundations | Organization-level changes have the largest blast radius: infrastructure as code, peer review, staging OUs, and change windows apply here more than anywhere |
| Network strategy | Central address management, hub-and-spoke or managed WAN, central egress, a DNS design covering private endpoints and on-premises |
| Cost partnership | Cost visibility per team, commitments managed centrally, regular reviews with finance (chapter 36) |
| Provider relationship | Support plans matched to criticality, quota planning before launches, escalation paths tested before incidents |
| Reviews | Regular well-architected reviews for critical workloads; architecture decision records for foundation choices |
| Measures | Time to a ready account, percentage of resources compliant with guardrails, number and age of exceptions, unowned resources, cost per unit of business |
| Regional expansion | A checklist: service availability, quotas, data residency, latency tests, network connectivity, support for disaster recovery |

## 18. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `AccessDenied ... with an explicit deny in a service control policy` | An organization guardrail blocks the action | Check which policy and statement; use an approved region or service, or request a documented exception |
| Access denied across accounts despite correct IAM permissions | The other side's resource policy, a key policy (for encrypted data), or a guardrail denies it | Both identity and resource policies must allow it; check key policies; check SCPs and RCPs |
| Quota or limit exceeded | Service quota reached in this region or account | Request an increase early; spread across accounts or regions where appropriate |
| Insufficient capacity for an instance type | Temporary shortage in that zone | Allow several instance types and zones; use capacity reservations for critical events |
| Instances in a private subnet cannot reach the internet | No NAT, wrong route table association, or blocked egress | Check the subnet's route table, NAT health, security rules, and egress firewall |
| Private endpoint created but the service still resolves to a public address | Private DNS zone not linked to the network, or the client uses another resolver | Link the private DNS zone; configure resolver forwarding for on-premises clients |
| Peering cannot be created | Overlapping address ranges | Re-address one network, or use NAT-based or service-endpoint connectivity; fix the address plan |
| Unexpected bill increase | Data transfer, NAT processing, logging, forgotten resources | Cost explorer by service and tag; check NAT and transfer line items; set anomaly alerts |
| Resources created in the wrong region | CLI or SDK default region | Set the region explicitly in code and profiles; add a region guardrail |
| A region is not available to the account | Opt-in regions must be enabled first | Enable the region (if allowed by policy) |

## 19. Practice labs

### Lab 1: plan subnets and find overlaps (basic)

```python
"""Plan subnets for a VPC and check address plans for overlaps."""
import ipaddress
from itertools import combinations

VPC = ipaddress.ip_network("10.40.0.0/16")
ZONES = ["a", "b", "c"]
TIERS = {"public": 24, "private": 20, "data": 24}   # prefix length per tier

def plan(vpc, zones, tiers):
    free = [vpc]
    result = {}
    # allocate the largest subnets first so smaller ones do not fragment the space
    for tier, prefix in sorted(tiers.items(), key=lambda kv: kv[1]):
        for zone in zones:
            for i, block in enumerate(free):
                if block.prefixlen <= prefix:
                    subnet = next(block.subnets(new_prefix=prefix))
                    free.pop(i)
                    free[i:i] = list(block.address_exclude(subnet))
                    free.sort()
                    result[f"{tier}-{zone}"] = subnet
                    break
            else:
                raise SystemExit(f"no space left for {tier}-{zone}")
    return result

subnets = plan(VPC, ZONES, TIERS)
for name, net in sorted(subnets.items(), key=lambda kv: kv[1]):
    usable = net.num_addresses - 5     # most clouds reserve some addresses per subnet (AWS: 5)
    print(f"{name:10} {str(net):16} {usable:6} usable")

# Overlap check across the organization's address plan
plans = {
    "prod-eu": "10.40.0.0/16",
    "staging-eu": "10.41.0.0/16",
    "office-vpn": "10.40.128.0/20",
    "partner": "172.16.0.0/16",
}
for (a, na), (b, nb) in combinations(plans.items(), 2):
    if ipaddress.ip_network(na).overlaps(ipaddress.ip_network(nb)):
        print(f"OVERLAP: {a} {na} and {b} {nb}")
```

Run it with `python3 plan_subnets.py`. It prints nine subnets (three `/20` private, three `/24` public, three `/24` data) and one overlap: the office VPN range sits inside the production network. Change the plan so nothing overlaps, then add a fourth zone and an IPv6 note to your design.

### Lab 2: availability arithmetic (basic)

```python
"""Estimate availability of components in series and in parallel."""
MINUTES_PER_YEAR = 60 * 24 * 365

def series(*parts):
    total = 1.0
    for a in parts:
        total *= a
    return total

def parallel(a, copies):
    return 1 - (1 - a) ** copies      # assumes independent failures, which is optimistic

def report(name, a):
    print(f"{name:36} {a * 100:10.5f}%  {(1 - a) * MINUTES_PER_YEAR:8.1f} min/year down")

report("Load balancer", 0.9999)
report("Database (single region)", 0.9995)
report("App: LB + instances + DB in series", series(0.9999, 0.9999, 0.9995))
report("Two independent 99.9% copies", parallel(0.999, 2))
report("Two regions of the series app", parallel(series(0.9999, 0.9999, 0.9995), 2))
```

The series application comes out at about 99.93% (roughly 368 minutes of downtime a year). Add a third-party payment API at 99.9% in series and see what happens. Then write down three reasons why the two-region number is unrealistically good.

### Lab 3: map an application between clouds (intermediate)

Draw a small web application in one cloud: DNS, CDN, load balancer, containers in two zones, a managed PostgreSQL database, object storage, a queue, secrets, and logs. Map each component to the other two providers with the table in section 5, then list every assumption that must be re-checked (scope, failover, limits, identity integration, pricing) instead of translating names.

### Lab 4: design an account structure and guardrails (intermediate)

For a company with three product teams, a data team, and strict audit needs: draw the OU (or management group, or folder) tree, list the accounts, write the region and audit-protection guardrails from section 10 for your chosen provider, and describe the exception process with an expiry.

### Lab 5: hunt for cost surprises (intermediate)

Save this as `bill.csv` and write a short script (Python's `csv` module is enough) that totals cost by service and by `team` tag and prints the top three line items:

```text
service,usage_type,team,cost
compute,instances,checkout,1250.00
network,nat-gateway-bytes,checkout,980.40
network,inter-zone-transfer,search,410.10
logging,ingestion,search,1675.00
storage,snapshots,,320.75
compute,instances,search,890.00
network,public-ipv4,,96.00
```

What would you investigate first, and which costs have no owner?

### Lab 6: a zone failure game day (advanced, needs a cloud sandbox)

Run a small autoscaling group or node pool across three zones behind a load balancer. While sending steady traffic, make one zone unavailable (stop its instances, or use the provider's fault-injection service). Measure errors and recovery time, and check whether the remaining zones had enough capacity without scaling (static stability).

### Lab 7: a landing zone design document (advanced)

Write a two-page design for a landing zone: hierarchy, account vending flow, identity, network and address plan, logging, security baseline, guardrails, cost allocation, backup, and the exception process. Name what you would build first and what you would postpone.

### Lab 8: the multi-cloud question (senior)

A director asks for "active-active across two clouds within six months". Write a one-page response: clarifying questions, the failure modes each option protects against, an estimate of the effort and new risks, and a recommended alternative with its trade-offs.

## 20. Interview questions

<details><summary><b>1. (Basic) Explain the shared responsibility model.</b></summary>

The provider is responsible for the security and operation of the cloud itself (facilities, hardware, virtualization, and the managed parts of services). The customer is responsible for what they build and configure: identities and permissions, data, network exposure, and application code, plus the operating system on IaaS. The more managed the service, the more the provider handles, but data, identity, and configuration always stay with the customer.

</details>

<details><summary><b>2. (Basic) What are regions and availability zones, and how do you use them?</b></summary>

A region is a geographic area; availability zones are isolated data centers within it with independent power and networking. Run production across at least two or three zones so a data center failure does not cause an outage, and use additional regions for disaster recovery or serving distant users when requirements justify the cost and complexity.

</details>

<details><summary><b>3. (Basic) Why use multiple accounts, subscriptions, or projects?</b></summary>

They are strong isolation boundaries: separate permissions, quotas, billing, and blast radius. Separating production from development and teams from each other limits the damage of mistakes and compromises, and makes costs and ownership clear.

</details>

<details><summary><b>4. (Basic) What is the difference between a public and a private subnet?</b></summary>

A public subnet has a route to an internet gateway, so resources with public addresses can be reached from the internet; it typically holds load balancers and NAT gateways. A private subnet has no direct inbound internet route; applications and databases live there and reach the internet, if needed, through NAT.

</details>

<details><summary><b>5. (Intermediate) What is a landing zone?</b></summary>

A prepared multi-account environment with foundations built in: account vending, single sign-on, network connectivity, centralized audit logging, a security baseline, guardrails, cost allocation, and backup policies, plus an exception process. It lets teams get a compliant account quickly and makes the approved path the easiest one.

</details>

<details><summary><b>6. (Intermediate) How do AWS service control policies work?</b></summary>

They define the maximum permissions for accounts in an OU and grant nothing themselves. A request must be allowed by IAM or resource policies and not denied by any SCP. They do not apply to the management account. They are used for organization-wide guardrails such as approved regions, protecting audit logs, and preventing accounts from leaving the organization.

</details>

<details><summary><b>7. (Intermediate) What is the difference between the control plane and the data plane, and why does it matter for resilience?</b></summary>

The control plane is the API that creates and changes resources; the data plane serves traffic. Data planes are generally more available, and control planes can be throttled or impaired during incidents. Resilient designs are statically stable: they keep working during failures without needing to create or change resources, for example by pre-provisioning capacity in each zone.

</details>

<details><summary><b>8. (Intermediate) A service depends on a load balancer (99.99%), compute (99.99%), and a database (99.95%). What availability can you expect?</b></summary>

In series, multiply: about 99.93%, or roughly six hours of downtime a year, before counting your own deployments and bugs. Redundancy improves it only to the extent failures are independent, and the provider SLA is a credit promise, not a guarantee.

</details>

<details><summary><b>9. (Intermediate) Name cloud costs that commonly surprise teams.</b></summary>

Data transfer (internet egress, cross-region, and cross-zone on some providers), NAT gateway processing, log and metric ingestion, idle or forgotten resources (disks, snapshots, environments, public IPv4 addresses), and managed services that charge while idle. Tagging, budgets with alerts, and per-team cost reports make them visible.

</details>

<details><summary><b>10. (Advanced) How would you design disaster recovery for a critical service?</b></summary>

Start from the business RTO and RPO for each component. Use multi-zone deployment for zone failures. For region failures, choose backup-and-restore, pilot light, warm standby, or active-active based on the RTO/RPO and budget. Protect backups in a separate account against deletion and corruption, include quotas and capacity in the recovery region, keep the failover path statically stable, and rehearse regularly with measured results.

</details>

<details><summary><b>11. (Advanced) Private endpoints were created, but applications still reach the service over the public endpoint. Why?</b></summary>

Usually DNS: the service name still resolves to public addresses because the private DNS zone is not linked to the client's network, or the client uses a different resolver (for example on-premises DNS without forwarding). Fix the DNS integration, then optionally block public access to the service.

</details>

<details><summary><b>12. (Advanced) "We need multi-cloud to avoid outages." How do you respond?</b></summary>

Ask which failures are being mitigated, how data and identity would work across providers, who would operate both stacks, and what the budget and timeline are. Explain that correlated failures (bad deployments, shared dependencies) are more common than provider-wide outages, and that multi-region in one provider often gives most of the benefit. If multi-cloud is still needed, prefer workload-per-cloud or a tested portable stack over active-active.

</details>

<details><summary><b>13. (Senior) How do you roll out a new organization-wide guardrail without breaking teams?</b></summary>

Write it as code, run it in audit mode to measure impact, fix existing violations with owners, apply it to a policy-staging OU, then non-production, then production, with clear error messages and a documented exception path. Monitor blocked requests and exceptions, and be ready to roll back quickly.

</details>

<details><summary><b>14. (Senior) What would you measure to know whether your cloud foundations are working?</b></summary>

Time to a ready account, percentage of resources compliant with guardrails, number and age of exceptions, unowned or untagged resources, security findings by severity and age, cost per unit of business and anomalies, restore-test results, and developer satisfaction with the paved road.

</details>

## 21. Cheat sheet

| Idea | Remember |
|---|---|
| Shared responsibility | Data, identity, and configuration are always yours |
| Zones versus regions | Multi-zone for data center failures; other regions for regional disasters |
| Static stability | Survive failures without needing the control plane |
| Series availability | Multiply: 99.99% × 99.99% × 99.95% ≈ 99.93% |
| Redundancy | 1 − (1 − a)ⁿ, only if failures are independent |
| Accounts | Separate by environment and team; nothing runs in the management account |
| SCPs | Maximum permissions; grant nothing; not applied to the management account |
| Guardrail rollout | Audit, fix, staging OU, non-production, production |
| Address plan | No overlaps, room to grow, central record |
| Private endpoints | Need private DNS to work |
| Surprise costs | Egress, cross-zone traffic, NAT, logs, idle resources |
| Budgets | Alert; they do not cap spending |

| Concept | AWS | Azure | Google Cloud |
|---|---|---|---|
| Container | Account | Subscription | Project |
| Hierarchy | Organization, OUs | Management groups | Organization, folders |
| Preventive policy | SCPs, RCPs | Azure Policy (deny) | Organization policies |
| Network | VPC | VNet | VPC (global, with regional subnets) |
| Private service access | PrivateLink, VPC endpoints | Private Endpoint | Private Service Connect |
| Dedicated link | Direct Connect | ExpressRoute | Cloud Interconnect |
| Audit log | CloudTrail | Activity Log | Cloud Audit Logs |

## References

- [NIST SP 800-145: The NIST definition of cloud computing](https://csrc.nist.gov/pubs/sp/800/145/final)
- [AWS shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/)
- [Azure: shared responsibility in the cloud](https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility)
- [Google Cloud: shared responsibilities and shared fate](https://cloud.google.com/architecture/framework/security/shared-responsibility-shared-fate)
- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)
- [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/)
- [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- [Organizing your AWS environment using multiple accounts](https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html)
- [AWS Organizations: service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)
- [AWS Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html)
- [Azure landing zones (Cloud Adoption Framework)](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/)
- [Google Cloud enterprise foundations blueprint](https://cloud.google.com/architecture/security-foundations)

---

[Index](../../README.md) · [← 17 Ansible and Packer](../17-ansible-packer/README.md) · [19 AWS →](../19-aws/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

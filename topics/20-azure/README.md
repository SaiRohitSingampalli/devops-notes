# 20 · Azure operations and architecture

[Index](../../README.md) · [← 19 AWS](../19-aws/README.md) · [21 Google Cloud →](../21-google-cloud/README.md)

> **In short:** Azure is Microsoft's cloud, common in enterprises that already use Microsoft identity and software. This chapter teaches what DevOps and SRE work on Azure needs: tenants, subscriptions, and resource groups; Microsoft Entra ID, Azure RBAC, and managed identities; governance with Azure Policy and landing zones; networking with private endpoints and DNS; compute choices from VMs to AKS; storage, databases, and messaging; monitoring with KQL; security; reliability; cost; Bicep; and running Azure at organization scale.

**Before you start:** Cloud foundations (chapter 18), networking (chapter 03), and identity basics (chapter 22). An Azure sandbox subscription with a budget alert is needed for most labs.  
**Related topics:** [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [19 AWS](../19-aws/README.md) · [21 Google Cloud](../21-google-cloud/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [50 On-prem, virtualization, Windows](../50-onprem-virtualization-windows/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core if you use Azure | Entra ID, RBAC, networking, and compute choices |
| SRE | Core if you use Azure | Zones, failover, and Azure failure modes |
| Platform engineer | Core if you use Azure | Landing zones, Azure Policy, and subscription vending |

## Contents

- [1. How Azure is organized](#1-how-azure-is-organized)
- [2. Identity: Microsoft Entra ID](#2-identity-microsoft-entra-id)
- [3. Permissions: Entra roles, Azure RBAC, and data planes](#3-permissions-entra-roles-azure-rbac-and-data-planes)
- [4. Governance: Azure Policy, tags, locks, and landing zones](#4-governance-azure-policy-tags-locks-and-landing-zones)
- [5. Networking](#5-networking)
- [6. Load balancing and global traffic](#6-load-balancing-and-global-traffic)
- [7. Compute: choosing and running it](#7-compute-choosing-and-running-it)
- [8. Storage](#8-storage)
- [9. Databases and caches](#9-databases-and-caches)
- [10. Messaging and events](#10-messaging-and-events)
- [11. Monitoring and operations](#11-monitoring-and-operations)
- [12. Security services](#12-security-services)
- [13. Reliability and disaster recovery](#13-reliability-and-disaster-recovery)
- [14. Cost management](#14-cost-management)
- [15. Infrastructure as code: Bicep and friends](#15-infrastructure-as-code-bicep-and-friends)
- [16. A reference architecture: a web service on Azure](#16-a-reference-architecture-a-web-service-on-azure)
- [17. Azure at organization scale (for senior engineers)](#17-azure-at-organization-scale-for-senior-engineers)
- [18. Troubleshooting guide](#18-troubleshooting-guide)
- [19. Practice labs](#19-practice-labs)
- [20. Interview questions](#20-interview-questions)
- [21. Cheat sheet](#21-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 explain how Azure is organized and how identity and permissions work, which causes most confusion. Section 4 covers governance. Sections 5–10 cover the core services: networking, load balancing, compute, storage, databases, and messaging. Sections 11–16 cover operating it: monitoring, security, reliability, cost, infrastructure as code, and a reference architecture. Section 17 is for senior engineers. Sections 18–21 are for practice.

## 1. How Azure is organized

```mermaid
flowchart TB
  T[Microsoft Entra ID tenant: users, groups, applications] --> R[Tenant root management group]
  R --> MG1[Management group: Platform]
  R --> MG2[Management group: Landing zones]
  MG2 --> S1[Subscription: shop-prod]
  MG2 --> S2[Subscription: shop-dev]
  S1 --> RG1[Resource group: shop-prod-app]
  S1 --> RG2[Resource group: shop-prod-data]
  RG1 --> RES[Resources: app, VNet, Key Vault]
```

| Level | What it is | Key facts |
|---|---|---|
| **Tenant** | An instance of Microsoft Entra ID: the directory of users, groups, and applications | One organization usually has one main tenant; it is the identity boundary |
| **Management group** | A folder of subscriptions (nested up to six levels) | Policies and role assignments here apply to everything below |
| **Subscription** | A billing and management boundary with its own quotas | The main isolation unit for environments and teams |
| **Resource group** | A container for resources that share a lifecycle | Deleting a resource group deletes everything in it. Its location only stores metadata; resources inside can be in other regions |
| **Resource** | A VM, a storage account, a database, and so on | Identified by a resource ID such as `/subscriptions/<id>/resourceGroups/shop-prod-app/providers/Microsoft.Web/sites/shop-api` |

**Azure Resource Manager (ARM)** is the control plane: every portal click, CLI command, Bicep deployment, and Terraform run is an ARM API call. Resource types belong to **resource providers** (for example `Microsoft.Compute`), which must be registered in a subscription before use.

**Regions and zones.** Most regions have three **availability zones**. Many regions have a **paired region** in the same geography, used for some geo-replicated services and for sequencing platform updates; some newer regions have no pair, so check before relying on pairing.

### The Azure CLI

```bash
az login                                    # interactive sign-in (use --use-device-code on remote machines)
az account list --output table              # subscriptions you can access
az account set --subscription "shop-dev"
az account show --query '{name:name, id:id, tenant:tenantId, user:user.name}'
az group list --query "[?tags.environment=='dev'].name" --output table
az configure --defaults group=shop-dev-app location=westeurope
```

**Habit:** run `az account show` before any change. The most common Azure mistake is acting in the wrong subscription.

## 2. Identity: Microsoft Entra ID

### Kinds of identities

| Identity | Use |
|---|---|
| Users and groups | People, usually synchronized or federated from the company directory. Assign roles to **groups**, not individuals |
| App registration and service principal | An application's identity. The app registration is the definition; the service principal is its instance in a tenant |
| **Managed identity** | An identity for an Azure resource (VM, App Service, Container App, Function, AKS workload) whose credentials Azure manages. No secret to store or rotate |
| **Workload identity federation** | Lets an external workload (GitHub Actions, another cloud, a Kubernetes service account) exchange its own token for an Entra token, without a stored secret |

**System-assigned or user-assigned managed identity?**

| | System-assigned | User-assigned |
|---|---|---|
| Lifecycle | Created and deleted with the resource | Independent resource |
| Sharing | One resource only | Can be attached to several resources |
| Good for | A single app with its own permissions | Pre-granting permissions before the resource exists, or several instances needing the same access |

### Deploying from GitHub Actions without secrets

Create a federated credential on an app registration (or a user-assigned managed identity) that trusts only one repository and environment:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:example-org/shop:environment:production",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id "$APP_ID" --parameters github-production.json
```

The workflow then signs in with the client ID, tenant ID, and subscription ID (none of them secret) and receives a short-lived token.

## 3. Permissions: Entra roles, Azure RBAC, and data planes

### Two separate role systems

| | Microsoft Entra roles | Azure RBAC roles |
|---|---|---|
| Control | The directory: users, groups, applications, tenant settings | Azure resources: subscriptions, resource groups, resources |
| Examples | Global Administrator, User Administrator, Application Administrator | Owner, Contributor, Reader, User Access Administrator, Role Based Access Control Administrator, and many service roles |
| Where assigned | Tenant (or administrative units) | Management group, subscription, resource group, or resource |

Being a Global Administrator does not automatically give access to subscriptions, and being Owner of a subscription does not let you manage users.

### Role assignments

A **role assignment** = a **principal** (user, group, service principal, managed identity) + a **role definition** + a **scope**. Assignments are **inherited** downward: Reader on a subscription applies to every resource group and resource in it.

```bash
# Give an app's managed identity read access to secrets in one Key Vault only
az role assignment create \
  --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal \
  --role "Key Vault Secrets User" \
  --scope "$(az keyvault show --name shop-prod-kv --query id -o tsv)"

az role assignment list --assignee "$PRINCIPAL_ID" --all --output table
```

Role assignment changes can take several minutes to take effect.

### Control plane versus data plane

Role definitions have `Actions` (control plane: create, configure, delete resources) and `DataActions` (data plane: read a blob, get a secret, send a message).

| Role | Can manage a storage account | Can read blobs with Entra authentication |
|---|---|---|
| Contributor | Yes | **No** (it has no data actions) |
| Storage Blob Data Reader | No | Yes |

So "I am Contributor but get 403 reading blobs" is expected: assign the data role. The same pattern applies to Key Vault (`Key Vault Secrets User`, `Key Vault Administrator`), Service Bus, Event Hubs, and Cosmos DB.

**Least privilege practices:**
- Use built-in roles where they fit; create custom roles only for clear needs.
- Assign at the narrowest useful scope (resource group or resource, not subscription).
- Use **Privileged Identity Management (PIM)** for just-in-time, approved, time-limited elevation to powerful roles.
- Protect sign-ins with **Conditional Access** (MFA, compliant devices, location rules).
- Review assignments regularly (access reviews), and remove direct user assignments.

## 4. Governance: Azure Policy, tags, locks, and landing zones

### Azure Policy

A **policy definition** describes a rule and an **effect**; an **initiative** groups definitions; an **assignment** applies them to a scope.

| Effect | What it does |
|---|---|
| `Deny` | Blocks non-compliant create or update requests |
| `Audit` | Allows, but marks the resource non-compliant |
| `Modify` / `Append` | Changes the request (for example, adds a tag) |
| `DeployIfNotExists` | Deploys something missing (for example, diagnostic settings or an agent) through a remediation task |
| `AuditIfNotExists` | Reports when a related resource is missing |
| `DenyAction` | Blocks specific actions, such as deleting a resource |
| `Disabled` | Turns the rule off |

A custom definition that requires a `cost-center` tag on resource groups:

```json
{
  "properties": {
    "displayName": "Require a cost-center tag on resource groups",
    "mode": "All",
    "policyRule": {
      "if": {
        "allOf": [
          { "field": "type", "equals": "Microsoft.Resources/subscriptions/resourceGroups" },
          { "field": "tags['cost-center']", "exists": "false" }
        ]
      },
      "then": { "effect": "deny" }
    }
  }
}
```

**Roll out safely:** assign with `--enforcement-mode DoNotEnforce` (the effect is evaluated and reported but not enforced), review compliance, fix existing resources, then switch to `Default`. Use **exemptions** with an expiry date and an owner for justified exceptions. Many useful rules already exist as built-in policies (allowed locations, allowed SKUs, require private endpoints, deny public storage access).

### Tags, naming, and locks

- **Tags**: owner, environment, application, and cost center on every resource group and resource; enforce with policy; enable tag inheritance in Cost Management for cost reports.
- **Naming**: a consistent convention (for example the Cloud Adoption Framework abbreviations: `rg-`, `vnet-`, `kv-`, `st`).
- **Locks**: `CanNotDelete` prevents deletion; `ReadOnly` prevents changes. Read-only locks also block some operations that look harmless (such as listing storage keys), so test before applying them broadly.

### Azure landing zones

The Cloud Adoption Framework's reference hierarchy:

```text
Tenant root group
└── Contoso (intermediate root: organization-wide policies)
    ├── Platform
    │   ├── Identity        (domain controllers, identity services)
    │   ├── Management      (Log Analytics, automation, monitoring)
    │   └── Connectivity    (hub networks, firewalls, DNS, VPN and ExpressRoute gateways)
    ├── Landing zones
    │   ├── Corp            (internal workloads, connected to the hub)
    │   └── Online          (internet-facing workloads)
    ├── Sandbox             (experiments, isolated, budget-limited)
    └── Decommissioned      (subscriptions being retired)
```

Policies at **Landing zones** apply to every application subscription below it; **Corp** adds rules such as "no public IPs". New subscriptions are created by a **subscription vending** process (Bicep or Terraform modules, or the landing zone accelerators) that applies the baseline: management group placement, networking, role assignments, budgets, and diagnostics.

## 5. Networking

| Component | Azure behavior to know |
|---|---|
| Virtual network (VNet) | Regional. **Subnets are regional too** (they span all zones), unlike AWS subnets |
| Network security group (NSG) | Stateful rules with priorities (lower number first). Can attach to subnets and to network interfaces; **both** are evaluated. Default rules allow traffic inside the VNet and from the Azure load balancer, and deny other inbound traffic |
| Application security groups | Group VMs by role ("web", "db") and write NSG rules between groups instead of IP addresses |
| Service tags | Named address sets maintained by Azure (`Internet`, `AzureLoadBalancer`, `Storage.WestEurope`) for use in rules |
| Route tables (user-defined routes) | Override system routes, for example sending `0.0.0.0/0` through a firewall |
| Outbound internet | New VNets no longer get implicit "default outbound access" (Azure changed this in 2025). Use **NAT Gateway**, a firewall, or load balancer outbound rules |
| Azure Firewall | Managed, stateful firewall for central inspection in a hub |
| Peering | Connects VNets with low latency; **not transitive**; hub-and-spoke uses gateway transit and routes through a hub firewall |
| Virtual WAN | Managed hub-and-spoke at scale, including branch and VPN connectivity |
| **Private endpoints** | A private IP in your VNet for a PaaS resource (storage, SQL, Key Vault). Requires **private DNS zones** (for example `privatelink.blob.core.windows.net`) linked to the VNets that need them |
| Service endpoints | Older, simpler option: routes traffic to a service over the Azure backbone and lets the service's firewall allow your subnet, without a private IP |
| VPN Gateway, ExpressRoute | Hybrid connectivity over the internet or a private circuit |
| Azure DNS Private Resolver | Conditional forwarding between Azure private DNS and on-premises DNS |
| Azure Bastion | Browser or native-client RDP and SSH to VMs without public IPs |
| Network Watcher | Connection troubleshoot, IP flow verify, effective routes and security rules, VNet flow logs |

**Private endpoint plus DNS, the most common problem.** After you create a private endpoint, clients must resolve the service's normal name (`shopdata.blob.core.windows.net`) to the private IP. That only happens if the private DNS zone is linked to the client's VNet, or if on-premises DNS forwards to Azure through a resolver. Otherwise clients use the public address and fail (if public access is disabled) or bypass the private path.

```bash
az network nic show-effective-route-table --resource-group shop-prod-app --name vm-shop-01-nic --output table
az network nic list-effective-nsg --resource-group shop-prod-app --name vm-shop-01-nic
nslookup shopdata.blob.core.windows.net     # from inside the VNet: should return a private address
```

## 6. Load balancing and global traffic

| Service | Layer and scope | Use |
|---|---|---|
| **Azure Load Balancer** (Standard) | Layer 4, regional, zone-redundant | TCP/UDP traffic to VMs and scale sets; outbound rules |
| **Application Gateway** (v2) | Layer 7, regional | HTTP routing, TLS termination, Web Application Firewall, private backends |
| **Front Door** | Layer 7, global edge | Global HTTP entry point, CDN, WAF, fast failover between regions, Private Link to origins |
| **Traffic Manager** | DNS-based, global | Routing by priority, weight, performance, or geography for any protocol |
| Application Gateway for Containers | Layer 7 for AKS | Kubernetes Gateway API-based ingress for AKS |

A typical internet-facing design uses **Front Door** (global, WAF) in front of regional backends that accept traffic only from Front Door (Private Link origins or access restrictions).

## 7. Compute: choosing and running it

| Need | Service | Main question |
|---|---|---|
| Operating system control | Virtual Machines, Virtual Machine Scale Sets | Who patches, scales, and recovers hosts? |
| Managed web hosting | App Service | Do the runtime, networking, and scaling limits fit? |
| Serverless containers | Container Apps | Do its scaling and networking model fit? |
| Kubernetes APIs | AKS | Can the team run workloads, add-ons, and upgrades? |
| Event-driven code | Functions | Are timeouts, concurrency, and retries understood? |

### Virtual Machines

- **Sizes**: B (burstable), D (general purpose), E (memory), F (compute), L (storage), N (GPU). Spot VMs for interruptible work.
- **Resilience**: place VMs in **availability zones** (or availability sets with fault and update domains in regions without zones), and use **Virtual Machine Scale Sets** (flexible orchestration) for groups of identical VMs with autoscaling.
- **Disks**: managed disks (Standard HDD, Standard SSD, Premium SSD, Premium SSD v2, Ultra Disk). Zone-redundant disk options exist for some types.
- **Images**: build with Packer (chapter 17) and share through **Azure Compute Gallery**, with replication to the regions you use.
- **Operations**: Azure Update Manager for patching, boot diagnostics and the serial console for broken VMs, VM extensions for agents and scripts.

### App Service

- An **App Service plan** sets the compute size and price; apps run on it. Use **deployment slots** (for example `staging`) to deploy, warm up, and **swap** into production: a blue/green release with fast swap-back.
- Configure **health check** paths so unhealthy instances are removed, **VNet integration** for outbound access to private resources, and private endpoints for private inbound access.

### Container Apps

- Runs containers on a managed Kubernetes-based platform with KEDA-based scaling (including scale to zero) and built-in ingress.
- Each deployment creates a **revision**; split traffic between revisions for canary releases (`az containerapp ingress traffic set`).
- Pull images from Azure Container Registry with a managed identity that has the `AcrPull` role.
- **Jobs** run scheduled or event-driven tasks.

### AKS

| Topic | What to know |
|---|---|
| Control plane | Managed by Azure; choose the tier (Free, Standard with an uptime SLA, Premium with long-term support) |
| Node pools | A **system** pool for critical add-ons and **user** pools for workloads; spread across zones; separate pools for special hardware |
| Networking | **Azure CNI Overlay** is the usual choice for new clusters (pods get addresses from a separate range); kubenet is being retired |
| Identity | **Microsoft Entra Workload ID** federates Kubernetes service accounts with managed identities; no secrets in the cluster |
| Secrets | Key Vault provider for the Secrets Store CSI driver |
| Upgrades | Auto-upgrade channels for Kubernetes versions and a separate node OS upgrade channel; planned maintenance windows; pod disruption budgets (chapter 09) |
| Registry access | `az aks update --attach-acr` grants the cluster's kubelet identity `AcrPull` |
| Simplified option | **AKS Automatic** preconfigures many production settings (node management, scaling, security) |

### Functions

Triggers (HTTP, queues, timers, Event Grid) start functions; bindings connect inputs and outputs. For new serverless apps, the **Flex Consumption** plan is the recommended serverless option; Premium and Dedicated plans suit steady or VNet-heavy workloads. **Durable Functions** provide stateful workflows.

## 8. Storage

A **storage account** contains four services: **Blob** (objects), **Files** (SMB and NFS shares), **Queues**, and **Tables**.

### Redundancy

| Option | Copies | Survives |
|---|---|---|
| LRS (locally redundant) | 3 in one data center | Disk and rack failures |
| ZRS (zone-redundant) | 3 across zones in one region | A zone failure |
| GRS (geo-redundant) | LRS in the primary region plus LRS in the paired region | A regional disaster (after failover) |
| GZRS (geo-zone-redundant) | ZRS in the primary plus LRS in the secondary | Zone and regional failures |
| RA-GRS / RA-GZRS | As above, with read access to the secondary | Read availability during a regional outage |

Replication copies deletions and corruption too: also enable **soft delete**, **versioning**, **point-in-time restore**, and, for records that must not change, **immutable storage** (WORM policies).

### Blob storage essentials

- **Access tiers**: Hot, Cool, Cold, and Archive (offline; rehydration takes hours). **Lifecycle management** rules move or delete blobs automatically.
- **Access**: prefer Entra ID with data roles. Disable shared key access (`allowSharedKeyAccess=false`) where possible; if you need delegated links, use **user delegation SAS** (signed with Entra credentials) rather than account-key SAS.
- **Network**: disable public network access and use private endpoints for sensitive data; disable anonymous blob access.

```bash
az storage blob upload --account-name shopdevdata01 --container-name uploads \
  --name report.csv --file ./report.csv --auth-mode login      # uses your Entra identity and data role
az storage account update --name shopdevdata01 --resource-group shop-dev-data \
  --allow-shared-key-access false --allow-blob-public-access false --min-tls-version TLS1_2
```

## 9. Databases and caches

| Service | Use | Resilience features |
|---|---|---|
| **Azure SQL Database** | Managed SQL Server engine (single databases, elastic pools, Hyperscale) | Zone redundancy, geo-replication, **failover groups** (one listener name that follows the primary), automated backups with point-in-time restore and long-term retention |
| SQL Managed Instance | Near-complete SQL Server compatibility for migrations | Failover groups, backups |
| **Azure Database for PostgreSQL – Flexible Server** (and MySQL) | Managed open-source databases | Zone-redundant high availability with a standby, read replicas (including cross-region), point-in-time restore |
| **Cosmos DB** | Globally distributed NoSQL (and other APIs) | Multi-region replication, optional multi-region writes, five consistency levels |
| Azure Managed Redis | Managed Redis-compatible cache | Zone redundancy, geo-replication options |

**Cosmos DB essentials:**
- Choose the **partition key** carefully (high cardinality, evenly spread, used in most queries): it decides scalability and cost.
- Throughput is measured in **Request Units (RU/s)**: provisioned, autoscale, or serverless.
- **Consistency levels**, from strongest to weakest: Strong, Bounded staleness, **Session** (the default: a client always reads its own writes), Consistent prefix, Eventual. Stronger consistency costs latency and throughput.

As on any cloud, applications must handle failovers: reconnect, retry with backoff, and avoid caching DNS answers forever.

## 10. Messaging and events

| Service | Model | Use |
|---|---|---|
| **Service Bus** | Enterprise queues and topics with subscriptions | Commands and business messages: dead-letter queues, sessions for ordering, duplicate detection, transactions |
| **Event Grid** | Push-based event routing | Reacting to events from Azure resources (a blob was created) and your own applications |
| **Event Hubs** | High-throughput event streaming (with a Kafka-compatible endpoint) | Telemetry and event streams, analytics pipelines |
| Storage Queues | Simple queues | Basic background work at low cost |

Process messages idempotently (they can arrive more than once), and alert on dead-letter counts and message age.

## 11. Monitoring and operations

| Tool | Answers |
|---|---|
| **Azure Monitor metrics** | Is the resource healthy? (platform metrics per resource) |
| **Log Analytics workspaces** | Central log store, queried with **KQL** |
| **Application Insights** | Application performance: requests, dependencies, exceptions, traces (with the OpenTelemetry-based distribution) |
| **Activity log** | Who did what at the control plane (kept 90 days by default; export it for longer) |
| **Diagnostic settings** | Send resource logs and metrics to a workspace, storage, or Event Hubs. **Resource logs are not collected until you configure this**; enforce with `DeployIfNotExists` policies |
| Alerts and action groups | Metric, log search, and activity log alerts sent to people and systems |
| Azure Resource Graph | Query every resource across subscriptions with KQL |
| Service Health and Resource Health | Azure incidents, planned maintenance, and per-resource health |
| Azure Advisor | Reliability, security, performance, and cost recommendations |
| Managed Prometheus and Managed Grafana | Prometheus metrics (often for AKS) and dashboards (chapter 26) |

**KQL** reads like a pipeline. Request rate, failures, and 95th-percentile latency per five minutes:

```kusto
AppRequests
| where TimeGenerated > ago(1h)
| summarize requests = count(),
            failures = countif(Success == false),
            p95_ms = percentile(DurationMs, 95)
          by bin(TimeGenerated, 5m)
| order by TimeGenerated asc
```

Useful commands:

```bash
az monitor activity-log list --resource-group shop-prod-app --offset 24h \
  --query "[].{when:eventTimestamp, who:caller, what:operationName.localizedValue, status:status.value}" -o table
az graph query -q "Resources | where type =~ 'microsoft.storage/storageaccounts' | where properties.allowBlobPublicAccess == true | project name, resourceGroup, subscriptionId"
```

**Log costs** grow quickly: set table retention, use cheaper table plans (Basic or Auxiliary logs) for verbose data you rarely query, and filter at collection with data collection rules.

## 12. Security services

| Service | Purpose |
|---|---|
| **Key Vault** | Secrets, keys, and certificates. Use the **Azure RBAC permission model** (not legacy access policies), keep **soft delete** and enable **purge protection**, restrict network access, and use private endpoints for production |
| Managed HSM | Dedicated hardware security modules for keys with strict requirements |
| **Microsoft Defender for Cloud** | Security posture recommendations and threat protection for servers, containers, databases, storage, and more |
| **Microsoft Sentinel** | SIEM and automated response (chapter 57) |
| Entra ID Protection, Conditional Access, PIM | Risk-based sign-in protection and just-in-time privilege |
| Azure DDoS Protection, Azure Firewall, WAF | Network and application protection (chapter 56) |

### "The VM can read Key Vault, but the container cannot"

Work through the layers instead of granting Owner:
1. **Which identity** does the container actually use? (System or user-assigned managed identity? Did `DefaultAzureCredential` pick a different credential, such as environment variables?)
2. Does **that** identity have a **data role** (`Key Vault Secrets User`) on the vault?
3. Is the **token audience** right for Key Vault?
4. **Network**: is the vault's firewall allowing the container's network, and does the vault name resolve to the private endpoint from the container's VNet (private DNS zone link)?
5. **Routing**: does a user-defined route send the traffic somewhere that blocks it?

## 13. Reliability and disaster recovery

| Layer | Practice |
|---|---|
| Zones | Use zone-redundant SKUs (App Service, Container Apps environments, AKS node pools across zones, zone-redundant storage and databases) for production |
| Regions | Geo-replication (SQL failover groups, PostgreSQL cross-region replicas, Cosmos DB multi-region, GZRS storage) when the RTO and RPO require it |
| Traffic | Front Door or Traffic Manager health probes for failover between regions |
| Backups | **Azure Backup** (Recovery Services and Backup vaults) with soft delete, immutability, cross-region restore where available; copies outside the workload team's control |
| Servers | **Azure Site Recovery** replicates VMs to another region |
| Testing | **Azure Chaos Studio** for fault experiments; regular restore drills |
| Awareness | **Service Health alerts** for incidents and planned maintenance affecting your subscriptions |

## 14. Cost management

- **Cost Management**: cost analysis by subscription, resource group, and tag; budgets with alerts; scheduled exports; anomaly alerts.
- **Commitments**: Reservations and Savings Plans for steady compute; **Azure Hybrid Benefit** to reuse existing Windows Server and SQL Server licenses.
- **Spot VMs** and autoscaling for flexible workloads; stop non-production VMs and scale App Service and AKS down outside working hours.
- **Watch for**: Log Analytics ingestion, premium disks larger than needed, idle App Service plans, egress, NAT Gateway and Firewall hourly charges, forgotten public IPs.
- **Advisor** cost recommendations reviewed monthly by each owning team.

## 15. Infrastructure as code: Bicep and friends

| Tool | Notes |
|---|---|
| ARM templates | JSON, the native format underneath everything |
| **Bicep** | A cleaner language that compiles to ARM; first-class support; `what-if` previews changes |
| Deployment stacks | Manage a group of resources as one unit, with deny settings that protect them from out-of-band changes |
| Terraform (`azurerm`, `azapi` providers) | Multi-cloud, large ecosystem (chapter 16) |
| Azure Verified Modules | Microsoft-maintained modules for Bicep and Terraform |
| Azure Developer CLI (`azd`) | Templates for building and deploying whole applications |

A storage account with secure defaults in Bicep:

```bicep
@description('Name of the storage account (3-24 lowercase letters and digits)')
param name string
param location string = resourceGroup().location

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: name
  location: location
  sku: {
    name: 'Standard_ZRS'
  }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false
    supportsHttpsTrafficOnly: true
    publicNetworkAccess: 'Disabled'
  }
}

output storageId string = storage.id
```

```bash
az deployment group what-if --resource-group shop-dev-data --template-file storage.bicep --parameters name=shopdevdata01
az deployment group create  --resource-group shop-dev-data --template-file storage.bicep --parameters name=shopdevdata01
az deployment operation group list --resource-group shop-dev-data --name storage --output table   # debug failures
```

## 16. A reference architecture: a web service on Azure

```mermaid
flowchart TB
  U[Users] --> FD[Front Door with WAF]
  FD -->|Private Link origin| CA[Container Apps environment in a spoke VNet, zone-redundant]
  CA --> PG[(PostgreSQL Flexible Server, zone-redundant HA)]
  CA --> RD[(Azure Managed Redis)]
  CA --> SB[Service Bus queue] --> WK[Worker app] --> PG
  CA -->|managed identity, private endpoint| KV[Key Vault]
  CA -->|managed identity, private endpoint| ST[Blob storage, ZRS]
  CA --> AI[Application Insights and Log Analytics]
  HUB[Hub VNet: Azure Firewall, private DNS zones, DNS resolver] --- CA
  PG --> BK[Backups and geo-redundant restore]
```

| Choice | Reason |
|---|---|
| Separate subscriptions for dev, staging, and prod under the Online landing zone | Isolation, inherited policies, clear costs |
| Front Door with WAF and Private Link origins | Global entry, protection, origins not exposed publicly |
| Container Apps, zone-redundant, with revisions | Low operations, canary releases with traffic splitting |
| Managed identities everywhere | No secrets in configuration |
| Private endpoints with centrally managed private DNS zones in the hub | Data services not reachable from the internet |
| Zone-redundant PostgreSQL with backups | Survives a zone failure; point-in-time restore for mistakes |
| Application Insights alerts on latency, failure rate, and queue age | Symptom-based alerting |

## 17. Azure at organization scale (for senior engineers)

| Topic | Guidance |
|---|---|
| Foundations as code | Landing zone management groups, policies, and subscription vending in Bicep or Terraform, with pull requests and staged rollout |
| Policy-driven operations | `DeployIfNotExists` policies for diagnostic settings, Defender plans, and agents, so new resources are monitored without manual work |
| Identity governance | PIM for Azure and Entra roles, access reviews, guest account policies, hygiene for app registrations (owners, expiring secrets, moving to workload identity federation) |
| Network at scale | Virtual WAN or hub-and-spoke per region, central private DNS zones linked by policy, DNS Private Resolver for hybrid, central egress through Azure Firewall |
| Quotas | vCPU quotas are per subscription, region, and VM family; request increases ahead of launches and include recovery regions |
| Service retirements | Azure announces retirements of features, SKUs, and versions with notice; track them (Advisor, Service Health, retirement notices) and plan migrations as regular work |
| Cost | Central commitments and Hybrid Benefit, tag inheritance, showback per team, Log Analytics cost governance |
| Resilience | Zone-redundant defaults enforced by policy where available; tested regional recovery for critical services |

## 18. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `AuthorizationFailed ... does not have authorization to perform action ... over scope` | No role at that scope, or a new assignment not yet effective | Assign the needed role at the right scope; wait a few minutes after assigning |
| 403 reading blobs or secrets despite being Owner or Contributor | Control-plane role only | Assign the data role (`Storage Blob Data Reader`, `Key Vault Secrets User`) |
| `RequestDisallowedByPolicy` | An Azure Policy `Deny` assignment | The error names the assignment; comply, or request a time-limited exemption |
| `MissingSubscriptionRegistration` | The resource provider is not registered | `az provider register --namespace Microsoft.X` |
| `SkuNotAvailable` or quota errors | The size is not offered in that region or zone, or vCPU quota for the family is exhausted | Choose another size or zone; request a quota increase |
| A VM has no outbound internet | No explicit outbound method (no default outbound access), an NSG rule, or a route to a firewall that drops it | Add NAT Gateway or firewall rules; check effective routes and NSGs |
| A private endpoint exists but clients resolve a public IP | Private DNS zone not linked to the client VNet, or on-premises DNS not forwarding | Link the zone; configure the DNS Private Resolver and conditional forwarders |
| Storage `AuthorizationPermissionMismatch` | Signed in with Entra but missing a data role, or shared key disabled for a tool that uses keys | Assign the data role; switch the tool to `--auth-mode login` |
| Container App or AKS cannot pull from ACR | Missing `AcrPull` for the identity, or registry network rules | Grant `AcrPull`; `az aks update --attach-acr`; allow the network |
| AKS pods cannot get IP addresses | Subnet too small with non-overlay Azure CNI | Larger subnet or Azure CNI Overlay |
| AKS upgrade stalls | Pod disruption budgets that allow no evictions | Fix the PDBs; check `kubectl get events` |
| App Service returns 503 or is slow after idle | Instance unhealthy, restarts, or cold start | Health check path, Always On, scale out, check application logs |
| Deployment fails with `InvalidTemplateDeployment` or `DeploymentFailed` | A resource in the template failed | `az deployment operation group list` to find the failing resource and its message |
| Cannot delete a resource: `ScopeLocked` | A lock on the resource, group, or subscription | Remove the lock (with approval), then delete |

## 19. Practice labs

### Lab 1: the CLI, scopes, and tags (basic)

Sign in with `az login`, list subscriptions, and set the sandbox subscription. Create a resource group with tags (`az group create --name rg-lab-01 --location westeurope --tags owner=you environment=lab cost-center=training`), list groups with a JMESPath query that filters by tag, and delete the group. Explain what deleting a resource group does to the resources inside.

### Lab 2: who can do what? (basic)

On paper, draw a hierarchy: tenant root → management group `Landing zones` → subscription `shop-prod` → resource groups `shop-prod-app` and `shop-prod-data`. Assignments: group `platform-team` has Reader at `Landing zones`; group `shop-devs` has Contributor on `shop-prod-app`; managed identity `shop-api` has Storage Blob Data Reader on one storage account in `shop-prod-data`. For each pair (principal, action), decide allow or deny: delete a VM in `shop-prod-app`, read a blob, change a role assignment, read the storage account's settings. Then check your reasoning in a sandbox with `az role assignment list`.

### Lab 3: Bicep, what-if, and a policy (intermediate)

Deploy the storage account from section 15 with `what-if` first. Create the `cost-center` policy definition, assign it to your sandbox subscription with `--enforcement-mode DoNotEnforce`, create a resource group without the tag, and look at the compliance state. Switch to `Default` enforcement, try again, and read the `RequestDisallowedByPolicy` error.

### Lab 4: secrets with a managed identity (intermediate)

Create a Key Vault with the RBAC permission model and a secret. Deploy a container app with a system-assigned managed identity that reads the secret at startup (or with `az containerapp exec` and a small script). Without the role assignment, observe the 403; assign `Key Vault Secrets User` at the vault scope and retry. Then disable public network access on the vault and explain what you would need (private endpoint, DNS zone link, VNet integration) to make it work again.

### Lab 5: canary releases with Container Apps (intermediate)

Deploy the sample application from [Project 1](../../projects/01-local-service/README.md) to Container Apps with multiple-revision mode. Deploy a second revision with a changed environment variable, send 10% of traffic to it with `az containerapp ingress traffic set`, observe both in Application Insights or the logs, then move to 100% or roll back.

### Lab 6: KQL practice (advanced)

In a workspace with Application Insights data (your lab app from Lab 5 works), write queries for: requests per minute, failure rate by operation name, 95th- and 99th-percentile duration, the ten slowest dependencies, and exceptions grouped by type. Turn the failure-rate query into a log search alert with an action group.

### Lab 7: private endpoints and DNS (advanced)

Create a storage account with public network access disabled, a VNet with a small VM (no public IP; use Bastion), and a private endpoint for blob storage. From the VM, run `nslookup` on the storage hostname **before** and **after** linking the `privatelink.blob.core.windows.net` zone to the VNet, and try an upload with `--auth-mode login` each time. Delete the resource group when done.

### Lab 8: a subscription vending design (senior)

Design subscription vending for 30 product teams: the request form fields, the management group placement rules, the baseline (network, roles, policies, budgets, diagnostics), how teams get least-privilege access without tickets for every deployment, the exception process, and how you would roll out a new policy to all subscriptions safely.

## 20. Interview questions

<details><summary><b>1. (Basic) Explain tenants, management groups, subscriptions, and resource groups.</b></summary>

The tenant is the Entra ID directory (identities). Management groups organize subscriptions and carry inherited policies and role assignments. Subscriptions are billing, quota, and isolation boundaries, typically per environment and team. Resource groups hold resources that share a lifecycle; deleting one deletes everything in it.

</details>

<details><summary><b>2. (Basic) What is the difference between Entra roles and Azure RBAC roles?</b></summary>

Entra roles manage the directory (users, groups, applications, tenant settings). Azure RBAC roles manage Azure resources at management group, subscription, resource group, or resource scope. They are separate: a Global Administrator does not automatically manage subscriptions, and an Owner cannot manage users.

</details>

<details><summary><b>3. (Basic) System-assigned or user-assigned managed identity?</b></summary>

System-assigned identities live and die with one resource, which is simple for a single app. User-assigned identities are separate resources that can be shared by several resources and granted permissions before the resource exists. Either way, the role assignments decide what the identity can do.

</details>

<details><summary><b>4. (Basic) How are NSG rules evaluated?</b></summary>

NSGs are stateful; rules are processed by priority (lowest number first) until one matches. An NSG can be on the subnet and on the network interface; inbound traffic must be allowed by both (subnet first, then interface), and outbound the reverse. Default rules allow VNet and load balancer traffic and deny other inbound traffic.

</details>

<details><summary><b>5. (Intermediate) A Contributor gets 403 when reading blobs with Entra authentication. Why?</b></summary>

Contributor grants control-plane actions only. Reading blob data requires a data-plane role such as Storage Blob Data Reader. The same split applies to Key Vault, Service Bus, and other services.

</details>

<details><summary><b>6. (Intermediate) How do you introduce a new Azure Policy without breaking teams?</b></summary>

Start with Audit or `DoNotEnforce`, review compliance results, fix existing resources with their owners, communicate, then enforce at a test scope, then broadly. Use time-limited exemptions with owners for justified exceptions and remediation tasks for `DeployIfNotExists` and `Modify` policies.

</details>

<details><summary><b>7. (Intermediate) Explain storage redundancy options.</b></summary>

LRS keeps three copies in one data center; ZRS spreads three copies across zones; GRS adds an asynchronous copy in the paired region; GZRS combines zone redundancy in the primary with a secondary region; RA- variants allow reads from the secondary. None protects against accidental deletion or corruption by themselves; add soft delete, versioning, backups, or immutability.

</details>

<details><summary><b>8. (Intermediate) How do you choose between App Service, Container Apps, AKS, Functions, and VMs?</b></summary>

App Service for standard web apps with deployment slots; Container Apps for containerized services wanting serverless scaling and revisions without running Kubernetes; AKS when Kubernetes APIs and ecosystem justify the operating effort; Functions for event-driven code; VMs for full operating system control or legacy software. Check limits, networking needs, cost model, and team skills.

</details>

<details><summary><b>9. (Intermediate) Load Balancer, Application Gateway, Front Door, or Traffic Manager?</b></summary>

Load Balancer for regional layer-4 traffic; Application Gateway for regional HTTP routing, TLS, and WAF; Front Door for a global HTTP edge with CDN, WAF, and fast regional failover; Traffic Manager for DNS-based global routing of any protocol. Front Door in front of regional backends is a common pattern.

</details>

<details><summary><b>10. (Advanced) The VM can access Key Vault, but the container cannot. How do you investigate?</b></summary>

Compare the identities actually used (the container may use a different managed identity or credential source), the data role assignments on the vault, the token audience, the vault firewall and private endpoint, private DNS resolution from the container's network, and routes. Fix the specific gap rather than granting broad roles.

</details>

<details><summary><b>11. (Advanced) A private endpoint was created, yet the app still connects to the public endpoint or fails. Why?</b></summary>

The service name must resolve to the private IP from the client's network. If the private DNS zone is not linked to that VNet, or on-premises DNS does not forward to Azure, the name resolves publicly. Link the zone (often by policy), configure the DNS Private Resolver, and then disable public access.

</details>

<details><summary><b>12. (Advanced) How do you choose a Cosmos DB partition key and consistency level?</b></summary>

The partition key should have high cardinality, spread reads and writes evenly, and appear in most queries, so operations target a single partition. Session consistency (the default) fits most apps; strong consistency costs latency and throughput and limits multi-region options; weaker levels suit data that tolerates staleness.

</details>

<details><summary><b>13. (Advanced) How do you deploy to Azure from GitHub Actions without storing secrets?</b></summary>

Create a federated credential on an app registration or user-assigned managed identity that trusts the specific repository and environment subject, grant it least-privilege roles at the right scope, and use the login action with OIDC (client, tenant, and subscription IDs only). Tokens are short-lived and nothing needs rotation.

</details>

<details><summary><b>14. (Senior) Design a subscription layout for sandbox, production, and shared services.</b></summary>

Use the landing zone hierarchy: Platform (identity, management, connectivity) for shared services; Landing zones with Corp and Online for workloads, one subscription per application environment; Sandbox for experiments with budgets; Decommissioned for retirement. Policies inherit from management groups, exceptions are time-limited exemptions, and subscription vending gives teams least-privilege access through groups and PIM.

</details>

<details><summary><b>15. (Senior) Azure costs grew 40% in a quarter. Where do you look?</b></summary>

Cost analysis by subscription, service, and tag to find the growth; then common drivers: Log Analytics ingestion, oversized or idle compute and premium disks, missing reservations or Hybrid Benefit, data egress and network appliances, and environments left running. Fix with owners, commitments, retention and table plans for logs, autoscaling and schedules, and budgets with anomaly alerts.

</details>

## 21. Cheat sheet

| Task | Command |
|---|---|
| Sign in / pick subscription | `az login` / `az account set --subscription NAME` |
| Where am I? | `az account show` |
| Resource groups | `az group list -o table` |
| Role assignments for a principal | `az role assignment list --assignee ID --all -o table` |
| Assign a role at a scope | `az role assignment create --assignee-object-id ID --role ROLE --scope SCOPE` |
| Register a provider | `az provider register --namespace Microsoft.X` |
| Preview a Bicep deployment | `az deployment group what-if -g RG --template-file main.bicep` |
| Debug a failed deployment | `az deployment operation group list -g RG --name DEPLOYMENT` |
| Recent control-plane activity | `az monitor activity-log list -g RG --offset 24h` |
| Query all resources | `az graph query -q "Resources \| where ..."` |
| Effective routes and NSGs | `az network nic show-effective-route-table`, `az network nic list-effective-nsg` |
| Upload with Entra auth | `az storage blob upload ... --auth-mode login` |

| Remember | Detail |
|---|---|
| Two role systems | Entra roles for the directory, Azure RBAC for resources |
| Two planes | Contributor is not a data role |
| Inheritance | Assignments and policies flow down from management groups |
| Subnets | Regional, not zonal |
| Outbound | Plan it explicitly (NAT Gateway or firewall) |
| Private endpoints | Need linked private DNS zones |
| Resource logs | Off until diagnostic settings are configured |
| Policy rollout | DoNotEnforce, fix, then enforce |

## References

- [Azure Resource Manager overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview)
- [Azure CLI documentation](https://learn.microsoft.com/en-us/cli/azure/)
- [Azure RBAC overview](https://learn.microsoft.com/en-us/azure/role-based-access-control/overview)
- [Managed identities for Azure resources](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation)
- [Azure Policy overview](https://learn.microsoft.com/en-us/azure/governance/policy/overview)
- [Azure landing zones](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/)
- [Network security groups](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview)
- [Private endpoint DNS configuration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)
- [Azure Storage redundancy](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy)
- [Key Vault: Azure RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)
- [AKS best practices](https://learn.microsoft.com/en-us/azure/aks/best-practices)
- [Azure Container Apps overview](https://learn.microsoft.com/en-us/azure/container-apps/overview)
- [Log queries in Azure Monitor (KQL)](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-query-overview)
- [Azure Resource Graph](https://learn.microsoft.com/en-us/azure/governance/resource-graph/overview)
- [Bicep documentation](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview)
- [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/)

---

[Index](../../README.md) · [← 19 AWS](../19-aws/README.md) · [21 Google Cloud →](../21-google-cloud/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

# Azure operations and architecture

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Cloud foundations, identity, networking, and IaC.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Establish resource and identity boundaries

Learn Microsoft Entra ID, tenants, management groups, subscriptions, resource groups, Azure RBAC, managed identities, Azure Policy, virtual networks, and regional deployment behavior. A resource group organizes lifecycle and access scope; it is not equivalent to an availability zone or an isolated tenant.

Distinguish directory roles from Azure resource roles. Management-plane permission does not automatically grant every data-plane operation. Key Vault and storage access failures often require examining both layers, network access, and the identity actually used by the application.

## Select an operating model

| Need | Candidate | Main question |
|---|---|---|
| OS-level control | Virtual Machines/scale sets | Who patches, scales, and recovers hosts? |
| Managed web hosting | App Service | Do runtime, network, and scaling constraints fit? |
| Managed containers | Container Apps | Do execution and connectivity requirements fit? |
| Kubernetes APIs | AKS | Can the team operate workloads, add-ons, and upgrades? |
| Event-driven execution | Functions | Are deadlines, concurrency, and retries understood? |

These are starting points, not a ranking. Validate regional availability, limits, and plan-specific behavior using current documentation.

## Landing zones and governance

Use subscriptions and management groups to express ownership and policy. Define central logging, network topology, naming/tagging, budget visibility, and a repeatable environment-creation process. Azure Policy can audit or enforce configuration, but policy effects and exemptions need testing and ownership.

Managed identities reduce the need to distribute application secrets. Decide whether a system-assigned or user-assigned identity fits lifecycle and reuse requirements. Broad role assignments remain broad access even when the credential is managed for you.

## Networking and data

Understand NSGs, routes, load balancers, application gateways, private endpoints, DNS zones, peering, and hybrid connectivity. A private endpoint without correct DNS can leave clients using the public path or failing to resolve the intended address.

Select database and storage redundancy according to the actual data contract. Read the chosen SKU's zone, region, replication, and failover semantics. Replication can copy accidental deletion or corruption; backup and retention remain separate decisions.

## Operations

```bash
az account show
az account list --output table
az group list --output table
```

Run with an authorized account. Confirm the intended subscription and resource scope before any change. Collect Azure Activity Log for administrative changes and application/data telemetry through the chosen monitoring stack. Know retention, ingestion cost, and access restrictions.

For AKS, plan node and control-plane upgrades, workload identity, network policy, quotas, and disruption. For virtual machines, maintain image and patch pipelines plus boot diagnostics and recovery access.

## Practice and interview

Design a subscription layout for sandbox, production, and shared services. Explain which policies inherit, where exceptions live, and how a product team receives least-privilege access without a ticket for every deployment.

**Interview:** “The VM can access Key Vault but the container cannot.” Compare principal identity, role/data policy, token audience, private DNS, routing, firewall rules, and credential selection rather than immediately adding an owner role.

## Official references and further study

- [Azure architecture framework](https://learn.microsoft.com/en-us/azure/well-architected/)
- [Azure landing zones](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/)
- [Managed identities](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)
- [Azure RBAC overview](https://learn.microsoft.com/en-us/azure/role-based-access-control/overview)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

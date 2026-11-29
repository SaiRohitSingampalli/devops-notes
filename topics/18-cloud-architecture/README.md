# Cloud foundations, landing zones, and shared responsibility

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Networking, IAM concepts, and infrastructure as code.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Start with failure and ownership boundaries

Cloud resources exist within organizational, regional, zonal, and service-specific scopes. These scopes affect availability, permissions, quotas, and recovery. A managed service transfers some responsibilities to a provider; it does not transfer responsibility for data classification, access, configuration, or application behavior.

Learn IaaS, PaaS, and SaaS; compute, storage, networking, identity, and managed databases; control plane versus data plane; quotas and rate limits; and the difference between a product SLA and your end-to-end SLO.

## Landing-zone design

A landing zone establishes repeatable account/subscription/project creation, identity federation, network boundaries, centralized audit, security controls, billing allocation, and baseline policy. It should make the approved path easier to use while retaining an exception process.

Separate production from experiments with real administrative and billing boundaries. Design emergency access and recovery before relying entirely on one identity provider. Protect organization-level permissions because their blast radius exceeds an individual application.

## Provider mapping

These are rough responsibility mappings, not claims of identical semantics.

| Capability | AWS | Azure | Google Cloud |
|---|---|---|---|
| Resource grouping boundary | Account | Subscription/resource group | Project |
| Private network | VPC | Virtual Network | VPC |
| Virtual machines | EC2 | Virtual Machines | Compute Engine |
| Managed Kubernetes | EKS | AKS | GKE |
| Object storage | S3 | Blob Storage | Cloud Storage |
| Secret storage | Secrets Manager | Key Vault | Secret Manager |
| Telemetry suite | CloudWatch | Azure Monitor | Cloud Monitoring/Logging |

A service with a similar name can have different scope, failover behavior, limits, identity, and pricing. Test the contract you need.

## Architecture decision sequence

1. Define user geography, data classification, latency, RTO/RPO, and budget constraints.
2. Choose the simplest compute and data services that satisfy the workload.
3. Model dependencies and failure domains, including identity and DNS.
4. Design least-privilege workload access and private connectivity where appropriate.
5. Define backup, restore, deployment, telemetry, cost allocation, and ownership.
6. Test quotas, failure behavior, and recovery from outside the normal control path.

Managed services often reduce undifferentiated operational work, but can introduce product limits, region gaps, portability costs, and opaque failure modes. Self-hosting gives control while requiring staffing, upgrades, security, and recovery expertise.

## Hidden constraints

Budget alerts generally notify; they are not a universal spending cap. Quota increases may take time. NAT, cross-zone traffic, logs, snapshots, and public addresses can incur cost beyond compute. Private endpoints can introduce DNS and routing complexity. Zone redundancy does not automatically provide regional disaster recovery.

## Practice and interview

Draw a small application in one cloud, then map it to another. List the assumptions that must be revalidated rather than translating product names mechanically.

**Interview:** “We need multi-cloud to avoid outages.” Ask which failure is being mitigated, how data and identity will work, who will operate both stacks, and whether the additional complexity raises more risk than it removes.

## Official references and further study

- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/)
- [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/)
- [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

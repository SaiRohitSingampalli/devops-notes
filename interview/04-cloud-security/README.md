# Interview preparation: cloud, infrastructure as code, and security

[Interview index](../README.md) · [Home](../../README.md)

Questions 061–080: cloud boundaries, networking, identity, secrets, infrastructure as code, supply chain, policy, and cost. Asked in interviews for **all three roles**. Answer in your own words, add an example, and use the **Read more** links to go deeper.

### 061. What remains your responsibility when you use a managed service?

The provider runs the infrastructure and the service software, but you still own its configuration (network exposure, encryption settings), identity and access, your data (classification, backups, retention), how your application uses it (quotas, retries), and monitoring. The exact split differs for each service, so read the provider's shared-responsibility documentation.

**Read more:** [18 · Cloud foundations](../../topics/18-cloud-architecture/README.md)

### 062. Why separate cloud accounts, subscriptions, or projects?

They are the strongest isolation boundary in each cloud for permissions, quotas, billing, and blast radius. Separating production from non-production, and teams or workloads from each other, limits the damage of a mistake or a compromise and makes cost and access clear. A landing zone creates them automatically with guardrails.

**Read more:** [18 · Cloud foundations](../../topics/18-cloud-architecture/README.md) · [19 · AWS](../../topics/19-aws/README.md) · [20 · Azure](../../topics/20-azure/README.md) · [21 · Google Cloud](../../topics/21-google-cloud/README.md)

### 063. Does a private subnet guarantee isolation?

No. "Private" usually means there is no direct route from the internet, but resources may still reach out through NAT, be exposed through load balancers or private endpoints, be reachable from peered networks or VPNs, or receive public IPs depending on configuration. Check effective routes, security groups and firewall rules, endpoints, and identity permissions, and test the actual path.

**Read more:** [18 · Cloud foundations](../../topics/18-cloud-architecture/README.md) · [56 · Network security](../../topics/56-network-security-zero-trust/README.md)

### 064. Why do private endpoints so often fail because of DNS?

A private endpoint gives a service a private IP in your network, but clients must also resolve the service's name to that private IP. If the private DNS zone is not linked to the client's network, or the client uses another resolver (for example, on-premises DNS without conditional forwarding), the name resolves to the public IP, and the connection fails or bypasses the endpoint. Test name resolution from the real client.

**Read more:** [18 · Cloud foundations](../../topics/18-cloud-architecture/README.md) · [03 · Networking, DNS, and TLS](../../topics/03-networking-dns-tls/README.md)

### 065. What does least privilege mean in practice?

Each identity gets only the actions it needs, on the specific resources it needs, for as long as it needs them. In practice: start from what is actually used (access logs, IAM analyzers), scope permissions to resources, prefer short-lived credentials and just-in-time elevation, remove unused permissions regularly, and keep a documented break-glass path for emergencies.

**Read more:** [22 · IAM and secrets](../../topics/22-iam-secrets/README.md)

### 066. How can identity federation be misconfigured?

The trust policy can be too broad: trusting any repository on a CI provider instead of only yours, not checking the subject (branch or environment), skipping the audience check, or using wildcards. Then other people's workflows can assume your roles. Restrict the issuer, audience, and subject exactly, and give the federated role minimal permissions.

**Read more:** [22 · IAM and secrets](../../topics/22-iam-secrets/README.md) · [12 · GitHub Actions](../../topics/12-github-actions/README.md)

### 067. Why is base64 not encryption?

Base64 is an encoding: anyone can decode it without a key. Kubernetes Secret values are base64-encoded, and by default they are stored unencrypted in etcd unless encryption at rest is configured. Protect secrets with RBAC, encryption at rest (ideally with a KMS provider), and an external secrets manager, and do not commit plain Secret manifests to Git (use SOPS or External Secrets).

**Read more:** [22 · IAM and secrets](../../topics/22-iam-secrets/README.md) · [52 · Kubernetes security](../../topics/52-kubernetes-security-multitenancy/README.md)

### 068. How do you rotate a credential without downtime?

Keep two valid credentials during the switch:

1. Create the new credential while the old one still works.
2. Move every consumer to the new one, and verify they all did.
3. Revoke the old credential.
4. Watch for failures caused by anything still using the old one.

Systems that accept two credentials at once make this possible. Better still, use short-lived credentials that rotate automatically.

**Read more:** [22 · IAM and secrets](../../topics/22-iam-secrets/README.md) · [60 · PKI and secrets platforms](../../topics/60-pki-certificates-secrets-platforms/README.md)

### 069. What is Terraform state for?

It maps each resource block in your code to a real object, stores that object's attributes, and records dependencies, so Terraform can plan changes. Without state, Terraform could not know which real resource a block manages. Question 105 covers what goes wrong with state.

**Read more:** [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md)

### 070. What does state locking prevent?

Two runs changing the same state at once, which can corrupt the state or make conflicting changes. The first run takes the lock; others wait or fail. Remove a stale lock left by a crashed run with `force-unlock` only after confirming that no run is still active.

**Read more:** [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md) · [IaC state runbook](../../runbooks/iac-state.md)

### 071. What changed in Terraform's S3 backend locking?

The S3 backend now supports native locking with a lock file stored in the bucket (`use_lockfile = true`), and DynamoDB-based locking is deprecated. When migrating, check the Terraform version you need, grant IAM permissions for the lock object, and test the change, enabling both mechanisms during the transition if you need to.

**Read more:** [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md)

### 072. How would you evaluate moving between Terraform and OpenTofu?

Check compatibility of your current version and state, the providers and modules you use, features that differ (for example, OpenTofu's state encryption, or features only Terraform has), CI integrations, and licensing and support needs. Try it on low-risk stacks first: a plan with the new tool should show no changes. Do not assume the two will stay identical; pin versions.

**Read more:** [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md)

### 073. Why can a small IaC change trigger a replacement?

Some attributes cannot be changed on an existing resource (for example, a database's engine or a subnet's address range), so the provider must destroy and recreate it. Renaming a resource block without a `moved` block also looks like a delete plus a create. Always read the plan for "must be replaced", and protect critical resources with `prevent_destroy` and policy checks.

**Read more:** [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md) · [Scenario 4](../scenarios.md)

### 074. What is the difference between an SBOM and provenance?

An **SBOM** (software bill of materials) lists what is inside an artifact: components, versions, and licenses. **Provenance** describes how the artifact was built: the source repository and commit, the build system, and its inputs, signed so it can be verified (for example, SLSA provenance). The SBOM answers "what is in it?"; provenance answers "where did it come from?".

**Read more:** [23 · Supply chain](../../topics/23-devsecops-supply-chain/README.md)

### 075. What must signature verification check to be meaningful?

Not only "is it signed?" but "signed by whom, for what": the expected identity (for keyless signing, the certificate identity and OIDC issuer, such as your CI workflow on your repository's main branch), the exact artifact digest, and any required attestations such as provenance from your build system. Otherwise any valid signature from anyone would pass.

**Read more:** [23 · Supply chain](../../topics/23-devsecops-supply-chain/README.md)

### 076. Where should policy be enforced?

At several points, each with a purpose: in the editor and pre-commit hooks (fast feedback), in CI on code and plans (catch problems before merge), at admission or deployment time (the last line of defense, whatever path a change took), and through runtime audits (detect drift). The authoritative point is the one nobody can bypass, usually admission control or the cloud's organization policies.

**Read more:** [24 · Policy as code](../../topics/24-policy-security-governance/README.md)

### 077. Why is Ansible check mode not enough to prove a run is safe?

Check mode predicts changes, but tasks that run commands (`command`, `shell`) are skipped or cannot predict their effect, tasks that depend on earlier changes can report misleading results, and some modules do not support check mode. Use it with `--diff`, test on staging, roll out to a few hosts first (`--limit`, `serial`), and keep tasks idempotent.

**Read more:** [17 · Ansible and Packer](../../topics/17-ansible-packer/README.md)

### 078. Do cloud budget alerts cap spending?

No. Budgets notify you when actual or forecast spending crosses a threshold. They do not stop resources by themselves, and billing data can lag by hours. To limit spending you need automated actions (some clouds can trigger them from budget alerts), quotas, and policies that prevent expensive resources.

**Read more:** [36 · FinOps](../../topics/36-finops-sustainability/README.md)

### 079. What is a useful cost metric?

A unit cost that links spending to business value: cost per request, per customer, per order, or per gigabyte processed. Unlike total spend, it shows whether efficiency improves as the business grows. Combine it with cost allocation by team and service.

**Read more:** [36 · FinOps](../../topics/36-finops-sustainability/README.md)

### 080. How do you assess whether a service is ready to run in several regions?

Check data replication and the resulting RPO, where state lives, regional dependencies (identity, secrets, DNS, CI/CD), capacity and quotas in each region, how traffic is routed and failed over, how long a failover takes and whether it has been tested, data residency rules, and cost. Then run a failover exercise.

**Read more:** [46 · Multi-region and edge](../../topics/46-multiregion-edge/README.md) · [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md)

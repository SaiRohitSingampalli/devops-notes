# Interview preparation — Cloud, infrastructure, and security

[Interview index](../README.md) · [Topic index](../../README.md)

These are answer anchors, not scripts to memorize. Add an example, a failure mode, and a tradeoff. Consult the linked topic chapters and their official references for depth.

### 061. What remains your responsibility in a managed service?

Workload correctness, configuration, identity, data classification, relevant recovery, and service integration. The exact shared-responsibility boundary depends on the product and deployment mode.

### 062. Why separate cloud accounts/subscriptions/projects?

To establish administrative, billing, quota, and failure boundaries. The exact strength varies by provider; organization-level identities and shared services can still couple environments.

### 063. Does a private subnet guarantee isolation?

No. Effective routes, NAT, endpoints, firewall policies, identity, and attached services determine connectivity. Inspect the actual forward and return path.

### 064. Why does a private endpoint often fail because of DNS?

Clients may resolve the public address, lack a linked private zone, or use a different resolver path. Test resolution from the actual caller and then verify routes and authorization.

### 065. What does least privilege mean operationally?

Grant the actions and resources needed for a defined role, for an appropriate duration and context. Review observed use, maintain emergency access, and remove obsolete grants.

### 066. How can federation be misconfigured?

Broad issuer trust, weak audience/subject constraints, unsafe attribute mapping, or excessive target permissions can authorize unintended workloads. Short token life does not repair broad trust.

### 067. Why is base64 not secret encryption?

It is reversible encoding without a secret key. Protect the storage/API, transport, node exposure, and workload permissions around the encoded value.

### 068. How do you rotate a credential without downtime?

Support overlap or a coordinated switch, deliver the new value, verify adoption, revoke the old one, and observe. Account for connection pools, caches, sessions, and failed consumers.

### 069. What is Terraform state for?

It associates configured addresses with managed objects and records attributes. Protect it as sensitive operational data; configuration alone may not safely reconstruct management identity.

### 070. What does state locking prevent?

It helps prevent concurrent state writers. It does not guarantee application correctness, prevent every out-of-band infrastructure change, or replace plan review.

### 071. What changed in Terraform S3 locking guidance?

The reviewed backend documents native S3 lock files via use_lockfile and deprecates DynamoDB locking. Verify engine version, migration compatibility, and permissions for state and lock objects.

### 072. How should Terraform/OpenTofu migration be evaluated?

Treat engines as distinct products: inventory features/providers, back up state, test on copies or controlled environments, inspect plans, and document rollback constraints. Shared ancestry is not perpetual compatibility.

### 073. Why can a small IaC edit propose replacement?

Identity/address changes, immutable provider attributes, lifecycle settings, or provider behavior can require recreation. Inspect the exact plan and data impact before applying.

### 074. What is the difference between an SBOM and provenance?

An SBOM inventories components; provenance describes production of an artifact. Both need trustworthy generation and interpretation, and neither alone proves the software is safe.

### 075. What must signature verification constrain?

The artifact digest and the expected authorized signing identity/key, issuer where relevant, and trust policy. A valid signature from an arbitrary identity is not sufficient.

### 076. Where should policy be enforced?

Provide early feedback in development and enforce at authoritative boundaries where bypass matters. Test input schemas, exceptions, availability, and failure behavior.

### 077. Why can check mode still be insufficient for Ansible safety?

It is a simulation with module-dependent support, and tasks can opt out. Read task behavior, protect diff output, and validate on disposable targets before fleet rollout.

### 078. Do cloud budget alerts cap spending?

Not inherently. They usually provide notification unless an explicit enforcement action is configured. Understand delay, covered charges, and whether automated restrictions could harm critical workloads.

### 079. What is a useful cost metric?

Cost per meaningful business unit, with a documented allocation boundary and denominator. Pair it with reliability and quality so cheaper failures are not mistaken for efficiency.

### 080. How do you assess multi-region readiness?

Test data authority, failover/failback, remaining capacity, keys, identity, quotas, external dependencies, and user routing. Multiple deployed copies alone do not prove recoverability.

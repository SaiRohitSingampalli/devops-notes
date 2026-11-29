# Kubernetes production operations

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Kubernetes fundamentals; IAM and storage basics.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Production is an operating model

A cluster becomes production-ready when someone can safely change it, detect user impact, recover data, and explain its access paths. Multiple replicas alone do not provide that operating model. Maintain an inventory of clusters, owners, versions, add-ons, identities, quotas, and recovery dependencies.

## Reliability controls

Spread replicas across meaningful failure domains using topology constraints compatible with storage. Reserve capacity for upgrades and one-domain failures. A PodDisruptionBudget constrains supported voluntary evictions; it does not stop hardware failure or every controller-driven deletion, and it can block maintenance if configured without enough capacity.

Horizontal Pod Autoscaling changes replica count using configured metrics. Node autoscaling adds capacity under provider and scheduling constraints. Neither is instantaneous. Test startup time, metrics availability, pending-Pod behavior, quota exhaustion, and scale-down disruption. A CPU-based utilization target depends on requests; bad requests produce bad scaling decisions.

For stateful systems, decide whether a managed service or a specialist operator provides a better ownership model. StatefulSet identity does not replace database replication, leader election, fencing, or backups.

## Security boundaries

Use scoped RBAC and separate human, deployment, and workload identities. Disable unnecessary service-account token mounting. Apply Pod Security Admission appropriate to the namespace. Use network policy with a CNI that enforces it; creating a NetworkPolicy object alone is not proof of enforcement.

Protect secrets at rest and in transit, audit sensitive API activity, and monitor privileged workloads. CRDs and admission webhooks extend the control plane's trusted surface. A failed webhook can block changes during an incident, so define timeouts, availability, and failure behavior explicitly.

## Upgrade procedure

1. Inventory API deprecations and the supported versions of every add-on.
2. Back up cluster state where you operate it, application data, and recovery credentials.
3. Rehearse in a representative environment, including restore and workload disruption.
4. Upgrade in the order supported by the distribution and version-skew policy.
5. Rotate nodes gradually while observing disruption budgets, storage attachment, and capacity.
6. Verify application SLOs, admission, DNS, network policy, and telemetry after each stage.

An in-place downgrade is not a universal recovery strategy. Predefine whether recovery means restoring a backup, rebuilding a cluster, or moving traffic to another environment.

## Operational checks

| Area | Evidence |
|---|---|
| Control plane | API latency/errors, etcd health if self-managed, webhook latency |
| Nodes | Pressure, allocatable capacity, runtime health, certificate validity |
| Workloads | Pending Pods, restarts, readiness, deployment progress |
| Network | DNS latency/errors, dropped flows, endpoint health |
| Storage | Attach failures, capacity, latency, recovery tests |
| Cost | Requested vs used resources, idle nodes, egress, logging volume |

Avoid giving routine workloads cluster-admin to make an operator install succeed. Inspect the permissions and support scope of the component instead.

## Practice and interview

Drain a node in a disposable multi-node cluster after predicting the outcome. Record which Pods can move, which cannot, and why. Introduce a quota limit, observe pending workloads, and restore the original configuration.

**Interview:** “A cluster upgrade is stuck draining a node.” Check disruption budgets, unhealthy replicas, replacement capacity, local storage, long termination, and eviction errors. Bypassing a budget is a risk decision, not the first command to try.

## Official references and further study

- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [Network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Kubernetes version skew](https://kubernetes.io/releases/version-skew-policy/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

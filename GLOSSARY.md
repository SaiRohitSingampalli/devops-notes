# Glossary

[Home](README.md)

| Term | Meaning |
|---|---|
| ADR | Architecture Decision Record: context, options, choice, consequences, and revisit conditions. |
| API | Application Programming Interface: a contract for interacting with software. |
| Artifact | A versioned output such as a package, image, model, or configuration bundle. |
| Attestation | A statement about an artifact or process, whose producer and subject must be verified. |
| Availability | Whether a service can provide the required operation when needed; define how it is measured. |
| Backpressure | A mechanism that limits incoming work when downstream processing cannot keep up. |
| Blast radius | The set of users, data, or systems a failure or change can affect. |
| Blue/green | Two distinct deployment environments with a controlled traffic transition. |
| Burn rate | Observed bad-event fraction divided by the SLO-allowed bad fraction. |
| Canary | Limited release exposure used to evaluate behavior before broader rollout. |
| CDC | Change Data Capture: a mechanism for observing changes to source data. |
| CDN | Content Delivery Network: distributed delivery/caching infrastructure near clients. |
| Cgroup | Linux mechanism for resource accounting and control of process groups. |
| CI | Continuous Integration: frequent integration with automated feedback on a shared codebase. |
| CNI | Container Network Interface: a specification and plugin ecosystem for container networking. |
| Control plane | Components that manage desired state and configuration; distinguish from serving data/work. |
| CRD | CustomResourceDefinition: Kubernetes API extension defining a custom resource type. |
| CSI | Container Storage Interface: an interface for storage integrations with orchestrators. |
| Data plane | Components that handle application traffic or work under control-plane configuration. |
| Deadline | The latest useful completion time for an operation, often propagated across calls. |
| Declarative | Describing intended state rather than only an ordered sequence of actions. |
| Digest | A content-derived identifier; it identifies bytes but does not by itself establish trust. |
| DORA | Research program associated with software delivery capabilities and performance measures. |
| Drift | A difference between intended/recorded state and observed state. |
| Dry run | A preview or simulation with tool-specific limits; not universal proof that no side effect occurs. |
| eBPF | Linux technology for running verified programs at supported hooks, including observability uses. |
| Error budget | The amount of bad service allowed by the SLO over its defined window. |
| Eventual consistency | A consistency approach where replicas may differ temporarily; precise guarantees depend on the system. |
| Federation | Trusting an external identity source under explicit claims and authorization rules. |
| Fencing | Preventing a stale or former owner from continuing writes or privileged actions. |
| FinOps | Collaborative management of technology spending and its business value. |
| GitOps | Declarative versioned desired state managed through automated reconciliation. |
| HPA | Horizontal Pod Autoscaler: a Kubernetes controller adjusting workload replica count. |
| IaC | Infrastructure as Code: versioned infrastructure intent and lifecycle automation. |
| IAM | Identity and Access Management: principals, authentication, authorization, and access lifecycle. |
| Idempotency | A property that makes repeated execution preserve the intended result or recognize an existing result. |
| Immutable artifact | An artifact identity that is not overwritten with different content. |
| Ingress | Incoming traffic; in Kubernetes also the name of a specific routing API resource. |
| IOPS | Input/output operations per second; interpret with size, latency, and access pattern. |
| KV cache | Stored attention keys/values used during some language-model inference; a memory/capacity concern. |
| Latency | Time to complete an operation, measured at a specified boundary and percentile/aggregate. |
| Lease | Time-bounded ownership or permission; expiry alone may require fencing for safe writes. |
| mTLS | Mutual TLS: both endpoints authenticate certificates, with authorization still separately required. |
| Namespace | A scoped grouping or isolated view; its meaning differs between Linux and Kubernetes. |
| NAT | Network Address Translation: mapping addresses and often ports across network boundaries. |
| OCI | Open Container Initiative specifications for container images, runtimes, and distribution. |
| OIDC | OpenID Connect: an identity layer using signed claims and issuer/audience validation. |
| OOM | Out of Memory: memory exhaustion handling at a host or constrained group boundary. |
| OTel | OpenTelemetry: instrumentation and telemetry transport/processing ecosystem. |
| PDB | PodDisruptionBudget: Kubernetes policy constraining supported voluntary evictions. |
| PITR | Point-in-Time Recovery: restoring to a selected data point using a suitable backup/log chain. |
| Provenance | Evidence describing how an artifact was produced and from which inputs. |
| PVC | PersistentVolumeClaim: a Kubernetes request for persistent storage. |
| Quorum | A required subset of participants for a distributed decision under a specific protocol. |
| RBAC | Role-Based Access Control: permissions associated with roles assigned to principals. |
| Reconciliation | Repeated comparison and adjustment of observed state toward intended state. |
| RPO | Recovery Point Objective: target maximum data-loss interval. |
| RTO | Recovery Time Objective: target time to restore the required service level. |
| SBOM | Software Bill of Materials: an inventory of software components. |
| SLI | Service Level Indicator: a specified measurement of service behavior. |
| SLO | Service Level Objective: a target for an SLI over a defined window. |
| SLA | Service Level Agreement: an agreement with defined service commitments and consequences. |
| SLSA | Supply-chain security framework with versioned requirements and named tracks/levels. |
| SRE | Site Reliability Engineering: software-engineering approaches to dependable service operation. |
| Stateful | Behavior depends on persistent or retained state across operations. |
| Tail latency | The slower portion of the latency distribution, such as p95 or p99. |
| Toil | Repetitive operational work that scales with service growth and yields little lasting improvement. |
| TTL | Time to Live: a lifetime/cache validity parameter with system-specific semantics. |
| WAL | Write-Ahead Log: a durability/recovery mechanism recording changes before relevant data updates. |
| Workload identity | An identity representing software execution rather than a human operator. |
| Zero trust | An approach requiring explicit verification and scoped access rather than implicit network-location trust. |

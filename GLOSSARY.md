# Glossary

[Home](README.md) · [Cheat sheets](cheatsheets/README.md)

194 terms used in this guide, in plain language. The **Chapter** column links to where each term is taught.

[0–9](#09) · [A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [G](#g) · [H](#h) · [I](#i) · [J](#j) · [K](#k) · [L](#l) · [M](#m) · [N](#n) · [O](#o) · [P](#p) · [Q](#q) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [V](#v) · [W](#w) · [Z](#z)

## 0–9

| Term | Meaning | Chapter |
|---|---|---|
| **3-2-1 backup rule** | Keep at least three copies of data, on two different kinds of storage, with one copy off-site. | [47](topics/47-storage-backup/README.md) |

## A

| Term | Meaning | Chapter |
|---|---|---|
| **ACME** | Automatic Certificate Management Environment: the protocol tools such as cert-manager use to get and renew certificates automatically, for example from Let's Encrypt. | [60](topics/60-pki-certificates-secrets-platforms/README.md) |
| **Active Directory** | Microsoft's directory service for users, computers, groups, and policies in Windows environments. | [50](topics/50-onprem-virtualization-windows/README.md) |
| **Admission controller** | Kubernetes code that checks, and can change, objects before they are stored. Used to enforce policies such as "images must come from our registry". | [52](topics/52-kubernetes-security-multitenancy/README.md), [54](topics/54-kubernetes-operators-crds/README.md) |
| **ADR** | Architecture decision record: a short document recording a decision, its context, the options considered, and the consequences. | [35](topics/35-system-design-architecture/README.md) |
| **AIOps** | Using machine learning and AI in operations: anomaly detection, alert correlation, summaries, and suggested fixes. | [41](topics/41-ai-assisted-operations/README.md) |
| **Anomaly detection** | Finding data points that differ from the normal pattern, such as an unusual spike in errors. | [41](topics/41-ai-assisted-operations/README.md) |
| **Anycast** | One IP address announced from many locations, so the internet's routing sends each user to the nearest one. Used by CDNs and DNS providers. | [46](topics/46-multiregion-edge/README.md) |
| **API** | Application programming interface: a defined way for programs to talk to each other. | [48](topics/48-http-api-reliability/README.md) |
| **Artifact** | A versioned build output, such as a package, container image, or model file. | [06](topics/06-builds-artifacts-dependencies/README.md) |
| **Artifact registry** | A service that stores and serves build artifacts such as container images and packages. | [06](topics/06-builds-artifacts-dependencies/README.md) |
| **Attestation** | A signed statement about an artifact, such as how it was built or what it contains. | [23](topics/23-devsecops-supply-chain/README.md) |
| **Audit evidence** | Records that prove a control actually worked, such as approval records, logs, and configuration snapshots. | [58](topics/58-compliance-audit-evidence/README.md) |
| **Availability** | The share of time or requests in which a service works as required. Always say how it is measured. | [28](topics/28-sre-slos-error-budgets/README.md), [18](topics/18-cloud-architecture/README.md) |

## B

| Term | Meaning | Chapter |
|---|---|---|
| **Backpressure** | A way for a busy component to slow down the work sent to it instead of being overwhelmed. | [33](topics/33-distributed-systems-messaging/README.md) |
| **BGP** | Border Gateway Protocol: how networks announce to each other which IP addresses they can reach. It is how traffic finds its way across the internet. | [03](topics/03-networking-dns-tls/README.md) |
| **Bin packing** | Placing workloads onto as few nodes as possible to use capacity efficiently. | [53](topics/53-autoscaling/README.md) |
| **Blast radius** | Everything a failure or change can affect: users, data, or systems. | [18](topics/18-cloud-architecture/README.md), [30](topics/30-resilience-disaster-recovery/README.md) |
| **Blue/green deployment** | A release method with two environments: traffic switches from the old one (blue) to the new one (green) all at once, and can switch back. | [14](topics/14-release-engineering/README.md) |
| **Burn rate** | How fast the error budget is being spent. A burn rate of 1 uses exactly the whole budget over the SLO window. | [28](topics/28-sre-slos-error-budgets/README.md) |

## C

| Term | Meaning | Chapter |
|---|---|---|
| **CA (certificate authority)** | An organization or system that issues certificates and vouches for the identities in them. | [60](topics/60-pki-certificates-secrets-platforms/README.md), [03](topics/03-networking-dns-tls/README.md) |
| **Canary release** | A release sent first to a small share of traffic, so problems appear before everyone is affected. | [14](topics/14-release-engineering/README.md) |
| **CAP theorem** | During a network partition, a distributed system must choose between staying consistent and staying available. | [33](topics/33-distributed-systems-messaging/README.md) |
| **CDC** | Change data capture: streaming every change made in a database to other systems. | [49](topics/49-dataops-pipelines/README.md), [33](topics/33-distributed-systems-messaging/README.md) |
| **CDN** | Content delivery network: servers around the world that cache content close to users. | [46](topics/46-multiregion-edge/README.md) |
| **CEL** | Common Expression Language: a small expression language used in Kubernetes validation rules and admission policies. | [52](topics/52-kubernetes-security-multitenancy/README.md), [54](topics/54-kubernetes-operators-crds/README.md) |
| **Cgroup** | A Linux kernel feature that limits and measures the CPU, memory, and I/O used by a group of processes. Containers rely on it. | [02](topics/02-linux-operating-systems/README.md), [07](topics/07-containers-docker/README.md) |
| **Chaos engineering** | Running controlled experiments that inject failures, to find weaknesses before they cause real incidents. | [30](topics/30-resilience-disaster-recovery/README.md) |
| **CI** | Continuous integration: merging small changes into the main branch often, with automatic builds and tests. | [11](topics/11-ci-cd-design/README.md) |
| **Circuit breaker** | A pattern that stops calling a failing dependency for a while, so callers fail fast and the dependency can recover. | [30](topics/30-resilience-disaster-recovery/README.md) |
| **CNI** | Container Network Interface: the plugin standard that gives Kubernetes pods their network connectivity. | [51](topics/51-kubernetes-networking/README.md) |
| **Cognitive load** | The mental effort a team needs to do its work. Platforms aim to reduce it so teams can focus on their product. | [34](topics/34-platform-engineering/README.md) |
| **Cold start** | Extra latency when a serverless function or new instance starts from nothing. | [37](topics/37-serverless-event-driven/README.md) |
| **Connection draining** | Letting in-flight requests finish before removing a server from a load balancer. | [55](topics/55-load-balancers-proxies/README.md) |
| **Conntrack** | The Linux kernel's connection-tracking table, used by NAT and firewalls. When it fills up, new connections are dropped. | [51](topics/51-kubernetes-networking/README.md), [59](topics/59-linux-performance-tuning/README.md) |
| **Consistent hashing** | A way of mapping keys to servers so that only a small share of keys moves when servers are added or removed. | [55](topics/55-load-balancers-proxies/README.md), [33](topics/33-distributed-systems-messaging/README.md) |
| **Control (compliance)** | A safeguard required by a policy or framework, such as "every production change is reviewed". | [58](topics/58-compliance-audit-evidence/README.md) |
| **Control plane** | The part of a system that makes decisions and stores the desired state, such as the Kubernetes API server and controllers. | [08](topics/08-kubernetes-fundamentals/README.md) |
| **CoreDNS** | The DNS server that runs inside most Kubernetes clusters and resolves Service names. | [51](topics/51-kubernetes-networking/README.md) |
| **CPU throttling** | A container being paused because it used up its CPU quota for the current period. It causes latency even when average CPU looks low. | [59](topics/59-linux-performance-tuning/README.md), [09](topics/09-kubernetes-production/README.md) |
| **CRD** | Custom resource definition: a way to add new object types to the Kubernetes API. | [54](topics/54-kubernetes-operators-crds/README.md) |
| **CSI** | Container Storage Interface: the plugin standard that connects storage systems to Kubernetes. | [47](topics/47-storage-backup/README.md) |
| **Cutover** | The moment traffic or data moves from an old system to a new one. | [42](topics/42-migration-modernization/README.md) |
| **CVSS and EPSS** | CVSS scores how severe a vulnerability is; EPSS estimates how likely it is to be exploited soon. Use both, plus known exploitation, to prioritize. | [57](topics/57-security-operations-incident-response/README.md) |

## D

| Term | Meaning | Chapter |
|---|---|---|
| **DAG** | Directed acyclic graph: a set of tasks with dependencies and no loops. Pipeline orchestrators such as Airflow run DAGs. | [49](topics/49-dataops-pipelines/README.md) |
| **Data contract** | An agreement between the producers and consumers of data about its schema, meaning, freshness, and quality. | [49](topics/49-dataops-pipelines/README.md) |
| **Data lineage** | A record of where data came from and how it was transformed, used to trace problems and their impact. | [49](topics/49-dataops-pipelines/README.md) |
| **Data plane** | The part of a system that handles the actual traffic or data, such as proxies forwarding requests. | [38](topics/38-gateway-service-mesh/README.md) |
| **Dead-letter queue** | A queue where messages that keep failing are moved, so they stop blocking others and can be inspected. | [33](topics/33-distributed-systems-messaging/README.md), [37](topics/37-serverless-event-driven/README.md) |
| **Deadline** | The latest time a result is still useful. Passing it along with each call lets downstream work stop in time. | [48](topics/48-http-api-reliability/README.md) |
| **Declarative** | Describing the desired end state and letting a tool work out the steps, as Kubernetes manifests and Terraform do. | [16](topics/16-terraform-opentofu-iac/README.md) |
| **Detection engineering** | Writing, testing, and maintaining the rules that find attacks in logs and other telemetry. | [57](topics/57-security-operations-incident-response/README.md) |
| **Dev container** | A development environment defined as a container in the repository, so everyone gets the same tools. | [45](topics/45-developer-experience/README.md) |
| **Digest** | A hash of content (for example, `sha256:...`) that identifies an image or file exactly. Unlike a tag, it cannot be moved. | [07](topics/07-containers-docker/README.md), [06](topics/06-builds-artifacts-dependencies/README.md) |
| **DORA metrics** | Five software delivery metrics from the DevOps Research and Assessment program: change lead time, deployment frequency, failed deployment recovery time, change fail rate, and deployment rework rate. | [01](topics/01-devops-culture/README.md) |
| **DRA** | Dynamic Resource Allocation: the Kubernetes API for requesting devices such as GPUs in a flexible way. | [40](topics/40-mlops-llmops-gpu/README.md) |
| **Drift** | A difference between the desired configuration in code and what is actually running. | [16](topics/16-terraform-opentofu-iac/README.md), [15](topics/15-gitops/README.md) |
| **Dry run** | Running a command in a mode that shows what it would do without changing anything. | [05](topics/05-scripting-automation/README.md) |
| **Dynamic secrets** | Credentials created on demand with a short lifetime, such as database passwords issued by Vault for one application. | [60](topics/60-pki-certificates-secrets-platforms/README.md) |

## E

| Term | Meaning | Chapter |
|---|---|---|
| **eBPF** | A Linux technology for running small, safe programs inside the kernel, used for networking, tracing, and security tools. | [27](topics/27-logging-tracing-profiling/README.md), [59](topics/59-linux-performance-tuning/README.md) |
| **Egress** | Traffic leaving a network or cluster. It is often restricted for security and charged for by cloud providers. | [56](topics/56-network-security-zero-trust/README.md) |
| **EndpointSlice** | A Kubernetes object that lists the pod addresses behind a Service. | [51](topics/51-kubernetes-networking/README.md) |
| **Envelope encryption** | Encrypting data with a data key, then encrypting that data key with a master key kept in a KMS. | [22](topics/22-iam-secrets/README.md) |
| **Error budget** | The amount of failure an SLO allows (1 − SLO), used to balance release speed against reliability. | [28](topics/28-sre-slos-error-budgets/README.md) |
| **Error budget policy** | An agreement, made in advance, on what happens when the error budget runs out, such as pausing risky releases. | [28](topics/28-sre-slos-error-budgets/README.md) |
| **Eventual consistency** | Replicas may disagree for a while, but they converge once new writes stop. | [33](topics/33-distributed-systems-messaging/README.md) |
| **Expand and contract** | A safe way to change a schema or API: add the new form, migrate users and data, then remove the old form. | [14](topics/14-release-engineering/README.md) |

## F

| Term | Meaning | Chapter |
|---|---|---|
| **Feature flag** | A switch that turns functionality on or off without deploying new code. | [14](topics/14-release-engineering/README.md) |
| **Federation (identity)** | Trusting identities issued by another system, for example letting cloud IAM accept a CI provider's OIDC tokens. | [22](topics/22-iam-secrets/README.md) |
| **Fencing** | Stopping an old leader or primary from acting after a new one has taken over, so two writers cannot conflict. | [33](topics/33-distributed-systems-messaging/README.md), [30](topics/30-resilience-disaster-recovery/README.md) |
| **FinOps** | Managing cloud cost as a shared responsibility of engineering, finance, and the business. | [36](topics/36-finops-sustainability/README.md) |
| **Flame graph** | A picture of profiling data that shows which code paths use the most CPU time. | [59](topics/59-linux-performance-tuning/README.md), [27](topics/27-logging-tracing-profiling/README.md) |
| **FOCUS** | FinOps Open Cost and Usage Specification: a common format for billing data from different cloud providers. | [36](topics/36-finops-sustainability/README.md) |

## G

| Term | Meaning | Chapter |
|---|---|---|
| **Gateway API** | The newer Kubernetes API for routing traffic, with separate objects for infrastructure owners and application teams. | [38](topics/38-gateway-service-mesh/README.md) |
| **GitOps** | Keeping the desired state in Git and having an agent continuously apply it to the running system. | [15](topics/15-gitops/README.md) |
| **Golden path** | The supported, documented, and easiest way to build and run a common kind of service. Also called a paved road. | [34](topics/34-platform-engineering/README.md) |
| **gRPC** | A remote procedure call framework that uses HTTP/2 and Protocol Buffers. | [48](topics/48-http-api-reliability/README.md) |

## H

| Term | Meaning | Chapter |
|---|---|---|
| **Helm chart** | A package of templated Kubernetes manifests that Helm can install, upgrade, and roll back. | [10](topics/10-helm-kustomize/README.md) |
| **HPA** | HorizontalPodAutoscaler: the Kubernetes feature that changes the number of pods based on metrics. | [53](topics/53-autoscaling/README.md) |
| **HSM** | Hardware security module: a tamper-resistant device that stores keys and performs cryptographic operations without exposing the keys. | [60](topics/60-pki-certificates-secrets-platforms/README.md) |
| **Hypervisor** | Software that runs virtual machines on physical hardware. | [50](topics/50-onprem-virtualization-windows/README.md) |

## I

| Term | Meaning | Chapter |
|---|---|---|
| **IaC** | Infrastructure as code: defining infrastructure in version-controlled files that tools apply. | [16](topics/16-terraform-opentofu-iac/README.md) |
| **IAM** | Identity and access management: who or what can perform which actions on which resources. | [22](topics/22-iam-secrets/README.md) |
| **Idempotency** | An operation is idempotent if doing it twice has the same effect as doing it once. Essential for safe retries. | [05](topics/05-scripting-automation/README.md), [33](topics/33-distributed-systems-messaging/README.md) |
| **Idempotency key** | A unique value a client sends with a request so the server can recognize and ignore duplicates. | [48](topics/48-http-api-reliability/README.md) |
| **Immutable artifact** | An artifact that never changes after it is built. Any change produces a new artifact with a new version or digest. | [06](topics/06-builds-artifacts-dependencies/README.md) |
| **Immutable backup** | A backup that cannot be changed or deleted for a set period, which protects it from ransomware and mistakes. | [47](topics/47-storage-backup/README.md) |
| **Incident commander** | The person who coordinates an incident response: roles, priorities, decisions, and communication. | [29](topics/29-incidents-oncall/README.md) |
| **Ingress** | The older Kubernetes API for routing external HTTP traffic to Services. Gateway API is its successor. | [51](topics/51-kubernetes-networking/README.md), [38](topics/38-gateway-service-mesh/README.md) |
| **Inner loop** | The edit, build, and test cycle a developer repeats many times an hour on their own machine. | [45](topics/45-developer-experience/README.md) |
| **Inode** | The filesystem record that stores a file's metadata. Running out of inodes prevents new files even when space is free. | [02](topics/02-linux-operating-systems/README.md) |
| **Internal developer platform** | The self-service tools, golden paths, and managed services a platform team provides to developers. | [34](topics/34-platform-engineering/README.md) |
| **IOPS** | Input/output operations per second: how many reads and writes a disk can perform. | [47](topics/47-storage-backup/README.md) |

## J

| Term | Meaning | Chapter |
|---|---|---|
| **Jitter** | Random variation added to retry delays or schedules, so many clients do not act at exactly the same moment. | [30](topics/30-resilience-disaster-recovery/README.md), [05](topics/05-scripting-automation/README.md) |

## K

| Term | Meaning | Chapter |
|---|---|---|
| **Karpenter** | An open-source node autoscaler that chooses instance types for waiting pods and removes underused nodes. | [53](topics/53-autoscaling/README.md) |
| **KEDA** | Kubernetes Event-Driven Autoscaling: scales workloads on event sources such as queue length, including down to zero. | [53](topics/53-autoscaling/README.md) |
| **KEV** | Known Exploited Vulnerabilities: CISA's list of vulnerabilities attackers are known to be using. Fix these first. | [57](topics/57-security-operations-incident-response/README.md) |
| **KMS** | Key management service: a managed service that stores encryption keys and uses them without exposing them. | [22](topics/22-iam-secrets/README.md) |
| **Kustomize overlay** | A set of patches applied on top of base Kubernetes manifests to produce one environment's configuration. | [10](topics/10-helm-kustomize/README.md) |
| **KV cache** | Memory an LLM server uses to store attention data for tokens it has already processed. It often limits how many requests fit on a GPU. | [40](topics/40-mlops-llmops-gpu/README.md) |

## L

| Term | Meaning | Chapter |
|---|---|---|
| **L4 and L7 load balancing** | Layer 4 balancing forwards TCP or UDP connections; layer 7 understands HTTP and can route by host, path, or header. | [55](topics/55-load-balancers-proxies/README.md) |
| **Landing zone** | A prepared, governed cloud environment (accounts, networks, identity, guardrails) ready for teams to use. | [18](topics/18-cloud-architecture/README.md) |
| **Latency** | How long an operation takes. Look at percentiles such as p50 and p99, not only the average. | [31](topics/31-performance-capacity/README.md) |
| **Lease** | A lock or role that expires unless it is renewed, used for leader election. | [33](topics/33-distributed-systems-messaging/README.md) |
| **Little's law** | The average number of items in a system equals the arrival rate multiplied by the average time each item spends there. | [31](topics/31-performance-capacity/README.md) |
| **Load shedding** | Deliberately rejecting some requests when overloaded, so the remaining requests still succeed. | [30](topics/30-resilience-disaster-recovery/README.md), [48](topics/48-http-api-reliability/README.md) |
| **Lockfile** | A file recording the exact versions of all dependencies, so builds are repeatable. | [06](topics/06-builds-artifacts-dependencies/README.md) |

## M

| Term | Meaning | Chapter |
|---|---|---|
| **MITRE ATT&CK** | A public catalog of attacker techniques, used to plan and measure detection coverage. | [57](topics/57-security-operations-incident-response/README.md) |
| **Module (IaC)** | A reusable, versioned package of infrastructure code with inputs and outputs. | [16](topics/16-terraform-opentofu-iac/README.md) |
| **mTLS** | Mutual TLS: both client and server prove their identity with certificates. | [38](topics/38-gateway-service-mesh/README.md), [56](topics/56-network-security-zero-trust/README.md) |
| **MTTR** | Mean time to recovery: the average time from a failure to recovery. Useful for trends, but a few long incidents distort it. | [29](topics/29-incidents-oncall/README.md) |
| **Multi-tenancy** | Several teams or customers sharing one system, with isolation between them. | [52](topics/52-kubernetes-security-multitenancy/README.md) |

## N

| Term | Meaning | Chapter |
|---|---|---|
| **Namespace (Kubernetes)** | A named group of Kubernetes objects, used for organization, access control, and quotas. On its own it is not a strong security boundary. | [08](topics/08-kubernetes-fundamentals/README.md), [52](topics/52-kubernetes-security-multitenancy/README.md) |
| **Namespace (Linux)** | A kernel feature that gives processes their own isolated view of a resource, such as process IDs, network, or mounts. | [02](topics/02-linux-operating-systems/README.md), [07](topics/07-containers-docker/README.md) |
| **NAT** | Network address translation: rewriting IP addresses, for example so machines with private addresses can reach the internet. | [03](topics/03-networking-dns-tls/README.md) |
| **NetworkPolicy** | A Kubernetes object that controls which pods may talk to which, enforced by the network plugin. | [51](topics/51-kubernetes-networking/README.md) |

## O

| Term | Meaning | Chapter |
|---|---|---|
| **Object storage** | Storage of whole objects (data plus metadata) by key over HTTP, such as Amazon S3, Azure Blob Storage, or Google Cloud Storage. | [47](topics/47-storage-backup/README.md) |
| **Observability** | The ability to understand what a system is doing from its outputs: metrics, logs, traces, and profiles. | [25](topics/25-observability-opentelemetry/README.md) |
| **OCI** | Open Container Initiative: the standards for container images, registries, and runtimes. | [07](topics/07-containers-docker/README.md) |
| **OIDC** | OpenID Connect: a standard for signed identity tokens, used for single sign-on and for workload and CI federation. | [22](topics/22-iam-secrets/README.md), [12](topics/12-github-actions/README.md) |
| **OOM** | Out of memory. The kernel's OOM killer ends a process when memory runs out or a container exceeds its memory limit. | [59](topics/59-linux-performance-tuning/README.md), [07](topics/07-containers-docker/README.md) |
| **OPA and Rego** | Open Policy Agent, a general policy engine, and Rego, its policy language. | [24](topics/24-policy-security-governance/README.md) |
| **Operator** | A Kubernetes controller that encodes the knowledge needed to run an application, such as backups, upgrades, and failover for a database. | [54](topics/54-kubernetes-operators-crds/README.md) |
| **OTel** | OpenTelemetry: the open standard and tools for producing and collecting traces, metrics, and logs. | [25](topics/25-observability-opentelemetry/README.md) |
| **Outbox (transactional outbox)** | Saving outgoing events in the same database transaction as the data change, then publishing them separately, so neither is lost. | [33](topics/33-distributed-systems-messaging/README.md) |

## P

| Term | Meaning | Chapter |
|---|---|---|
| **PDB** | PodDisruptionBudget: limits how many pods of an application can be voluntarily evicted at the same time. | [09](topics/09-kubernetes-production/README.md) |
| **PITR** | Point-in-time recovery: restoring a database to any moment within a retention window. | [32](topics/32-databases-data-reliability/README.md), [47](topics/47-storage-backup/README.md) |
| **PKI** | Public key infrastructure: the certificate authorities, certificates, and processes that link keys to identities. | [60](topics/60-pki-certificates-secrets-platforms/README.md) |
| **Platform as a product** | Running an internal platform like a product: users, research, a roadmap, support, and measured adoption. | [34](topics/34-platform-engineering/README.md) |
| **Pod Security Admission** | Built-in Kubernetes admission control that enforces the Pod Security Standards: privileged, baseline, or restricted. | [52](topics/52-kubernetes-security-multitenancy/README.md) |
| **Policy as code** | Rules written as code and checked automatically, for example with OPA, Kyverno, or ValidatingAdmissionPolicy. | [24](topics/24-policy-security-governance/README.md) |
| **Postmortem** | A written, blameless review of an incident: what happened, why, and what will change. | [29](topics/29-incidents-oncall/README.md) |
| **Private endpoint** | A private IP address in your own network for reaching a cloud service without going over the internet. | [18](topics/18-cloud-architecture/README.md) |
| **Problem Details** | A standard JSON format for HTTP API errors, defined in RFC 9457. | [48](topics/48-http-api-reliability/README.md) |
| **Progressive delivery** | Releasing a change to growing groups of users, with automated checks deciding whether to continue. | [14](topics/14-release-engineering/README.md) |
| **Prompt injection** | Text that tries to make an AI system follow an attacker's instructions instead of its own. | [41](topics/41-ai-assisted-operations/README.md) |
| **Provenance** | Verifiable information about how, where, and from which source an artifact was built. | [23](topics/23-devsecops-supply-chain/README.md) |
| **PSI** | Pressure stall information: Linux metrics showing how much time tasks spend waiting for CPU, memory, or I/O. | [59](topics/59-linux-performance-tuning/README.md) |
| **PVC** | PersistentVolumeClaim: a pod's request for storage in Kubernetes. | [47](topics/47-storage-backup/README.md) |

## Q

| Term | Meaning | Chapter |
|---|---|---|
| **QoS class** | The Kubernetes classification of a pod (Guaranteed, Burstable, or BestEffort), set by its requests and limits; it affects eviction order. | [09](topics/09-kubernetes-production/README.md) |
| **Quorum** | The minimum number of members, usually a majority, that must agree for a decision to count. | [33](topics/33-distributed-systems-messaging/README.md) |

## R

| Term | Meaning | Chapter |
|---|---|---|
| **RAG** | Retrieval-augmented generation: an LLM answers using documents retrieved for each request. | [40](topics/40-mlops-llmops-gpu/README.md) |
| **Rate limiting** | Restricting how many requests a client may make in a time period. | [48](topics/48-http-api-reliability/README.md) |
| **RBAC** | Role-based access control: permissions are granted to roles, and roles are assigned to users or service accounts. | [52](topics/52-kubernetes-security-multitenancy/README.md) |
| **Reconciliation** | Repeatedly comparing desired and actual state and acting to remove the difference. The core of controllers and GitOps. | [54](topics/54-kubernetes-operators-crds/README.md), [15](topics/15-gitops/README.md) |
| **RED method** | Rate, errors, and duration: the three key metrics to collect for every service. | [26](topics/26-prometheus-grafana/README.md), [25](topics/25-observability-opentelemetry/README.md) |
| **Retry budget** | A cap on retries as a share of normal traffic, to stop retry storms from overloading a struggling service. | [38](topics/38-gateway-service-mesh/README.md), [30](topics/30-resilience-disaster-recovery/README.md) |
| **Reverse proxy** | A server that receives client requests and forwards them to backend servers, often adding TLS, caching, or routing. | [55](topics/55-load-balancers-proxies/README.md) |
| **RPO** | Recovery point objective: how much data, measured in time, you can afford to lose. | [30](topics/30-resilience-disaster-recovery/README.md) |
| **RTO** | Recovery time objective: how long recovery may take. | [30](topics/30-resilience-disaster-recovery/README.md) |
| **Runbook** | Step-by-step instructions for a known operational task or alert. | [29](topics/29-incidents-oncall/README.md) |
| **Runner** | A machine or container that executes CI/CD jobs. | [12](topics/12-github-actions/README.md), [11](topics/11-ci-cd-design/README.md) |

## S

| Term | Meaning | Chapter |
|---|---|---|
| **Saga** | A sequence of local transactions, each with a compensating step to undo it, used instead of one distributed transaction. | [33](topics/33-distributed-systems-messaging/README.md) |
| **SBOM** | Software bill of materials: the list of components inside an artifact. | [23](topics/23-devsecops-supply-chain/README.md) |
| **Secrets manager** | A service that stores secrets, controls access to them, and can rotate them, such as Vault or a cloud secret manager. | [22](topics/22-iam-secrets/README.md), [60](topics/60-pki-certificates-secrets-platforms/README.md) |
| **Segregation of duties** | Splitting critical tasks so that no single person can complete them alone, for example writing and approving a production change. | [58](topics/58-compliance-audit-evidence/README.md) |
| **Semantic versioning** | MAJOR.MINOR.PATCH version numbers: a major change breaks compatibility, a minor change adds features, a patch fixes bugs. | [06](topics/06-builds-artifacts-dependencies/README.md) |
| **Serverless** | Running code without managing servers: the platform starts, scales, and bills it per use. | [37](topics/37-serverless-event-driven/README.md) |
| **Service mesh** | Infrastructure (sidecar proxies or node agents) that adds mutual TLS, traffic control, and telemetry between services. | [38](topics/38-gateway-service-mesh/README.md) |
| **Severity** | A classification of an incident's impact that decides how strong the response is. | [29](topics/29-incidents-oncall/README.md) |
| **Shared responsibility model** | How security and operations duties are divided between a cloud provider and its customer. | [18](topics/18-cloud-architecture/README.md) |
| **Showback and chargeback** | Showing teams what they spend (showback) or billing them internally for it (chargeback). | [36](topics/36-finops-sustainability/README.md) |
| **Sidecar** | A helper container that runs next to the main container in a pod, such as a proxy or log shipper. | [38](topics/38-gateway-service-mesh/README.md), [08](topics/08-kubernetes-fundamentals/README.md) |
| **SIEM** | Security information and event management: a system that collects security logs and runs detection rules on them. | [57](topics/57-security-operations-incident-response/README.md) |
| **Sigstore and cosign** | Open-source tools for signing and verifying artifacts, often without long-lived keys by using OIDC identities. | [23](topics/23-devsecops-supply-chain/README.md) |
| **SLA** | Service level agreement: a contract with customers that has consequences, such as credits, if it is missed. | [28](topics/28-sre-slos-error-budgets/README.md) |
| **SLI** | Service level indicator: a measurement of user experience, such as the share of fast, successful requests. | [28](topics/28-sre-slos-error-budgets/README.md) |
| **SLO** | Service level objective: a target for an SLI over a time window, such as 99.9% over 28 days. | [28](topics/28-sre-slos-error-budgets/README.md) |
| **SLSA** | Supply-chain Levels for Software Artifacts: a framework of build integrity requirements and provenance. | [23](topics/23-devsecops-supply-chain/README.md) |
| **SNI** | Server Name Indication: the hostname a client sends at the start of TLS so the server can choose the right certificate. | [03](topics/03-networking-dns-tls/README.md), [55](topics/55-load-balancers-proxies/README.md) |
| **SPIFFE** | A standard for giving workloads identities with short-lived certificates or tokens. SPIRE is its reference implementation. | [56](topics/56-network-security-zero-trust/README.md), [22](topics/22-iam-secrets/README.md) |
| **Split-brain** | Two parts of a system both believe they are in charge and accept conflicting writes. | [30](topics/30-resilience-disaster-recovery/README.md) |
| **Spot capacity** | Spare cloud capacity sold at a discount that the provider can take back at short notice. | [36](topics/36-finops-sustainability/README.md), [53](topics/53-autoscaling/README.md) |
| **SRE** | Site reliability engineering: applying software engineering to operations, guided by SLOs and error budgets. | [28](topics/28-sre-slos-error-budgets/README.md) |
| **Stateful** | A system that keeps data between requests, so its instances are not interchangeable. | [08](topics/08-kubernetes-fundamentals/README.md), [30](topics/30-resilience-disaster-recovery/README.md) |
| **Strangler fig pattern** | Replacing a legacy system gradually by routing one piece of functionality at a time to the new system. | [42](topics/42-migration-modernization/README.md) |
| **systemd** | The init system and service manager on most Linux distributions. | [02](topics/02-linux-operating-systems/README.md) |

## T

| Term | Meaning | Chapter |
|---|---|---|
| **Tail latency** | The slowest requests, such as p99 or p99.9. They often decide how users experience a service. | [31](topics/31-performance-capacity/README.md) |
| **Taint and toleration** | A taint keeps pods off a node unless the pods have a matching toleration. | [09](topics/09-kubernetes-production/README.md) |
| **Team Topologies** | A model of team types (stream-aligned, platform, enabling, complicated-subsystem) and how they interact. | [34](topics/34-platform-engineering/README.md), [01](topics/01-devops-culture/README.md) |
| **Thundering herd** | Many clients acting at the same moment, such as retrying together, and overwhelming a system. | [30](topics/30-resilience-disaster-recovery/README.md) |
| **Time to first token** | How long an LLM server takes to return the first piece of its answer. A key latency measure for LLM serving. | [40](topics/40-mlops-llmops-gpu/README.md) |
| **Toil** | Manual, repetitive work that grows with the service and leaves no lasting improvement. | [28](topics/28-sre-slos-error-budgets/README.md) |
| **Trunk-based development** | Everyone integrates small changes into one main branch frequently, instead of keeping long-lived branches. | [04](topics/04-git-collaboration/README.md) |
| **TTL** | Time to live: how long something, such as a DNS record or cache entry, stays valid. | [03](topics/03-networking-dns-tls/README.md) |

## U

| Term | Meaning | Chapter |
|---|---|---|
| **Unit cost** | Cost per unit of business value, such as per request, customer, or order. | [36](topics/36-finops-sustainability/README.md) |
| **USE method** | Utilization, saturation, and errors: a checklist for examining every resource. | [59](topics/59-linux-performance-tuning/README.md), [31](topics/31-performance-capacity/README.md) |

## V

| Term | Meaning | Chapter |
|---|---|---|
| **ValidatingAdmissionPolicy** | A built-in Kubernetes admission policy written in CEL, with no webhook to run. | [52](topics/52-kubernetes-security-multitenancy/README.md), [24](topics/24-policy-security-governance/README.md) |
| **VPA** | Vertical Pod Autoscaler: recommends or sets pods' CPU and memory requests. | [53](topics/53-autoscaling/README.md) |
| **VPC or VNet** | A private virtual network in a cloud: AWS and Google Cloud call it a VPC; Azure calls it a VNet. | [18](topics/18-cloud-architecture/README.md) |

## W

| Term | Meaning | Chapter |
|---|---|---|
| **WAF** | Web application firewall: filters HTTP traffic to block attacks such as SQL injection. | [56](topics/56-network-security-zero-trust/README.md) |
| **WAL** | Write-ahead log: a database records each change in a log before applying it, for durability and recovery. | [32](topics/32-databases-data-reliability/README.md) |
| **Workload identity** | An identity for software (a pod or a job) rather than a person, used to get short-lived credentials without stored keys. | [22](topics/22-iam-secrets/README.md) |

## Z

| Term | Meaning | Chapter |
|---|---|---|
| **Zero trust** | A security approach that checks every request by identity and context instead of trusting network location. | [56](topics/56-network-security-zero-trust/README.md) |

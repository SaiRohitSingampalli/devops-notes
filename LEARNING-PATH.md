# Learning paths

[Home](README.md) · [Projects](projects/README.md) · [Interview preparation](interview/README.md)

There are three paths: **DevOps engineer**, **SRE**, and **platform engineer**. Each has four phases. Phase 1 is the same for everyone. A phase lists chapters in a suggested order, the skills you should have afterwards, and the projects that prove them.

**How long does it take?** For someone with basic programming knowledge, roughly 4–8 weeks per phase at 8–10 hours a week. Senior skills come from applying these chapters in real systems over years, not from finishing a path.

Marks: **●** core for the role · **◐** core if it applies to you (choose **one** of AWS, Azure, or Google Cloud in depth) · **○** useful.

- [DevOps engineer path](#devops-engineer-path)
- [SRE path](#sre-path)
- [Platform engineer path](#platform-engineer-path)
- [How the roles overlap](#how-the-roles-overlap)
- [Your first month](#your-first-month)
- [Levels: beginner to principal](#levels-beginner-to-principal)
- [Weekly study loop](#weekly-study-loop)

## DevOps engineer path

You build and run the path from code to production: builds, pipelines, infrastructure as code, containers, Kubernetes, cloud resources, and the monitoring that tells you a release is healthy.

### Phase 1: Foundations

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [01 · DevOps, delivery systems, and engineering culture](topics/01-devops-culture/README.md) | ● | Delivery flow, DORA metrics, small batches, and team habits |
| [02 · Linux and operating-system fundamentals](topics/02-linux-operating-systems/README.md) | ● | Everyday administration: processes, services, files, packages, and logs |
| [03 · Networking, DNS, TLS, and packet paths](topics/03-networking-dns-tls/README.md) | ● | DNS, TLS, load balancers, and firewall rules for your services |
| [04 · Git, collaboration, and repository governance](topics/04-git-collaboration/README.md) | ● | Branching, reviews, and repository protection |
| [05 · Shell, Python, Go, and automation design](topics/05-scripting-automation/README.md) | ● | Automating tasks safely in Bash, Python, and Go |
| [44 · Troubleshooting methodology and diagnostic reasoning](topics/44-troubleshooting-method/README.md) | ● | A repeatable way to debug anything |

**After this phase you can:**

- [ ] Navigate Linux, read logs, and manage processes and services
- [ ] Trace a request through DNS, TCP, TLS, and HTTP
- [ ] Work with Git branches, reviews, and history safely
- [ ] Write a small, safe, tested automation script
- [ ] Diagnose a failure with hypotheses instead of guesses

**Prove it with:** Project 1: local service. See [projects](projects/README.md).

### Phase 2: Build, package, and deliver

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [06 · Build systems, dependencies, and artifact management](topics/06-builds-artifacts-dependencies/README.md) | ● | Reproducible builds, caching, and artifact repositories |
| [07 · Containers, Docker, OCI, and runtime security](topics/07-containers-docker/README.md) | ● | Building small, secure, reproducible images |
| [11 · CI/CD architecture and pipeline design](topics/11-ci-cd-design/README.md) | ● | Pipeline architecture, stages, and quality gates |
| [12 · GitHub Actions and secure workflow engineering](topics/12-github-actions/README.md) | ● | Workflows, OIDC, and secure pipelines |
| [13 · GitLab CI/CD, Jenkins, and delivery-platform choices](topics/13-gitlab-jenkins/README.md) | ◐ | Pipelines in GitLab CI and Jenkins |
| [39 · Testing strategy, contracts, and infrastructure validation](topics/39-testing-quality/README.md) | ● | Test strategy and fast feedback in pipelines |
| [14 · Release engineering, progressive delivery, and migrations](topics/14-release-engineering/README.md) | ● | Versioning, canaries, feature flags, and database migrations |

**After this phase you can:**

- [ ] Produce versioned, reproducible artifacts and container images
- [ ] Design a pipeline with fast feedback, promotion, and scoped credentials
- [ ] Choose tests for each risk, including infrastructure tests
- [ ] Release with canaries or blue/green and roll back safely

**Prove it with:** Project 1: add a container image and CI checks. See [projects](projects/README.md).

### Phase 3: Infrastructure, Kubernetes, and cloud

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [08 · Kubernetes fundamentals and workload modeling](topics/08-kubernetes-fundamentals/README.md) | ● | Deploying and configuring workloads |
| [09 · Kubernetes production operations](topics/09-kubernetes-production/README.md) | ● | Rollouts, resource settings, and upgrades |
| [10 · Helm, Kustomize, and configuration design](topics/10-helm-kustomize/README.md) | ● | Packaging and configuring applications per environment |
| [15 · GitOps, Argo CD, Flux, and reconciliation ownership](topics/15-gitops/README.md) | ● | Deploying with Argo CD or Flux |
| [16 · Infrastructure as code: Terraform, OpenTofu, and lifecycle](topics/16-terraform-opentofu-iac/README.md) | ● | Writing and running Terraform or OpenTofu safely |
| [17 · Configuration management, Ansible, Packer, and machine images](topics/17-ansible-packer/README.md) | ● | Configuring servers and building machine images |
| [18 · Cloud foundations, landing zones, and shared responsibility](topics/18-cloud-architecture/README.md) | ● | Building on the cloud with shared responsibility in mind |
| [19 · AWS operations and architecture](topics/19-aws/README.md) | ◐ | IAM, networking, compute, and data services |
| [20 · Azure operations and architecture](topics/20-azure/README.md) | ◐ | Entra ID, RBAC, networking, and compute choices |
| [21 · Google Cloud operations and architecture](topics/21-google-cloud/README.md) | ◐ | IAM, networking, Cloud Run, and GKE |
| [22 · IAM, workload identity, secrets, and key management](topics/22-iam-secrets/README.md) | ● | Keyless CI/CD and secrets in pipelines |
| [23 · DevSecOps and software supply-chain security](topics/23-devsecops-supply-chain/README.md) | ● | Scanning, SBOMs, and signing in pipelines |

**After this phase you can:**

- [ ] Deploy and debug workloads on Kubernetes
- [ ] Package configuration with Helm or Kustomize and deliver it with GitOps
- [ ] Write, review, and test Terraform or OpenTofu with remote state
- [ ] Build a landing zone design and use one cloud provider in depth
- [ ] Give pipelines and workloads short-lived, least-privilege credentials
- [ ] Scan, sign, and verify what you ship

**Prove it with:** Project 2: Kubernetes operations; Project 3: GitOps; Project 4: infrastructure as code. See [projects](projects/README.md).

### Phase 4: Operate what you ship

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [25 · Observability architecture and OpenTelemetry](topics/25-observability-opentelemetry/README.md) | ● | Instrumenting services and deployments |
| [26 · Metrics, PromQL, Prometheus, and Grafana](topics/26-prometheus-grafana/README.md) | ● | Metrics, dashboards, and alerts for your services |
| [27 · Logging, tracing, profiling, and eBPF](topics/27-logging-tracing-profiling/README.md) | ● | Structured logs and log pipelines |
| [29 · Incident response, on-call, and postmortems](topics/29-incidents-oncall/README.md) | ● | Being on call for what you build |
| [48 · HTTP, APIs, proxies, and application reliability contracts](topics/48-http-api-reliability/README.md) | ● | HTTP behavior, proxies, and timeouts |
| [55 · Load balancers, reverse proxies, and web servers](topics/55-load-balancers-proxies/README.md) | ● | Configuring load balancers and reverse proxies |
| [35 · System design, architecture decisions, and production readiness](topics/35-system-design-architecture/README.md) | ● | Designing systems that are easy to deploy and operate |
| [50 · On-premises, virtualization, Windows, and hybrid operations](topics/50-onprem-virtualization-windows/README.md) | ◐ | Virtualization, Windows, and hybrid operations |

**After this phase you can:**

- [ ] Instrument a service and build useful dashboards and alerts
- [ ] Find a failing request with logs and traces
- [ ] Take part in incidents and write a blameless postmortem
- [ ] Debug HTTP and load balancer problems (502, 503, 504, timeouts)
- [ ] Review a design for operability and production readiness

**Prove it with:** Project 5: observability; Project 6: SLO and incident drill (optional). See [projects](projects/README.md).

### Broaden your skills

Useful for this role once the phases above are solid, in any order:

- [24 · Policy as code, threat modeling, and security governance](topics/24-policy-security-governance/README.md): Policy checks in CI and on infrastructure plans
- [28 · SRE, SLIs, SLOs, and error budgets](topics/28-sre-slos-error-budgets/README.md): Shipping within an error budget
- [30 · Resilience, disaster recovery, and chaos engineering](topics/30-resilience-disaster-recovery/README.md): Backups and tested recovery plans
- [31 · Performance engineering, load testing, and capacity planning](topics/31-performance-capacity/README.md): Load tests in pipelines
- [32 · Databases, caching, and data reliability](topics/32-databases-data-reliability/README.md): Running managed databases and schema migrations
- [33 · Distributed systems, queues, streams, and consistency](topics/33-distributed-systems-messaging/README.md): Queues and events in the systems you deploy
- [34 · Platform engineering and internal developer platforms](topics/34-platform-engineering/README.md): Using and contributing to an internal platform
- [36 · FinOps, unit economics, and efficient engineering](topics/36-finops-sustainability/README.md): Cost-aware infrastructure choices
- [37 · Serverless and event-driven operations](topics/37-serverless-event-driven/README.md): Deploying and operating functions and event pipelines
- [38 · Gateway API, service mesh, and traffic policy](topics/38-gateway-service-mesh/README.md): Ingress, routing, and TLS for your services
- [41 · AI-assisted operations, AIOps, and automation boundaries](topics/41-ai-assisted-operations/README.md): Automation with AI assistants, safely
- [42 · Migration, modernization, and decommissioning](topics/42-migration-modernization/README.md): Migrating applications and infrastructure
- [43 · Principal-level leadership and technical strategy](topics/43-principal-engineering/README.md): Growing into senior and staff roles
- [45 · Developer experience and reproducible environments](topics/45-developer-experience/README.md): Reproducible local environments
- [46 · Multi-region architecture, CDNs, and edge delivery](topics/46-multiregion-edge/README.md): CDNs and multi-region deployments
- [47 · Storage systems, backup design, and data lifecycle](topics/47-storage-backup/README.md): Storage choices and backups
- [51 · Kubernetes networking, CNI, Services, DNS, and NetworkPolicy](topics/51-kubernetes-networking/README.md): Services, Ingress, and DNS inside clusters
- [52 · Kubernetes security, RBAC, and multi-tenancy](topics/52-kubernetes-security-multitenancy/README.md): Secure workloads and RBAC for your services
- [53 · Autoscaling: HPA, VPA, KEDA, Cluster Autoscaler, and Karpenter](topics/53-autoscaling/README.md): Autoscaling your workloads
- [56 · Network security, zero trust, WAF, and DDoS defense](topics/56-network-security-zero-trust/README.md): Network controls for your services
- [57 · Security operations, detection engineering, and security incident response](topics/57-security-operations-incident-response/README.md): Detection-friendly pipelines and logs
- [58 · Compliance engineering and audit evidence](topics/58-compliance-audit-evidence/README.md): Producing audit evidence from pipelines
- [59 · Linux performance analysis and kernel tuning](topics/59-linux-performance-tuning/README.md): Finding resource bottlenecks
- [60 · PKI, certificate lifecycle, and secrets platforms](topics/60-pki-certificates-secrets-platforms/README.md): Certificates and secrets for your services

Optional for this role: [40 · MLOps, LLMOps, model serving, and GPU operations](topics/40-mlops-llmops-gpu/README.md), [49 · DataOps, ETL/ELT, orchestration, and data contracts](topics/49-dataops-pipelines/README.md), [54 · Kubernetes extensibility: CRDs, controllers, operators, and webhooks](topics/54-kubernetes-operators-crds/README.md).

**Interview practice:** [DevOps engineer questions](interview/06-devops-engineer/README.md), plus the interview questions at the end of each chapter.

## SRE path

You keep services reliable: you define what reliable means with SLOs, build observability, lead incident response, plan capacity, and remove failure modes through engineering.

### Phase 1: Foundations

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [01 · DevOps, delivery systems, and engineering culture](topics/01-devops-culture/README.md) | ● | Toil, ownership, blameless culture, and balancing speed with reliability |
| [02 · Linux and operating-system fundamentals](topics/02-linux-operating-systems/README.md) | ● | Debugging hosts under pressure: resources, signals, systemd, and the kernel |
| [03 · Networking, DNS, TLS, and packet paths](topics/03-networking-dns-tls/README.md) | ● | Packet-level troubleshooting, latency, and TLS failures |
| [05 · Shell, Python, Go, and automation design](topics/05-scripting-automation/README.md) | ● | Writing tools that remove toil and are safe to run in production |
| [44 · Troubleshooting methodology and diagnostic reasoning](topics/44-troubleshooting-method/README.md) | ● | Diagnosis under pressure: the core SRE skill |
| [59 · Linux performance analysis and kernel tuning](topics/59-linux-performance-tuning/README.md) | ● | Deep Linux performance analysis |

**After this phase you can:**

- [ ] Explain how a request travels and where it can fail
- [ ] Find which resource limits a slow Linux host (USE method, PSI)
- [ ] Automate repetitive diagnosis safely
- [ ] Run a structured investigation and record evidence

**Prove it with:** Project 1: local service. See [projects](projects/README.md).

### Phase 2: The systems you operate

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [07 · Containers, Docker, OCI, and runtime security](topics/07-containers-docker/README.md) | ● | Debugging containers: limits, signals, and the runtime |
| [08 · Kubernetes fundamentals and workload modeling](topics/08-kubernetes-fundamentals/README.md) | ● | Probes, scheduling, and debugging pods |
| [09 · Kubernetes production operations](topics/09-kubernetes-production/README.md) | ● | Capacity, disruptions, and cluster failure modes |
| [51 · Kubernetes networking, CNI, Services, DNS, and NetworkPolicy](topics/51-kubernetes-networking/README.md) | ● | Debugging cluster networking |
| [53 · Autoscaling: HPA, VPA, KEDA, Cluster Autoscaler, and Karpenter](topics/53-autoscaling/README.md) | ● | Scaling for load, cost, and resilience |
| [18 · Cloud foundations, landing zones, and shared responsibility](topics/18-cloud-architecture/README.md) | ● | Failure domains, quotas, and multi-zone design |
| [19 · AWS operations and architecture](topics/19-aws/README.md) | ◐ | Multi-AZ design, quotas, and AWS failure modes |
| [20 · Azure operations and architecture](topics/20-azure/README.md) | ◐ | Zones, failover, and Azure failure modes |
| [21 · Google Cloud operations and architecture](topics/21-google-cloud/README.md) | ◐ | Regional design, quotas, and failure modes |
| [22 · IAM, workload identity, secrets, and key management](topics/22-iam-secrets/README.md) | ● | Access during incidents and responding to leaked credentials |
| [48 · HTTP, APIs, proxies, and application reliability contracts](topics/48-http-api-reliability/README.md) | ● | Retries, overload protection, and API reliability contracts |
| [55 · Load balancers, reverse proxies, and web servers](topics/55-load-balancers-proxies/README.md) | ● | Health checks, connection behavior, and overload |

**After this phase you can:**

- [ ] Debug containers, pods, Services, DNS, and NetworkPolicy
- [ ] Explain how autoscaling reacts and how long it takes
- [ ] Understand cloud failure domains (zones, regions, accounts)
- [ ] Debug HTTP, timeouts, retries, and load balancer errors

**Prove it with:** Project 2: Kubernetes operations. See [projects](projects/README.md).

### Phase 3: Observability and reliability

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [25 · Observability architecture and OpenTelemetry](topics/25-observability-opentelemetry/README.md) | ● | Designing telemetry that shortens diagnosis |
| [26 · Metrics, PromQL, Prometheus, and Grafana](topics/26-prometheus-grafana/README.md) | ● | PromQL, alert quality, and SLO queries |
| [27 · Logging, tracing, profiling, and eBPF](topics/27-logging-tracing-profiling/README.md) | ● | Tracing and profiling to find root causes |
| [28 · SRE, SLIs, SLOs, and error budgets](topics/28-sre-slos-error-budgets/README.md) | ● | The central SRE practice: SLIs, SLOs, and burn-rate alerts |
| [29 · Incident response, on-call, and postmortems](topics/29-incidents-oncall/README.md) | ● | Leading incidents, communication, and postmortems |
| [30 · Resilience, disaster recovery, and chaos engineering](topics/30-resilience-disaster-recovery/README.md) | ● | Disaster recovery design, chaos engineering, and game days |
| [14 · Release engineering, progressive delivery, and migrations](topics/14-release-engineering/README.md) | ● | Progressive delivery and rollback as reliability tools |

**After this phase you can:**

- [ ] Design SLIs and SLOs with users and alert on burn rate
- [ ] Write PromQL and build dashboards that answer questions
- [ ] Command an incident and run a blameless postmortem
- [ ] Design timeouts, retries, failover, and DR tests
- [ ] Make releases safe with canaries and fast rollback

**Prove it with:** Project 5: observability; Project 6: SLO and incident drill. See [projects](projects/README.md).

### Phase 4: Performance, data, and scale

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [31 · Performance engineering, load testing, and capacity planning](topics/31-performance-capacity/README.md) | ● | Capacity planning and performance debugging |
| [32 · Databases, caching, and data reliability](topics/32-databases-data-reliability/README.md) | ● | Replication, failover, and data reliability |
| [33 · Distributed systems, queues, streams, and consistency](topics/33-distributed-systems-messaging/README.md) | ● | Failure modes of distributed systems |
| [46 · Multi-region architecture, CDNs, and edge delivery](topics/46-multiregion-edge/README.md) | ● | Multi-region failover and data consistency |
| [47 · Storage systems, backup design, and data lifecycle](topics/47-storage-backup/README.md) | ● | Backups and restores that actually work |
| [35 · System design, architecture decisions, and production readiness](topics/35-system-design-architecture/README.md) | ● | Reliability-focused design and production readiness reviews |

**After this phase you can:**

- [ ] Load test correctly and forecast capacity with headroom
- [ ] Operate databases: replication, failover, backups, migrations
- [ ] Reason about queues, delivery guarantees, and consistency
- [ ] Plan multi-region failover with realistic timing
- [ ] Prove restores work and measure RTO and RPO

**Prove it with:** Project 7: backup and restore; Project 8: capstone (reliability view). See [projects](projects/README.md).

### Broaden your skills

Useful for this role once the phases above are solid, in any order:

- [04 · Git, collaboration, and repository governance](topics/04-git-collaboration/README.md): Reading change history and reverting safely during incidents
- [06 · Build systems, dependencies, and artifact management](topics/06-builds-artifacts-dependencies/README.md): Knowing exactly which artifact is running
- [10 · Helm, Kustomize, and configuration design](topics/10-helm-kustomize/README.md): Reviewing rendered changes and rolling back
- [11 · CI/CD architecture and pipeline design](topics/11-ci-cd-design/README.md): Deployment patterns that protect reliability
- [15 · GitOps, Argo CD, Flux, and reconciliation ownership](topics/15-gitops/README.md): Drift, emergencies, and reconciliation during incidents
- [16 · Infrastructure as code: Terraform, OpenTofu, and lifecycle](topics/16-terraform-opentofu-iac/README.md): Safe changes, drift, and recovering from bad applies
- [17 · Configuration management, Ansible, Packer, and machine images](topics/17-ansible-packer/README.md): Fleet patching and drift correction
- [23 · DevSecOps and software supply-chain security](topics/23-devsecops-supply-chain/README.md): Patch urgency and responding to compromised dependencies
- [24 · Policy as code, threat modeling, and security governance](topics/24-policy-security-governance/README.md): Threat models and safe emergency bypasses
- [34 · Platform engineering and internal developer platforms](topics/34-platform-engineering/README.md): Reliability of platforms and paved roads
- [36 · FinOps, unit economics, and efficient engineering](topics/36-finops-sustainability/README.md): Efficiency and the cost of capacity
- [37 · Serverless and event-driven operations](topics/37-serverless-event-driven/README.md): Limits and failure modes of serverless
- [38 · Gateway API, service mesh, and traffic policy](topics/38-gateway-service-mesh/README.md): Timeouts, retries, and traffic policy
- [39 · Testing strategy, contracts, and infrastructure validation](topics/39-testing-quality/README.md): Testing infrastructure and failure paths
- [41 · AI-assisted operations, AIOps, and automation boundaries](topics/41-ai-assisted-operations/README.md): AI in incident response and its limits
- [42 · Migration, modernization, and decommissioning](topics/42-migration-modernization/README.md): Cutovers without outages
- [43 · Principal-level leadership and technical strategy](topics/43-principal-engineering/README.md): Leading reliability strategy
- [50 · On-premises, virtualization, Windows, and hybrid operations](topics/50-onprem-virtualization-windows/README.md): Hybrid failure modes
- [52 · Kubernetes security, RBAC, and multi-tenancy](topics/52-kubernetes-security-multitenancy/README.md): Security failures that cause incidents
- [54 · Kubernetes extensibility: CRDs, controllers, operators, and webhooks](topics/54-kubernetes-operators-crds/README.md): Operating operators and webhooks safely
- [56 · Network security, zero trust, WAF, and DDoS defense](topics/56-network-security-zero-trust/README.md): DDoS and attack-driven incidents
- [57 · Security operations, detection engineering, and security incident response](topics/57-security-operations-incident-response/README.md): Security incidents alongside reliability incidents
- [60 · PKI, certificate lifecycle, and secrets platforms](topics/60-pki-certificates-secrets-platforms/README.md): Certificate expiry and rotation incidents

Optional for this role: [12 · GitHub Actions and secure workflow engineering](topics/12-github-actions/README.md), [13 · GitLab CI/CD, Jenkins, and delivery-platform choices](topics/13-gitlab-jenkins/README.md), [40 · MLOps, LLMOps, model serving, and GPU operations](topics/40-mlops-llmops-gpu/README.md), [45 · Developer experience and reproducible environments](topics/45-developer-experience/README.md), [49 · DataOps, ETL/ELT, orchestration, and data contracts](topics/49-dataops-pipelines/README.md), [58 · Compliance engineering and audit evidence](topics/58-compliance-audit-evidence/README.md).

**Interview practice:** [SRE questions](interview/07-sre/README.md), plus the interview questions at the end of each chapter.

## Platform engineer path

You build the internal platform other engineers use: golden paths, self-service infrastructure, Kubernetes as a product, secure defaults, and the developer experience around them.

### Phase 1: Foundations

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [01 · DevOps, delivery systems, and engineering culture](topics/01-devops-culture/README.md) | ● | Team Topologies, cognitive load, and the platform as a product |
| [02 · Linux and operating-system fundamentals](topics/02-linux-operating-systems/README.md) | ● | Node baselines and images for shared infrastructure |
| [03 · Networking, DNS, TLS, and packet paths](topics/03-networking-dns-tls/README.md) | ● | Network designs for clusters and shared services |
| [04 · Git, collaboration, and repository governance](topics/04-git-collaboration/README.md) | ● | Repository standards, rulesets, and monorepo tooling |
| [05 · Shell, Python, Go, and automation design](topics/05-scripting-automation/README.md) | ● | CLIs and automation behind self-service |
| [44 · Troubleshooting methodology and diagnostic reasoning](topics/44-troubleshooting-method/README.md) | ● | Debugging shared systems for many teams |

**After this phase you can:**

- [ ] Work fluently with Linux, networking, Git, and scripting
- [ ] Explain how DevOps, SRE, and platform teams interact
- [ ] Diagnose problems methodically

**Prove it with:** Project 1: local service. See [projects](projects/README.md).

### Phase 2: Delivery building blocks

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [06 · Build systems, dependencies, and artifact management](topics/06-builds-artifacts-dependencies/README.md) | ● | Shared build systems and artifact platforms |
| [07 · Containers, Docker, OCI, and runtime security](topics/07-containers-docker/README.md) | ● | Base images and runtime standards for all teams |
| [11 · CI/CD architecture and pipeline design](topics/11-ci-cd-design/README.md) | ● | Shared pipelines and templates |
| [12 · GitHub Actions and secure workflow engineering](topics/12-github-actions/README.md) | ● | Reusable workflows and organization-wide governance |
| [14 · Release engineering, progressive delivery, and migrations](topics/14-release-engineering/README.md) | ● | Release automation offered to every team |
| [15 · GitOps, Argo CD, Flux, and reconciliation ownership](topics/15-gitops/README.md) | ● | Fleet management and multi-tenant GitOps |
| [16 · Infrastructure as code: Terraform, OpenTofu, and lifecycle](topics/16-terraform-opentofu-iac/README.md) | ● | Module catalogs and self-service infrastructure |
| [10 · Helm, Kustomize, and configuration design](topics/10-helm-kustomize/README.md) | ● | Chart and template standards for teams |

**After this phase you can:**

- [ ] Build reusable pipelines with secure, short-lived credentials
- [ ] Design release strategies teams can adopt by default
- [ ] Create reusable IaC modules with tests and versioning
- [ ] Run GitOps for many teams and clusters

**Prove it with:** Project 3: GitOps; Project 4: infrastructure as code. See [projects](projects/README.md).

### Phase 3: Kubernetes and cloud platform

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [08 · Kubernetes fundamentals and workload modeling](topics/08-kubernetes-fundamentals/README.md) | ● | The API and objects you build a platform on |
| [09 · Kubernetes production operations](topics/09-kubernetes-production/README.md) | ● | Running clusters as a product for many teams |
| [51 · Kubernetes networking, CNI, Services, DNS, and NetworkPolicy](topics/51-kubernetes-networking/README.md) | ● | CNI choices, network policy, and cluster network design |
| [52 · Kubernetes security, RBAC, and multi-tenancy](topics/52-kubernetes-security-multitenancy/README.md) | ● | Multi-tenancy, RBAC, and secure defaults for every team |
| [53 · Autoscaling: HPA, VPA, KEDA, Cluster Autoscaler, and Karpenter](topics/53-autoscaling/README.md) | ● | Cluster autoscaling as a platform capability |
| [54 · Kubernetes extensibility: CRDs, controllers, operators, and webhooks](topics/54-kubernetes-operators-crds/README.md) | ● | Extending Kubernetes with your own APIs |
| [38 · Gateway API, service mesh, and traffic policy](topics/38-gateway-service-mesh/README.md) | ● | Ingress and service-to-service networking as a platform |
| [18 · Cloud foundations, landing zones, and shared responsibility](topics/18-cloud-architecture/README.md) | ● | Landing zones, account vending, and guardrails |
| [19 · AWS operations and architecture](topics/19-aws/README.md) | ◐ | Organizations, account vending, and data perimeters |
| [20 · Azure operations and architecture](topics/20-azure/README.md) | ◐ | Landing zones, Azure Policy, and subscription vending |
| [21 · Google Cloud operations and architecture](topics/21-google-cloud/README.md) | ◐ | Shared VPC, organization policies, and project factories |
| [22 · IAM, workload identity, secrets, and key management](topics/22-iam-secrets/README.md) | ● | Workload identity and secrets as paved roads |
| [60 · PKI, certificate lifecycle, and secrets platforms](topics/60-pki-certificates-secrets-platforms/README.md) | ● | PKI and secrets platforms for every team |

**After this phase you can:**

- [ ] Operate clusters: upgrades, networking, autoscaling, and capacity
- [ ] Design multi-tenancy with RBAC, pod security, quotas, and policies
- [ ] Extend Kubernetes with CRDs and operators where it pays off
- [ ] Run gateways and (if needed) a service mesh
- [ ] Provide workload identity, certificates, and secrets as services

**Prove it with:** Project 2: Kubernetes operations. See [projects](projects/README.md).

### Phase 4: Platform as a product

| Chapter | Priority | Focus for this role |
|---|:-:|---|
| [34 · Platform engineering and internal developer platforms](topics/34-platform-engineering/README.md) | ● | The heart of the role: platform as a product |
| [45 · Developer experience and reproducible environments](topics/45-developer-experience/README.md) | ● | Developer experience as the platform's main outcome |
| [23 · DevSecOps and software supply-chain security](topics/23-devsecops-supply-chain/README.md) | ● | Secure-by-default pipeline templates |
| [24 · Policy as code, threat modeling, and security governance](topics/24-policy-security-governance/README.md) | ● | Guardrails and admission control for every team |
| [25 · Observability architecture and OpenTelemetry](topics/25-observability-opentelemetry/README.md) | ● | Observability as a platform service |
| [26 · Metrics, PromQL, Prometheus, and Grafana](topics/26-prometheus-grafana/README.md) | ● | Running metrics infrastructure at scale |
| [28 · SRE, SLIs, SLOs, and error budgets](topics/28-sre-slos-error-budgets/README.md) | ● | SLOs for the platform and its services |
| [29 · Incident response, on-call, and postmortems](topics/29-incidents-oncall/README.md) | ● | On-call for shared platforms with many customers |
| [36 · FinOps, unit economics, and efficient engineering](topics/36-finops-sustainability/README.md) | ● | Cost visibility and efficient defaults |
| [35 · System design, architecture decisions, and production readiness](topics/35-system-design-architecture/README.md) | ● | Designing platform services and their interfaces |

**After this phase you can:**

- [ ] Run the platform as a product with users, roadmap, and SLOs
- [ ] Build golden paths that make the secure path the easy path
- [ ] Build supply-chain security and policy into templates
- [ ] Provide observability and cost visibility for every team
- [ ] Write ADRs and drive adoption across teams

**Prove it with:** Project 5: observability; Project 8: platform architecture capstone. See [projects](projects/README.md).

### Broaden your skills

Useful for this role once the phases above are solid, in any order:

- [13 · GitLab CI/CD, Jenkins, and delivery-platform choices](topics/13-gitlab-jenkins/README.md): Choosing and operating CI platforms
- [17 · Configuration management, Ansible, Packer, and machine images](topics/17-ansible-packer/README.md): Image pipelines and base images
- [27 · Logging, tracing, profiling, and eBPF](topics/27-logging-tracing-profiling/README.md): Logging, tracing, and profiling platforms
- [30 · Resilience, disaster recovery, and chaos engineering](topics/30-resilience-disaster-recovery/README.md): Resilient shared infrastructure
- [31 · Performance engineering, load testing, and capacity planning](topics/31-performance-capacity/README.md): Capacity of shared clusters and services
- [32 · Databases, caching, and data reliability](topics/32-databases-data-reliability/README.md): Database and cache offerings for teams
- [33 · Distributed systems, queues, streams, and consistency](topics/33-distributed-systems-messaging/README.md): Messaging platforms for teams
- [37 · Serverless and event-driven operations](topics/37-serverless-event-driven/README.md): Serverless offerings for teams
- [39 · Testing strategy, contracts, and infrastructure validation](topics/39-testing-quality/README.md): Test tooling and environments for teams
- [40 · MLOps, LLMOps, model serving, and GPU operations](topics/40-mlops-llmops-gpu/README.md): GPU and model-serving platforms
- [41 · AI-assisted operations, AIOps, and automation boundaries](topics/41-ai-assisted-operations/README.md): AI features in the platform, with guardrails
- [42 · Migration, modernization, and decommissioning](topics/42-migration-modernization/README.md): Moving teams onto the platform and retiring old systems
- [43 · Principal-level leadership and technical strategy](topics/43-principal-engineering/README.md): Leading platform strategy
- [46 · Multi-region architecture, CDNs, and edge delivery](topics/46-multiregion-edge/README.md): Multi-region platform design
- [47 · Storage systems, backup design, and data lifecycle](topics/47-storage-backup/README.md): Storage classes and backup services for teams
- [48 · HTTP, APIs, proxies, and application reliability contracts](topics/48-http-api-reliability/README.md): API gateways and contracts
- [49 · DataOps, ETL/ELT, orchestration, and data contracts](topics/49-dataops-pipelines/README.md): Data platform tooling
- [50 · On-premises, virtualization, Windows, and hybrid operations](topics/50-onprem-virtualization-windows/README.md): Hybrid platform design
- [55 · Load balancers, reverse proxies, and web servers](topics/55-load-balancers-proxies/README.md): Shared ingress and proxy services
- [56 · Network security, zero trust, WAF, and DDoS defense](topics/56-network-security-zero-trust/README.md): Zero-trust access and network guardrails
- [57 · Security operations, detection engineering, and security incident response](topics/57-security-operations-incident-response/README.md): Security telemetry from the platform
- [58 · Compliance engineering and audit evidence](topics/58-compliance-audit-evidence/README.md): Automated evidence from the platform
- [59 · Linux performance analysis and kernel tuning](topics/59-linux-performance-tuning/README.md): Node tuning for shared clusters

**Interview practice:** [Platform engineer questions](interview/08-platform-engineer/README.md), plus the interview questions at the end of each chapter.

## How the roles overlap

The three roles share most foundations and differ in emphasis:

| Area | DevOps engineer | SRE | Platform engineer |
|---|---|---|---|
| Main question | How do we deliver changes quickly and safely? | Is the service reliable enough, and how do we keep it so? | How do we make every team productive and safe by default? |
| Typical work | Pipelines, IaC, releases, environments | SLOs, incidents, capacity, resilience | Self-service platform, golden paths, Kubernetes and cloud as products |
| Measures | Lead time, deployment frequency, change failure rate | SLO attainment, error budgets, time to restore | Adoption, developer satisfaction, time to first deploy |
| Deep chapters | 11–17, 39 | 25–33, 44, 59 | 34, 45, 51–54, 60 |

In small companies one person often does all three. In larger ones the roles separate, but they work together daily: platforms carry DevOps practices to many teams, and SREs bring reliability requirements into both.

## Your first month

Short on time? These ten chapters give each role the most value first:

| Role | First ten chapters |
|---|---|
| DevOps engineer | 01, 02, 03, 04, 07, 08, 11, 14, 16, 44 |
| SRE | 02, 03, 08, 25, 26, 28, 29, 30, 44, 59 |
| Platform engineer | 01, 07, 08, 09, 11, 15, 16, 22, 34, 45 |

## Levels: beginner to principal

| Level | You can explain | You can demonstrate |
|---|---|---|
| Beginner | Core mechanisms and terms | A working local service and safe diagnosis |
| Intermediate | Tool behavior and operational limits | Repeatable delivery, scoped access, and recovery |
| Senior | Failure modes across services and design trade-offs | Ownership of reliability, capacity, data, and security decisions |
| Principal | Organizational constraints and long-term strategy | Cross-team adoption, measurable improvement, and good decisions |

Inside each chapter: the early sections and **basic** labs fit beginners; **intermediate** and **advanced** labs build working skill; the **for senior engineers** section and **senior** labs cover design and leadership; interview questions are labeled by level.

## Weekly study loop

1. Read one or two chapters and follow one official reference.
2. Explain the main idea in your own words without looking.
3. Run an example or lab, predicting the result first.
4. Introduce one bounded fault, collect evidence, and recover.
5. Write down one design trade-off you now understand.
6. Answer five interview questions aloud and improve weak answers.

Keep a learning journal: date, hypothesis, command or change, observation, explanation, and follow-up. Label lab work and hypothetical designs clearly in your portfolio.

# DevOps, SRE, and Platform Engineering Field Guide

A practical guide to building, delivering, securing, and operating software, written for three roles: **DevOps engineers**, **site reliability engineers (SREs)**, and **platform engineers**. It has **60 chapters**. Each one covers a single topic from the basics to senior-level practice, in plain language, with examples you can run, labs, interview questions, and a cheat sheet.

**Edition:** 2026-12-04. **Levels:** beginner to principal. **Clouds:** vendor-neutral foundations with AWS, Azure, and Google Cloud chapters.

## Choose your path

| Role | What the role is about | Your path | Interview set |
|---|---|---|---|
| **DevOps engineer** (33 core chapters) | You build and run the path from code to production: builds, pipelines, infrastructure as code, containers, Kubernetes, cloud resources, and the monitoring that tells you a release is healthy. | [DevOps engineer path](LEARNING-PATH.md#devops-engineer-path) | [DevOps engineer questions](interview/06-devops-engineer/README.md) |
| **SRE** (31 core chapters) | You keep services reliable: you define what reliable means with SLOs, build observability, lead incident response, plan capacity, and remove failure modes through engineering. | [SRE path](LEARNING-PATH.md#sre-path) | [SRE questions](interview/07-sre/README.md) |
| **Platform engineer** (37 core chapters) | You build the internal platform other engineers use: golden paths, self-service infrastructure, Kubernetes as a product, secure defaults, and the developer experience around them. | [Platform engineer path](LEARNING-PATH.md#platform-engineer-path) | [Platform engineer questions](interview/08-platform-engineer/README.md) |

Not sure yet? Start with the six foundation chapters (01–05 and 44); they are the same for every role.

## How every chapter is organized

1. **In short**, **Before you start**, and **Who needs this chapter**: a table showing how important the chapter is for each role and what each role should focus on.
2. **Topic sections**, ordered from basics to advanced. Each explains what something is, why it matters, how it works, and how to use it, with diagrams and tested examples.
3. **A section for senior engineers**: design, scale, and organization-level decisions.
4. **Troubleshooting guide**: symptom, likely cause, fix.
5. **Practice labs** from basic to senior, **interview questions** with answers, a **cheat sheet**, and **references** to official documentation.

## Topic index

Role columns: **●** core for the role · **◐** core in some environments (for example, only if you use that cloud) · **○** useful · blank: optional.

### Foundations

Start here whatever your role.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [01 · DevOps, delivery systems, and engineering culture](topics/01-devops-culture/README.md) | How DevOps, SRE, and platform teams deliver value; DORA metrics; culture | ● | ● | ● |
| [02 · Linux and operating-system fundamentals](topics/02-linux-operating-systems/README.md) | Processes, files, permissions, systemd, logs, and the shell | ● | ● | ● |
| [03 · Networking, DNS, TLS, and packet paths](topics/03-networking-dns-tls/README.md) | IP, routing, DNS, TLS, and how a request reaches a server | ● | ● | ● |
| [04 · Git, collaboration, and repository governance](topics/04-git-collaboration/README.md) | Branching, reviews, history repair, and repository rules | ● | ○ | ● |
| [05 · Shell, Python, Go, and automation design](topics/05-scripting-automation/README.md) | Bash, Python, and Go for safe, testable automation | ● | ● | ● |
| [44 · Troubleshooting methodology and diagnostic reasoning](topics/44-troubleshooting-method/README.md) | A repeatable method for finding causes, with playbooks | ● | ● | ● |

### Build and deliver software

From source code to safely released software.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [06 · Build systems, dependencies, and artifact management](topics/06-builds-artifacts-dependencies/README.md) | Builds, dependency locking, artifacts, and versioning | ● | ○ | ● |
| [07 · Containers, Docker, OCI, and runtime security](topics/07-containers-docker/README.md) | Images, Dockerfiles, registries, and container security | ● | ● | ● |
| [11 · CI/CD architecture and pipeline design](topics/11-ci-cd-design/README.md) | Pipeline stages, artifacts, promotion, and pipeline security | ● | ○ | ● |
| [12 · GitHub Actions and secure workflow engineering](topics/12-github-actions/README.md) | Workflows, runners, OIDC, and secure GitHub Actions | ● |  | ● |
| [13 · GitLab CI/CD, Jenkins, and delivery-platform choices](topics/13-gitlab-jenkins/README.md) | GitLab CI/CD, Jenkins, and choosing a delivery platform | ◐ |  | ○ |
| [14 · Release engineering, progressive delivery, and migrations](topics/14-release-engineering/README.md) | Canary, blue/green, feature flags, and safe database changes | ● | ● | ● |
| [15 · GitOps, Argo CD, Flux, and reconciliation ownership](topics/15-gitops/README.md) | Desired state in Git with Argo CD and Flux | ● | ○ | ● |
| [39 · Testing strategy, contracts, and infrastructure validation](topics/39-testing-quality/README.md) | Unit to end-to-end tests, contracts, and infrastructure tests | ● | ○ | ○ |
| [45 · Developer experience and reproducible environments](topics/45-developer-experience/README.md) | Onboarding, reproducible environments, and fast feedback | ○ |  | ● |

### Kubernetes

Running and extending workloads on Kubernetes.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [08 · Kubernetes fundamentals and workload modeling](topics/08-kubernetes-fundamentals/README.md) | Pods, Deployments, Services, probes, and the Kubernetes API | ● | ● | ● |
| [09 · Kubernetes production operations](topics/09-kubernetes-production/README.md) | Requests and limits, upgrades, disruptions, and cluster operations | ● | ● | ● |
| [10 · Helm, Kustomize, and configuration design](topics/10-helm-kustomize/README.md) | Packaging and per-environment configuration with Helm and Kustomize | ● | ○ | ● |
| [51 · Kubernetes networking, CNI, Services, DNS, and NetworkPolicy](topics/51-kubernetes-networking/README.md) | CNI, Services, kube-proxy, cluster DNS, and NetworkPolicy | ○ | ● | ● |
| [52 · Kubernetes security, RBAC, and multi-tenancy](topics/52-kubernetes-security-multitenancy/README.md) | RBAC, pod security, admission policies, and tenant isolation | ○ | ○ | ● |
| [53 · Autoscaling: HPA, VPA, KEDA, Cluster Autoscaler, and Karpenter](topics/53-autoscaling/README.md) | HPA, KEDA, VPA, and node autoscaling with Karpenter | ○ | ● | ● |
| [54 · Kubernetes extensibility: CRDs, controllers, operators, and webhooks](topics/54-kubernetes-operators-crds/README.md) | CRDs, controllers, operators, and admission webhooks |  | ○ | ● |

### Infrastructure and cloud

Provisioning, cloud platforms, storage, and hybrid environments.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [16 · Infrastructure as code: Terraform, OpenTofu, and lifecycle](topics/16-terraform-opentofu-iac/README.md) | Modules, state, plans, testing, and OpenTofu differences | ● | ○ | ● |
| [17 · Configuration management, Ansible, Packer, and machine images](topics/17-ansible-packer/README.md) | Ansible, idempotent configuration, and images built with Packer | ● | ○ | ○ |
| [18 · Cloud foundations, landing zones, and shared responsibility](topics/18-cloud-architecture/README.md) | Accounts, networks, landing zones, and shared responsibility | ● | ● | ● |
| [19 · AWS operations and architecture](topics/19-aws/README.md) | Core AWS services for compute, networking, data, and IAM | ◐ | ◐ | ◐ |
| [20 · Azure operations and architecture](topics/20-azure/README.md) | Core Azure services, identity, and governance | ◐ | ◐ | ◐ |
| [21 · Google Cloud operations and architecture](topics/21-google-cloud/README.md) | Core Google Cloud services, projects, and IAM | ◐ | ◐ | ◐ |
| [46 · Multi-region architecture, CDNs, and edge delivery](topics/46-multiregion-edge/README.md) | Multi-region topologies, failover, CDNs, and HTTP caching | ○ | ● | ○ |
| [47 · Storage systems, backup design, and data lifecycle](topics/47-storage-backup/README.md) | Block, file, and object storage; backups and restores | ○ | ● | ○ |
| [50 · On-premises, virtualization, Windows, and hybrid operations](topics/50-onprem-virtualization-windows/README.md) | Virtualization, Windows, Active Directory, and hybrid links | ◐ | ○ | ○ |

### Networking and traffic

How requests travel and how to control them.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [38 · Gateway API, service mesh, and traffic policy](topics/38-gateway-service-mesh/README.md) | Gateway API, service mesh, mTLS, and traffic policy | ○ | ○ | ● |
| [48 · HTTP, APIs, proxies, and application reliability contracts](topics/48-http-api-reliability/README.md) | HTTP semantics, timeouts, API design, rate limits, and gRPC | ● | ● | ○ |
| [55 · Load balancers, reverse proxies, and web servers](topics/55-load-balancers-proxies/README.md) | L4 and L7 load balancing, NGINX, HAProxy, and TLS termination | ● | ● | ○ |

### Security and compliance

Identity, supply chain, network security, detection, audits, and PKI.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [22 · IAM, workload identity, secrets, and key management](topics/22-iam-secrets/README.md) | Identities, least privilege, workload identity, and secrets | ● | ● | ● |
| [23 · DevSecOps and software supply-chain security](topics/23-devsecops-supply-chain/README.md) | Scanning, SBOMs, signing, provenance, and SLSA | ● | ○ | ● |
| [24 · Policy as code, threat modeling, and security governance](topics/24-policy-security-governance/README.md) | Threat modeling and policy as code with OPA and Kyverno | ○ | ○ | ● |
| [56 · Network security, zero trust, WAF, and DDoS defense](topics/56-network-security-zero-trust/README.md) | Segmentation, egress control, zero trust, WAF, and DDoS defense | ○ | ○ | ○ |
| [57 · Security operations, detection engineering, and security incident response](topics/57-security-operations-incident-response/README.md) | Security logging, detections, vulnerabilities, and security incidents | ○ | ○ | ○ |
| [58 · Compliance engineering and audit evidence](topics/58-compliance-audit-evidence/README.md) | Controls, change evidence, access reviews, and audits | ○ |  | ○ |
| [60 · PKI, certificate lifecycle, and secrets platforms](topics/60-pki-certificates-secrets-platforms/README.md) | Certificates, ACME, internal PKI, and secrets platforms | ○ | ○ | ● |

### Observability and reliability

Seeing what systems do and keeping them reliable.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [25 · Observability architecture and OpenTelemetry](topics/25-observability-opentelemetry/README.md) | Metrics, logs, traces, and OpenTelemetry pipelines | ● | ● | ● |
| [26 · Metrics, PromQL, Prometheus, and Grafana](topics/26-prometheus-grafana/README.md) | Prometheus, PromQL, alerting, and Grafana dashboards | ● | ● | ● |
| [27 · Logging, tracing, profiling, and eBPF](topics/27-logging-tracing-profiling/README.md) | Structured logs, distributed tracing, profiling, and eBPF | ● | ● | ○ |
| [28 · SRE, SLIs, SLOs, and error budgets](topics/28-sre-slos-error-budgets/README.md) | SLIs, SLOs, error budgets, and burn-rate alerts | ○ | ● | ● |
| [29 · Incident response, on-call, and postmortems](topics/29-incidents-oncall/README.md) | On-call, incident command, communication, and postmortems | ● | ● | ● |
| [30 · Resilience, disaster recovery, and chaos engineering](topics/30-resilience-disaster-recovery/README.md) | Timeouts, retries, failover, disaster recovery, and chaos experiments | ○ | ● | ○ |
| [31 · Performance engineering, load testing, and capacity planning](topics/31-performance-capacity/README.md) | Load testing, queueing, and capacity forecasts | ○ | ● | ○ |
| [59 · Linux performance analysis and kernel tuning](topics/59-linux-performance-tuning/README.md) | CPU, memory, disk, and network analysis; kernel tuning | ○ | ● | ○ |

### Data and distributed systems

Databases, messaging, and data pipelines.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [32 · Databases, caching, and data reliability](topics/32-databases-data-reliability/README.md) | Database operations, replication, caching, and schema changes | ○ | ● | ○ |
| [33 · Distributed systems, queues, streams, and consistency](topics/33-distributed-systems-messaging/README.md) | Queues, streams, delivery guarantees, and consistency | ○ | ● | ○ |
| [49 · DataOps, ETL/ELT, orchestration, and data contracts](topics/49-dataops-pipelines/README.md) | Pipelines, orchestration, data quality, and data contracts |  |  | ○ |

### Architecture, platforms, and leadership

Designing systems, running platforms, and leading change.

| Chapter | You will learn | DevOps | SRE | Platform |
|---|---|:-:|:-:|:-:|
| [34 · Platform engineering and internal developer platforms](topics/34-platform-engineering/README.md) | Internal developer platforms, golden paths, and platform as a product | ○ | ○ | ● |
| [35 · System design, architecture decisions, and production readiness](topics/35-system-design-architecture/README.md) | Requirements, estimates, ADRs, and production readiness | ● | ● | ● |
| [36 · FinOps, unit economics, and efficient engineering](topics/36-finops-sustainability/README.md) | Cost allocation, unit economics, commitments, and carbon | ○ | ○ | ● |
| [37 · Serverless and event-driven operations](topics/37-serverless-event-driven/README.md) | Functions, event sources, retries, idempotency, and workflows | ○ | ○ | ○ |
| [40 · MLOps, LLMOps, model serving, and GPU operations](topics/40-mlops-llmops-gpu/README.md) | Model serving, LLM applications, evaluation, and GPUs |  |  | ○ |
| [41 · AI-assisted operations, AIOps, and automation boundaries](topics/41-ai-assisted-operations/README.md) | Anomaly detection, safe AI assistants, and automation limits | ○ | ○ | ○ |
| [42 · Migration, modernization, and decommissioning](topics/42-migration-modernization/README.md) | Migration strategies, data moves, cutovers, and decommissioning | ○ | ○ | ○ |
| [43 · Principal-level leadership and technical strategy](topics/43-principal-engineering/README.md) | Strategy, influence, decisions, and growing other engineers | ○ | ○ | ○ |

## Practice and reference

| Resource | What it contains |
|---|---|
| [Learning paths](LEARNING-PATH.md) | Phased, role-specific study plans with skills checklists |
| [Projects](projects/README.md) | 8 hands-on projects, from a local service to a platform capstone |
| [Interview preparation](interview/README.md) | 160 questions with answer outlines (60 of them role-specific) and 12 scenario drills |
| [Runbooks](runbooks/README.md) | 6 operational runbooks to adapt |
| [Templates](templates/README.md) | 7 templates: ADR, SLO, postmortem, production readiness, and more |
| [Cheat sheets](cheatsheets/README.md) | Links to every chapter's cheat sheet, plus common commands and formulas |
| [Glossary](GLOSSARY.md) | Short definitions of the terms used in the guide |

## First hands-on session

From the repository root, with Python 3.12 available:

```bash
python3 -m unittest discover -s projects/01-local-service/app -v
python3 projects/01-local-service/app/app.py
```

In another terminal, call `http://127.0.0.1:8080/work`, then continue with [Project 1](projects/01-local-service/README.md). Python examples use the standard library unless a chapter says otherwise. Docker, Kubernetes, infrastructure-as-code tools, and cloud accounts are needed only for specific later labs.

## How to study a chapter

1. Read **In short** and **Who needs this chapter** to set your focus.
2. Read the sections up to your level; skip ahead when something is familiar.
3. Run the examples and at least one lab. Predict the result first, then compare.
4. Break something on purpose in a lab, find it with evidence, and fix it.
5. Answer the interview questions aloud, then check the answers.

## About this guide

- [Current guidance and version policy](about/CURRENT-STATUS.md)
- [What was tested](about/VALIDATION.md)
- [Sources and reference map](about/SOURCES.md)
- [Changelog](about/CHANGELOG.md)
- [Contributing](about/CONTRIBUTING.md) and [publishing on GitHub](about/PUBLISHING.md)

Examples are teaching material: verify commands and versions against official documentation and your own environment before using them in production. Add your preferred license and author attribution before publishing; neither is invented here.

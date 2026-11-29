# DevOps Field Guide

## From first deployment to principal-level judgment

A comprehensive, practical reference for learning how to build, deliver, secure, and operate software. The guide progresses from Linux and Git to production SRE, cloud architecture, platform engineering, and AI/ML operations. It includes **50 topic READMEs, 8 projects, 100 interview questions, 12 scenario drills, 6 runbooks, and 7 reusable templates**.

**Edition:** 2026-11-29. **Audience:** beginner through experienced/principal engineers. **Approach:** vendor-neutral foundations, with AWS, Azure, and Google Cloud coverage.

This is a broad engineering handbook, not an exhaustive manual for every product. The explanations and exercises are original teaching material grounded in linked primary documentation. Recommendations depend on the workload and operating context; proposed designs are distinguished from measured lab results.

## Start here

- [Learning path and competency milestones](LEARNING-PATH.md)
- [Practical projects](projects/README.md)
- [Interview preparation](interview/README.md)
- [Operational runbooks](runbooks/README.md)
- [Reusable templates](templates/README.md)
- [Command and formula reference](cheatsheets/README.md)
- [Glossary](GLOSSARY.md)
- [Current guidance and version policy](CURRENT-STATUS.md)
- [Sources and review log](reference/README.md)
- [What was tested](VALIDATION.md)
- [Publishing this repository on GitHub](PUBLISHING.md)

## First hands-on session

From the extracted repository root, with Python 3.12 available:

```bash
python3 -m unittest discover -s projects/01-local-service/app -v
python3 projects/01-local-service/app/app.py
```

In another terminal, call `http://127.0.0.1:8080/work`. Continue with [Project 1](projects/01-local-service/README.md). Python-only exercises use the standard library. Docker, Kubernetes, IaC engines, and cloud accounts are optional prerequisites for specific later labs.

## How to study a topic

First explain the mechanism in your own words. Then run the relevant lab, predict a failure, collect evidence, and recover. Finish by defending one architecture tradeoff. A principal-level understanding includes ownership, risk, economics, adoption, and operating consequences—not only a larger collection of tools.

Each topic provides prerequisites, core concepts, operational workflows, tradeoffs, failure modes, an exercise/interview prompt, and official references. Navigation links work directly on GitHub.

## Topic index

### Foundations

| # | Topic |
|---|---|
| 01 | [DevOps, delivery systems, and engineering culture](topics/01-devops-culture/README.md) |
| 02 | [Linux and operating-system fundamentals](topics/02-linux-operating-systems/README.md) |
| 03 | [Networking, DNS, TLS, and packet paths](topics/03-networking-dns-tls/README.md) |
| 04 | [Git, collaboration, and repository governance](topics/04-git-collaboration/README.md) |
| 05 | [Shell, Python, Go, and automation design](topics/05-scripting-automation/README.md) |
| 06 | [Build systems, dependencies, and artifact management](topics/06-builds-artifacts-dependencies/README.md) |
| 07 | [Containers, Docker, OCI, and runtime security](topics/07-containers-docker/README.md) |
| 08 | [Kubernetes fundamentals and workload modeling](topics/08-kubernetes-fundamentals/README.md) |

### Delivery and infrastructure automation

| # | Topic |
|---|---|
| 09 | [Kubernetes production operations](topics/09-kubernetes-production/README.md) |
| 10 | [Helm, Kustomize, and configuration design](topics/10-helm-kustomize/README.md) |
| 11 | [CI/CD architecture and pipeline design](topics/11-ci-cd-design/README.md) |
| 12 | [GitHub Actions and secure workflow engineering](topics/12-github-actions/README.md) |
| 13 | [GitLab CI/CD, Jenkins, and delivery-platform choices](topics/13-gitlab-jenkins/README.md) |
| 14 | [Release engineering, progressive delivery, and migrations](topics/14-release-engineering/README.md) |
| 15 | [GitOps, Argo CD, Flux, and reconciliation ownership](topics/15-gitops/README.md) |
| 16 | [Infrastructure as code: Terraform, OpenTofu, and lifecycle](topics/16-terraform-opentofu-iac/README.md) |
| 17 | [Configuration management, Ansible, Packer, and machine images](topics/17-ansible-packer/README.md) |

### Cloud and security

| # | Topic |
|---|---|
| 18 | [Cloud foundations, landing zones, and shared responsibility](topics/18-cloud-architecture/README.md) |
| 19 | [AWS operations and architecture](topics/19-aws/README.md) |
| 20 | [Azure operations and architecture](topics/20-azure/README.md) |
| 21 | [Google Cloud operations and architecture](topics/21-google-cloud/README.md) |
| 22 | [IAM, workload identity, secrets, and key management](topics/22-iam-secrets/README.md) |
| 23 | [DevSecOps and software supply-chain security](topics/23-devsecops-supply-chain/README.md) |
| 24 | [Policy as code, threat modeling, and security governance](topics/24-policy-security-governance/README.md) |

### Observability and reliability

| # | Topic |
|---|---|
| 25 | [Observability architecture and OpenTelemetry](topics/25-observability-opentelemetry/README.md) |
| 26 | [Metrics, PromQL, Prometheus, and Grafana](topics/26-prometheus-grafana/README.md) |
| 27 | [Logging, tracing, profiling, and eBPF](topics/27-logging-tracing-profiling/README.md) |
| 28 | [SRE, SLIs, SLOs, and error budgets](topics/28-sre-slos-error-budgets/README.md) |
| 29 | [Incident response, on-call, and postmortems](topics/29-incidents-oncall/README.md) |
| 30 | [Resilience, disaster recovery, and chaos engineering](topics/30-resilience-disaster-recovery/README.md) |
| 31 | [Performance engineering, load testing, and capacity planning](topics/31-performance-capacity/README.md) |
| 32 | [Databases, caching, and data reliability](topics/32-databases-data-reliability/README.md) |
| 33 | [Distributed systems, queues, streams, and consistency](topics/33-distributed-systems-messaging/README.md) |

### Platforms and modern workloads

| # | Topic |
|---|---|
| 34 | [Platform engineering and internal developer platforms](topics/34-platform-engineering/README.md) |
| 35 | [System design, architecture decisions, and production readiness](topics/35-system-design-architecture/README.md) |
| 36 | [FinOps, unit economics, and efficient engineering](topics/36-finops-sustainability/README.md) |
| 37 | [Serverless and event-driven operations](topics/37-serverless-event-driven/README.md) |
| 38 | [Gateway API, service mesh, and traffic policy](topics/38-gateway-service-mesh/README.md) |
| 39 | [Testing strategy, contracts, and infrastructure validation](topics/39-testing-quality/README.md) |
| 40 | [MLOps, LLMOps, model serving, and GPU operations](topics/40-mlops-llmops-gpu/README.md) |
| 41 | [AI-assisted operations, AIOps, and automation boundaries](topics/41-ai-assisted-operations/README.md) |
| 42 | [Migration, modernization, and decommissioning](topics/42-migration-modernization/README.md) |

### Principal practice and extended operations

| # | Topic |
|---|---|
| 43 | [Principal-level leadership and technical strategy](topics/43-principal-engineering/README.md) |
| 44 | [Troubleshooting methodology and diagnostic reasoning](topics/44-troubleshooting-method/README.md) |
| 45 | [Developer experience and reproducible environments](topics/45-developer-experience/README.md) |
| 46 | [Multi-region architecture, CDNs, and edge delivery](topics/46-multiregion-edge/README.md) |
| 47 | [Storage systems, backup design, and data lifecycle](topics/47-storage-backup/README.md) |
| 48 | [HTTP, APIs, proxies, and application reliability contracts](topics/48-http-api-reliability/README.md) |
| 49 | [DataOps, ETL/ELT, orchestration, and data contracts](topics/49-dataops-pipelines/README.md) |
| 50 | [On-premises, virtualization, Windows, and hybrid operations](topics/50-onprem-virtualization-windows/README.md) |

## Keep the guide useful

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing examples. Re-check release-sensitive guidance against official sources, record the review date, and run the repository validation. Do not label a copied command “production ready” without testing its target environment and assumptions.

The guide is ready to customize and publish. Add your preferred author attribution and repository license before publication; neither is invented here. See [CHANGELOG.md](CHANGELOG.md) for this edition's scope.

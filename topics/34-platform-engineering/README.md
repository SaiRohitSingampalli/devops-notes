# 34 · Platform engineering and internal developer platforms

[Index](../../README.md) · [← 33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [35 System design →](../35-system-design-architecture/README.md)

> **In short:** Platform engineering builds an internal platform, run as a product, that gives development teams self-service capabilities (deploying, infrastructure, observability, security) without each team building them from scratch. This chapter teaches what a platform is and is not, capabilities and golden paths, keeping templates up to date across many services, platform interfaces and Backstage, platform architecture and self-service design, running the platform as a product, measuring it, its own reliability, team organization, maturity, and platform strategy.

**Before you start:** DevOps culture and team topologies (chapter 01), CI/CD (chapter 11), Kubernetes (chapters 08–09), infrastructure as code (chapter 16), and GitOps (chapter 15).  
**Related topics:** [01 DevOps culture](../01-devops-culture/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [15 GitOps](../15-gitops/README.md) · [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [45 Developer experience](../45-developer-experience/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [54 Operators and CRDs](../54-kubernetes-operators-crds/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Using and contributing to an internal platform |
| SRE | Useful | Reliability of platforms and paved roads |
| Platform engineer | Core | The heart of the role: platform as a product |

## Contents

- [1. What platform engineering is](#1-what-platform-engineering-is)
- [2. What a platform provides](#2-what-a-platform-provides)
- [3. Golden paths](#3-golden-paths)
- [4. Keeping golden paths current (day 2)](#4-keeping-golden-paths-current-day-2)
- [5. Platform interfaces](#5-platform-interfaces)
- [6. Developer portals and Backstage](#6-developer-portals-and-backstage)
- [7. Platform architecture](#7-platform-architecture)
- [8. Designing a self-service workflow](#8-designing-a-self-service-workflow)
- [9. Running the platform as a product](#9-running-the-platform-as-a-product)
- [10. Measuring the platform](#10-measuring-the-platform)
- [11. Platform reliability](#11-platform-reliability)
- [12. Organizing platform teams](#12-organizing-platform-teams)
- [13. Platform maturity](#13-platform-maturity)
- [14. Platform strategy (for senior engineers)](#14-platform-strategy-for-senior-engineers)
- [15. Troubleshooting guide (platform anti-patterns)](#15-troubleshooting-guide-platform-anti-patterns)
- [16. Practice labs](#16-practice-labs)
- [17. Interview questions](#17-interview-questions)
- [18. Cheat sheet](#18-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain what platform engineering is and what a platform provides. Sections 3–4 cover golden paths and keeping them current. Sections 5–6 cover interfaces and Backstage. Sections 7–8 cover platform architecture and designing self-service. Sections 9–12 cover running the platform as a product: product management, measurement, reliability, and organization. Section 13 covers maturity. Section 14 is for senior engineers setting platform strategy. Sections 15–18 are for practice.

## 1. What platform engineering is

**What it is.** Building and running an **internal platform**: a set of self-service capabilities (create a service, deploy it, get a database, see its telemetry, manage its secrets) that development teams use to deliver and operate software. The platform is treated as a **product**: its customers are internal developers, and its success is measured by how much it helps them.

**Why it emerged.** "You build it, you run it" (chapter 01) gave teams ownership, but also made every team learn Kubernetes, Terraform, CI security, observability, and compliance. That **cognitive load** slows delivery, and dozens of teams solving the same problems differently creates inconsistency and risk. A platform team builds these capabilities once, well, and offers them as a service.

| | Without a platform | With a platform |
|---|---|---|
| New service | Days or weeks of copying pipelines, writing infrastructure code, requesting access | Minutes: a template creates a working, compliant service |
| Security and compliance | Every team implements controls differently | Built into the paved road by default |
| Operations | Each team assembles its own monitoring and alerting | Standard telemetry, dashboards, and SLOs out of the box |
| Upgrades | Every team upgrades tools separately, or never | The platform upgrades shared parts centrally |

### What a platform is not

- **Not a portal.** A web portal can expose the platform, but a portal without reliable workflows, ownership, and support is just a catalog UI.
- **Not a ticket desk.** If developers must file tickets and wait for the platform team, it is a bottleneck with a new name. Self-service is the point.
- **Not a mandate.** Forcing teams onto a platform that does not help them produces workarounds and resentment. A good platform wins by being the easiest way to do the right thing.
- **Not everything.** The **thinnest viable platform** (a term from Team Topologies) might be a wiki page, a few templates, and shared pipelines. Build more only when it removes real friction.

Chapter 1 compares platform engineering with DevOps and SRE. In short: DevOps is the culture and practices, SRE is the reliability discipline, and platform engineering provides the shared tools and paved roads that make both scale.

## 2. What a platform provides

| Capability | Examples | Chapters |
|---|---|---|
| Service creation | Templates for services, jobs, libraries; repository with CI/CD and ownership | 11, 12 |
| Build and delivery | Shared pipelines, artifact repositories, signing, progressive delivery, GitOps | 06, 11–15, 23 |
| Runtime | Kubernetes clusters, serverless, managed containers, with secure defaults | 08, 09, 37, 52 |
| Infrastructure on demand | Databases, queues, buckets, caches through self-service | 16, 32, 33 |
| Environments | Development, preview (per pull request), staging, production | 45 |
| Identity and secrets | Workload identity, secret management, certificates | 22, 60 |
| Observability | Telemetry defaults, dashboards, alerting, SLO templates | 25–28 |
| Security and policy | Guardrails, admission policies, scanning, compliance evidence | 23, 24, 58 |
| Cost visibility | Cost per team and per service, budgets | 36 |
| Knowledge | Service catalog, documentation, runbooks, ownership | This chapter |

### The layers

```mermaid
flowchart TB
  U[Developers] --> I[Interfaces: portal, CLI, API, Git pull requests]
  I --> O[Orchestration: templates, workflows, controllers, pipelines]
  O --> C[Capabilities: delivery, runtime, data, identity, observability, security]
  C --> R[Infrastructure: clouds, clusters, networks, managed services]
```

Developers should mostly interact with the top layer, and be able to see down into the others when they need to debug.

## 3. Golden paths

**What they are.** A **golden path** (or **paved road**) is a supported, opinionated, documented way to accomplish a common task, such as "create and run a new HTTP service", from start to production.

A good golden path:
- **Works end to end**: from an empty repository to a monitored service in production, not only the first step.
- **Is opinionated** about the important decisions (language versions, pipeline stages, telemetry, security controls) so teams do not have to make them.
- **Is optional but attractive**: teams can leave it for legitimate reasons, but rarely want to because it is the easiest way.
- **Is maintained**: owned, versioned, upgraded, and documented.
- **Is understandable**: the generated code and configuration can be read and changed by the owning team.

### What "new HTTP service" might create

| Output | Details |
|---|---|
| Repository | Code skeleton, tests, linting, a README with ownership, branch protection |
| Pipeline | Build, test, scan, SBOM, sign, deploy through environments with progressive delivery |
| Runtime configuration | Deployment manifests or chart values with resource defaults, probes, disruption budget |
| Identity | A workload identity with least-privilege access to its own resources |
| Telemetry | OpenTelemetry configured, RED metrics, a dashboard, logs with trace IDs |
| Reliability | A default SLO and burn-rate alerts, runbook skeleton, on-call routing |
| Catalog entry | Owner, system, dependencies, links to dashboards and docs |

### Escape hatches

Some teams have real needs the path does not cover (a special runtime, unusual hardware, strict latency). Provide a documented way to step off the path, with clear responsibilities ("you own the pipeline you build; these controls are still required"). Treat frequent exceptions as **product signals**: if many teams leave the path for the same reason, the path is missing something.

## 4. Keeping golden paths current (day 2)

Generating a service is the easy part. The hard part is that **fifty services created from last year's template are now fifty different snapshots**. Plan how improvements reach existing services:

| Technique | How it works | Good for |
|---|---|---|
| **Shared, versioned building blocks** | Services reference reusable workflows, Helm chart dependencies, Terraform modules, base images, and libraries by version | Pipelines, deployment configuration, infrastructure |
| Automated update pull requests | Renovate or Dependabot propose version bumps to those references | Rolling out new versions with each team's review and tests |
| Template update tools | Tools such as Copier (`copier update`) or Cruft re-apply a template's changes to generated projects | Files that must live in each repository |
| Fleet-wide changes | Scripted changes across repositories (multi-repository refactoring tools) with pull requests | One-off migrations |
| Platform-side changes | Some improvements happen centrally without touching services (cluster defaults, admission mutations, central telemetry processing) | Runtime and policy defaults |

**Rule:** keep the generated part **thin** and the shared part **versioned**. A template that copies 500 lines of pipeline into every repository creates 50 copies to update; a template that references `org/pipelines/.github/workflows/service.yml@v4` creates one.

## 5. Platform interfaces

| Interface | Strengths | Weaknesses |
|---|---|---|
| **Git and pull requests** (GitOps, Terraform modules) | Reviewable, auditable, familiar | Slow for interactive tasks; YAML-heavy |
| **CLI** | Fast for developers; scriptable | Needs distribution and updates |
| **API** | Integrates with everything; the foundation for other interfaces | Needs versioning and documentation |
| **Kubernetes custom resources** (CRDs and controllers) | Declarative, reconciled, works with GitOps and RBAC | Requires Kubernetes knowledge; controllers are code to maintain (chapter 54) |
| **Portal** | Discovery, onboarding, visibility for everyone | Becomes stale without automation; not a substitute for APIs |
| Chat | Convenient for quick actions and notifications | Poor for complex workflows; audit needs care |

**Build APIs first, portals later.** Every interface should call the same underlying platform API, so behavior is consistent.

### Contracts each interface needs

| Interface | Contract to define |
|---|---|
| Service template | Inputs, generated output, ownership, upgrade path |
| Environment API | Provisioning status, quotas, permissions, deletion behavior |
| Deployment service | Artifact identity, policies, progress reporting, recovery |
| Catalog | Ownership, dependencies, lifecycle, documentation |
| Support | Hours, response targets, escalation, deprecation policy |

A platform API expressed as a Kubernetes custom resource might look like this (an illustrative API defined by your platform, not a standard one):

```yaml
apiVersion: platform.example.com/v1alpha1
kind: Database
metadata:
  name: orders
  namespace: shop
spec:
  engine: postgres
  version: "17"
  size: small                 # the platform maps sizes to instance classes and storage
  highAvailability: true
  backups:
    pointInTimeRecovery: true
    retentionDays: 14
```

The developer states **what** they need; the platform decides **how** (which cloud service, network, encryption, monitoring, backups), using controllers such as Crossplane or custom operators (chapter 54).

## 6. Developer portals and Backstage

**Backstage** (a CNCF project created at Spotify) is the most widely used open-source framework for developer portals. Commercial portals (Port, Cortex, OpsLevel, Roadie, and others) offer similar features as a service.

| Backstage feature | Purpose |
|---|---|
| **Software catalog** | Every component, API, resource, system, and team, with owners and relationships |
| **Software templates** (scaffolder) | Golden-path creation flows |
| **TechDocs** | Documentation written as Markdown next to the code, published in the portal |
| Search | Across catalog, docs, and plugins |
| Plugins | Integrations: CI status, Kubernetes, cost, on-call, security findings |
| Permissions | Controls who can see or do what in the portal |

### A catalog entry

```yaml
apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: shop-api
  description: Checkout and order API
  annotations:
    github.com/project-slug: example-org/shop-api
    backstage.io/techdocs-ref: dir:.
  tags: [python, http]
  links:
    - url: https://grafana.example.com/d/shop-api
      title: Dashboard
spec:
  type: service
  lifecycle: production
  owner: group:team-shop
  system: shop
  providesApis: [shop-api]
  dependsOn:
    - resource:shop-orders-db
```

### A software template

```yaml
apiVersion: scaffolder.backstage.io/v1beta3
kind: Template
metadata:
  name: http-service
  title: New HTTP service
  description: A Python HTTP service with CI/CD, telemetry, and an SLO
spec:
  owner: group:platform-team
  type: service
  parameters:
    - title: Service details
      required: [name, owner]
      properties:
        name:
          title: Name
          type: string
          pattern: '^[a-z][a-z0-9-]{2,30}$'
        owner:
          title: Owning team
          type: string
          ui:field: OwnerPicker
          ui:options:
            catalogFilter:
              kind: Group
  steps:
    - id: fetch
      name: Generate files
      action: fetch:template
      input:
        url: ./skeleton
        values:
          name: ${{ parameters.name }}
          owner: ${{ parameters.owner }}
    - id: publish
      name: Create repository
      action: publish:github
      input:
        repoUrl: github.com?owner=example-org&repo=${{ parameters.name }}
        defaultBranch: main
    - id: register
      name: Register in the catalog
      action: catalog:register
      input:
        repoContentsUrl: ${{ steps.publish.output.repoContentsUrl }}
        catalogInfoPath: /catalog-info.yaml
  output:
    links:
      - title: Repository
        url: ${{ steps.publish.output.remoteUrl }}
```

**Cautions:**
- **Catalog ownership is metadata, not authorization.** Who may deploy or read secrets is decided by the real identity and access systems, not by an `owner` field in YAML.
- **Keep the catalog accurate automatically**: discover entities from repositories and cloud accounts, validate `catalog-info.yaml` in CI, and flag components without owners. A stale catalog is worse than none.
- **Backstage is a product to operate**: upgrades, plugin maintenance, authentication, performance. Budget for it, or use a hosted offering.

## 7. Platform architecture

| Principle | Why |
|---|---|
| **Declarative, reconciled requests** | "I want a database like this" is stored and continuously enforced, so drift is corrected and status is visible |
| **Asynchronous with visible status** | Provisioning takes minutes; users need progress, errors, and a way to retry |
| **Idempotent operations** | Retrying a request must not create a second database |
| **Durable state** | Requests and their status survive restarts of platform components |
| **Cancellation and cleanup** | Deleting a request removes what it created (with protection for data) |
| **Scoped credentials** | No single automation identity with administrator rights in every account; per-tenant roles and bounded operations limit the blast radius |
| **Tenant isolation** | One team's request cannot affect another's resources |
| **Treated as production** | Platform controllers and pipelines get the same security review, SLOs, monitoring, and disaster recovery as customer-facing services |

**Common building blocks:** Kubernetes as the control plane for platform APIs (custom resources and controllers, Crossplane for cloud resources), GitOps (Argo CD or Flux) for delivery, workflow engines (Argo Workflows, Temporal) for multi-step operations, Terraform modules run by pipelines for foundations, and a portal on top.

## 8. Designing a self-service workflow

Take one journey, for example "a team needs a new PostgreSQL database", and design it fully:

| Stage | Design questions |
|---|---|
| Request | Which inputs are required? What are the defaults? How is the request authenticated and authorized? |
| Validation | Naming rules, quotas, policy checks (allowed sizes, regions, data classification), cost estimate |
| Provisioning | Which systems are called, in what order? What if step 3 of 5 fails: retry, roll back, or wait for a human? |
| Configuration | Network access, credentials delivered to the workload's secret store, monitoring and alerts, backups |
| Registration | Catalog entry with owner, links, and dependencies |
| Status and errors | What the user sees at each stage; error messages that say what to do next |
| Day 2 | Resizing, upgrades, restore requests, access changes |
| Deletion | Who can delete, protection for data (snapshots, delays), cost stops |
| Audit | Who requested and changed what, when |
| Support | Where users ask for help, and what the platform team promises |

**Measure it before and after:** time from request to usable database, failure rate, number of support requests, and user satisfaction.

## 9. Running the platform as a product

| Practice | How |
|---|---|
| **Know your users** | Interview developers; shadow them; map their journeys and the slowest, most error-prone steps |
| **Start from friction** | Pick the most painful recurring journey (onboarding, environments, deployment setup), measure it, fix it end to end, then move to the next |
| **Roadmap** | Publish priorities and the reasons; involve users in choosing them |
| **Adoption by attraction** | Make the platform clearly better than the alternative; migrate early adopters first and use their success stories |
| **Documentation** | Tutorials for the golden paths, reference for APIs, troubleshooting guides, and examples |
| **Support model** | A support channel with response targets, office hours, and a rotation; publish known issues |
| **Versioning and deprecation** | Semantic versions for templates and APIs; deprecation notices with migration guides and enough time |
| **Feedback loops** | Surveys, interviews, usage analytics, support ticket themes |
| **Say no** | Not every request belongs in the platform; build what many teams need |

### Who owns what

| Area | Platform team | Product (stream-aligned) team |
|---|---|---|
| Golden path templates and shared pipelines | Builds and maintains | Uses, gives feedback, contributes |
| The service's code and its correctness | | Owns |
| Clusters, shared infrastructure, platform APIs | Owns, including on-call | Consumes |
| Service SLOs, alerts, and on-call | Provides templates and tooling | Owns |
| Security controls built into the paved road | Implements | Follows; requests exceptions through the documented process |
| Cost of the service | Provides visibility | Owns decisions |

## 10. Measuring the platform

| Measure | What it tells you |
|---|---|
| Time to first deployment for a new service | Onboarding friction |
| Self-service completion rate and time | Whether workflows work without help |
| Adoption of golden paths (share of services, voluntary) | Whether the platform is attractive |
| Support tickets per team and their themes | Where the platform confuses or fails users |
| DORA metrics of teams using the platform (chapter 01) | Effect on delivery speed and stability |
| Platform SLOs: CI success and duration, provisioning success, deployment success, cluster API availability | Platform reliability |
| Developer satisfaction surveys (for example with SPACE or DevEx questions, chapter 45) | Perceived value and pain points |
| Cost per environment or per service | Efficiency |

**Avoid vanity metrics**: the number of templates, plugins, or portal page views says little. **Adoption forced by policy** says nothing about value; measure whether teams would choose it.

## 11. Platform reliability

A platform outage can block every team at once: no deployments, no new environments, sometimes no running workloads.

| Practice | Why |
|---|---|
| SLOs and error budgets for platform services | Make reliability visible and negotiable (chapter 28) |
| On-call for platform components | Teams depend on it during their own incidents |
| **Emergency paths** | If the deployment platform is down during an incident, how does a team ship a fix? A documented, audited break-glass path proportional to the dependency |
| Progressive rollout of platform changes | Upgrade platform components for friendly or internal tenants first, then everyone (canary tenants) |
| Blast radius limits | Separate clusters or cells for critical workloads; per-tenant failure isolation |
| Disaster recovery | Rebuild clusters and platform services from code (chapters 15 and 16); back up platform state |
| Upgrade discipline | Kubernetes versions, add-ons, template dependencies, and Backstage itself on a regular schedule |

## 12. Organizing platform teams

- **Team Topologies** describes a **platform team** providing services to **stream-aligned** (product) teams in an **X-as-a-service** interaction, and **enabling teams** that coach teams in new skills. Large platforms are often several platform teams (runtime, data, developer experience), each with clear interfaces.
- **Skills**: software engineering (the platform is software), infrastructure, security, product management, technical writing, and developer empathy.
- **Funding**: the platform needs stable funding as a product, not project budgets that end after launch.
- **Inner source**: let product teams contribute templates, plugins, and fixes through reviewed pull requests; it scales the platform team.
- **Communities of practice**: regular forums where users and the platform team share patterns and problems.

## 13. Platform maturity

The CNCF platform engineering maturity model describes four levels across several aspects:

| Aspect | Provisional | Operational | Scalable | Optimizing |
|---|---|---|---|---|
| Investment | Voluntary, ad hoc | A dedicated team | Funded as a product | Ecosystem of contributors |
| Adoption | Erratic | Pushed by mandate | Pulled by users | Participatory: users shape and extend it |
| Interfaces | Custom processes | Standard tools | Self-service solutions | Integrated services |
| Operations | By request | Centrally tracked | Centrally enabled | Managed services |
| Measurement | Ad hoc | Consistent collection | Insights | Quantitative and qualitative feedback |

Use it to locate yourself honestly and choose the next step, not as a scorecard to game.

## 14. Platform strategy (for senior engineers)

| Decision | Guidance |
|---|---|
| Should we build a platform? | Only for repeated, measurable friction that existing products do not solve; with an owner, funding, and a target outcome. Start with one journey |
| Build versus buy | Prefer managed services and commercial products for undifferentiated parts (CI, portals, managed Kubernetes, PaaS); build glue, defaults, and opinions specific to your organization |
| Kubernetes or not | A platform does not need Kubernetes; managed containers or serverless may be the better runtime for many organizations (chapters 18 and 37) |
| Migration onto the platform | Pilot with willing teams, keep compatibility layers, support migrations hands-on, retire old paths deliberately with dates |
| Special requirements | Exceptions with clear support boundaries; recurring exceptions become roadmap items |
| Multi-cloud | Abstract only what teams need abstracted; do not hide useful provider capabilities behind a lowest common denominator |
| Justifying investment | Translate platform outcomes into business terms: onboarding days saved, incidents avoided, engineering hours returned, cost reductions |
| AI features | AI assistants that help developers use the platform (generating configuration, explaining failures) inside the same guardrails (chapter 41) |

**"Should we build an internal developer platform?"** Ask which repeated problems exist and how they are measured, whether existing services already solve them, who will own the product long term, and what measurable outcome justifies the ongoing maintenance cost.

## 15. Troubleshooting guide (platform anti-patterns)

| Symptom | Likely cause | Fix |
|---|---|---|
| Low adoption despite a big launch | Built without user research; does not solve the painful journeys; migration too costly | Interview users, fix one journey end to end, help migrations, measure voluntary adoption |
| The platform team drowns in tickets | Not self-service; unclear interfaces | Automate the top request types; publish APIs and docs |
| Services created from templates have drifted apart | Copy-heavy templates without an update mechanism | Thin templates with versioned shared parts; automated update pull requests |
| The portal shows stale or wrong information | Manually maintained catalog | Automated discovery, CI validation of catalog files, ownership checks |
| One platform outage blocks every team | No emergency path; tight coupling | Platform SLOs, break-glass deployment path, cells, progressive platform rollouts |
| A single compromised automation account could change everything | God credentials in platform workflows | Per-tenant roles, bounded operations, audit |
| Teams resent the platform | Mandated without value; too rigid; slow support | Escape hatches, faster support, product management, measure satisfaction |
| Endless features, no impact | Building what is interesting rather than what users need | Roadmap tied to measured friction and outcomes |

## 16. Practice labs

### Lab 1: a friction audit (basic)

Interview three developers (or yourself, honestly) about the last time they created a new service and deployed a change. Map each step, its time, its waiting time, and its failure rate. Rank the top three frictions and write which one a platform should fix first, and how you would measure the improvement.

### Lab 2: catalog the sample service (basic)

Write a `catalog-info.yaml` for the sample service from [Project 1](../../projects/01-local-service/README.md), including an owner group, system, lifecycle, links to its dashboard (Project 5) and runbook, and its dependencies. Validate the YAML in CI with a schema check or a small script that checks required fields.

### Lab 3: a golden path template (intermediate)

Create a template (with Copier or cookiecutter, or a local Backstage app created with `npx @backstage/create-app@latest` and the template from section 6) that generates a small HTTP service with tests, a Dockerfile, a CI workflow that **references** a shared reusable workflow by version, Kubernetes manifests with probes and resource defaults, and a catalog file. Generate two services from it.

### Lab 4: upgrade the template across services (intermediate)

Change the template from Lab 3 (for example, add a security scan step and a new label). Update the two generated services with `copier update` (or by bumping the shared workflow version). Compare how much changed in each repository in the two approaches, and write the update strategy you would use for 50 services.

### Lab 5: design a self-service workflow (advanced)

Design the "new PostgreSQL database" workflow from section 8 in detail: inputs and defaults, validation rules, the provisioning steps and their failure handling, status messages, day-2 operations, deletion protection, audit, and support. Include the API (or custom resource) definition and the error messages users would see.

### Lab 6: platform SLOs (advanced)

Choose three platform services (CI, deployments, database provisioning). For each, define an SLI and SLO from the user's point of view (for example "95% of pipelines start within 30 seconds"), the data source, and the alert. Describe the emergency path when each one is down during a customer incident.

### Lab 7: the platform capstone (senior)

Complete [Project 8](../../projects/08-platform-capstone/README.md): requirements, architecture, delivery, self-service, operations, cost, migration, and decision records, then answer its design review challenges.

### Lab 8: a platform product strategy (senior)

Write a one-year platform strategy for an organization of 200 engineers: the problems to solve (from measured friction), principles, the capability roadmap by quarter, build-versus-buy decisions, team structure and funding, adoption plan, success metrics, and the risks you will monitor.

## 17. Interview questions

<details><summary><b>1. (Basic) What is platform engineering?</b></summary>

Building and running an internal platform, as a product, that gives development teams self-service capabilities for creating, delivering, and operating software, reducing their cognitive load while building in security, reliability, and consistency.

</details>

<details><summary><b>2. (Basic) What is a golden path?</b></summary>

A supported, opinionated, documented way to complete a common task end to end, such as creating and running a new service. It is optional but the easiest option, maintained by the platform team, with escape hatches for legitimate exceptions.

</details>

<details><summary><b>3. (Basic) Is a developer portal the same as a platform?</b></summary>

No. A portal is one interface to the platform. Without reliable self-service workflows, APIs, ownership, and support behind it, a portal is just a catalog UI that quickly becomes stale.

</details>

<details><summary><b>4. (Intermediate) How do you keep services created from templates up to date?</b></summary>

Keep templates thin and reference shared, versioned building blocks (reusable workflows, chart dependencies, modules, base images, libraries), roll out updates with automated pull requests, use template update tools for files that must live in each repository, and make some changes centrally in the platform.

</details>

<details><summary><b>5. (Intermediate) How do you measure whether a platform is successful?</b></summary>

Time to first deployment, self-service completion rate and time, voluntary adoption, support tickets and their themes, DORA metrics of consuming teams, platform SLOs, developer satisfaction, and cost per service. Not template counts or portal views, and not adoption forced by mandate.

</details>

<details><summary><b>6. (Intermediate) Why should platform requests be declarative and asynchronous?</b></summary>

Provisioning takes time and can fail midway. Declarative requests stored durably can be reconciled, retried idempotently, show status, and correct drift; asynchronous processing with visible progress gives users clear feedback instead of hanging calls.

</details>

<details><summary><b>7. (Intermediate) What does Backstage provide, and what are its pitfalls?</b></summary>

A software catalog, software templates, TechDocs, search, and plugins. Pitfalls: treating catalog ownership as authorization, a stale manually maintained catalog, and underestimating the effort to operate and upgrade Backstage itself.

</details>

<details><summary><b>8. (Advanced) How do you handle a team that needs something the golden path does not support?</b></summary>

Provide a documented escape hatch with clear support boundaries and required controls, help the team succeed, and treat the request as product feedback: if several teams need the same thing, add it to the roadmap.

</details>

<details><summary><b>9. (Advanced) How do you make the platform reliable when everyone depends on it?</b></summary>

SLOs and on-call for platform services, progressive rollout of platform changes through canary tenants, blast-radius limits (cells, per-tenant isolation), rebuild-from-code disaster recovery, regular upgrades, and an audited emergency path so teams can still ship fixes during a platform outage.

</details>

<details><summary><b>10. (Advanced) What are the security risks of a platform, and how do you limit them?</b></summary>

The platform's automation can change everything: a compromised workflow or credential becomes a fleet-wide incident. Limit it with per-tenant scoped roles, bounded operations, separate credentials per environment, review of platform code and templates, audit logs, and the same security standards as production systems.

</details>

<details><summary><b>11. (Senior) Should we build an internal developer platform?</b></summary>

Only if repeated, measurable friction exists that current tools do not solve, there is an owner and stable funding, and a measurable outcome justifies ongoing maintenance. Start with the thinnest viable platform focused on one painful journey, buy undifferentiated parts, and grow based on evidence.

</details>

<details><summary><b>12. (Senior) How would you migrate 30 teams onto a new platform?</b></summary>

Pilot with willing teams on their most painful journey, measure and publish results, provide migration tooling and hands-on help, keep compatibility layers during the transition, set and communicate retirement dates for old paths, and track adoption, satisfaction, and support load throughout.

</details>

## 18. Cheat sheet

| Idea | Remember |
|---|---|
| Platform | A product for internal developers; self-service; measured by their outcomes |
| Thinnest viable platform | Docs, templates, shared pipelines can be enough to start |
| Golden path | End to end, opinionated, optional but attractive, maintained |
| Day 2 | Thin templates, versioned shared parts, automated update pull requests |
| Interfaces | API first; portal, CLI, Git, and custom resources on top |
| Catalog | Automated and validated; ownership is not authorization |
| Self-service | Declarative, asynchronous, idempotent, visible status, cleanup, audit |
| Reliability | SLOs, on-call, canary tenants, emergency paths |
| Metrics | Time to first deploy, completion rate, voluntary adoption, tickets, DORA, satisfaction |

## References

- [CNCF platforms white paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/)
- [CNCF platform engineering maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)
- [DORA: platform engineering capability](https://dora.dev/capabilities/platform-engineering/)
- [Team Topologies key concepts](https://teamtopologies.com/key-concepts)
- [Martin Fowler: what I talk about when I talk about platforms](https://martinfowler.com/articles/talk-about-platforms.html)
- [Spotify: how we use golden paths](https://engineering.atspotify.com/2020/08/how-we-use-golden-paths-to-solve-fragmentation-in-our-software-ecosystem/)
- [Backstage: catalog descriptor format](https://backstage.io/docs/features/software-catalog/descriptor-format/)
- [Backstage: software templates](https://backstage.io/docs/features/software-templates/)
- [Crossplane documentation](https://docs.crossplane.io/)
- [Copier: updating projects from templates](https://copier.readthedocs.io/en/stable/updating/)

---

[Index](../../README.md) · [← 33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [35 System design →](../35-system-design-architecture/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

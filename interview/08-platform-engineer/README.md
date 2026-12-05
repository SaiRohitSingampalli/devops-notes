# Interview preparation: platform engineer

[Interview index](../README.md) · [Platform engineer path](../../LEARNING-PATH.md#platform-engineer-path) · [Home](../../README.md)

Questions 141–160. Each answer is an outline: say it in your own words, add an example from your own work or labs, and mention a trade-off. **Read more** links point to the chapter that teaches the topic in depth.

## How platform engineering interviews usually run

Companies differ, but most loops combine some of these stages:

| Stage | What happens | Prepare with |
|---|---|---|
| Fundamentals | Kubernetes, cloud, networking, and infrastructure as code | Chapters [08](../../topics/08-kubernetes-fundamentals/README.md), [16](../../topics/16-terraform-opentofu-iac/README.md), [18](../../topics/18-cloud-architecture/README.md), [51](../../topics/51-kubernetes-networking/README.md) |
| Coding | Automation or a small tool; sometimes a controller or API | Chapters [05](../../topics/05-scripting-automation/README.md) and [54](../../topics/54-kubernetes-operators-crds/README.md) |
| Platform design | Design a self-service capability, a multi-tenant cluster, or a whole internal platform | Questions 144, 148, and 157, [Project 8](../../projects/08-platform-capstone/README.md) |
| Product thinking | How you find user needs, measure success, and drive adoption | Questions 143, 149, and 158, [chapter 34](../../topics/34-platform-engineering/README.md) |
| Behavioral | Working with many teams, saying no, and handling failure | Questions 159–160 |

## Fundamentals and hands-on

### 141. What is platform engineering, and how is it different from DevOps and SRE?

**What they are checking:** a clear view of the three disciplines and how they fit together.

- **DevOps** is a culture and set of practices: shared ownership of delivery and operations, automation, and fast feedback.
- **SRE** is an engineering discipline for reliability: SLOs, error budgets, incident response, and reducing toil.
- **Platform engineering** builds an internal product (self-service tools, golden paths, and managed infrastructure) so application teams can follow those practices without each team becoming an expert in everything. Its main goal is reducing cognitive load.

In *Team Topologies* terms, a platform team serves stream-aligned teams through an "X as a service" interaction.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [01 · DevOps culture](../../topics/01-devops-culture/README.md)

### 142. What is a golden path? Give an example.

**What they are checking:** that you think in terms of developer journeys.

A golden path is the supported, documented, and easiest way to build and run a common kind of software. Teams are not forced to use it, but it is convenient enough that most do.

**Example:** a "new web service" template in a developer portal creates a repository with a code skeleton, Dockerfile, CI/CD pipeline, deployment manifests, dashboards, alerts, and a service catalog entry. The service runs in a development environment within minutes, with security and observability already in place.

**Good to mention:** keeping paths maintained (template updates must reach services created earlier) and measuring how many teams use them.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [45 · Developer experience](../../topics/45-developer-experience/README.md)

### 143. How do you measure whether an internal platform is successful?

**What they are checking:** outcome metrics rather than feature counts.

| Dimension | Example measures |
|---|---|
| Adoption | Share of services on the golden path, ideally by choice |
| Speed | Time to first deployment for a new service; change lead time |
| Developer experience | Regular surveys, onboarding time, support ticket volume and themes |
| Platform reliability | SLOs for its own capabilities: CI, deployments, clusters |
| Efficiency | Cost per service, toil removed |

Avoid vanity metrics such as the number of features or templates.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [45 · Developer experience](../../topics/45-developer-experience/README.md) · [01 · DevOps culture](../../topics/01-devops-culture/README.md)

### 144. How would you design multi-tenancy on a shared Kubernetes cluster?

**What they are checking:** layered isolation, and knowing where it stops.

For teams inside one company (**soft multi-tenancy**):

- A namespace per team or application, with RBAC bound to groups.
- ResourceQuota and LimitRange for fair sharing.
- Default-deny NetworkPolicies, then explicit allows.
- Pod Security Admission at the `restricted` level, plus admission policies (ValidatingAdmissionPolicy or Kyverno) for registries, labels, and resource requests.
- Labels for cost allocation, and separate node pools for sensitive workloads.

For untrusted tenants (**hard multi-tenancy**), a namespace is not enough: use separate clusters, virtual clusters, or sandboxed container runtimes.

**Read more:** [52 · Kubernetes security and multi-tenancy](../../topics/52-kubernetes-security-multitenancy/README.md)

### 145. When should you build a Kubernetes operator, and when should you not?

**What they are checking:** judgment about the cost of custom software.

**Build one** when software needs continuous, domain-specific management that a person would otherwise do (backups, failover, and version upgrades for a database), and your team will own it for the long term.

**Do not build one** when Helm or Kustomize templates are enough, when a Job or CronJob would do, or when a mature operator already exists.

**Costs:** CRD versioning and conversion, upgrade compatibility, RBAC, testing reconciliation edge cases, and on-call for the controller itself.

**Read more:** [54 · Operators and CRDs](../../topics/54-kubernetes-operators-crds/README.md)

### 146. How do you upgrade Kubernetes safely across a fleet of clusters?

**What they are checking:** that you treat upgrades as routine, careful engineering.

- **Follow the version skew rules:** control plane first, then nodes. Kubelets may be up to three minor versions older than the API server.
- **Find breaking changes first:** removed or deprecated APIs in manifests and in live traffic (API server deprecation metrics, or tools such as Pluto), and the compatibility of add-ons: CNI, gateway or ingress controller, and CSI drivers.
- **Go in waves:** non-production and canary clusters first, with automated checks.
- **Protect workloads** with PodDisruptionBudgets and surge node replacement.
- **Plan the rollback:** control planes usually cannot be downgraded, so the fallback is often replacement (blue/green clusters).
- **Keep a cadence:** Kubernetes ships about three minor versions a year, each supported for roughly a year.

**Read more:** [09 · Kubernetes production](../../topics/09-kubernetes-production/README.md)

### 147. How do you give workloads access to cloud resources without static keys?

**What they are checking:** workload identity, the modern default.

Use **workload identity federation**: Kubernetes issues a short-lived, audience-bound service account token; the cloud's IAM trusts the cluster's OIDC issuer and exchanges the token for temporary credentials mapped to a role.

| Cloud | Feature |
|---|---|
| AWS | EKS Pod Identity, or IAM roles for service accounts (IRSA) |
| Google Cloud | Workload Identity Federation for GKE |
| Azure | Microsoft Entra Workload ID on AKS |

Give each workload its own identity and a least-privilege role. Use OIDC federation the same way for CI, and SPIFFE identities or service-mesh mTLS for service-to-service authentication.

**Read more:** [22 · IAM and secrets](../../topics/22-iam-secrets/README.md)

### 148. Design self-service database provisioning for application teams.

**What they are checking:** interface design, guardrails, and day-2 ownership.

**Interface options:**

- An IaC module requested through a pull request and applied by a pipeline.
- A Kubernetes custom resource (for example, a Crossplane claim) stored next to the application's manifests.
- A portal form that calls an API.

**Built-in guardrails:** approved engines and sizes, encryption, backups and point-in-time recovery on by default, private networking, owner and cost-center tags, and deletion protection.

**Credentials:** generated secrets delivered through External Secrets, or IAM database authentication.

**Day 2:** monitoring, patching, upgrades, and restore tests, with a written split of responsibilities between the platform and the application team.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md) · [54 · Operators and CRDs](../../topics/54-kubernetes-operators-crds/README.md) · [32 · Databases](../../topics/32-databases-data-reliability/README.md)

### 149. How do you ship a breaking change to a module or API that 100 teams depend on?

**What they are checking:** respect for your users' time.

- **Version it** with semantic versioning, and keep the old version working for a published deprecation period.
- **Know who is affected:** usage telemetry or code search by version.
- **Make migration cheap:** automated pull requests (Renovate, codemods), clear migration guides, and office hours.
- **Communicate** early and often, and show migration progress publicly.
- **Avoid big-bang switches:** remove the old version when usage reaches zero or an agreed deadline passes, handling exceptions explicitly.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md)

### 150. How do you make the secure way the easy way?

**What they are checking:** security through defaults rather than documents.

- **Secure defaults in templates:** non-root containers, signed images, network policies, secrets-manager integration, and minimal IAM.
- **Policy as code** at the right points (CI and admission), starting in audit mode, with error messages that explain how to fix the problem.
- **An exception process** with an expiry date.
- **Automated fixes** where possible, such as dependency update pull requests.
- **Measure** violations over time and time to fix.

**Read more:** [24 · Policy as code](../../topics/24-policy-security-governance/README.md) · [52 · Kubernetes security](../../topics/52-kubernetes-security-multitenancy/README.md) · [23 · Supply chain](../../topics/23-devsecops-supply-chain/README.md)

### 151. Why move from Ingress to Gateway API, and how would you migrate?

**What they are checking:** current Kubernetes traffic management and migration planning.

**Why:** the Ingress API is small, so most features live in controller-specific annotations. Gateway API separates roles (infrastructure owners manage GatewayClass and Gateway objects; application teams own HTTPRoutes), supports richer routing (header matching, weighted splits, and cross-namespace references with ReferenceGrant), and works across implementations. The community Ingress NGINX controller was retired in March 2026, which forces many migrations anyway.

**How:**

1. Choose a conformant Gateway API implementation.
2. Convert resources (the `ingress2gateway` tool helps) and review annotations that have no direct equivalent.
3. Run old and new side by side, test, and shift traffic gradually using DNS or load balancer weights.
4. Remove the old controller after all traffic has moved.

**Read more:** [38 · Gateway API and service mesh](../../topics/38-gateway-service-mesh/README.md) · [51 · Kubernetes networking](../../topics/51-kubernetes-networking/README.md) · [55 · Load balancers](../../topics/55-load-balancers-proxies/README.md)

### 152. Does your platform need a service mesh? How do you decide?

**What they are checking:** deciding from requirements instead of trends.

A mesh provides mutual TLS identity between services, traffic control (retries, timeouts, and splits), and uniform telemetry without code changes. It costs more moving parts, resource overhead (less with sidecarless or ambient modes), upgrade work, and harder debugging.

Decide from concrete needs: a zero-trust requirement for encrypted, authenticated traffic between services; many programming languages that make a shared library impractical; or fine-grained traffic management. If you only need routing at the edge, Gateway API may be enough. If you only need encryption, encryption in the CNI may be enough.

**Read more:** [38 · Gateway API and service mesh](../../topics/38-gateway-service-mesh/README.md) · [56 · Network security and zero trust](../../topics/56-network-security-zero-trust/README.md)

### 153. How would you offer certificates and secrets as platform services?

**What they are checking:** automation and identity for credentials.

- **Public certificates:** cert-manager with ACME (for example, Let's Encrypt) and fully automatic renewal. Maximum public TLS certificate lifetimes are shrinking: 200 days from March 2026, 100 days from March 2027, and 47 days from March 2029. Manual renewal will not scale.
- **Internal certificates:** a private CA (cert-manager with an internal issuer, or a cloud private CA) with short lifetimes and automatic rotation.
- **Secrets:** a central secrets manager (Vault or a cloud secret manager), delivered through External Secrets Operator or the Secrets Store CSI driver and authenticated with workload identity. Use dynamic, short-lived database credentials where possible.
- **Monitoring:** alert on upcoming certificate expiry and failed rotations.

**Read more:** [60 · PKI and secrets platforms](../../topics/60-pki-certificates-secrets-platforms/README.md) · [22 · IAM and secrets](../../topics/22-iam-secrets/README.md)

### 154. How do you show teams what their infrastructure costs?

**What they are checking:** making cost visible where decisions are made.

- Enforce tags and labels (owner, service, environment, cost center) with policy when resources are created.
- Allocate shared Kubernetes costs per namespace or workload (with OpenCost or similar) and agree rules for splitting shared costs.
- Give each team showback dashboards and unit costs, such as cost per request or per customer.
- Deliver budget alerts and rightsizing recommendations where engineers work, such as pull requests and chat.
- Normalize billing data across clouds; the FinOps FOCUS specification helps.

**Read more:** [36 · FinOps](../../topics/36-finops-sustainability/README.md)

### 155. How do you scale cluster nodes efficiently?

**What they are checking:** scheduling and autoscaling fundamentals.

- **Accurate resource requests come first:** the scheduler and autoscalers only see requests. Set them from usage data or VPA recommendations.
- **Node autoscaling:** Cluster Autoscaler grows and shrinks predefined node groups; Karpenter chooses instance types for pending pods and consolidates underused nodes.
- **Spot or preemptible capacity** for workloads that tolerate interruption, with disruption handling.
- **Headroom:** low-priority placeholder pods, so real pods schedule immediately.
- **PodDisruptionBudgets**, so consolidation does not break availability.

**Read more:** [53 · Autoscaling](../../topics/53-autoscaling/README.md) · [09 · Kubernetes production](../../topics/09-kubernetes-production/README.md) · [36 · FinOps](../../topics/36-finops-sustainability/README.md)

### 156. What SLOs and on-call should a platform team have?

**What they are checking:** treating the platform as a production service.

Other teams depend on the platform, so it needs SLOs for its capabilities: CI job start time and success rate, deployment success and duration, cluster API availability, DNS, and secret delivery.

On-call covers platform components, with clear boundaries: the platform team owns the platform, and application teams own their services. Provide a status page and incident updates for internal users, and run postmortems the same way product teams do.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [28 · SLOs](../../topics/28-sre-slos-error-budgets/README.md) · [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md)

## Design and senior questions

### 157. Would you adopt Backstage, buy a commercial portal, or build your own?

**What they are checking:** build-versus-buy judgment.

- **Backstage** (open source) is flexible and has many plugins, but needs dedicated engineers to integrate, upgrade, and maintain it.
- **A commercial portal** starts faster and is maintained by the vendor, at a license cost and with less flexibility.
- **Building your own** makes sense only for truly specific needs.

Often the best start is the **thinnest viable platform**: good documentation, templates, and a catalog file in each repository, then a portal when the pain justifies it. Record the decision and its criteria in an ADR.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [43 · Principal engineering](../../topics/43-principal-engineering/README.md) · [35 · System design](../../topics/35-system-design-architecture/README.md)

### 158. How do you drive platform adoption without forcing it?

**What they are checking:** product thinking and influence.

Treat developers as customers: interview them, find their biggest pain points, and solve those first. Make the platform clearly better than the alternatives, provide migration help and documentation, find champion teams, and publish results. Mandate only minimum standards for security and compliance. Retire old paths with clear timelines once the new path has proved itself.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [43 · Principal engineering](../../topics/43-principal-engineering/README.md)

## Behavioral questions

### 159. Tell me about a platform feature that teams did not adopt. What did you learn?

**What they are checking:** honesty, curiosity, and user focus.

Explain what you built and why, what adoption looked like, and how you found out the reason (interviews, data). Common reasons: it solved the wrong problem, migration was too hard, or documentation was missing. Finish with what you changed and what you now do differently, such as user research first or beta users before launch.

### 160. An application team asks for a feature that does not fit the platform. How do you respond?

**What they are checking:** saying no well, without losing the relationship.

Understand the underlying need first; the requested feature is only one possible solution. Check it against the platform's principles and roadmap. Then offer the best option: an existing capability they did not know about, an extension point they can own, a roadmap item with a date, or a clear no with the reasons. Record the request so patterns across teams become visible.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md) · [43 · Principal engineering](../../topics/43-principal-engineering/README.md)

## Practical exercises

| Exercise | A good result shows | Practice with |
|---|---|---|
| Design a golden path for a new service | Repository template, pipeline, deployment, observability, catalog entry, and an upgrade story | [Chapter 34](../../topics/34-platform-engineering/README.md) labs 3–4 |
| Write an admission policy that requires resource requests | Tested policy, audit mode first, clear messages, an exception process | [Chapter 24](../../topics/24-policy-security-governance/README.md) labs 4 and 6; [chapter 52](../../topics/52-kubernetes-security-multitenancy/README.md) lab 4 |
| Design a multi-tenant cluster | Namespaces, RBAC, quotas, network policies, pod security, onboarding steps | [Chapter 52](../../topics/52-kubernetes-security-multitenancy/README.md) labs 5 and 8 |
| Build a reusable IaC module | Versioning, validated inputs, tests, documentation | [Project 4](../../projects/04-iac/README.md); [chapter 16](../../topics/16-terraform-opentofu-iac/README.md) labs 4 and 9 |
| Design an internal platform for 200 engineers | Capabilities, roadmap, team, SLOs, adoption plan, and cost | [Project 8](../../projects/08-platform-capstone/README.md); [chapter 34](../../topics/34-platform-engineering/README.md) labs 7–8 |

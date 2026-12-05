# Interview preparation: DevOps engineer

[Interview index](../README.md) · [DevOps engineer path](../../LEARNING-PATH.md#devops-engineer-path) · [Home](../../README.md)

Questions 101–120. Each answer is an outline: say it in your own words, add an example from your own work or labs, and mention a trade-off. **Read more** links point to the chapter that teaches the topic in depth.

## How DevOps interviews usually run

Companies differ, but most loops combine some of these stages:

| Stage | What happens | Prepare with |
|---|---|---|
| Screening | Your experience, the tools you have used, and why | Your own project stories |
| Fundamentals | Linux, networking, Git, and scripting questions | Chapters [02](../../topics/02-linux-operating-systems/README.md), [03](../../topics/03-networking-dns-tls/README.md), [04](../../topics/04-git-collaboration/README.md), [05](../../topics/05-scripting-automation/README.md) |
| Hands-on | Write a Dockerfile, fix a pipeline, write Terraform, or debug a broken deployment | The practical exercises at the end of this page |
| Design | Design a delivery pipeline or environment setup for a described system | Questions 116–118, chapters [11](../../topics/11-ci-cd-design/README.md) and [35](../../topics/35-system-design-architecture/README.md) |
| Behavioral | Ownership, incidents, collaboration, and influence | Questions 119–120 |

## Fundamentals and hands-on

### 101. Walk me through what happens between `git push` and the change running in production.

**What they are checking:** that you see delivery as one connected system, not a list of tools.

1. **Fast checks.** The push or pull request starts CI: dependencies installed from a lockfile, then linting, unit tests, and security scans. Fast checks run first so feedback arrives in minutes.
2. **Build once.** CI builds one immutable artifact, usually a container image tagged with the commit SHA. It also produces an SBOM, signs the image, and pushes it to a registry.
3. **Test in a real environment.** The same artifact is deployed to a test environment using the same mechanism as production (for example, a GitOps commit that Argo CD applies). Integration and end-to-end tests run there.
4. **Promote, do not rebuild.** The exact image digest that passed is promoted to production, automatically or after an approval for high-risk services.
5. **Release gradually.** A canary or rolling update with health checks; metrics are compared with the stable version, and the release rolls back automatically if they get worse.
6. **Watch.** Dashboards show a deployment marker, and SLO alerts catch user impact.

**Good to mention:** short-lived cloud credentials through OIDC instead of stored keys, and what happens when each step fails.

**Read more:** [11 · CI/CD design](../../topics/11-ci-cd-design/README.md) · [06 · Builds and artifacts](../../topics/06-builds-artifacts-dependencies/README.md) · [14 · Release engineering](../../topics/14-release-engineering/README.md)

### 102. How do you build a container image that is small, fast to build, and secure?

**What they are checking:** practical Docker knowledge and security habits.

- **Multi-stage build:** compile in a builder stage and copy only the result into a minimal runtime image (slim or distroless), pinned by digest.
- **Layer order for caching:** copy the dependency files and install dependencies before copying the source code, so a code change does not reinstall everything. Add a `.dockerignore`.
- **Least privilege:** run as a non-root user, use a read-only root filesystem where possible, and leave shells and package managers out of the final image unless you need them.
- **No secrets in layers:** use BuildKit secret mounts during the build and inject secrets at runtime.
- **Keep it patched:** scan the image, generate an SBOM, sign it, and rebuild regularly to pick up base-image fixes.

**Good to mention:** size matters for pull time and attack surface, but regular patching matters more than the last few megabytes.

**Read more:** [07 · Containers](../../topics/07-containers-docker/README.md) · [23 · Supply chain](../../topics/23-devsecops-supply-chain/README.md)

### 103. A pipeline that used to take 8 minutes now takes 25. How do you find out why?

**What they are checking:** measuring before guessing.

1. Compare step durations for recent runs with older ones. Separate **queue time** (waiting for a runner) from **run time**.
2. Long queue time points to runner capacity: too few runners or autoscaling limits.
3. If one step grew, look at that step: a cache that stopped hitting (for example, `COPY . .` placed before the dependency install, or a cache key that changes every run), a test suite that grew or became flaky and now retries, or a slow external download.
4. Fix with evidence: cache keys based on lockfiles, parallel jobs and test sharding, running only the tests affected by a change, larger runners for heavy steps, and moving slow checks off the critical path.
5. Prevent a repeat: track pipeline duration as a metric with a target and alert when the median rises.

**Read more:** [11 · CI/CD design](../../topics/11-ci-cd-design/README.md) · [45 · Developer experience](../../topics/45-developer-experience/README.md) · [39 · Testing](../../topics/39-testing-quality/README.md)

### 104. How do you handle secrets in CI/CD pipelines?

**What they are checking:** that you prefer no secrets over well-hidden secrets.

- **Avoid long-lived secrets.** Use OIDC federation so each job receives short-lived cloud credentials limited to its repository, branch, and environment.
- **Store the rest properly.** Put remaining secrets in a secrets manager or the CI platform's protected secrets, available only to the jobs and environments that need them.
- **Protect production.** Use environment protection rules such as required reviewers and protected branches.
- **Keep secrets away from untrusted code.** Pull requests from forks must not run with secrets; be careful with `pull_request_target` in GitHub Actions.
- **Masking is not protection.** A script can still print or send a secret in an encoded form.
- **Plan for leaks.** Rotate regularly, audit access, and keep a runbook for exposed credentials.

**Read more:** [12 · GitHub Actions](../../topics/12-github-actions/README.md) · [22 · IAM and secrets](../../topics/22-iam-secrets/README.md) · [Credential exposure runbook](../../runbooks/credential-exposure.md)

### 105. What is Terraform state, what can go wrong with it, and how do you protect it?

**What they are checking:** that you understand how Terraform works, not only its syntax.

State is Terraform's record of which real resources belong to which addresses in your code, with their last known attributes. Terraform compares code, state, and reality to build a plan.

| Problem | Protection |
|---|---|
| Two runs at the same time | State locking in the backend |
| Lost or corrupted state | Remote backend with versioning and backups |
| Secrets stored in state | Encrypted backend and restricted read access; OpenTofu can also encrypt state on the client |
| Manual changes in the console (drift) | Scheduled `plan` runs to detect drift; limited console access |
| One huge state with a large blast radius | Split state by environment and component |
| Renaming or moving resources | `moved` and `import` blocks instead of manual state edits |

**Read more:** [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md) · [IaC state runbook](../../runbooks/iac-state.md)

### 106. How would you organize infrastructure code for dev, staging, and production?

**What they are checking:** isolation, reuse, and a safe workflow.

- Reusable, versioned **modules** for common building blocks such as networks, clusters, and databases.
- A separate root configuration and **separate state** for each environment (often for each component too), so a mistake in dev cannot touch production.
- Environment differences as explicit **variables** (sizes, counts), not copied code.
- Separate credentials per environment; production is changed **only by the pipeline**.
- Workflow: plan on the pull request, review the plan, apply exactly the reviewed plan after merge, with policy checks on the plan.
- Promote module versions through dev, then staging, then production.

**Trade-off:** workspaces are convenient but share one backend and set of credentials, so many teams prefer separate directories (or a wrapper such as Terragrunt) when they need strong isolation.

**Read more:** [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md) · [24 · Policy as code](../../topics/24-policy-security-governance/README.md)

### 107. A new release is stuck: its pods are in `CrashLoopBackOff`. How do you debug it?

**What they are checking:** a calm, systematic process, and protecting users first.

1. **Protect users.** If old pods still serve traffic, the stuck rollout is not yet hurting anyone. If users are affected, roll back first (`kubectl rollout undo`, or revert the commit when using GitOps).
2. **Read the evidence.** `kubectl describe pod` shows events, the last state, the exit code, and the reason. `OOMKilled` (exit code 137) means the container was killed, often for exceeding its memory limit; exit code 1 means the application exited with an error.
3. **Read the crash output.** `kubectl logs POD --previous` shows the logs of the container that crashed.
4. **Compare what changed.** Image, environment variables, ConfigMaps and Secrets, resource limits, and probes. A liveness probe that is too strict can kill a healthy but slow-starting app; a startup probe fixes that.
5. **Check startup dependencies** such as the database, DNS, and secrets.

**Read more:** [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md) · [09 · Kubernetes production](../../topics/09-kubernetes-production/README.md) · [44 · Troubleshooting](../../topics/44-troubleshooting-method/README.md)

### 108. Compare rolling updates, blue/green, and canary releases. When do you use each?

**What they are checking:** risk control in releases.

| Strategy | How it works | Strength | Cost or limit |
|---|---|---|---|
| Rolling update | Replaces instances a few at a time | Simple; built into Kubernetes | Both versions serve at once; no automatic metric comparison |
| Blue/green | Starts a full new environment, then switches all traffic | Instant switch back | Double capacity during the release; database must work with both versions |
| Canary | Sends a small share of traffic to the new version, compares metrics, then increases | Best risk control | Needs traffic splitting and good metrics |
| Feature flag | Ships code turned off, then enables it per user or percentage | Separates deploying from releasing | Flags need cleanup and testing |

Use rolling updates for low-risk services, canaries for high-traffic or high-risk changes, and blue/green when you need an instant cutover and can afford the capacity. Argo Rollouts or Flagger automate canaries using Gateway API or service-mesh traffic splitting.

**Read more:** [14 · Release engineering](../../topics/14-release-engineering/README.md) · [38 · Gateway API and service mesh](../../topics/38-gateway-service-mesh/README.md)

### 109. What problem does GitOps solve, and what are its limits?

**What they are checking:** that you know the tool's trade-offs, not only its benefits.

GitOps keeps the desired state in Git, and an agent in the cluster (Argo CD or Flux) continuously pulls it and applies it.

**Benefits:** every change is reviewed and recorded; drift is detected and corrected; rollback is a Git revert; CI does not need admin credentials for the cluster.

**Limits:**

- Secrets need extra tools (SOPS, Sealed Secrets, or External Secrets).
- Reverting Git does not revert data, such as a database migration.
- Ordering between resources needs sync waves or dependencies.
- Promotion across environments and many clusters needs a deliberate design.
- A manual emergency fix is reverted unless you change Git or pause syncing.

**Read more:** [15 · GitOps](../../topics/15-gitops/README.md)

### 110. How do you change a database schema without downtime?

**What they are checking:** that you know deployments and schema changes must stay compatible.

Use **expand and contract** (also called parallel change):

1. **Expand:** add the new column or table in a backward-compatible way (nullable, no renames, no drops).
2. Deploy code that writes to both the old and new structures.
3. Backfill existing rows in small batches.
4. Switch reads to the new structure.
5. Stop writing to the old structure.
6. **Contract:** remove the old column in a later release, once no running version uses it.

Also run migrations separately from the application rollout, set lock timeouts, use online schema-change tools for large tables, and test on production-sized data. Rolling back a schema is risky, so plan to fix forward.

**Read more:** [14 · Release engineering](../../topics/14-release-engineering/README.md) · [32 · Databases](../../topics/32-databases-data-reliability/README.md)

### 111. Terraform, Ansible, and Packer: what does each do, and how do they fit together?

**What they are checking:** choosing the right tool for each layer.

- **Terraform or OpenTofu** declares infrastructure (networks, virtual machines, databases, IAM) and manages its lifecycle with state.
- **Ansible** configures machines step by step over SSH: packages, files, and services. Its modules are idempotent, so rerunning is safe, and it keeps no state file.
- **Packer** builds machine images, often running Ansible during the build.

Together: Packer bakes a hardened image, Terraform launches instances from it, and Ansible handles the configuration that cannot be baked in. The more you bake, the less drift you get. For containers, the Dockerfile plays the role of Packer.

**Read more:** [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md) · [17 · Ansible and Packer](../../topics/17-ansible-packer/README.md)

### 112. How do you protect the software supply chain in your pipelines?

**What they are checking:** concrete controls at each stage, and knowing their limits.

| Stage | Controls |
|---|---|
| Dependencies | Lockfiles, pinned versions, automated update pull requests, dependency scanning |
| Build | Ephemeral, isolated runners; minimal job permissions; third-party actions pinned to a full commit SHA |
| Artifact | SBOM, signature (for example, Sigstore cosign), and SLSA provenance |
| Deploy | Admission policy that verifies signatures and provenance and allows only approved registries |
| Response | An SBOM inventory to find which services use a vulnerable component, and a fast path to ship fixes |

**Good to mention:** a signature proves who built an artifact, not that it is safe.

**Read more:** [23 · Supply chain](../../topics/23-devsecops-supply-chain/README.md) · [12 · GitHub Actions](../../topics/12-github-actions/README.md) · [24 · Policy as code](../../topics/24-policy-security-governance/README.md)

### 113. How do you make "it works in staging" mean something?

**What they are checking:** environment parity, and honesty about its limits.

- Deploy the **same artifact** (same digest) with the **same mechanism** and the same IaC modules to every environment.
- Keep configuration differences small, explicit, and reviewed.
- Use data with a production-like shape and volume (masked or synthetic) and the same dependency versions.
- Use short-lived preview environments for pull requests.

Staging rarely has real traffic, scale, or user behavior. That is why production also needs progressive delivery, feature flags, and good observability.

**Read more:** [11 · CI/CD design](../../topics/11-ci-cd-design/README.md) · [14 · Release engineering](../../topics/14-release-engineering/README.md) · [45 · Developer experience](../../topics/45-developer-experience/README.md)

### 114. How do you know whether a team's delivery process is healthy?

**What they are checking:** measuring outcomes, and using metrics responsibly.

Use the DORA metrics: change lead time, deployment frequency, failed deployment recovery time, change fail rate, and deployment rework rate. In high-performing teams, speed and stability improve together.

Add pipeline signals: pipeline duration, queue time, flaky-test rate, and how often the main branch is broken.

Use these to find bottlenecks and track a team's trend over time. Never use them to rank individuals or to compare very different services.

**Read more:** [01 · DevOps culture](../../topics/01-devops-culture/README.md)

### 115. Right after a release, the error rate rises from 0.1% to 2%. What do you do?

**What they are checking:** mitigation before investigation.

1. **Confirm the link.** Did errors start when the deployment did? Are they higher on new-version pods than on old ones?
2. **Mitigate.** Roll back or turn off the feature flag. If a safe rollback exists, do not debug while users are failing.
3. **Communicate.** Declare an incident if it meets your criteria, and post regular updates.
4. **Diagnose.** Filter logs and traces by version, and read the diff between the releases.
5. **Learn.** Hold a blameless review, including why the canary or tests did not catch the problem.

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md) · [14 · Release engineering](../../topics/14-release-engineering/README.md) · [44 · Troubleshooting](../../topics/44-troubleshooting-method/README.md)

## Design and senior questions

### 116. Design CI/CD for 50 teams that use different languages.

**What they are checking:** scaling practices across an organization.

- **Shared templates:** versioned, reusable pipeline templates per language for build, test, scan, sign, and deploy, owned by a platform or enablement team.
- **Runners:** autoscaled, ephemeral runners with caching, and separate pools for trusted and untrusted work.
- **Credentials:** OIDC to the cloud; no shared static keys.
- **Guardrails:** required checks, branch protection, signing, and policy checks, designed so they do not block teams without reason.
- **Self-service:** a new service gets a working pipeline from a template.
- **Escape hatches:** teams with unusual needs can extend or replace steps, with documented responsibilities.
- **Measure:** pipeline duration, success rate, cost, and developer satisfaction.

**Read more:** [11 · CI/CD design](../../topics/11-ci-cd-design/README.md) · [12 · GitHub Actions](../../topics/12-github-actions/README.md) · [34 · Platform engineering](../../topics/34-platform-engineering/README.md)

### 117. How do you lower the change failure rate without slowing delivery?

**What they are checking:** that you make changes safer instead of adding gates.

- Small batches and trunk-based development, so each change is easy to review and roll back.
- The right automated tests at each level, and fixing flaky tests quickly.
- Progressive delivery with automated analysis, and fast rollback.
- Feature flags to separate deployment from release.
- Blameless reviews of every failed change, with tracked improvements.

**Evidence:** the *Accelerate* research found that heavyweight external change approval was associated with slower delivery and no improvement in stability; peer review plus automation did better.

**Read more:** [01 · DevOps culture](../../topics/01-devops-culture/README.md) · [14 · Release engineering](../../topics/14-release-engineering/README.md) · [39 · Testing](../../topics/39-testing-quality/README.md)

### 118. How do you stop configuration drift across hundreds of servers or clusters?

**What they are checking:** reconciliation and prevention, not one-time cleanup.

- Keep one source of truth in Git.
- Reconcile continuously: GitOps agents for clusters, scheduled configuration runs for servers, and scheduled `terraform plan` runs to detect cloud drift.
- Prefer replacing over patching: immutable images and nodes.
- Restrict manual access; use audited break-glass access, and turn every manual fix into code.
- Alert on drift, and fix the reason people make manual changes, which is often a missing self-service option.

**Read more:** [15 · GitOps](../../topics/15-gitops/README.md) · [16 · Terraform and OpenTofu](../../topics/16-terraform-opentofu-iac/README.md) · [17 · Ansible and Packer](../../topics/17-ansible-packer/README.md)

## Behavioral questions

### 119. Tell me about a time a change you made caused a problem in production.

**What they are checking:** ownership, a calm response, and learning.

Answer with the STAR structure (situation, task, action, result): what you changed, how the problem was detected, what you did first to limit the impact, how you communicated, the cause, and the lasting improvement (a test, a canary, an alert, or a process change). Use a real example. Do not blame others, and do not exaggerate scale or impact.

### 120. How would you get a team to adopt a new pipeline or practice?

**What they are checking:** influence without authority.

Start by understanding the team's pain. Pilot with one willing team, and measure before and after (pipeline time, failed changes). Make the new way easier than the old one with templates, documentation, and help migrating. Share results, and set a retirement date for the old way only after the new one has proved itself.

**Read more:** [43 · Principal engineering](../../topics/43-principal-engineering/README.md) · [34 · Platform engineering](../../topics/34-platform-engineering/README.md)

## Practical exercises

Hands-on rounds often use tasks like these. Practice them until you can explain each decision while you work.

| Exercise | A good result shows | Practice with |
|---|---|---|
| Write a Dockerfile for a small web service | Multi-stage build, non-root user, good layer caching, no secrets | [Project 1](../../projects/01-local-service/README.md); [chapter 07](../../topics/07-containers-docker/README.md) labs 2–4 |
| Fix a failing CI workflow | Reading logs, job permissions, caching, pinned actions | [Chapter 12](../../topics/12-github-actions/README.md) labs 1–5 |
| Write a Terraform module, such as a storage bucket | Inputs and outputs, secure defaults, tests, and a plan you can explain | [Project 4](../../projects/04-iac/README.md); [chapter 16](../../topics/16-terraform-opentofu-iac/README.md) labs 1–4 |
| Debug a Deployment that never becomes ready | Systematic use of `describe`, logs, events, and probes | [Project 2](../../projects/02-kubernetes/README.md); [scenario 2](../scenarios.md) |
| Write a safe automation script | Dry-run mode, error handling, idempotency, clear output | [Chapter 05](../../topics/05-scripting-automation/README.md) labs 3 and 6 |

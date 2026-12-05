# 15 · GitOps, Argo CD, Flux, and reconciliation ownership

[Index](../../README.md) · [← 14 Release engineering](../14-release-engineering/README.md) · [16 Terraform and OpenTofu →](../16-terraform-opentofu-iac/README.md)

> **In short:** GitOps means the desired state of your systems lives in Git, and a controller continuously makes the real systems match it. This chapter explains the principles, repository design, Argo CD and Flux in practice, image updates, secrets, promotion between environments, handling drift and emergencies, security, bootstrap and disaster recovery, and running GitOps for many clusters.

**Before you start:** Git (chapter 04), Kubernetes (chapter 08), Helm or Kustomize (chapter 10), and CI/CD concepts (chapter 11).  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [09 Kubernetes production](../09-kubernetes-production/README.md) · [10 Helm and Kustomize](../10-helm-kustomize/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [14 Release engineering](../14-release-engineering/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [60 PKI and secrets platforms](../60-pki-certificates-secrets-platforms/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Deploying with Argo CD or Flux |
| SRE | Useful | Drift, emergencies, and reconciliation during incidents |
| Platform engineer | Core | Fleet management and multi-tenant GitOps |

## Contents

- [1. What GitOps is](#1-what-gitops-is)
- [2. How GitOps works](#2-how-gitops-works)
- [3. Repository design](#3-repository-design)
- [4. Argo CD: architecture and concepts](#4-argo-cd-architecture-and-concepts)
- [5. Argo CD Applications in practice](#5-argo-cd-applications-in-practice)
- [6. Argo CD Projects, multi-tenancy, and access](#6-argo-cd-projects-multi-tenancy-and-access)
- [7. ApplicationSets and app-of-apps](#7-applicationsets-and-app-of-apps)
- [8. Flux: architecture and concepts](#8-flux-architecture-and-concepts)
- [9. Flux in practice](#9-flux-in-practice)
- [10. Updating images automatically](#10-updating-images-automatically)
- [11. Secrets in GitOps](#11-secrets-in-gitops)
- [12. Promotion between environments](#12-promotion-between-environments)
- [13. Drift, manual changes, and emergencies](#13-drift-manual-changes-and-emergencies)
- [14. How reconciliation works at scale (advanced)](#14-how-reconciliation-works-at-scale-advanced)
- [15. Securing GitOps (advanced)](#15-securing-gitops-advanced)
- [16. Bootstrap and disaster recovery](#16-bootstrap-and-disaster-recovery)
- [17. GitOps at scale (for senior engineers)](#17-gitops-at-scale-for-senior-engineers)
- [18. Troubleshooting guide](#18-troubleshooting-guide)
- [19. Practice labs](#19-practice-labs)
- [20. Interview questions](#20-interview-questions)
- [21. Cheat sheet](#21-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 explain the idea and repository design. Sections 4–10 teach Argo CD and Flux in practice. Sections 11–13 cover secrets, promotion, and drift. Sections 14–16 go deeper: internals, security, and disaster recovery. Section 17 is for senior engineers running GitOps across many clusters. Sections 18–21 are for practice.

## 1. What GitOps is

**The idea.** Describe what should be running (Kubernetes manifests, Helm releases, configuration) as files in Git. A **controller** running in the cluster continuously compares Git with reality and changes reality to match. To change production, you change Git, through a reviewed pull request.

The OpenGitOps project summarizes four principles:

| Principle | Meaning |
|---|---|
| **Declarative** | The system's desired state is expressed as data, not as scripts of steps |
| **Versioned and immutable** | Desired state is stored with full history (Git), and each version is unchangeable |
| **Pulled automatically** | Agents fetch the desired state themselves; nobody pushes changes into the cluster |
| **Continuously reconciled** | Agents keep comparing and correcting, not just once at deploy time |

**What you gain:**
- **Audit trail**: every change to production is a commit, with author, reviewer, and reason.
- **Easy rollback of configuration**: revert the commit.
- **Drift correction**: manual changes are detected and (optionally) reverted.
- **Less exposure**: CI does not need credentials to production clusters; the in-cluster controller pulls.
- **Recovery**: a new cluster can be rebuilt from Git (section 16).

**What it is not:** running `kubectl apply` from CI is push-based deployment from Git, not GitOps: nothing reconciles afterward, and CI holds cluster credentials. And reverting a Git commit restores *manifests*, not data: it does not undo database migrations or other side effects.

## 2. How GitOps works

```mermaid
flowchart LR
  Dev[Developer] -->|pull request| App[App repository]
  App --> CI[CI: test, build, push image by digest]
  CI -->|pull request updating the digest| Cfg[Config repository]
  Rev[Reviewer] -->|approve and merge| Cfg
  Ctl[GitOps controller in cluster] -->|pulls| Cfg
  Ctl -->|applies and keeps in sync| K8s[Cluster]
  Ctl -->|status: synced, healthy| UI[Dashboards and alerts]
```

**The reconciliation loop:** the controller fetches the desired state (from Git or an OCI artifact), renders it (plain YAML, Kustomize, or Helm), compares it with the live objects, and applies the difference. It repeats on a schedule and when notified by a webhook.

**Two separate statuses** matter:
- **Sync status**: does the live state match Git? (`Synced` / `OutOfSync`)
- **Health status**: are the resources actually working? (`Healthy` / `Progressing` / `Degraded`)

An application can be Synced but Degraded (the right YAML is applied, but pods crash), or Healthy but OutOfSync (someone changed something manually).

## 3. Repository design

### Separate application code from deployment configuration (usually)

| Repository | Contains | Changed by |
|---|---|---|
| Application repository | Source code, Dockerfile, tests, chart or base manifests | Developers, through CI |
| Configuration repository | What runs where: per-environment overlays or values, image digests | CI (automated pull requests) and reviewers |

Separate configuration repositories give clean history ("what changed in production?"), independent access control, and stop every code commit from triggering deployments. A single repository can also work for small teams; choose boundaries by ownership and blast radius, not by fashion.

### Environments as folders, not branches

```text
shop-deploy/
├── apps/
│   ├── shop-api/
│   │   ├── base/                 # shared manifests or chart values
│   │   └── overlays/
│   │       ├── dev/
│   │       ├── staging/
│   │       └── prod/             # image digest, replicas, resources for prod
│   └── shop-web/
│       └── ...
├── infrastructure/               # cluster add-ons: ingress, cert-manager, monitoring
│   ├── base/
│   └── overlays/prod/
└── clusters/
    ├── prod-eu-1/                # entry point: what this cluster runs
    └── staging-eu-1/
```

**Avoid one long-lived branch per environment.** Branches drift through cherry-picks and merge conflicts until nobody knows the real differences. With folders on one branch, a diff between `staging/` and `prod/` shows every difference.

### Promotion changes an explicit version

Promoting to production should be a small, reviewable change, ideally a single line: the image **digest** (not a moving tag) in `overlays/prod` (section 12).

## 4. Argo CD: architecture and concepts

| Component | Role |
|---|---|
| `argocd-server` | API, web UI, and CLI endpoint |
| `argocd-repo-server` | Fetches Git and Helm sources and renders manifests |
| `argocd-application-controller` | Compares desired and live state, runs syncs, reports health |
| `argocd-applicationset-controller` | Generates Applications from templates (section 7) |
| Redis | Cache |
| Dex (optional) | Single sign-on integration |
| `argocd-notifications-controller` | Sends alerts on sync and health events |

**Core objects:** an **Application** (one source → one destination), an **AppProject** (a group of Applications with allowed sources, destinations, and permissions), and an **ApplicationSet** (a generator of Applications).

## 5. Argo CD Applications in practice

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: shop-api-prod
  namespace: argocd
spec:
  project: shop
  source:
    repoURL: https://github.com/example-org/shop-deploy.git
    targetRevision: main
    path: apps/shop-api/overlays/prod
  destination:
    server: https://kubernetes.default.svc
    namespace: shop-prod
  syncPolicy:
    automated:
      prune: true                 # delete resources removed from Git
      selfHeal: true              # revert manual changes to tracked fields
    syncOptions:
      - CreateNamespace=true
      - ServerSideApply=true
      - PruneLast=true            # delete old resources only after new ones are healthy
    retry:
      limit: 5
      backoff: { duration: 10s, factor: 2, maxDuration: 3m }
  ignoreDifferences:
    - group: apps
      kind: Deployment
      jsonPointers:
        - /spec/replicas          # the HorizontalPodAutoscaler owns replicas
```

**Three separate decisions** in `syncPolicy.automated`:

| Setting | When on | Risk |
|---|---|---|
| Automated sync | New commits are applied without a human clicking "Sync" | Bad merges reach the cluster immediately (keep reviews strong) |
| `prune` | Resources deleted from Git are deleted from the cluster | A bad change can delete things; protect stateful resources (section 16) |
| `selfHeal` | Manual changes are reverted | Emergency manual fixes are undone (section 13) |

**Sources can be** a plain folder, a Kustomize overlay, a Helm chart (from Git or a chart repository, with values), or multiple sources combined (for example a chart from one place and values from another).

**Ordering with sync waves and hooks.** Resources sync in waves (lowest first); within a wave, by kind (namespaces and CRDs early):

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "-1"        # before the default wave 0
---
apiVersion: batch/v1
kind: Job
metadata:
  name: db-migrate
  annotations:
    argocd.argoproj.io/hook: PreSync           # run before the sync applies the app
    argocd.argoproj.io/hook-delete-policy: BeforeHookCreation
```

**Health checks.** Argo CD knows how to judge health for built-in kinds (a Deployment is healthy when its rollout completes) and supports custom health checks written in Lua for custom resources.

**Everyday CLI:**

```bash
argocd app list
argocd app get shop-api-prod
argocd app diff shop-api-prod          # live versus Git
argocd app sync shop-api-prod
argocd app history shop-api-prod
argocd app rollback shop-api-prod 12   # temporary: Git is still the source of truth
argocd app set shop-api-prod --sync-policy none   # pause automated sync (emergencies)
```

A rollback in Argo CD is temporary if automated sync is on: the controller will re-apply Git. The durable rollback is a Git revert.

## 6. Argo CD Projects, multi-tenancy, and access

The built-in `default` project allows any source and any destination. For real use, create projects per team or domain:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: shop
  namespace: argocd
spec:
  description: Shop team applications
  sourceRepos:
    - https://github.com/example-org/shop-deploy.git
  destinations:
    - server: https://kubernetes.default.svc
      namespace: "shop-*"
  clusterResourceWhitelist: []          # no cluster-scoped resources (no CRDs, no ClusterRoles)
  namespaceResourceBlacklist:
    - group: ""
      kind: ResourceQuota               # quotas are set by the platform team
  roles:
    - name: deployer
      policies:
        - p, proj:shop:deployer, applications, sync, shop/*, allow
      groups:
        - example-org:shop-team
```

Configure single sign-on, map identity-provider groups to Argo CD roles (in the `argocd-rbac-cm` ConfigMap or project roles), disable or protect the local `admin` account, and never expose the UI or API to the internet without strong authentication.

## 7. ApplicationSets and app-of-apps

**App-of-apps**: one root Application points to a folder containing other Application manifests. Simple, and good for bootstrapping a cluster.

**ApplicationSets** generate many Applications from a template and a generator:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: shop-prod-apps
  namespace: argocd
spec:
  goTemplate: true
  generators:
    - git:
        repoURL: https://github.com/example-org/shop-deploy.git
        revision: main
        directories:
          - path: apps/*/overlays/prod
  template:
    metadata:
      name: '{{index .path.segments 1}}-prod'
    spec:
      project: shop
      source:
        repoURL: https://github.com/example-org/shop-deploy.git
        targetRevision: main
        path: '{{.path.path}}'
      destination:
        server: https://kubernetes.default.svc
        namespace: 'shop-prod'
      syncPolicy:
        automated: { prune: true, selfHeal: true }
```

Every new folder under `apps/*/overlays/prod` becomes an Application automatically. Other generators:

| Generator | Creates an Application per |
|---|---|
| List | Item in a fixed list |
| Cluster | Registered cluster (optionally filtered by labels): roll the same add-on to the whole fleet |
| Git directories or files | Folder or config file in a repository |
| Matrix / merge | Combination of two generators (every app × every cluster) |
| Pull request | Open pull request: preview environments (chapter 45) |

## 8. Flux: architecture and concepts

Flux is a set of Kubernetes controllers, each with its own custom resources:

| Controller | Resources | Job |
|---|---|---|
| source-controller | `GitRepository`, `OCIRepository`, `HelmRepository`, `HelmChart`, `Bucket` | Fetch and cache sources as versioned artifacts |
| kustomize-controller | `Kustomization` | Render and apply manifests, prune, check health, decrypt SOPS secrets |
| helm-controller | `HelmRelease` | Install and upgrade Helm releases, with remediation |
| notification-controller | `Provider`, `Alert`, `Receiver` | Send events to chat and incident tools; receive webhooks |
| image-reflector and image-automation controllers | `ImageRepository`, `ImagePolicy`, `ImageUpdateAutomation` | Watch registries and commit new image versions to Git |

Flux has no built-in web UI by default (third-party UIs exist); you work with the `flux` CLI, `kubectl`, and notifications. Its building blocks compose well and multi-tenancy is built on Kubernetes RBAC.

## 9. Flux in practice

**Bootstrap** installs Flux and commits its own configuration to a repository, so Flux manages itself:

```bash
flux bootstrap github \
  --owner=example-org --repository=fleet \
  --branch=main --path=clusters/prod-eu-1 --personal=false
```

**A source and a Kustomization:**

```yaml
apiVersion: source.toolkit.fluxcd.io/v1
kind: GitRepository
metadata:
  name: shop-deploy
  namespace: flux-system
spec:
  interval: 1m
  url: https://github.com/example-org/shop-deploy.git
  ref:
    branch: main
  secretRef:
    name: shop-deploy-auth
---
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata:
  name: shop-api
  namespace: flux-system
spec:
  interval: 10m
  sourceRef:
    kind: GitRepository
    name: shop-deploy
  path: ./apps/shop-api/overlays/prod
  prune: true
  wait: true                     # wait for resources to become ready (health)
  timeout: 5m
  dependsOn:
    - name: infrastructure       # apply only after the infrastructure Kustomization is ready
  decryption:
    provider: sops
    secretRef:
      name: sops-age
```

**A Helm release:**

```yaml
apiVersion: source.toolkit.fluxcd.io/v1
kind: HelmRepository
metadata:
  name: podinfo
  namespace: flux-system
spec:
  type: oci
  interval: 1h
  url: oci://ghcr.io/stefanprodan/charts
---
apiVersion: helm.toolkit.fluxcd.io/v2
kind: HelmRelease
metadata:
  name: podinfo
  namespace: demo
spec:
  interval: 30m
  chart:
    spec:
      chart: podinfo
      version: "6.x"
      sourceRef:
        kind: HelmRepository
        name: podinfo
        namespace: flux-system
  install:
    remediation:
      retries: 3
  upgrade:
    remediation:
      retries: 3
      remediateLastFailure: true   # roll back if the last retry also fails
  values:
    replicaCount: 2
```

**Everyday CLI:**

```bash
flux get all -A                                   # every Flux object and its readiness
flux reconcile kustomization shop-api --with-source   # fetch and apply now
flux tree kustomization shop-api                  # what it manages
flux diff kustomization shop-api --path ./apps/shop-api/overlays/prod
flux events --for Kustomization/shop-api
flux logs --level=error
flux suspend kustomization shop-api               # pause reconciliation (emergencies)
flux resume kustomization shop-api
```

### Argo CD or Flux?

| | Argo CD | Flux |
|---|---|---|
| Interface | Rich web UI, CLI, API | CLI and Kubernetes resources; UIs from third parties |
| Model | Applications and Projects | Composable controllers and custom resources |
| Multi-cluster | One Argo CD can manage many clusters (hub), or one per cluster | Typically one Flux per cluster, bootstrapped from a fleet repository |
| Multi-tenancy | AppProjects and Argo CD RBAC | Kubernetes RBAC with per-tenant service accounts |
| Helm | Rendered by Argo CD (not visible as Helm releases in the cluster) | Real Helm releases managed by helm-controller |
| Image automation | Separate Image Updater project | Built-in controllers |

Both are mature CNCF projects. Teams that want a UI for developers often choose Argo CD; teams that prefer composable, Kubernetes-native building blocks often choose Flux.

## 10. Updating images automatically

Three patterns, from most to least explicit:

1. **CI opens a pull request in the configuration repository** that updates the digest for the next environment. Reviewers see exactly what changes; works with any GitOps tool. Recommended default.
2. **Flux image automation** watches a registry, selects tags by policy (for example SemVer range `>=1.4.0 <2.0.0`), and commits the update itself. The manifest marks which field to update:

   ```yaml
   image: registry.example.com/shop/api:1.4.2 # {"$imagepolicy": "flux-system:shop-api"}
   ```

3. **Argo CD Image Updater** does something similar for Argo CD Applications.

Automated updates are convenient for development environments; production usually benefits from a reviewed promotion step.

## 11. Secrets in GitOps

Plain Secrets must never be committed (base64 is not encryption). Options:

| Approach | How | Watch out for |
|---|---|---|
| **External Secrets Operator** (recommended) | Git holds an `ExternalSecret` that *references* a value in Vault or a cloud secret manager; the operator creates the Kubernetes Secret | The operator's access to the secret store must be scoped per namespace or tenant |
| **SOPS** | Values are encrypted in Git with age, PGP, or a cloud KMS key; Flux decrypts natively, Argo CD through plugins | Key distribution, rotation, and backup of the decryption key |
| **Sealed Secrets** | Encrypted with a public key; only the in-cluster controller can decrypt | **Back up the controller's private key**, or a rebuilt cluster cannot decrypt anything |

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: shop-db
  namespace: shop-prod
spec:
  refreshInterval: 1h
  secretStoreRef:
    kind: ClusterSecretStore
    name: aws-secrets-manager
  target:
    name: shop-db                # the Kubernetes Secret to create
  data:
    - secretKey: DATABASE_PASSWORD
      remoteRef:
        key: prod/shop/db
        property: password
```

(The External Secrets API version depends on your installed release; check its documentation.) Chapter 60 covers these tools in depth.

## 12. Promotion between environments

**The goal:** move a tested artifact from dev to staging to production with a small, reviewable change at each step.

```mermaid
flowchart LR
  A[CI builds digest sha256:abc] --> B[PR: set dev digest] --> C[dev synced and tested]
  C --> D[PR: set staging digest] --> E[staging tests pass]
  E --> F[PR: set prod digest] --> G[prod canary and rollout]
```

- Each promotion is a pull request changing the digest (and any configuration) in the next environment's folder.
- Gates between steps: tests in the previous environment passed, approvals for production, change windows.
- Bots or CI jobs create the pull requests; dedicated promotion tools (for example Kargo) orchestrate multi-stage promotions on top of GitOps.
- Progressive delivery inside each environment (canary, chapter 14) works alongside GitOps: the GitOps controller applies a Rollout, and the rollout controller manages traffic.

## 13. Drift, manual changes, and emergencies

**Drift** is any difference between Git and the cluster: someone ran `kubectl edit`, an operator changed a field, a mutating webhook added defaults.

| Kind of drift | What to do |
|---|---|
| Accidental manual change | Let self-heal revert it, and find out why someone needed to make it |
| Field legitimately managed by another controller (HPA replicas, injected sidecars) | Tell the GitOps tool to ignore it (`ignoreDifferences`), or remove the field from Git, or use server-side apply field ownership |
| Defaults added by the API server | Usually handled by normalization; otherwise ignore the specific fields |
| Emergency fix during an incident | See below |

**Emergency changes.** During an incident, the fastest safe path is usually still Git: a small pull request, fast-tracked review, merge, `argocd app sync` or `flux reconcile`. If that is too slow:
1. Pause reconciliation for that application only (`argocd app set APP --sync-policy none` or `flux suspend kustomization NAME`).
2. Make the manual change and record it in the incident timeline.
3. Commit the same change to Git as soon as possible.
4. Resume reconciliation and confirm the application is Synced.

Fighting a self-healing controller (making a manual change that it immediately reverts, over and over) wastes critical minutes. Know which controller owns the resource before touching it. And remember: a bad desired state will be re-applied faithfully, so stopping reconciliation is a valid incident-response action.

## 14. How reconciliation works at scale (advanced)

- **Rendering cost.** Every refresh renders manifests (Helm templating, Kustomize builds). Argo CD caches renders per commit in the repo-server; large monorepos and heavy Helm charts make repo-servers the bottleneck. Scale repo-servers horizontally and keep sources small.
- **Polling versus webhooks.** Controllers poll sources periodically (Argo CD every few minutes by default; Flux per object `interval`). Configure Git webhooks for near-instant syncs and keep polling as a safety net.
- **Diffing and normalization.** Comparing desired and live objects must ignore fields the API server or other controllers set. Server-side apply makes this more accurate, because the API server tracks which manager owns each field.
- **Sharding.** One Argo CD instance managing hundreds of clusters can shard application controllers across replicas. Many organizations instead run one GitOps controller per cluster, which limits blast radius.
- **Resource exclusions.** Excluding high-churn kinds the GitOps tool does not manage (events, endpoints) reduces watch load.
- **OCI artifacts as sources.** CI can publish rendered or packaged configuration as a signed OCI artifact; the controller pulls it from a registry instead of Git. This decouples deployment from Git hosting availability and allows signature verification.

## 15. Securing GitOps (advanced)

The GitOps controller can change everything it manages, and the configuration repository decides what it changes. Protect both:

| Risk | Control |
|---|---|
| A malicious or mistaken commit deploys to production | Branch protection, required reviews, CODEOWNERS for production folders |
| Forged commits | Commit signing, with the controller verifying signatures (Flux supports verification for Git commits and OCI artifacts) |
| A tenant deploys outside its area | Argo CD AppProjects with restricted sources, destinations, and kinds; Flux tenants applying with their own service account (`spec.serviceAccountName`) |
| Controller compromise | Least-privilege permissions per tenant instead of cluster-admin everywhere; keep the controller patched |
| Stolen repository credentials | Read-only deploy keys or tokens, scoped per repository |
| Exposed admin UI | Single sign-on, no public exposure, disabled local admin |
| Secret leakage | External secret stores; never plain Secrets in Git (section 11) |

GitOps gives a good audit trail through Git history, but also log the controller's own actions (sync events, who triggered manual syncs).

## 16. Bootstrap and disaster recovery

### Bootstrapping a new cluster

```text
1. Create the cluster from infrastructure code (chapter 16)
2. Install the GitOps controller (flux bootstrap, or the Argo CD install manifests or chart)
3. Apply the root: one Application or Kustomization pointing at clusters/<name>/
4. Infrastructure syncs first: CRDs, operators, ingress, cert-manager, external-secrets
5. Applications sync after their dependencies are healthy (sync waves, dependsOn)
```

### Avoid circular dependencies

- The key that decrypts your SOPS secrets must not live only inside the cluster it is needed to rebuild. Keep it in a cloud KMS or a secret manager outside the cluster.
- The Git server, image registry, and secret store should not run only inside the cluster that GitOps is rebuilding.
- The Sealed Secrets private key must be backed up outside the cluster.

### Protect against accidental deletion

Pruning and Application finalizers can delete real resources, including stateful ones:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-options: Prune=false,Delete=false    # Argo CD: never prune or delete this
    kustomize.toolkit.fluxcd.io/prune: disabled                  # Flux: never prune this
```

Apply these to PersistentVolumeClaims, databases managed by operators, and namespaces holding data. Restoring manifests recreates objects; it does not bring back the data (back data up separately, chapter 47).

### Rehearse

Delete a non-production cluster and rebuild it from scratch. Measure the time until all applications are healthy, and list every manual step you needed. Each manual step is a gap in your recovery plan.

## 17. GitOps at scale (for senior engineers)

| Decision | Guidance |
|---|---|
| Fleet layout | One entry folder per cluster (`clusters/<name>/`) composing shared infrastructure and app sets; cluster labels drive what each cluster gets |
| Hub or per-cluster controllers | A central Argo CD gives one view but a large blast radius; per-cluster controllers (Flux or Argo CD) contain failures; many use per-cluster controllers plus central dashboards |
| Rolling out fleet-wide changes | Change add-on versions in waves: dev clusters, then one production region, then the rest (ApplicationSet progressive sync features or separate folders per wave) |
| Who approves what | CODEOWNERS: platform team for infrastructure folders, product teams for their app folders, both for production |
| Rendering | Consider committing rendered manifests (chapter 10) so reviews show exact changes |
| Observability | Alert on applications OutOfSync or Degraded for too long, sync failures, and reconciliation errors; dashboard of versions per cluster |
| Policies | Admission policies (chapter 24) still apply: GitOps decides *what* to apply, policies decide what is *allowed* |
| Adoption | Start with infrastructure add-ons and one team; publish templates and runbooks; measure lead time and change failure rate before and after |

## 18. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Application always OutOfSync | A webhook or controller changes fields after apply (defaults, injected sidecars, HPA replicas) | `argocd app diff` to see the field; `ignoreDifferences`; server-side apply; remove the field from Git |
| Sync fails: "could not find the requested resource" | A custom resource is applied before its CRD exists | Sync waves (CRDs first); `SkipDryRunOnMissingResource=true`; Flux `dependsOn` |
| Stuck in Progressing | Resources never become healthy, or a missing health check for a custom kind | Check the underlying resources; add a custom health check |
| Something was deleted unexpectedly | Prune removed resources missing from Git (a bad path, a renamed folder) | Restore from Git; add prune protection for important resources; review prune scope |
| `ComparisonError` / manifest generation failed | Repo-server cannot render: Helm dependency fetch, private repository credentials, a timeout, a plugin error | Repo-server logs; credentials; render locally with the same versions |
| Changes take minutes to appear | Polling interval, no webhook | Configure Git webhooks |
| Flux Kustomization not ready: "dependency not ready" | A `dependsOn` target is failing | Fix the dependency first (`flux get kustomizations`) |
| Flux HelmRelease: install retries exhausted | The chart fails to install or a hook fails | `flux events`; `helm history`; fix values; `flux reconcile helmrelease NAME --force` after fixing |
| SOPS decryption failed | The decryption key Secret is missing or wrong | Restore the key Secret; check `.sops.yaml` recipients |
| Manual fix keeps being reverted | Self-heal is on | Commit the fix to Git, or pause sync for the application during the emergency |
| An Application is stuck deleting | Its resources finalizer waits for resource deletion | Check which resources remain; remove the finalizer only if you intend to orphan them |

## 19. Practice labs

### Lab 1: drift and self-heal (basic)

Follow [Project 3](../../projects/03-gitops/README.md): point the sample Application at your fork, sync it, then scale the Deployment by hand (`kubectl scale`). Watch self-heal revert the change. Then change replicas in Git and watch the cluster follow.

### Lab 2: prune, and protecting what matters (intermediate)

Turn on `prune: true`, delete a ConfigMap from Git, and watch it disappear from the cluster. Add the `Prune=false` annotation to another ConfigMap, remove it from Git too, and confirm it survives (Argo CD reports it as requiring pruning).

### Lab 3: ordering with sync waves (intermediate)

Create a folder with a CRD (any small example CRD) at wave `-1` and a custom resource using it at wave `0`. Sync both from Git into a fresh namespace. Then remove the wave annotations and see the ordering problem on a fresh cluster.

### Lab 4: an ApplicationSet (intermediate)

Create three app folders under `apps/*/overlays/dev` and the git-directory ApplicationSet from section 7 (pointing at `dev`). Add a fourth folder and watch a new Application appear without touching Argo CD.

### Lab 5: Flux from scratch (advanced)

Install Flux in a kind cluster (`flux install`), create a `GitRepository` pointing to a public repository you control, and a `Kustomization` with `prune: true`, `wait: true`, and `dependsOn` on an infrastructure Kustomization. Use `flux get all`, `flux tree`, and `flux events` to follow what happens, then `flux suspend` and `flux resume` it.

### Lab 6: encrypted secrets with SOPS and age (advanced)

```bash
age-keygen -o age.key                                         # keep this file out of Git
export SOPS_AGE_RECIPIENTS=$(grep -o 'age1[0-9a-z]*' age.key)
kubectl create secret generic demo --from-literal=password=s3cr3t --dry-run=client -o yaml > secret.yaml
sops --encrypt --encrypted-regex '^(data|stringData)$' secret.yaml > secret.enc.yaml
cat secret.enc.yaml                                           # values are encrypted; safe to commit
kubectl create secret generic sops-age -n flux-system --from-file=age.agekey=age.key
```

Commit `secret.enc.yaml`, add `decryption` to your Flux Kustomization (section 9), and confirm the Secret appears in the cluster with the plain value. Then think through: where would you keep `age.key` so you can rebuild the cluster after losing it?

### Lab 7: rebuild a cluster from Git (senior)

Delete your lab cluster, recreate it, bootstrap the GitOps controller, and time how long it takes for every application to be healthy. Write down every manual step and propose how to remove each one.

## 20. Interview questions

<details><summary><b>1. (Basic) What is GitOps?</b></summary>

Managing systems by storing their declarative desired state in Git and having an agent in the environment continuously pull that state and reconcile reality to match. Changes happen through reviewed commits, giving an audit trail, easy configuration rollback, and drift correction. Running `kubectl apply` from CI is not GitOps, because nothing reconciles afterward.

</details>

<details><summary><b>2. (Basic) What is the difference between sync status and health status?</b></summary>

Sync status says whether the live resources match Git (Synced or OutOfSync). Health status says whether they actually work (Healthy, Progressing, Degraded). A synced application can be unhealthy (correct YAML, crashing pods), and a healthy one can be out of sync (a manual change).

</details>

<details><summary><b>3. (Basic) Why use folders instead of branches for environments?</b></summary>

Environment branches drift through cherry-picks and merges until the real differences are unknown. Folders on one branch make every difference visible in a diff, make promotion a small pull request, and avoid merge conflicts between environments.

</details>

<details><summary><b>4. (Intermediate) What do <code>prune</code> and <code>selfHeal</code> do in Argo CD, and what are the risks?</b></summary>

`prune` deletes resources that were removed from Git; a mistaken change can delete real resources, so protect stateful ones. `selfHeal` reverts manual changes to tracked fields; it can undo emergency fixes, so the team needs a procedure for incidents. Automated sync, prune, and self-heal are separate decisions.

</details>

<details><summary><b>5. (Intermediate) An operator patched production during an incident, but the fix disappeared. Why, and what should they have done?</b></summary>

The GitOps controller reconciled the resource back to the Git state (self-heal). They should commit the fix to Git through a fast-tracked review, or pause reconciliation for that application, make the change, record it, commit it to Git, and resume. First identify which controller owns the resource.

</details>

<details><summary><b>6. (Intermediate) How do you handle secrets with GitOps?</b></summary>

Never commit plain Secrets. Prefer External Secrets Operator, where Git holds references and values stay in a secret manager. Alternatively, commit values encrypted with SOPS or Sealed Secrets, and protect, back up, and rotate the decryption keys outside the cluster.

</details>

<details><summary><b>7. (Intermediate) How do you promote a release from staging to production with GitOps?</b></summary>

Open a pull request that changes the image digest (and any configuration) in the production folder to the version tested in staging, with required approvals and checks, then merge. The controller applies it, and a progressive delivery controller can manage the canary. Rollback is a revert of that pull request.

</details>

<details><summary><b>8. (Advanced) An Argo CD application is permanently OutOfSync. How do you debug it?</b></summary>

Run `argocd app diff` to find the differing fields. Usually a mutating webhook, the API server's defaults, or another controller (like an HPA) changes them after apply. Fix with `ignoreDifferences` for those fields, server-side apply, or by removing controller-owned fields from Git.

</details>

<details><summary><b>9. (Advanced) How do you make sure a cluster can be rebuilt from Git?</b></summary>

Keep everything declarative in Git (infrastructure add-ons, CRDs, applications), use a bootstrap entry point per cluster, keep decryption keys and secret stores outside the cluster, order dependencies with waves or `dependsOn`, back up data separately, and rehearse a full rebuild, timing it and eliminating manual steps.

</details>

<details><summary><b>10. (Advanced) How do you secure a GitOps setup?</b></summary>

Protect the configuration repository with reviews, CODEOWNERS, and optionally signed commits verified by the controller; scope the controller per tenant (AppProjects or per-tenant service accounts) instead of cluster-admin everywhere; use read-only repository credentials; put SSO in front of any UI; keep secrets in external stores; patch the controller; and audit both Git history and controller events.

</details>

<details><summary><b>11. (Advanced) Argo CD or Flux?</b></summary>

Argo CD offers a rich UI, Application and Project abstractions, and can manage many clusters from one place. Flux is a composable set of Kubernetes controllers with built-in image automation, native Helm releases, and RBAC-based multi-tenancy, usually installed per cluster. Choose by team preferences, multi-cluster model, and how developers will interact with deployments.

</details>

<details><summary><b>12. (Senior) How would you roll out a new version of an add-on (for example the ingress controller) to 40 clusters safely?</b></summary>

Change it in waves defined in Git: development clusters first, then one production region, then the rest, with health checks and bake time between waves, automated by ApplicationSet progressive syncs or per-wave folders. Watch sync and health status and error rates per cluster, and roll back with a Git revert if a wave fails.

</details>

## 21. Cheat sheet

| Argo CD | Command |
|---|---|
| List / details | `argocd app list` / `argocd app get APP` |
| Diff against Git | `argocd app diff APP` |
| Sync now | `argocd app sync APP` |
| History / temporary rollback | `argocd app history APP` / `argocd app rollback APP ID` |
| Pause automated sync | `argocd app set APP --sync-policy none` |
| Sync wave | annotation `argocd.argoproj.io/sync-wave: "-1"` |
| Hook | annotation `argocd.argoproj.io/hook: PreSync` |
| Never prune or delete | annotation `argocd.argoproj.io/sync-options: Prune=false,Delete=false` |

| Flux | Command |
|---|---|
| Install / bootstrap | `flux install` / `flux bootstrap github ...` |
| Everything and readiness | `flux get all -A` |
| Reconcile now | `flux reconcile kustomization NAME --with-source` |
| What a Kustomization manages | `flux tree kustomization NAME` |
| Events and errors | `flux events --for Kustomization/NAME` / `flux logs --level=error` |
| Pause / resume | `flux suspend kustomization NAME` / `flux resume kustomization NAME` |
| Never prune | annotation `kustomize.toolkit.fluxcd.io/prune: disabled` |

| Principle | Practice |
|---|---|
| Git is the source of truth | Change production with pull requests |
| Promote digests | One small diff per environment |
| Folders, not branches | Environments as directories on one branch |
| Secrets stay outside Git | External Secrets, or encryption with keys kept outside the cluster |
| Rebuild is a drill | Time it and remove manual steps |

## References

- [OpenGitOps principles](https://opengitops.dev/)
- [Argo CD documentation](https://argo-cd.readthedocs.io/en/stable/)
- [Argo CD: automated sync policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Argo CD: sync phases and waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/)
- [Argo CD: ApplicationSet](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)
- [Argo CD: security considerations](https://argo-cd.readthedocs.io/en/stable/operator-manual/security/)
- [Flux concepts](https://fluxcd.io/flux/concepts/)
- [Flux: Kustomization API](https://fluxcd.io/flux/components/kustomize/kustomizations/)
- [Flux: image update automation](https://fluxcd.io/flux/guides/image-update/)
- [Flux: managing secrets with SOPS](https://fluxcd.io/flux/guides/mozilla-sops/)
- [SOPS](https://getsops.io/docs/)
- [Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets)
- [External Secrets Operator](https://external-secrets.io/latest/)
- [Kargo documentation](https://docs.kargo.io/)

---

[Index](../../README.md) · [← 14 Release engineering](../14-release-engineering/README.md) · [16 Terraform and OpenTofu →](../16-terraform-opentofu-iac/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

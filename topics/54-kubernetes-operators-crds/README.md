# 54 · Kubernetes extensibility: CRDs, controllers, operators, and webhooks

[Index](../../README.md) · [← 53 Autoscaling](../53-autoscaling/README.md) · [55 Load balancers and proxies →](../55-load-balancers-proxies/README.md)

> **In short:** Kubernetes can be extended with your own resource types and controllers, so teams manage databases, certificates, backups, or tenants the same declarative way they manage Deployments. This chapter covers custom resource definitions (schemas, CEL validation, versions, status), the controller reconcile loop (level-triggered logic, idempotency, finalizers, conditions), building operators with common frameworks, choosing and running third-party operators, admission webhooks and built-in admission policies, operating controllers safely, platform APIs built on CRDs, and when not to build an operator.

**Before you start:** Kubernetes fundamentals (chapter 08, especially section 18 on how the API works) and production operations (chapter 09). Some Go or Python helps for section 4.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [09 Kubernetes production](../09-kubernetes-production/README.md) · [15 GitOps](../15-gitops/README.md) · [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [34 Platform engineering](../34-platform-engineering/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Optional | Using operators in your deployments |
| SRE | Useful | Operating operators and webhooks safely |
| Platform engineer | Core | Extending Kubernetes with your own APIs |

## Contents

- [1. Extending Kubernetes](#1-extending-kubernetes)
- [2. Custom Resource Definitions](#2-custom-resource-definitions)
- [3. The controller reconcile loop](#3-the-controller-reconcile-loop)
- [4. Building operators](#4-building-operators)
- [5. Choosing and running third-party operators](#5-choosing-and-running-third-party-operators)
- [6. Admission webhooks and built-in policies](#6-admission-webhooks-and-built-in-policies)
- [7. Operating controllers safely](#7-operating-controllers-safely)
- [8. Platform APIs built on CRDs](#8-platform-apis-built-on-crds)
- [9. Extending Kubernetes wisely (for senior engineers)](#9-extending-kubernetes-wisely-for-senior-engineers)
- [10. Troubleshooting guide](#10-troubleshooting-guide)
- [11. Practice labs](#11-practice-labs)
- [12. Interview questions](#12-interview-questions)
- [13. Cheat sheet](#13-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 explains why and how Kubernetes is extended. Section 2 covers CRDs. Section 3 covers the controller loop. Sections 4–5 cover building and choosing operators. Section 6 covers admission webhooks. Section 7 covers operating controllers. Section 8 covers platform APIs. Section 9 is for senior engineers. Sections 10–13 are for practice.

## 1. Extending Kubernetes

Kubernetes is a **declarative API with control loops**: you store desired state, and controllers keep reality matching it. You can use the same pattern for your own concepts.

| Extension point | What it adds | Example |
|---|---|---|
| Custom Resource Definition (CRD) | A new resource type stored by the API server | `Backup`, `Certificate`, `PostgresCluster` |
| Controller | A program that reconciles those resources | Creates CronJobs and cloud resources for each `Backup` |
| Operator | A controller that encodes operational knowledge of a specific system | Installs, upgrades, fails over, and backs up a database |
| Admission webhook or policy | Validates or changes objects as they are written | Rejects invalid `Backup` objects |
| API aggregation | A separate API server behind the Kubernetes API | The metrics API (`metrics.k8s.io`) |

Well-known operators and controllers: cert-manager (certificates), External Secrets Operator, the Prometheus Operator, CloudNativePG (PostgreSQL), Strimzi (Kafka), Crossplane (cloud resources), Argo CD and Flux (GitOps), Karpenter (nodes).

## 2. Custom Resource Definitions

A CRD defines a new resource: its group, names, scope, versions, and **schema**.

```yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: backups.platform.example.com
spec:
  group: platform.example.com
  scope: Namespaced
  names:
    plural: backups
    singular: backup
    kind: Backup
    shortNames: ["bk"]
  versions:
    - name: v1alpha1
      served: true
      storage: true
      subresources:
        status: {}
      additionalPrinterColumns:
        - name: Schedule
          type: string
          jsonPath: .spec.schedule
        - name: Ready
          type: string
          jsonPath: .status.conditions[?(@.type=="Ready")].status
        - name: Age
          type: date
          jsonPath: .metadata.creationTimestamp
      schema:
        openAPIV3Schema:
          type: object
          properties:
            spec:
              type: object
              required: ["database", "schedule", "retentionDays"]
              properties:
                database:
                  type: string
                  x-kubernetes-validations:
                    - rule: "self == oldSelf"
                      message: "database is immutable; create a new Backup instead"
                schedule:
                  type: string
                  description: Cron schedule in UTC
                retentionDays:
                  type: integer
                  minimum: 1
                  maximum: 3650
                storageClass:
                  type: string
                  enum: ["standard", "archive"]
                  default: standard
              x-kubernetes-validations:
                - rule: "!has(self.storageClass) || self.storageClass != 'archive' || self.retentionDays >= 90"
                  message: "archive storage requires retentionDays of at least 90"
            status:
              type: object
              properties:
                observedGeneration:
                  type: integer
                lastSuccessfulBackup:
                  type: string
                  format: date-time
                conditions:
                  type: array
                  items:
                    type: object
                    required: ["type", "status"]
                    properties:
                      type: {type: string}
                      status: {type: string}
                      reason: {type: string}
                      message: {type: string}
                      lastTransitionTime: {type: string, format: date-time}
---
apiVersion: platform.example.com/v1alpha1
kind: Backup
metadata:
  name: orders-nightly
  namespace: shop
spec:
  database: orders-db
  schedule: "0 2 * * *"
  retentionDays: 35
```

| Feature | Why it matters |
|---|---|
| Structural OpenAPI schema | The API server validates types, required fields, enums, and ranges, and prunes unknown fields |
| CEL validation rules (`x-kubernetes-validations`) | Cross-field rules and **transition rules** (`self == oldSelf` makes a field immutable) without a webhook |
| Defaults | Values filled in by the API server (`storageClass: standard`) |
| Status subresource | `spec` (desired, written by users) and `status` (observed, written by the controller) are updated separately with separate permissions |
| Printer columns | Useful `kubectl get backups` output |
| Scale subresource | Lets HPA and `kubectl scale` work on the custom resource |

### Versions and conversion

APIs evolve: `v1alpha1` → `v1beta1` → `v1`. A CRD can **serve** several versions but **stores** one. If schemas differ, a **conversion webhook** translates between versions. Plan versioning like any public API: add optional fields compatibly; introduce a new version for breaking changes; migrate stored objects before removing an old version (storage version migration).

**Deleting a CRD deletes every object of that type**, cluster-wide. Protect CRDs from accidental deletion (GitOps prune settings, RBAC, admission policies).

## 3. The controller reconcile loop

```mermaid
flowchart LR
  W[Watch: informer caches resources and owned objects] --> Q[Work queue: object keys]
  Q --> R[Reconcile one object]
  R --> O[Observe desired spec and actual state]
  O --> D{Different?}
  D -->|yes| A[Act: create, update, delete owned resources or external systems]
  D -->|no| S[Update status and conditions]
  A --> S
  S -->|error or periodic resync| Q
```

### Principles

| Principle | Meaning |
|---|---|
| **Level-triggered** | Reconcile looks at the **current** desired and actual state, not at what event happened. Missed or duplicate events do not matter; the next reconcile fixes everything |
| **Idempotent** | Running reconcile twice does no harm: "create if missing, update if different" |
| **One object per reconcile** | The work queue deduplicates keys; many events become one reconcile |
| **Status reports reality** | `status.conditions` (for example `Ready`, `Progressing`, `Degraded`) and `observedGeneration` (which spec version the status describes) |
| **Owner references** | Resources a controller creates point to their owner; Kubernetes garbage-collects them when the owner is deleted |
| **Finalizers** | Block deletion until the controller cleans up things outside Kubernetes (cloud resources, external records) |
| **Requeue with backoff** | Errors retry with exponential backoff instead of hot-looping |
| **Leader election** | Several replicas for availability; only one reconciles at a time |

### A reconcile loop in miniature

```python
"""A controller's reconcile loop in miniature: level-triggered, idempotent, with a finalizer.

The "custom resources" are Bucket objects; the controller makes the outside world (a fake
storage service) match their spec and reports status. No cluster needed.
"""
api = {}          # name -> custom resource (what users declared)
world = {}        # name -> actual bucket in the fake external service
calls = []        # external API calls the controller made


def external_create(name, versioning):
    calls.append(f"create {name}")
    world[name] = {"versioning": versioning}


def external_update(name, versioning):
    calls.append(f"update {name}")
    world[name]["versioning"] = versioning


def external_delete(name):
    calls.append(f"delete {name}")
    world.pop(name, None)


def reconcile(name):
    """Compare desired and actual state and fix the difference. Safe to run any number of times."""
    obj = api.get(name)
    if obj is None:
        return                                            # already gone: nothing to do
    if obj.get("deleting"):
        if "cleanup" in obj["finalizers"]:
            external_delete(name)                         # clean up outside resources first
            obj["finalizers"].remove("cleanup")
        if not obj["finalizers"]:
            del api[name]                                 # now the API server may remove it
        return
    if "cleanup" not in obj["finalizers"]:
        obj["finalizers"].append("cleanup")               # add before creating anything outside
    desired = obj["spec"]["versioning"]
    if name not in world:
        external_create(name, desired)
    elif world[name]["versioning"] != desired:
        external_update(name, desired)
    obj["status"] = {"observedGeneration": obj["generation"],
                     "conditions": [{"type": "Ready", "status": "True"}]}


api["logs"] = {"spec": {"versioning": False}, "generation": 1, "finalizers": [], "status": {}}
for _ in range(3):                    # duplicate events: no duplicate side effects
    reconcile("logs")
api["logs"]["spec"]["versioning"] = True
api["logs"]["generation"] = 2         # the event for this change is lost...
world["logs"]["versioning"] = False   # ...and someone changes the bucket by hand (drift)
reconcile("logs")                     # the periodic resync still converges: level-triggered
api["logs"]["deleting"] = True        # user deletes the object
reconcile("logs")

print("external calls:", calls)
print("bucket left in the outside world:", world)
print("object left in the API:", api)
assert calls == ["create logs", "update logs", "delete logs"], calls
```

Three reconciles of the same object create the bucket once; a lost event plus manual drift is still corrected; deletion waits for the finalizer to clean up the external bucket. **The outside world ends up exactly as declared, whatever happened to the events.**

## 4. Building operators

| Framework | Language | Notes |
|---|---|---|
| Kubebuilder and controller-runtime | Go | The most common foundation; scaffolding, CRD generation, webhooks, testing helpers (envtest) |
| Operator SDK | Go, Ansible, Helm | Builds on controller-runtime; Ansible- and Helm-based operators for simpler cases |
| kopf | Python | Quick to write; good for platform automation |
| Java Operator SDK | Java | For JVM teams |
| Crossplane compositions, kro | Declarative (no code) | Compose existing resources into higher-level APIs (section 8) |

```python
"""A minimal operator with kopf (Python). Run against a test cluster: kopf run backup_operator.py"""
import kopf


@kopf.on.create("backups.platform.example.com")
@kopf.on.update("backups.platform.example.com")
def ensure_backup_job(spec, name, namespace, logger, **_):
    # Create or update a CronJob that runs the backup tool for spec["database"] (idempotently).
    logger.info("reconciling backup %s/%s for database %s", namespace, name, spec["database"])
    return {"observedSchedule": spec["schedule"]}          # kopf stores this in the status


@kopf.on.delete("backups.platform.example.com")
def cleanup(name, namespace, logger, **_):
    # kopf adds a finalizer automatically, so this runs before the object disappears.
    logger.info("removing schedules for %s/%s; stored backups follow their retention", namespace, name)
```

### Operator maturity

The Operator Framework describes capability levels:

| Level | Capability |
|---|---|
| 1. Basic install | Deploys the application from a custom resource |
| 2. Seamless upgrades | Upgrades the application (and itself) safely |
| 3. Full lifecycle | Backups, restores, failure recovery |
| 4. Deep insights | Metrics, alerts, and logs for the managed application |
| 5. Auto pilot | Automatic tuning, scaling, and healing |

### Testing controllers

- **Unit tests** for reconcile logic with fake clients.
- **Integration tests** against a real API server (controller-runtime's envtest, or kind clusters).
- **End-to-end tests** for upgrades: old controller version → new version with existing objects; CRD version migrations.
- **Chaos**: kill the controller mid-reconcile and verify it recovers (idempotency).

## 5. Choosing and running third-party operators

An operator runs with significant permissions and manages critical systems. Evaluate it like a dependency you will operate for years.

| Question | Why |
|---|---|
| Who maintains it, how active is it, and is there commercial support? | You depend on fixes and upgrades |
| What maturity level does it reach (section 4)? | Whether backups, upgrades, and failover are actually automated |
| What RBAC does it need? Cluster-wide or namespace-scoped? | Cluster-wide write access to Secrets or pods is a large blast radius |
| How are CRD upgrades handled? | CRDs are cluster-scoped and shared; upgrade them before controllers; Helm does not upgrade CRDs in its `crds/` directory |
| Does it run highly available, with resource requests and limits? | A crashed operator stops reconciliation (existing workloads usually keep running) |
| What happens to managed workloads if the operator is removed? | Some delete what they manage |
| How do you back up its custom resources and their data? | GitOps for the resources; the operator's own backup features for data (chapter 47) |

## 6. Admission webhooks and built-in policies

Admission happens on every create, update, and delete, in this order:

```text
request → authentication → authorization → mutating admission (policies and webhooks)
        → schema validation → validating admission (policies and webhooks) → stored in etcd
```

| Mechanism | Use |
|---|---|
| CRD schema and CEL rules (section 2) | Validation for your own resources, no extra service |
| ValidatingAdmissionPolicy and MutatingAdmissionPolicy (CEL, built into the API server) | Cluster-wide rules without running a webhook (chapter 52) |
| Validating webhook | Complex validation that needs external data or code |
| Mutating webhook | Defaults and injection (for example sidecars, labels) |

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingWebhookConfiguration
metadata:
  name: backup-validator
  annotations:
    cert-manager.io/inject-ca-from: platform-system/backup-webhook-cert   # cert-manager injects the CA
webhooks:
  - name: backups.validate.platform.example.com
    admissionReviewVersions: ["v1"]
    sideEffects: None
    failurePolicy: Fail
    timeoutSeconds: 5
    clientConfig:
      service:
        name: backup-webhook
        namespace: platform-system
        path: /validate-backup
        port: 443
    rules:
      - apiGroups: ["platform.example.com"]
        apiVersions: ["v1alpha1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["backups"]
    namespaceSelector:
      matchExpressions:
        - key: kubernetes.io/metadata.name
          operator: NotIn
          values: ["kube-system", "platform-system"]
```

### Webhook safety rules

| Rule | Why |
|---|---|
| Scope narrowly (specific resources, operations, namespaces) | Fewer requests pass through it; less blast radius |
| Exclude system namespaces and the webhook's own namespace | Otherwise the webhook can block its own recovery |
| Short `timeoutSeconds` | Slow webhooks slow every matching request |
| Choose `failurePolicy` deliberately | `Fail` blocks writes when the webhook is down; `Ignore` lets unchecked objects through |
| Several replicas, a PodDisruptionBudget, and priority | A down webhook with `Fail` stops deployments cluster-wide |
| Automated TLS certificates (cert-manager) with expiry monitoring | Expired webhook certificates break the API path (chapter 60) |
| No side effects in validation (`sideEffects: None`) | Dry runs and retries must be safe |
| Prefer CEL policies where they suffice | No service to run, scale, or secure |

## 7. Operating controllers safely

| Area | Practice |
|---|---|
| RBAC | Least privilege; namespace-scoped where possible; separate permissions for `status` (chapter 52) |
| Resources | Requests and limits; memory grows with the number of watched objects (informer caches) |
| Watch scope | Filter what the controller caches (labels, namespaces) on large clusters |
| Availability | Two or more replicas with leader election; PDBs |
| Metrics | Reconcile rate, errors, duration, work queue depth and latency (controller-runtime exposes these), plus custom resource conditions |
| Alerts | Sustained reconcile errors, growing queue depth, resources not `Ready` for too long |
| API load | Avoid hot loops: do not update status when nothing changed (status writes trigger new events); use rate-limited requeues |
| Field ownership | Use server-side apply with a field manager; two controllers writing the same field fight endlessly |
| Upgrades | CRDs first, then controllers; test with existing objects; read release notes for API changes |
| Finalizers | If the controller is gone, objects with its finalizers never finish deleting; namespaces get stuck `Terminating` |

```bash
# Why is this namespace stuck terminating? Find objects that still have finalizers.
kubectl api-resources --verbs=list --namespaced -o name \
  | xargs -n 1 kubectl get -n stuck-ns --ignore-not-found -o name 2>/dev/null
kubectl get backup orders-nightly -n shop -o jsonpath='{.metadata.finalizers}'
# Remove a finalizer by hand ONLY after confirming the external cleanup happened or is unnecessary:
# kubectl patch backup orders-nightly -n shop --type=merge -p '{"metadata":{"finalizers":[]}}'
```

## 8. Platform APIs built on CRDs

Platform teams use CRDs to offer **higher-level, self-service APIs** (chapter 34): a team writes a short `Database` or `Application` object, and controllers create everything behind it with the organization's defaults and guardrails.

| Approach | Notes |
|---|---|
| Custom operators | Full control; you own the code and its lifecycle |
| Crossplane | Compositions turn a custom API (for example `PostgresInstance`) into cloud resources through providers; reconciles continuously like other controllers |
| kro (Kube Resource Orchestrator) | Defines new APIs as graphs of existing Kubernetes resources, declaratively |
| Helm or Kustomize with GitOps | Templates without new APIs; simpler, but no continuous reconciliation of external resources (chapters 10 and 15) |

Design these APIs like products: small, stable `spec` fields that express intent ("size: medium", "backups: daily"), not every underlying setting; clear `status` conditions; versioning and deprecation plans.

## 9. Extending Kubernetes wisely (for senior engineers)

| Question | Guidance |
|---|---|
| Do we need an operator? | Not for a static install (Helm or Kustomize is enough), nor for a periodic task (a CronJob). Yes when continuous reconciliation of complex state or external systems is the core value |
| Build or adopt? | Adopt mature operators for common systems (databases, certificates, messaging); build only for your organization's own concepts |
| API design | Spec for intent, status for observation, conditions with reasons, `observedGeneration`, compatible evolution |
| Ownership | An operator is a product: on-call, upgrades, security patches, documentation, and support for its users |
| Blast radius | Namespace scoping, careful RBAC, staged rollouts of controller versions, admission safety rules |
| Fleet consistency | The same operator versions and CRDs across clusters, managed through GitOps |

## 10. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Custom resource created but nothing happens | Controller not running, lacks RBAC, watches other namespaces, or filters it out | Check controller pods, logs, and RBAC; check watch configuration |
| `status` never updates | Status subresource missing, RBAC lacks `status` permission, controller erroring | Enable the subresource; grant `<resource>/status`; read logs |
| Resource or namespace stuck deleting | Finalizer whose controller is down or failing cleanup | Restore the controller; fix the cleanup; remove the finalizer by hand only as a last resort |
| All deployments rejected cluster-wide | Admission webhook down or certificate expired, with `failurePolicy: Fail` | Restore the webhook or its certificate; narrow its scope; exclude system namespaces |
| Objects of a type cannot be read after an upgrade | Conversion webhook failing or a removed storage version | Fix the conversion webhook; migrate storage versions before removing versions |
| Controller uses lots of API server capacity | Hot loop (status updates on every reconcile), broad watches, no rate limits | Update only on change; filter watches; rate-limited requeues |
| Two tools keep changing the same field | Competing controllers or GitOps versus an operator | Clear field ownership; server-side apply; ignore operator-managed fields in GitOps |
| `kubectl apply` rejected with a validation error | CRD schema or CEL rule | Read the message; fix the object or the rule |

## 11. Practice labs

### Lab 1: the reconcile loop (basic)

Run the reconcile simulation in section 3. Add a second field (`retentionDays`) that needs an external update, and a failure in `external_update` on the first try; make reconcile retry with backoff and confirm the final state is still correct.

### Lab 2: a CRD with validation (basic)

Apply the `Backup` CRD from section 2 to a kind cluster. Create valid and invalid objects (archive with 30 days of retention, a changed `database`) and read the validation messages. Check the printer columns with `kubectl get bk -A`.

### Lab 3: a kopf operator (intermediate)

Extend the kopf example so each `Backup` creates or updates a CronJob (with an owner reference) and writes a `Ready` condition. Delete the `Backup` and confirm the CronJob is garbage-collected.

### Lab 4: finalizers (intermediate)

Add a finalizer to a `Backup` by hand, stop the operator, delete the object, and observe it stuck in deletion. Restart the operator (or remove the finalizer after "verifying" cleanup) and explain why removing finalizers by hand is risky.

### Lab 5: webhook failure (intermediate)

Deploy a simple validating webhook for `Backup` objects with `failurePolicy: Fail`, then scale it to zero and try to create objects. Add the namespace exclusions from section 6, compare `Fail` and `Ignore`, and replace the webhook with a CEL rule where possible.

### Lab 6: a third-party operator (advanced)

Install cert-manager or CloudNativePG in kind. Review its RBAC, CRDs, and resource usage; create a managed resource; then simulate an operator outage and an operator upgrade. Write the operational runbook for it.

### Lab 7: a platform API (advanced)

With Crossplane (or kro), define a small `Database` API that creates the resources a team needs (for example a database in a local provider or a StatefulSet plus Secret). Expose only a few intent-level fields and report status.

### Lab 8: build-or-adopt decision (senior)

Your organization wants a "Tenant" API that creates namespaces, RBAC, quotas, policies, and cloud accounts. Compare building an operator, using Crossplane or kro, and using templates with GitOps. Decide, with ownership, support, and migration plans.

## 12. Interview questions

<details><summary><b>1. (Basic) What is an operator?</b></summary>

A controller that manages a specific application through custom resources, encoding operational knowledge (install, upgrade, backup, failover) as continuous reconciliation, so users declare what they want and the operator keeps it true.

</details>

<details><summary><b>2. (Basic) What does "level-triggered" mean for controllers?</b></summary>

Reconcile acts on the current desired and actual state rather than on individual events. Missed, duplicated, or reordered events do not matter, because each reconcile computes and fixes the full difference.

</details>

<details><summary><b>3. (Intermediate) What are finalizers, and what can go wrong with them?</b></summary>

Entries on an object that block its deletion until a controller removes them, typically after cleaning up external resources. If the controller is gone or failing, objects (and their namespaces) stay stuck terminating; removing finalizers by hand can leave orphaned external resources.

</details>

<details><summary><b>4. (Intermediate) Why separate spec and status, and what is observedGeneration?</b></summary>

Spec is desired state written by users; status is observed state written by the controller, through a separate subresource with separate permissions. `observedGeneration` records which spec version the status describes, so clients can tell whether the controller has processed the latest change.

</details>

<details><summary><b>5. (Intermediate) How do you validate custom resources without writing a webhook?</b></summary>

Use the CRD's structural OpenAPI schema (types, required fields, enums, ranges, defaults) and CEL validation rules, including transition rules such as `self == oldSelf` for immutable fields. Built-in admission policies cover cross-resource rules.

</details>

<details><summary><b>6. (Advanced) What makes admission webhooks dangerous, and how do you operate them safely?</b></summary>

Every matching API request depends on them: if they are slow, down, or have expired certificates with `failurePolicy: Fail`, writes stop across the cluster. Scope them narrowly, exclude system namespaces, keep timeouts short, run several replicas with PDBs, automate certificates, and prefer CEL policies when possible.

</details>

<details><summary><b>7. (Advanced) What should you check before adopting a third-party operator?</b></summary>

Maintainers and support, maturity level, RBAC scope, CRD upgrade process, high availability and resource needs, behavior if the operator is removed, and how its resources and data are backed up and restored.

</details>

<details><summary><b>8. (Senior) When should you not build an operator?</b></summary>

When the problem is a static installation (Helm or Kustomize with GitOps is enough), a periodic task (a CronJob), or a common system with a mature operator available. Build one when continuous reconciliation of your organization's own concepts is the core value and you can own it as a product.

</details>

## 13. Cheat sheet

| Topic | Remember |
|---|---|
| CRD | Group, names, scope, versions; one storage version; structural schema |
| Validation | Schema + CEL rules (`self == oldSelf` for immutability) |
| Spec and status | Users write spec; controllers write status; conditions + `observedGeneration` |
| Reconcile | Level-triggered, idempotent, one object at a time, backoff on errors |
| Ownership | Owner references for garbage collection; finalizers for external cleanup |
| Deleting a CRD | Deletes all its objects |
| Webhooks | Narrow scope, exclude system namespaces, short timeouts, HA, cert automation |
| Operations | RBAC, limits, leader election, metrics, no hot loops, CRDs upgraded first |

| Command | Purpose |
|---|---|
| `kubectl get crd` | Installed custom resource types |
| `kubectl explain backup.spec` | Schema documentation from the CRD |
| `kubectl get bk -A` | Custom resources with printer columns |
| `kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations` | Webhooks on the API path |
| `kubectl get OBJECT -o jsonpath='{.metadata.finalizers}'` | Finalizers blocking deletion |

## References

- [Kubernetes: custom resources](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/)
- [Kubernetes: extend the API with CustomResourceDefinitions](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/)
- [Kubernetes: operator pattern](https://kubernetes.io/docs/concepts/extend-kubernetes/operator/)
- [Kubernetes: dynamic admission control](https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/)
- [Kubernetes: finalizers](https://kubernetes.io/docs/concepts/overview/working-with-objects/finalizers/)
- [The Kubebuilder book](https://book.kubebuilder.io/)
- [Operator SDK: capability levels](https://sdk.operatorframework.io/docs/overview/operator-capabilities/)
- [kopf documentation](https://kopf.readthedocs.io/)
- [Crossplane documentation](https://docs.crossplane.io/)
- [kro documentation](https://kro.run/docs/overview)

---

[Index](../../README.md) · [← 53 Autoscaling](../53-autoscaling/README.md) · [55 Load balancers and proxies →](../55-load-balancers-proxies/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

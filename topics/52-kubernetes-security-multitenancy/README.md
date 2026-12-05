# 52 · Kubernetes security, RBAC, and multi-tenancy

[Index](../../README.md) · [← 51 Kubernetes networking](../51-kubernetes-networking/README.md) · [53 Autoscaling →](../53-autoscaling/README.md)

> **In short:** Kubernetes security means controlling who can use the API, what workloads may do, and how tenants are kept apart. This chapter covers the cluster threat model, authentication, RBAC in depth (including dangerous permissions), service accounts and workload identity, Pod Security Standards and security contexts, admission policies with CEL, Secrets, image policy, node and runtime security, control plane hardening and audit logs, multi-tenancy models with quotas and isolation, and how to roll out security controls without breaking teams.

**Before you start:** Kubernetes fundamentals (chapter 08) and production operations (chapter 09). IAM and secrets (chapter 22) and policy as code (chapter 24) help.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [09 Kubernetes production](../09-kubernetes-production/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [34 Platform engineering](../34-platform-engineering/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [54 Operators and CRDs](../54-kubernetes-operators-crds/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md) · [60 PKI and secrets platforms](../60-pki-certificates-secrets-platforms/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Secure workloads and RBAC for your services |
| SRE | Useful | Security failures that cause incidents |
| Platform engineer | Core | Multi-tenancy, RBAC, and secure defaults for every team |

## Contents

- [1. The threat model](#1-the-threat-model)
- [2. Authentication: who is calling the API?](#2-authentication-who-is-calling-the-api)
- [3. RBAC in depth](#3-rbac-in-depth)
- [4. Service accounts and workload identity](#4-service-accounts-and-workload-identity)
- [5. Pod security](#5-pod-security)
- [6. Admission policies](#6-admission-policies)
- [7. Secrets](#7-secrets)
- [8. Images and the supply chain at admission](#8-images-and-the-supply-chain-at-admission)
- [9. Node and runtime security](#9-node-and-runtime-security)
- [10. Control plane hardening and audit logs](#10-control-plane-hardening-and-audit-logs)
- [11. Multi-tenancy](#11-multi-tenancy)
- [12. Detection and response](#12-detection-and-response)
- [13. Securing Kubernetes as a platform (for senior engineers)](#13-securing-kubernetes-as-a-platform-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 is the threat model. Sections 2–4 cover authentication, RBAC, and service accounts. Sections 5–7 cover pod security, admission policies, and Secrets. Sections 8–10 cover images, nodes, and the control plane. Section 11 covers multi-tenancy. Section 12 covers detection and audit. Section 13 is for senior engineers. Sections 14–17 are for practice.

## 1. The threat model

Think in layers, from the outside in: the **cloud** account, the **cluster**, the **container**, and the **code**. Weakness in an outer layer undermines everything inside it.

| Attack path | Example | Main controls |
|---|---|---|
| Stolen or over-privileged credentials | A CI token with cluster-admin leaks | Least-privilege RBAC, short-lived credentials, OIDC, audit logs |
| Compromised application pod | An attacker exploits a web app vulnerability | Restricted pod security, no service account token, NetworkPolicy, read-only file system |
| Pod to cluster | The pod's service account can create pods or read Secrets | Minimal RBAC for service accounts; no token when not needed |
| Container to node | Privileged pod, host mounts, kernel exploit | Pod Security Standards, seccomp, user namespaces, sandboxed runtimes |
| Node to cloud | Pod reads node credentials from the instance metadata endpoint | Block metadata access, workload identity instead of node roles |
| Supply chain | Malicious or vulnerable image | Trusted registries, signatures, scanning (chapter 23) |
| Exposed control plane or tools | Public API server, unauthenticated dashboards | Private endpoints, authentication everywhere |
| Neighbors | One tenant reads or starves another | Namespaces, RBAC, quotas, NetworkPolicy, node isolation |

## 2. Authentication: who is calling the API?

Kubernetes has no user database. Every request is authenticated by one of these:

| Method | Use |
|---|---|
| OIDC tokens from your identity provider | Humans, with groups from the identity provider; short-lived |
| Cloud IAM integration | Managed clusters map cloud identities to Kubernetes (for example EKS access entries, GKE IAM, AKS with Microsoft Entra ID) |
| Service account tokens | Workloads inside the cluster; short-lived, audience-bound projected tokens |
| Client certificates | Cluster components; avoid for humans (hard to revoke) |

**Avoid static, long-lived credentials** for people and CI: use OIDC and workload identity federation (chapters 13 and 22). Keep one break-glass admin path, stored securely and alerted on when used.

## 3. RBAC in depth

**Authorization** decides what an authenticated identity may do. RBAC grants permissions; there are no deny rules.

| Object | Scope | Contains |
|---|---|---|
| `Role` | One namespace | Rules: API groups, resources, verbs |
| `ClusterRole` | Cluster-wide, or reusable in namespaces | Same, plus cluster-scoped resources |
| `RoleBinding` | One namespace | Grants a Role or ClusterRole to users, groups, or service accounts **in that namespace** |
| `ClusterRoleBinding` | Whole cluster | Grants a ClusterRole everywhere |

| Verb | Meaning |
|---|---|
| `get`, `list`, `watch` | Read one, read many, stream changes |
| `create`, `update`, `patch`, `delete`, `deletecollection` | Change |
| `escalate`, `bind`, `impersonate` | Special verbs that bypass normal protections |

Subresources need their own rules: `pods/log`, `pods/exec`, `pods/portforward`, `deployments/scale`, `serviceaccounts/token`.

### Granting a team access to its namespace

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: team-a-developers
  namespace: team-a
subjects:
  - kind: Group
    name: team-a-developers        # group claim from the identity provider
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: ClusterRole
  name: edit                       # built-in; note that edit can read and change Secrets
  apiGroup: rbac.authorization.k8s.io
```

Built-in roles: `view` (read most objects, **not** Secrets), `edit` (change most objects, **including** reading Secrets), `admin` (edit plus Roles and RoleBindings in the namespace), `cluster-admin` (everything). Bind them to **groups**, not individuals, and per namespace.

### Permissions that are more powerful than they look

| Permission | Why it is dangerous |
|---|---|
| `list` or `watch` on Secrets | Returns the full Secret values, not just names |
| `create` on pods (or on Deployments, Jobs, and other workloads) | Lets you run any image as **any service account in the namespace** and mount its Secrets |
| `create` on `pods/exec` | Run commands inside other people's containers |
| `escalate`, `bind` | Grant permissions you do not have |
| `impersonate` | Act as any user or group |
| `create` on `serviceaccounts/token` | Mint tokens for other identities |
| `nodes/proxy` | Talk to kubelets directly |
| Write access to admission webhook configurations | Intercept or change every object |
| `*` in verbs or resources | Effectively admin within the scope |

```python
"""Flag risky permissions in Kubernetes Roles and ClusterRoles (a review aid, not a full audit).

Usage: python3 rbac_risk.py roles.yaml     (or run without arguments for the built-in example)
Export real roles with: kubectl get clusterroles,roles -A -o yaml > roles.yaml
"""
import sys

import yaml

RISKS = [  # (resource, verbs, why it matters)
    ("secrets", {"get", "list", "watch"}, "reads secrets (list and watch return their values too)"),
    ("pods/exec", {"create"}, "runs commands inside other workloads' containers"),
    ("pods", {"create"}, "can start pods that mount any service account or secret in the namespace"),
    ("deployments", {"create", "update", "patch"}, "can change workloads, and so run any code as them"),
    ("serviceaccounts/token", {"create"}, "mints tokens for other service accounts"),
    ("rolebindings", {"create", "update", "patch"}, "can grant permissions (limited by escalation checks)"),
    ("clusterrolebindings", {"create", "update", "patch"}, "can grant cluster-wide permissions"),
    ("nodes/proxy", {"get", "create"}, "talks to kubelets directly, bypassing much of the API's control"),
    ("mutatingwebhookconfigurations", {"create", "update", "patch"}, "can intercept and change every object"),
    ("persistentvolumes", {"create"}, "can create hostPath volumes that expose node files"),
]
SPECIAL_VERBS = {"escalate", "bind", "impersonate"}

EXAMPLE = """
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: {name: ci-deployer}
rules:
  - apiGroups: ["apps"]
    resources: ["deployments"]
    verbs: ["get", "list", "update", "patch"]
  - apiGroups: [""]
    resources: ["secrets"]
    verbs: ["list"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: support-debug, namespace: shop}
rules:
  - apiGroups: [""]
    resources: ["pods", "pods/log"]
    verbs: ["get", "list"]
  - apiGroups: [""]
    resources: ["pods/exec"]
    verbs: ["create"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: {name: helpful-operator}
rules:
  - apiGroups: ["*"]
    resources: ["*"]
    verbs: ["*"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: {name: read-only-viewer}
rules:
  - apiGroups: ["", "apps"]
    resources: ["pods", "services", "deployments"]
    verbs: ["get", "list", "watch"]
"""


def findings(role):
    for rule in role.get("rules") or []:
        resources, verbs = set(rule.get("resources", [])), set(rule.get("verbs", []))
        if "*" in verbs or "*" in resources:
            yield "wildcard verbs or resources: effectively admin within its scope"
            continue
        for special in sorted(verbs & SPECIAL_VERBS):
            yield f"verb '{special}' can bypass RBAC escalation protection"
        for resource, risky_verbs, why in RISKS:
            hit = verbs & risky_verbs
            if resource in resources and hit:
                yield f"{'/'.join(sorted(hit))} {resource}: {why}"


source = open(sys.argv[1]).read() if len(sys.argv) > 1 else EXAMPLE
documents = [d for d in yaml.safe_load_all(source) if d]
roles = [item for d in documents for item in (d.get("items") or [d])]
for role in roles:
    meta = role.get("metadata", {})
    name = f"{role.get('kind')} {meta.get('namespace', '') + '/' if meta.get('namespace') else ''}{meta.get('name')}"
    problems = list(findings(role))
    print(f"{name}: {'OK' if not problems else 'needs review'}")
    for problem in problems:
        print(f"  - {problem}")
```

The "deployer" that can patch Deployments can run any code as those workloads and also list Secrets; the "support" role can exec into every pod in the namespace; the "helpful operator" is a cluster admin in disguise. Only the viewer is safe.

```bash
# What can I do? What can someone else do?
kubectl auth can-i create pods -n team-a
kubectl auth can-i --list -n team-a --as=system:serviceaccount:team-a:api
kubectl auth can-i get secrets -n team-a --as=jane@example.com --as-group=team-a-developers
```

## 4. Service accounts and workload identity

Every pod runs as a **service account**. Its token lets the pod call the Kubernetes API with that account's permissions.

| Practice | Why |
|---|---|
| One service account per workload | Permissions and audit logs per application |
| `automountServiceAccountToken: false` unless the app calls the API | A stolen token is useless if there is none |
| Minimal RBAC for service accounts that need the API | A compromised pod gets little |
| Projected, short-lived, audience-bound tokens (the default for mounted tokens) | Tokens expire and cannot be replayed against other audiences |
| No long-lived token Secrets | Legacy token Secrets never expire; remove them |
| Workload identity for cloud access | Pods get cloud credentials for their own identity (EKS Pod Identity or IAM roles for service accounts, GKE Workload Identity Federation, Azure Workload Identity) instead of sharing the node's role (chapter 22) |

## 5. Pod security

### Pod Security Standards and Pod Security Admission

Kubernetes defines three **Pod Security Standards**:

| Level | Allows | Use |
|---|---|---|
| `privileged` | Everything | System components that truly need host access |
| `baseline` | Blocks known privilege escalations (privileged containers, host namespaces, hostPath, dangerous capabilities) | Minimum for ordinary workloads |
| `restricted` | Baseline plus hardening: non-root, no privilege escalation, dropped capabilities, seccomp | Target for application workloads |

The built-in **Pod Security Admission** controller enforces them per namespace through labels, in three modes: `enforce` (reject), `audit` (log), and `warn` (warn the user).

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: team-a
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/enforce-version: latest
    pod-security.kubernetes.io/warn: restricted
    pod-security.kubernetes.io/audit: restricted
```

### A workload that passes `restricted`

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: team-a
spec:
  replicas: 2
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      serviceAccountName: api
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        fsGroup: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: registry.example.com/team-a/api@sha256:REPLACE_WITH_DIGEST
          ports:
            - name: http
              containerPort: 8080
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          volumeMounts:
            - name: tmp
              mountPath: /tmp
      volumes:
        - name: tmp
          emptyDir: {}
```

| Setting | Protects against |
|---|---|
| `runAsNonRoot`, `runAsUser` | Root inside the container (which becomes more dangerous with any escape) |
| `allowPrivilegeEscalation: false` | setuid binaries gaining privileges |
| `capabilities.drop: ["ALL"]` | Kernel capabilities the app does not need |
| `readOnlyRootFilesystem: true` | Attackers writing tools or changing binaries; mount writable `emptyDir` volumes only where needed |
| `seccompProfile: RuntimeDefault` | Rarely needed, dangerous system calls |
| No `hostNetwork`, `hostPID`, `hostIPC`, `hostPath`, or `privileged` | Direct access to the node |
| AppArmor or SELinux profiles | Mandatory access control around the container |
| User namespaces (`hostUsers: false`, in recent versions with runtime support) | Root in the container maps to an unprivileged user on the node |

## 6. Admission policies

Admission control can reject or change objects before they are stored. Beyond Pod Security Admission:

| Mechanism | Notes |
|---|---|
| ValidatingAdmissionPolicy (built in, GA since 1.30) | Rules in CEL, evaluated inside the API server: no webhook to run or keep available |
| MutatingAdmissionPolicy (newer, check your version) | Built-in mutations with CEL |
| Kyverno, OPA Gatekeeper | Policy engines with rich libraries, mutation, generation, and reporting (chapter 24) |
| Image signature verification | Kyverno `verifyImages` or the Sigstore policy controller (chapter 23) |

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: images-from-internal-registry-by-digest
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
      - apiGroups: ["apps"]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["deployments", "statefulsets", "daemonsets"]
  validations:
    - expression: >-
        object.spec.template.spec.containers.all(c,
        c.image.startsWith('registry.example.com/') && c.image.contains('@sha256:'))
      message: "Images must come from registry.example.com and be pinned by digest."
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: images-from-internal-registry-by-digest
spec:
  policyName: images-from-internal-registry-by-digest
  validationActions: ["Warn", "Audit"]     # start here; switch to ["Deny"] after cleanup
  matchResources:
    namespaceSelector:
      matchLabels:
        tenant: "true"
```

**Roll out policies in stages:** audit and warn first, report violations to owners, fix, then deny. A real policy also covers `initContainers` and other workload types (Jobs, CronJobs, bare Pods).

**Webhooks are critical dependencies.** If a validating or mutating webhook is down and its `failurePolicy` is `Fail`, deployments across the cluster stop. Run webhooks with several replicas, PodDisruptionBudgets, and timeouts, exclude system namespaces, and monitor their latency and errors (chapter 54).

## 7. Secrets

| Fact | Consequence |
|---|---|
| Secret values are base64-encoded, not encrypted | Anyone who can read the object reads the value |
| Stored in etcd | Enable **encryption at rest** with a KMS provider (KMS v2) so etcd backups and disks do not expose them |
| Readable through RBAC (`get`, `list`, `watch`) | Restrict tightly; `edit` users can read them (section 3) |
| Mounted as files or environment variables | Files are preferable: environment variables leak into crash reports and child processes |

**External secrets:** keep the source of truth in a secrets manager and sync it into the cluster (External Secrets Operator) or mount it directly (Secrets Store CSI driver), with rotation (chapters 22 and 60).

## 8. Images and the supply chain at admission

- Allow images only from **trusted registries** and pin them by **digest**.
- **Verify signatures and provenance** at admission (chapter 23).
- **Scan** images in CI and continuously in registries; block critical, fixable vulnerabilities by policy.
- Use **minimal base images** (distroless or similar) to reduce attack surface.

## 9. Node and runtime security

| Area | Practice |
|---|---|
| Node OS | Minimal, hardened, preferably immutable container-optimized operating systems; automatic patching through node image updates |
| Kubelet | Anonymous access off, authorization through the API server, read-only port off (managed clusters do this) |
| Node access | No SSH by default; access through audited mechanisms; nodes treated as replaceable |
| Metadata endpoint | Block pod access to the cloud instance metadata service (or require IMDSv2 with a hop limit of 1) so pods cannot steal node credentials |
| Sandboxed runtimes | gVisor or Kata Containers through a `RuntimeClass` for untrusted code |
| Runtime detection | Falco or Tetragon watch system calls for suspicious behavior: shells in containers, unexpected network connections, writes to sensitive paths (chapter 57) |
| Benchmarks | CIS Kubernetes Benchmark checks with kube-bench; managed providers publish their own benchmark versions |

## 10. Control plane hardening and audit logs

| Control | Why |
|---|---|
| Private API endpoint or authorized networks | The API server is not exposed to the whole internet |
| etcd encryption and restricted access | etcd holds every Secret |
| Audit logging | Who did what, when: the evidence for investigations (chapter 57) |
| Regular upgrades | Security fixes; supported versions only (chapter 09) |

```yaml
apiVersion: audit.k8s.io/v1
kind: Policy
rules:
  - level: None                       # skip very noisy, low-value events
    users: ["system:kube-proxy"]
    verbs: ["watch"]
  - level: Metadata                   # who touched Secrets, without logging their values
    resources:
      - group: ""
        resources: ["secrets", "configmaps"]
  - level: RequestResponse            # full detail for permission changes
    resources:
      - group: "rbac.authorization.k8s.io"
        resources: ["roles", "rolebindings", "clusterroles", "clusterrolebindings"]
  - level: Request                    # interactive access into containers
    resources:
      - group: ""
        resources: ["pods/exec", "pods/attach", "pods/portforward"]
  - level: Metadata                   # everything else at low detail
```

Managed clusters provide audit logs through the cloud's logging service; enable them and keep them long enough for investigations.

## 11. Multi-tenancy

**Tenants** are teams, applications, or customers sharing a cluster. The question is how much isolation they need.

| Model | Isolation | Cost and effort | Use when |
|---|---|---|---|
| Namespace per tenant (soft multi-tenancy) | RBAC, quotas, NetworkPolicy, Pod Security; shared nodes and control plane | Lowest | Internal teams that trust each other moderately |
| Namespace per tenant with dedicated node pools | Plus taints and tolerations or node affinity so tenants do not share nodes | Medium | Noisy or sensitive workloads; stronger isolation from container escapes |
| Virtual clusters (for example vCluster) | Each tenant gets its own API server inside a host cluster | Medium | Tenants need cluster-scoped resources or admin-like control |
| Cluster per tenant (hard multi-tenancy) | Separate control planes and nodes | Highest | Untrusted tenants, strict compliance, very different requirements |

### The namespace-per-tenant baseline

Every tenant namespace gets, automatically from a template (chapter 34):

1. RBAC bindings for the tenant's groups (section 3).
2. Pod Security `restricted` labels (section 5).
3. Default-deny NetworkPolicies plus standard allows (chapter 51).
4. A **ResourceQuota** and **LimitRange**.
5. Labels for ownership, cost allocation (chapter 36), and policy targeting.

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: team-a-quota
  namespace: team-a
spec:
  hard:
    requests.cpu: "20"
    requests.memory: 64Gi
    limits.memory: 96Gi
    pods: "200"
    services.loadbalancers: "2"
    persistentvolumeclaims: "20"
    requests.storage: 2Ti
---
apiVersion: v1
kind: LimitRange
metadata:
  name: team-a-defaults
  namespace: team-a
spec:
  limits:
    - type: Container
      defaultRequest:
        cpu: 100m
        memory: 128Mi
      default:
        memory: 512Mi
      max:
        memory: 8Gi
```

| Noisy-neighbor control | Effect |
|---|---|
| ResourceQuota | Caps a tenant's total requests, objects, and expensive resources such as load balancers |
| LimitRange | Default requests and limits so pods without settings do not get unlimited resources |
| PriorityClasses | Critical workloads preempt less important ones when capacity is short |
| Dedicated node pools | Tenants do not share CPU caches, disks, or kernels |
| API priority and fairness | One tenant's controllers cannot starve the API server for others |

**Shared cluster-scoped resources** (CRDs, admission webhooks, ingress classes, storage classes) are owned by the platform team; tenants request changes through the platform.

## 12. Detection and response

| Signal | Source | Why |
|---|---|---|
| New ClusterRoleBindings or bindings to `cluster-admin` | Audit logs | Privilege escalation |
| `pods/exec` into production workloads | Audit logs | Interactive access; expected only in incidents |
| Secrets read by unusual identities | Audit logs | Credential theft |
| Pods with privileged settings or host mounts | Admission audit results | Policy bypass attempts |
| Shells spawned in containers, unexpected outbound connections | Runtime detection | Active compromise |
| Service account tokens used from outside the cluster | Audit logs with source IPs | Stolen tokens |

When a cluster may be compromised, follow the security incident process (chapter 57): preserve evidence (audit logs, pod specs, node snapshots), isolate affected workloads and nodes, rotate credentials, and rebuild from known-good sources (GitOps makes this possible).

## 13. Securing Kubernetes as a platform (for senior engineers)

| Topic | Guidance |
|---|---|
| Secure by default | Templates produce restricted pods, no service account tokens, default-deny networking, quotas, and ownership labels |
| Tenancy decision | Choose per tenant type, from namespaces to clusters, by trust, compliance, and blast radius; write it down |
| Policy rollout | Audit → warn → enforce, with reports to owners and time-boxed exceptions |
| Access model | Groups from the identity provider, namespace-scoped roles, just-in-time elevation for production, break-glass with alerts |
| Reviews | Periodic RBAC reviews with the risk scanner; remove unused bindings and service accounts |
| Evidence | Admission reports, audit logs, and benchmark results as compliance evidence (chapter 58) |
| Upgrades | Supported versions only; security patches applied quickly |
| Exercises | Tabletop and live exercises for a compromised pod and a leaked kubeconfig |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `Forbidden: User ... cannot list resource ...` | Missing RBAC permission or wrong namespace | `kubectl auth can-i ... --as ...`; add the narrowest rule needed |
| Pods rejected with `violates PodSecurity "restricted"` | Missing security context settings | Add the fields from section 5; use `warn` mode to find issues before enforcing |
| App fails with "read-only file system" | `readOnlyRootFilesystem: true` and the app writes to its directories | Mount `emptyDir` volumes at the paths it writes to |
| Permission denied on mounted volumes as non-root | Volume owned by root | `fsGroup` or an init step to set ownership; storage driver settings |
| Deployments blocked cluster-wide | Admission webhook down with `failurePolicy: Fail` | Restore the webhook; exclude system namespaces; replicas and PDBs for webhooks |
| App cannot reach the cloud API after hardening | Metadata access blocked and no workload identity configured | Set up workload identity for the service account |
| Tenant consumes all capacity | No quotas or limits | ResourceQuota, LimitRange, priority classes |
| Old token still works after a person left | Long-lived token Secret or static credentials | Remove legacy tokens; OIDC with group removal; rotate |

## 15. Practice labs

### Lab 1: RBAC review (basic)

Run the RBAC script in section 3. Then export the roles from a kind cluster (`kubectl get clusterroles,roles -A -o yaml > roles.yaml`) and run it against them. Explain why some built-in system roles are flagged and why that is expected.

### Lab 2: can-i (basic)

Create a namespace, a service account, and a Role allowing only `get` and `list` on pods. Bind it, and use `kubectl auth can-i` with `--as` to prove what the account can and cannot do, including reading Secrets and exec into pods.

### Lab 3: restricted pods (intermediate)

Label a namespace with `enforce: restricted`. Deploy a typical image as-is and read the rejection, then fix the Deployment with the settings from section 5 until it runs. Note which application changes were needed (for example writable directories).

### Lab 4: ValidatingAdmissionPolicy (intermediate)

Apply the image policy from section 6 in `Warn` mode, deploy compliant and non-compliant images, and observe warnings. Extend it to `initContainers`, then switch to `Deny`.

### Lab 5: tenant onboarding (intermediate)

Write a script or Helm chart that creates a tenant namespace with RBAC bindings, Pod Security labels, default-deny NetworkPolicies, ResourceQuota, and LimitRange from a few inputs. Onboard two tenants and test that they cannot see or reach each other.

### Lab 6: a stolen token (advanced)

In a test cluster, run a pod with a service account that can list Secrets. From inside the pod, use its token to call the API and list Secrets. Then fix it three ways (no token mounted, RBAC removed, NetworkPolicy blocking API access where appropriate) and confirm each.

### Lab 7: detection (advanced)

Enable audit logging in a kind cluster with the policy from section 10. Perform an exec into a pod, create a ClusterRoleBinding to `cluster-admin`, and read a Secret; find each event in the audit log and write alert rules for them.

### Lab 8: tenancy design (senior)

Design the tenancy model for a platform serving 30 internal teams and two external customers with strict isolation requirements: models per tenant type, onboarding automation, policies, network isolation, quotas, node isolation, access reviews, and evidence for audits.

## 16. Interview questions

<details><summary><b>1. (Basic) What is the difference between a Role and a ClusterRole, and between their bindings?</b></summary>

A Role holds permissions in one namespace; a ClusterRole holds cluster-wide or reusable permissions. A RoleBinding grants a Role or ClusterRole within one namespace; a ClusterRoleBinding grants a ClusterRole across the whole cluster.

</details>

<details><summary><b>2. (Basic) Are Kubernetes Secrets encrypted?</b></summary>

Not by default: values are base64-encoded. Enable encryption at rest in etcd (ideally with a KMS provider), restrict RBAC access tightly, and consider keeping the source of truth in an external secrets manager.

</details>

<details><summary><b>3. (Intermediate) Why is permission to create pods so powerful?</b></summary>

A pod can run any image as any service account in its namespace and mount that namespace's Secrets, so anyone who can create pods (or workloads that create pods) can obtain those identities' permissions and secrets.

</details>

<details><summary><b>4. (Intermediate) What does the restricted Pod Security Standard require?</b></summary>

Running as non-root, no privilege escalation, all capabilities dropped (except a few allowed ones), a seccomp profile such as RuntimeDefault, and none of the host namespaces, host paths, or privileged mode that baseline already forbids.

</details>

<details><summary><b>5. (Intermediate) How do you give a pod access to cloud resources safely?</b></summary>

With workload identity: the pod's service account is mapped to a cloud identity with least-privilege permissions, and short-lived credentials are issued to that pod only. Block access to the node's metadata credentials so pods cannot borrow the node's role.

</details>

<details><summary><b>6. (Advanced) What are the risks of admission webhooks?</b></summary>

They sit on the path of every matching API request: if they are slow or down with `failurePolicy: Fail`, deployments stop cluster-wide, and write access to their configuration lets an attacker change every object. Run them highly available, scope them tightly, exclude system namespaces, and monitor them. Built-in CEL policies avoid the separate service.

</details>

<details><summary><b>7. (Advanced) How do you choose a multi-tenancy model?</b></summary>

By trust between tenants, compliance requirements, need for cluster-scoped resources, blast radius, and cost: namespaces with RBAC, quotas, policies, and Pod Security for trusted internal teams; dedicated node pools for noisy or sensitive workloads; virtual clusters for tenants needing admin-like control; separate clusters for untrusted tenants.

</details>

<details><summary><b>8. (Senior) How would you roll out pod security enforcement across an existing cluster?</b></summary>

Label namespaces with `audit` and `warn` at `restricted` first, report violations to owners, provide fixed templates and examples, give time-boxed exceptions with `baseline` where needed, then switch namespaces to `enforce` in waves, and make restricted the default for new namespaces.

</details>

## 17. Cheat sheet

| Topic | Remember |
|---|---|
| Identities | OIDC for people, workload identity for pods, no long-lived tokens |
| RBAC | Groups, namespace scope, least privilege; watch Secrets, pod creation, exec, escalate/bind/impersonate, wildcards |
| Built-in roles | view (no Secrets), edit (reads Secrets), admin, cluster-admin |
| Service accounts | One per workload; no token unless needed |
| Pod security | Namespace labels `enforce`/`warn`/`audit` at `restricted` |
| Security context | Non-root, no escalation, drop ALL, read-only root FS, RuntimeDefault seccomp |
| Admission | CEL policies built in; audit → warn → deny; webhooks are critical dependencies |
| Secrets | Encryption at rest with KMS, tight RBAC, external managers |
| Nodes | Hardened OS, no metadata access from pods, runtime detection |
| Tenancy | Namespaces + RBAC + PSS + NetworkPolicy + quotas, up to separate clusters |

| Command | Purpose |
|---|---|
| `kubectl auth can-i VERB RESOURCE -n NS --as USER` | Check permissions |
| `kubectl auth can-i --list -n NS --as SA` | Everything an identity can do |
| `kubectl get rolebindings,clusterrolebindings -A -o wide` | Who is bound to what |
| `kubectl label ns NS pod-security.kubernetes.io/warn=restricted` | Preview pod security violations |
| `kubectl get validatingadmissionpolicies` | Built-in admission policies |

## References

- [Kubernetes: security overview](https://kubernetes.io/docs/concepts/security/)
- [Kubernetes: RBAC good practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/)
- [Kubernetes: Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Kubernetes: Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [Kubernetes: ValidatingAdmissionPolicy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)
- [Kubernetes: encrypting confidential data at rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
- [Kubernetes: auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)
- [Kubernetes: multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)
- [CIS Kubernetes Benchmark (kube-bench)](https://github.com/aquasecurity/kube-bench)
- [Falco documentation](https://falco.org/docs/)

---

[Index](../../README.md) · [← 51 Kubernetes networking](../51-kubernetes-networking/README.md) · [53 Autoscaling →](../53-autoscaling/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

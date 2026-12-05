# 24 · Policy as code, threat modeling, and security governance

[Index](../../README.md) · [← 23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [25 Observability and OpenTelemetry →](../25-observability-opentelemetry/README.md)

> **In short:** Security governance decides which risks matter, who owns them, which controls apply, and how you prove the controls work. This chapter teaches threat modeling with data-flow diagrams and STRIDE, turning threats into layered controls, policy as code with OPA/Rego, Conftest, Kyverno, and Kubernetes ValidatingAdmissionPolicy, policies for infrastructure plans, rolling out policies and exceptions safely, operational security basics, the documents and frameworks of governance, and running a governance program that helps teams instead of slowing them down.

**Before you start:** Kubernetes basics (chapter 08), infrastructure as code (chapter 16), cloud guardrails (chapter 18), and identity (chapter 22). The labs use a kind cluster, OPA or Conftest, and Python.  
**Related topics:** [09 Kubernetes production](../09-kubernetes-production/README.md) · [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [56 Network security](../56-network-security-zero-trust/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md) · [58 Compliance](../58-compliance-audit-evidence/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Policy checks in CI and on infrastructure plans |
| SRE | Useful | Threat models and safe emergency bypasses |
| Platform engineer | Core | Guardrails and admission control for every team |

## Contents

- [1. Security governance in one page](#1-security-governance-in-one-page)
- [2. Threat modeling](#2-threat-modeling)
- [3. From threats to controls](#3-from-threats-to-controls)
- [4. Policy as code](#4-policy-as-code)
- [5. Writing policies in Rego](#5-writing-policies-in-rego)
- [6. Kubernetes admission control](#6-kubernetes-admission-control)
- [7. Policies for infrastructure as code](#7-policies-for-infrastructure-as-code)
- [8. Choosing where each rule lives](#8-choosing-where-each-rule-lives)
- [9. Rolling out policies safely](#9-rolling-out-policies-safely)
- [10. Exceptions and emergencies](#10-exceptions-and-emergencies)
- [11. Operational security basics](#11-operational-security-basics)
- [12. The documents and frameworks of governance](#12-the-documents-and-frameworks-of-governance)
- [13. Running a governance program (for senior engineers)](#13-running-a-governance-program-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 explains governance in one page. Sections 2–3 teach threat modeling and how to turn threats into controls. Sections 4–8 teach policy as code: engines, writing and testing Rego, Kubernetes admission, and infrastructure plans. Sections 9–10 cover rolling out policies and handling exceptions. Sections 11–12 cover operational security and governance documents. Section 13 is for senior engineers running a governance program. Sections 14–17 are for practice.

## 1. Security governance in one page

**What it is.** The system an organization uses to decide which security risks matter, who owns them, which controls reduce them, and how to show those controls work.

| Part | What it is |
|---|---|
| Risks | What could go wrong, how likely, how bad (kept in a risk register with owners) |
| Policies and standards | Written rules: "production data is encrypted", "admin access requires MFA" |
| Controls | Technical and process mechanisms that implement the rules (a guardrail, a review, an alert) |
| Evidence | Proof that a control works: logs, reports, test results, configuration exports |
| Exceptions | Approved, time-limited deviations with an owner and compensating controls |
| Metrics | Whether controls work and where risk is growing |

**Security and compliance overlap but are not the same.** Compliance shows that you meet an external obligation (a contract, a regulation, a certification). Security reduces real risk. A control can satisfy an auditor and still be weak, and a strong control may not map to any framework. Chapter 58 covers compliance and audit evidence.

## 2. Threat modeling

**What it is.** A structured conversation about what you are building, what could go wrong, and what you will do about it, held while the design can still change.

**The four questions** (from the Threat Modeling Manifesto):
1. What are we working on?
2. What can go wrong?
3. What are we going to do about it?
4. Did we do a good enough job?

**When:** for new systems, for major changes to identity, networking, data flows, or deployment, and before exposing something new to the internet or to customers. A focused session of an hour with the right people beats a long document nobody reads.

### Step 1: draw the system

Draw a **data-flow diagram**: actors, processes, data stores, data flows, and **trust boundaries** (places where the level of trust changes: internet to load balancer, application to database, CI to production).

```mermaid
flowchart LR
  subgraph Internet[Untrusted: internet]
    U[Customer browser]
    A[Attacker]
  end
  subgraph Edge[Trust boundary: edge]
    LB[Load balancer and WAF]
  end
  subgraph App[Trust boundary: application network]
    API[Shop API]
    W[Worker]
    Q[(Queue)]
  end
  subgraph Data[Trust boundary: data]
    DB[(Orders database)]
    S3[(Invoice storage)]
  end
  subgraph Delivery[Trust boundary: delivery]
    CI[CI pipeline]
    REG[(Image registry)]
  end
  U -->|HTTPS| LB --> API
  API --> DB
  API --> Q --> W --> S3
  CI --> REG --> API
  A -.-> LB
```

### Step 2: find what can go wrong with STRIDE

Walk through each element and each flow crossing a trust boundary, and ask the STRIDE questions:

| Threat | Question | Example in the shop | Typical controls |
|---|---|---|---|
| **S**poofing | Can someone pretend to be another user or service? | Stolen session cookie; a pod calling the API as another service | Strong authentication, MFA, mTLS or workload identity |
| **T**ampering | Can data or code be changed without authorization? | Modified image in the registry; edited order in transit | Signatures, integrity checks, TLS, write permissions |
| **R**epudiation | Can someone deny an action because there is no evidence? | An admin changes prices with no audit trail | Audit logs, tamper-resistant log storage |
| **I**nformation disclosure | Can data leak to the wrong party? | Invoice bucket readable by anyone with the URL; secrets in logs | Access control, encryption, data minimization |
| **D**enial of service | Can the service be made unavailable? | Expensive search queries; queue flooding | Rate limits, quotas, autoscaling with limits, timeouts |
| **E**levation of privilege | Can someone gain more access than intended? | API bug lets customers act as admins; CI job assumes a production role | Authorization checks, least privilege, isolation |

Other helpful lenses: **attack trees** (break one attacker goal into steps), **LINDDUN** (privacy threats), and **MITRE ATT&CK** (attacker techniques, useful for detection design).

### Step 3: decide what to do

For each threat: **mitigate** (add a control), **eliminate** (remove the feature or path), **transfer** (insurance, a provider), or **accept** (documented, with an owner). Prioritize by impact and exposure, not by how many tools exist for it.

**A threat model should change the design.** Typical outcomes: fewer privileges, fewer public paths, shorter data retention, stronger tenant isolation, and better visibility of suspicious activity. Record decisions as tickets with owners, and revisit the model when identity, network, data, or deployment design changes.

## 3. From threats to controls

### Kinds of controls

| Type | Purpose | Examples |
|---|---|---|
| Preventive | Stop the bad thing | Admission policies, IAM denies, network policies |
| Detective | Notice it | Alerts on unusual access, configuration drift reports |
| Corrective | Fix it | Automatic remediation, rollback, credential revocation |
| Compensating | Reduce risk when the ideal control is not possible | Extra monitoring and isolation for a legacy privileged agent |

**Defense in depth**: no single control is perfect, so layer them: identity, network, workload, data, and delivery pipeline. **Secure by default**: make the safe configuration the default in templates and platforms, so teams must opt out (visibly) rather than opt in.

### A requirement-to-control map

| Requirement | Control | Enforcement point | Evidence |
|---|---|---|---|
| Production workloads have an owner | Admission policy requiring an `owner` label | Kubernetes admission | Policy reports, denied requests |
| Only images from approved registries, by digest | Admission policy and signature verification | Kubernetes admission (chapter 23) | Admission logs |
| No privileged containers without an exception | Pod Security Admission plus a policy with exceptions | Kubernetes admission | Exception register, policy reports |
| All cloud resources tagged with an owner | Plan policy in CI, plus a cloud tag policy | Pull request and cloud guardrail | CI results, compliance dashboard |
| No public storage buckets | Organization guardrail | Cloud organization policy (chapters 18–21) | Guardrail configuration, compliance scans |

## 4. Policy as code

**What it is.** Rules written as code, evaluated by a policy engine against structured input (a Kubernetes object, a Terraform plan, a cloud API request), stored in Git, reviewed, tested, and versioned like any other code.

**Why it matters:** rules become consistent, testable, and automatic; reviewers see exactly what a rule does; and feedback reaches engineers in seconds instead of in an audit months later.

### Where policies are enforced

```mermaid
flowchart LR
  IDE[Editor and pre-commit] --> PR[Pull request checks: manifests, Terraform plans]
  PR --> GATE[Deployment gate]
  GATE --> ADM[Kubernetes admission control]
  ADM --> CLOUD[Cloud guardrails: SCPs, Azure Policy, organization policies]
  CLOUD --> AUD[Continuous audit of what is running]
```

Early checks give fast, cheap feedback, but they can be skipped (someone uses `kubectl` directly, or another pipeline). **Only a control at the authoritative boundary (admission control, the cloud API) prevents bypass.** Use both: early for feedback, authoritative for enforcement.

### Policy engines and where they fit

| Engine | Input and language | Typical use |
|---|---|---|
| **OPA** (Open Policy Agent) with **Rego** | Any JSON; Rego language | General-purpose: APIs, Kubernetes, Terraform, CI |
| **Conftest** | Files (YAML, JSON, HCL, Dockerfiles) checked with Rego | Pull request checks on manifests and plans |
| **Gatekeeper** | Kubernetes admission with Rego in ConstraintTemplates | Kubernetes policy with OPA |
| **Kyverno** | Kubernetes-native policies in YAML (patterns and CEL) | Validate, mutate, generate resources; verify images |
| **ValidatingAdmissionPolicy** | Built into Kubernetes; CEL expressions | Simple validations without running a webhook |
| **Pod Security Admission** | Built into Kubernetes; three fixed levels | Baseline pod security per namespace |
| Cloud guardrails | AWS SCPs and RCPs, Azure Policy, Google Cloud organization policies | Preventing configurations at the cloud API |
| Sentinel or OPA in HCP Terraform | Terraform plans | Policy checks in a Terraform platform |
| IaC scanners (Checkov, Trivy misconfiguration checks) | Built-in rule libraries | Quick coverage of common misconfigurations |
| Cedar (and services such as Amazon Verified Permissions) | Application authorization policies | Authorization inside your own applications |

**Choose by** the input you need to check, the enforcement point, the operational burden (a webhook is a production dependency), and your team's skills.

## 5. Writing policies in Rego

### The essentials

```rego
package example

import rego.v1

# A set of messages; the input is denied if the set is not empty
deny contains msg if {
	input.kind == "Deployment"
	not input.metadata.labels.owner          # "not" succeeds when the value is missing
	msg := "Deployments need an owner label"
}
```

| Concept | Meaning |
|---|---|
| `package` | Namespace of the rules (`data.example.deny`) |
| `input` | The document being checked |
| `data` | Extra data loaded with the policy (allowlists, exceptions) |
| `deny contains msg if { ... }` | Adds `msg` to the `deny` set when every line in the body is true |
| `some x in collection` | Iterate |
| `not expr` | True when `expr` is false **or undefined** |
| Functions | `name(args) if { ... }` |
| **Undefined** | A reference to a missing field is undefined, not false: the rule body simply does not match |

The last point is the source of most policy bugs: a rule that looks at `input.spec.containers` silently matches nothing for a Deployment (whose containers are in `spec.template.spec.containers`). That is a policy that **fails open**.

### A complete, tested workload policy

Requirements: workloads must have an `owner` label, use approved registries, reference images by digest, and avoid privileged containers unless an unexpired exception exists. Unknown shapes must be denied, not silently passed.

```rego
package kubernetes.workload

import rego.v1

approved_registries := {"ghcr.io/example-org/", "registry.example.com/"}

workload_kinds := {"Pod", "Deployment", "StatefulSet", "DaemonSet", "Job", "CronJob"}

# Find the pod spec for each workload kind
pod_spec := input.spec if input.kind == "Pod"

pod_spec := input.spec.template.spec if input.kind in {"Deployment", "StatefulSet", "DaemonSet", "Job"}

pod_spec := input.spec.jobTemplate.spec.template.spec if input.kind == "CronJob"

containers contains c if {
	some c in pod_spec.containers
}

containers contains c if {
	some c in pod_spec.initContainers
}

deny contains msg if {
	input.kind in workload_kinds
	not input.metadata.labels.owner
	msg := sprintf("%s/%s must have an 'owner' label", [input.kind, input.metadata.name])
}

deny contains msg if {
	some c in containers
	not approved_registry(c.image)
	msg := sprintf("container '%s' uses image '%s' from an unapproved registry", [c.name, c.image])
}

deny contains msg if {
	some c in containers
	not contains(c.image, "@sha256:")
	msg := sprintf("container '%s' must reference its image by digest", [c.name])
}

deny contains msg if {
	some c in containers
	c.securityContext.privileged == true
	not excepted("no-privileged")
	msg := sprintf("container '%s' must not be privileged", [c.name])
}

# Fail closed: a workload whose pod spec we cannot find is an error, not a silent pass
deny contains msg if {
	input.kind in workload_kinds
	not pod_spec
	msg := sprintf("%s/%s: no pod spec found; the policy cannot check it", [input.kind, input.metadata.name])
}

approved_registry(image) if {
	some prefix in approved_registries
	startswith(image, prefix)
}

# Exceptions come from data, each with an owner and an expiry date (YYYY-MM-DD)
today := time.format([time.now_ns(), "UTC", "2006-01-02"])

excepted(rule) if active_exception(rule, input.metadata.name, data.exceptions)

active_exception(rule, name, exceptions) if {
	some e in exceptions
	e.rule == rule
	e.name == name
	today <= e.expires
}
```

### Tests: positive, negative, malformed, and exceptions

```rego
package kubernetes.workload_test

import rego.v1

import data.kubernetes.workload

good := {
	"kind": "Deployment",
	"metadata": {"name": "shop-api", "labels": {"owner": "team-shop"}},
	"spec": {"template": {"spec": {"containers": [{
		"name": "api",
		"image": "ghcr.io/example-org/shop-api@sha256:0123456789abcdef",
	}]}}},
}

no_owner := {
	"kind": "Deployment",
	"metadata": {"name": "shop-api", "labels": {}},
	"spec": {"template": {"spec": {"containers": [{
		"name": "api",
		"image": "ghcr.io/example-org/shop-api@sha256:0123456789abcdef",
	}]}}},
}

privileged := {
	"kind": "DaemonSet",
	"metadata": {"name": "node-agent", "labels": {"owner": "team-platform"}},
	"spec": {"template": {"spec": {"containers": [{
		"name": "agent",
		"image": "registry.example.com/agent@sha256:fedcba9876543210",
		"securityContext": {"privileged": true},
	}]}}},
}

public_tag := {
	"kind": "Pod",
	"metadata": {"name": "debug", "labels": {"owner": "team-shop"}},
	"spec": {"containers": [{"name": "shell", "image": "docker.io/library/busybox:latest"}]},
}

malformed := {"kind": "Deployment", "metadata": {"name": "odd", "labels": {"owner": "x"}}, "spec": {}}

test_good_workload_passes if {
	count(workload.deny) == 0 with input as good
}

test_missing_owner_is_denied if {
	msgs := workload.deny with input as no_owner
	some msg in msgs
	contains(msg, "owner")
}

test_privileged_is_denied if {
	msgs := workload.deny with input as privileged
	some msg in msgs
	contains(msg, "privileged")
}

test_valid_exception_is_active if {
	exc := [{"rule": "no-privileged", "name": "node-agent", "owner": "team-platform", "expires": "2999-01-01"}]
	workload.active_exception("no-privileged", "node-agent", exc)
}

test_expired_exception_is_not_active if {
	exc := [{"rule": "no-privileged", "name": "node-agent", "owner": "team-platform", "expires": "2020-01-01"}]
	not workload.active_exception("no-privileged", "node-agent", exc)
}

test_public_registry_and_tag_are_denied if {
	msgs := workload.deny with input as public_tag
	count(msgs) == 2
}

test_malformed_input_fails_closed if {
	msgs := workload.deny with input as malformed
	some msg in msgs
	contains(msg, "no pod spec")
}
```

```bash
opa test policy/ -v                                          # run the unit tests
conftest test deploy/*.yaml --policy policy/ --namespace kubernetes.workload --data exceptions.yaml
```

**Habits for good policies:**
- Write **positive and negative fixtures** for every rule, plus **malformed input** and **exceptions**.
- Write messages that say **what is wrong and how to fix it**.
- Version policies, review changes in pull requests, and run tests in CI.
- Measure evaluation time for admission policies; slow policies slow every deployment.

## 6. Kubernetes admission control

When a request reaches the API server, it passes **authentication**, **authorization** (RBAC), **mutating admission** (which may change the object), **schema validation**, and **validating admission** (which may reject it). Only then is it stored. Admission is the authoritative place to enforce rules for everything created in the cluster, whoever creates it.

### Pod Security Admission: the quick win

Built into Kubernetes, it applies the **Pod Security Standards** per namespace with labels:

| Level | Meaning |
|---|---|
| `privileged` | No restrictions (system components only) |
| `baseline` | Blocks known privilege escalations (privileged containers, host namespaces, host paths) |
| `restricted` | Hardened: non-root, no privilege escalation, dropped capabilities, seccomp profile |

```bash
kubectl label namespace shop \
  pod-security.kubernetes.io/enforce=baseline \
  pod-security.kubernetes.io/warn=restricted \
  pod-security.kubernetes.io/audit=restricted
```

Start with `warn` and `audit` at the stricter level to see what would break, then raise `enforce`.

### ValidatingAdmissionPolicy: built-in CEL rules

No webhook to run: the API server evaluates **CEL** expressions itself.

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: require-owner-and-no-privileged
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
      - apiGroups: ["apps"]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["deployments"]
  validations:
    - expression: "has(object.metadata.labels) && 'owner' in object.metadata.labels"
      message: "Deployments must have an 'owner' label."
    - expression: >-
        object.spec.template.spec.containers.all(c,
          !has(c.securityContext) || !has(c.securityContext.privileged) ||
          c.securityContext.privileged == false)
      message: "Privileged containers are not allowed."
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: require-owner-and-no-privileged
spec:
  policyName: require-owner-and-no-privileged
  validationActions: ["Warn", "Audit"]       # observe first; change to ["Deny"] to enforce
  matchResources:
    namespaceSelector:
      matchLabels:
        policy.example.com/enforce: "true"
```

The binding decides **where** and **how strictly** a policy applies, so the same policy can warn in one set of namespaces and deny in another.

### Kyverno: Kubernetes-native policies

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-owner-label
spec:
  rules:
    - name: check-owner
      match:
        any:
          - resources:
              kinds: [Deployment, StatefulSet, DaemonSet]
      validate:
        failureAction: Audit          # report only; switch to Enforce after cleanup
        message: "Add an 'owner' label naming the team responsible for this workload."
        pattern:
          metadata:
            labels:
              owner: "?*"
```

Kyverno also **mutates** (add defaults), **generates** (create a default NetworkPolicy in every new namespace), **verifies images** (chapter 23), records results in **PolicyReports**, and supports **PolicyException** resources for approved exceptions.

### Admission control is a production dependency

| Decision | Guidance |
|---|---|
| Failure policy | `Fail` (block requests if the policy engine is unavailable) protects the rule but can block deployments and incident recovery; `Ignore` keeps the cluster working but skips the rule. Decide per policy, explicitly |
| Availability | Run webhook engines with several replicas, pod disruption budgets, and resource limits; monitor their latency and errors |
| Scope | Exclude `kube-system` and the policy engine's own namespace, or a broken engine can prevent its own recovery |
| Timeouts | Keep them short; a slow webhook slows every request |
| Compatibility | Test engine and policy upgrades against your Kubernetes version before rollout |
| Emergency bypass | Decide in advance who may disable or scope a policy during an incident, how it is logged, and how it is restored (section 10) |

"Fail closed" protects one property while possibly blocking incident recovery: design the trade-off deliberately.

## 7. Policies for infrastructure as code

Check Terraform plans before apply (chapter 16), and keep cloud guardrails underneath as the authoritative backstop.

```rego
package terraform.tags

import rego.v1

required_tags := {"owner", "environment", "cost-center"}

# A resource is taggable if its planned state has a tags attribute
taggable(after) if "tags" in object.keys(after)

# Prefer tags_all (it includes the provider's default_tags); treat null as no tags
tags_of(after) := t if {
	t := after.tags_all
	is_object(t)
} else := t if {
	t := after.tags
	is_object(t)
} else := {}

deny contains msg if {
	some rc in input.resource_changes
	some action in rc.change.actions
	action in {"create", "update"}
	after := rc.change.after
	taggable(after)
	missing := required_tags - object.keys(tags_of(after))
	count(missing) > 0
	msg := sprintf("%s is missing required tags: %s", [rc.address, concat(", ", sort(missing))])
}
```

```bash
terraform plan -out=tfplan && terraform show -json tfplan > plan.json
conftest test plan.json --policy policy/ --namespace terraform.tags
```

Notice the null handling: if `tags` were read directly and were `null`, a careless rule could error and match nothing, failing open. Combine plan policies with **scanners** (Checkov, Trivy) for broad coverage of common misconfigurations, and with **cloud guardrails** (SCPs, Azure Policy, organization policies) for what must never happen regardless of the tool used.

## 8. Choosing where each rule lives

| Rule | Best enforcement | Also check early in |
|---|---|---|
| No public storage | Cloud guardrail | Terraform plan policy |
| Required tags | Cloud tag policy or audit | Terraform plan policy |
| Approved regions | Cloud guardrail | Terraform plan policy |
| Pod security settings | Pod Security Admission or admission policy | Manifest checks in CI |
| Signed images only | Admission verification | Release pipeline |
| Resource requests and limits | Admission policy | Manifest checks in CI |
| No secrets in code | Secret scanning on push (server side) | Pre-commit hooks |

Rule of thumb: put the **must-never-happen** rules at the authoritative boundary, and duplicate them early only for faster feedback.

## 9. Rolling out policies safely

1. **Observe**: inventory existing violations in audit or dry-run mode.
2. **Explain**: tell owners what the rule is, why it exists, and exactly how to fix violations.
3. **Measure**: run in audit mode long enough to find false positives; fix the policy or the workloads.
4. **Enforce narrowly**: one namespace, account, or environment first, with a tested way back.
5. **Expand gradually**, and review exceptions on a schedule.

**Observe-only modes by engine:**

| Engine | Observe-only mode |
|---|---|
| Kyverno | `failureAction: Audit` (results in PolicyReports) |
| ValidatingAdmissionPolicy | Binding `validationActions: ["Warn", "Audit"]` |
| Pod Security Admission | `warn` and `audit` labels |
| Gatekeeper | `enforcementAction: dryrun` or `warn` on constraints |
| Conftest | `warn` rules instead of `deny` |
| Azure Policy | Enforcement mode `DoNotEnforce`, or the Audit effect |
| Google Cloud organization policies | Dry-run spec |
| AWS SCPs | No dry-run: test in a policy-staging OU first (chapter 18) |

Track **violation counts over time**, **false positive reports**, and **exceptions**: a policy rollout succeeds when violations go to zero without a pile of permanent exceptions.

## 10. Exceptions and emergencies

### Exceptions done right

Every exception needs: the **scope** (which resource and which rule), the **reason**, **compensating controls**, an **owner**, an **approver**, and an **expiry date**. Keep them in Git so they are reviewed like code:

```yaml
exceptions:
  - rule: no-privileged
    name: node-agent
    owner: team-platform
    approved_by: security-lead
    reason: "eBPF monitoring agent needs host access; tracked in SEC-142"
    compensating_controls: "dedicated node pool, runtime detection, restricted RBAC"
    expires: "2027-03-31"
```

Alert owners before expiry, and report the number and age of exceptions. Engine-native mechanisms (Kyverno `PolicyException`, Azure Policy exemptions) work too, as long as they carry the same information.

### When a policy blocks an emergency fix

Prepare the answer before the incident:
- **Scoped recovery authority**: named roles (for example the incident commander plus a security on-call) may create a temporary exception or switch one policy to audit for one namespace.
- **Evidence**: the bypass is logged automatically (Git commit, admission logs, ticket).
- **Time limit**: the exception expires in hours, not weeks.
- **Compensating controls**: extra monitoring of the affected workload while the exception is active.
- **Reconciliation**: after the incident, fix the workload or the policy, remove the exception, and review in the postmortem.

Disabling all controls indefinitely is not a recovery design.

## 11. Operational security basics

| Practice | Why |
|---|---|
| Asset inventory with owners | You cannot protect, patch, or retire what you do not know about |
| Vulnerability response with SLAs (chapter 23) | Known weaknesses are the most common way in |
| Regular access reviews (chapter 22) | Access accumulates and outlives its purpose |
| Protected audit logs: separate account, write-once storage, retention | Attackers delete evidence; investigations need history |
| Encryption and key lifecycle (chapter 22) | Data stays protected, and recoverable, over time |
| Incident response readiness (chapter 57) | Fast, practiced response limits damage |
| Secure disposal | Old disks, backups, snapshots, and accounts still contain data |

**Collect logs with care**: logs need integrity and controlled access, but collecting every request payload creates a new store of sensitive data. Log what you need for detection and investigation, and redact the rest.

**Separation of duties where it matters**: two-person approval reduces risk only if the second person actually reviews. A rubber-stamped approval adds delay without scrutiny. Prefer evidence tied to a specific change (a reviewed pull request, a signed deployment) and clear decision authority.

## 12. The documents and frameworks of governance

| Document | Purpose | Example |
|---|---|---|
| Policy | High-level intent, approved by leadership | "Customer data must be protected against unauthorized access" |
| Standard | Specific, mandatory requirements | "Production databases use encryption at rest and private networking only" |
| Procedure | Step-by-step instructions | "How to grant temporary production access" |
| Guideline | Recommended practice | "Prefer managed databases over self-hosted ones" |

**Map every requirement** to: the control that implements it, its owner, where it is implemented, the evidence it produces, how often it is reviewed, and how exceptions are handled. That map is what auditors ask for and what engineers need.

**Common frameworks** (chapter 58 has more):

| Framework | What it is |
|---|---|
| NIST Cybersecurity Framework 2.0 | Outcomes organized into Govern, Identify, Protect, Detect, Respond, and Recover |
| ISO/IEC 27001 | Certifiable information security management system |
| SOC 2 | Audit report on controls for security, availability, confidentiality, processing integrity, privacy |
| CIS Controls | A prioritized list of practical safeguards |
| NIST SSDF (SP 800-218) | Secure software development practices (chapter 23) |
| PCI DSS | Requirements for systems handling payment card data |

Always check whether you are referencing a **final** standard or a **draft**, and which version: claims based on drafts or outdated versions do not hold up in assessments. Which obligations apply depends on your contracts, jurisdiction, data, and scope; installing a tool does not make anything compliant.

## 13. Running a governance program (for senior engineers)

| Topic | Guidance |
|---|---|
| Guardrails, not gates | Automate the rules that matter at authoritative boundaries; let teams move fast inside them |
| Policy library as a product | Versioned policy bundles with tests, documentation, changelogs, and owners; distributed by GitOps (chapter 15) or OCI bundles |
| Shadow mode before enforcement | Replay new policies against real objects (a dump of cluster resources, a corpus of recent plans) to find impact before rollout |
| Contribution model | Central security and platform teams own the core; product teams can propose rules and exceptions through pull requests |
| Policy reliability | Admission latency and error SLOs for policy engines; on-call ownership of the engine |
| Threat modeling at scale | Lightweight templates, a required model only for high-risk changes, security champions trained to facilitate |
| Risk decisions | A visible risk register with named owners; risk acceptance by the people who own the business impact, with expiry |
| Measures | Violations prevented, time to fix violations, exceptions (count, age, expired), coverage of policies across clusters and accounts, findings by severity and age |
| Avoiding theater | Remove controls that produce no decisions or evidence anyone uses; prefer fewer, enforced rules over many ignored ones |
| Evidence automation | Controls emit their own evidence (policy reports, guardrail exports) into the compliance system (chapter 58) |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| A policy never denies anything | It reads fields that do not exist for that kind (undefined, so the rule silently matches nothing) | Add tests with real objects of every kind; add a fail-closed rule for unknown shapes |
| All pod creation fails cluster-wide | A webhook policy engine is down with `failurePolicy: Fail`, or a policy matches system namespaces | Exclude system namespaces; scale and monitor the engine; review failure policies |
| Deployments succeed but their pods are rejected | A Pod-level policy blocks pods created by controllers (ReplicaSets, Jobs) after the Deployment was accepted | Apply the policy to the controller kinds too (Kyverno can generate these rules automatically) so users see errors early |
| ValidatingAdmissionPolicy does nothing | No binding, the binding's selector does not match, or `validationActions` is only `Warn`/`Audit` | Check the binding and selectors; switch to `Deny` when ready |
| Conftest reports no failures for a bad file | Wrong namespace (`main` is the default), or the rules are named differently | Pass `--namespace` or use `--all-namespaces`; name rules `deny`, `violation`, or `warn` |
| Rego rule errors only on some inputs | Built-in functions given `null` or the wrong type | Check types (`is_object`, `is_string`) and use defaults (`object.get`) |
| Engineers cannot tell which policy blocked them | Vague messages; cloud denials that do not name the policy | Write actionable messages; publish a guardrail catalogue with the error text and how to request an exception |
| Exceptions pile up | Policy rolled out before workloads were fixed, or no expiry | Fix the policy or the platform defaults; require expiry; report exception age |
| Policies differ between clusters | Manual installs | Deliver policies with GitOps and verify versions per cluster |

## 15. Practice labs

### Lab 1: threat-model the sample service (basic)

Draw the data-flow diagram for the sample service and its pipeline (use section 2 as a start). Mark trust boundaries. For each element and boundary-crossing flow, list at least one STRIDE threat, a control, and whether the control exists today. Pick the three highest-risk gaps and write them as tickets with owners.

### Lab 2: Pod Security Admission (basic)

In a kind cluster, create a namespace and label it with `enforce=baseline` and `warn=restricted`. Apply a plain pod (observe the warnings), then a pod with `securityContext.privileged: true` (rejected). Fix the plain pod until it produces no warnings under `restricted` (non-root user, no privilege escalation, dropped capabilities, `RuntimeDefault` seccomp).

### Lab 3: write and test a Rego policy (intermediate)

Save the workload policy and its tests from section 5 under `policy/`. Run `opa test policy/ -v` and see all tests pass. Then run Conftest against the manifests from [Project 2](../../projects/02-kubernetes/README.md) and fix what it reports (or add a justified exception to `exceptions.yaml`). Finally, break the policy on purpose (change `input.spec.template.spec` to `input.spec.containers`) and confirm the malformed-input test catches the fail-open behavior.

### Lab 4: ValidatingAdmissionPolicy from warn to deny (intermediate)

Apply the policy and binding from section 6 to a kind cluster (Kubernetes 1.30 or newer). Label a namespace `policy.example.com/enforce=true`, create a Deployment without an `owner` label, and read the warning. Change the binding to `validationActions: ["Deny"]`, try again, and read the rejection.

### Lab 5: policy on a Terraform plan (intermediate)

Using a Terraform configuration with a few tagged and untagged resources (a sandbox account, or a plan JSON you edit by hand), export the plan as JSON and run the tags policy from section 7 with Conftest. Then add `default_tags` to the provider and see how `tags_all` changes the result.

### Lab 6: Kyverno audit to enforce, with an exception (advanced)

Install Kyverno in kind, apply the `require-owner-label` policy in `Audit` mode, and read the PolicyReports for existing workloads. Fix them, switch to `Enforce`, and create a `PolicyException` for one workload with a comment recording owner and expiry. Discuss how you would make the expiry enforceable.

### Lab 7: an emergency bypass drill (advanced)

Scenario: during an incident, the fix requires deploying a debug image from a public registry, and your admission policy blocks it. Practice your procedure: who approves, how a scoped, time-limited exception is created, what is logged, which compensating controls apply, and how you reconcile afterward. Time it and turn it into a runbook.

### Lab 8: requirements to enforcement (senior)

Write five policy requirements for a production service. For each, state exactly where it is enforced (authoritative boundary and early checks), how it is tested, what evidence it produces, and who owns it. Add one legitimate exception with an expiry and owner, and three metrics you would review monthly.

## 16. Interview questions

<details><summary><b>1. (Basic) What is threat modeling, and when should you do it?</b></summary>

A structured way to understand what you are building, what can go wrong, and what to do about it, usually with a data-flow diagram, trust boundaries, and a method like STRIDE. Do it during design for new systems and for major changes to identity, network, data flows, or deployment, while the design can still change.

</details>

<details><summary><b>2. (Basic) What does STRIDE stand for?</b></summary>

Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, and Elevation of privilege. Each category prompts questions about a system element or data flow and maps to typical controls: authentication, integrity, audit logs, access control and encryption, resource limits, and authorization.

</details>

<details><summary><b>3. (Basic) What is policy as code?</b></summary>

Security and operational rules written as code, evaluated automatically by a policy engine against structured input such as Kubernetes objects, Terraform plans, or API requests, and versioned, reviewed, and tested like software.

</details>

<details><summary><b>4. (Basic) What are the Pod Security Standards levels?</b></summary>

Privileged (no restrictions), Baseline (blocks known privilege escalations such as privileged containers and host namespaces), and Restricted (hardened settings: non-root, no privilege escalation, dropped capabilities, seccomp). Pod Security Admission applies them per namespace in enforce, warn, and audit modes.

</details>

<details><summary><b>5. (Intermediate) Why enforce policies at admission if you already check manifests in CI?</b></summary>

CI checks give early feedback but can be bypassed by other paths (direct `kubectl`, another pipeline, a controller). Admission control is the authoritative boundary every object passes through. Use CI for fast feedback and admission for enforcement.

</details>

<details><summary><b>6. (Intermediate) How can a policy fail open, and how do you prevent it?</b></summary>

In Rego, missing fields are undefined, so a rule reading the wrong path silently matches nothing; built-in functions given unexpected types can also make rules undefined. Prevent it with tests for every resource kind and malformed input, explicit deny rules for unknown shapes, and type checks.

</details>

<details><summary><b>7. (Intermediate) Gatekeeper, Kyverno, or ValidatingAdmissionPolicy?</b></summary>

ValidatingAdmissionPolicy is built in and runs CEL without a webhook: good for straightforward validations. Kyverno offers Kubernetes-native YAML policies with mutation, generation, image verification, reports, and exceptions. Gatekeeper uses Rego, useful if you already use OPA elsewhere. Choose by needed features, operational burden, and team skills.

</details>

<details><summary><b>8. (Intermediate) How do you roll out a new policy without breaking teams?</b></summary>

Run it in audit or dry-run mode to inventory violations, explain the rule and the fix to owners, measure false positives, enforce in a narrow scope with a way back, expand gradually, and review exceptions on a schedule. Track violations, false positives, and exceptions throughout.

</details>

<details><summary><b>9. (Intermediate) What makes a good exception process?</b></summary>

Exceptions are scoped to a resource and rule, justified, backed by compensating controls, owned, approved by the right person, stored where they are reviewed (for example in Git), and they expire. Owners are reminded before expiry, and the count and age of exceptions are reported.

</details>

<details><summary><b>10. (Advanced) A new admission policy blocks an emergency fix. What should happen?</b></summary>

A pre-agreed, scoped recovery path: named roles can create a temporary exception or switch the policy to audit for the affected scope only, the action is logged automatically, compensating monitoring is applied, and after the incident the workload or policy is fixed, the exception is removed, and the postmortem reviews it. Disabling all controls indefinitely is not a recovery design.

</details>

<details><summary><b>11. (Advanced) Should admission webhooks fail open or closed?</b></summary>

It depends on the policy. Failing closed protects the rule but can block deployments and incident recovery if the engine is down; failing open keeps the cluster working but skips the control. Decide per policy, exclude system namespaces, run the engine highly available, monitor it, and document the emergency procedure.

</details>

<details><summary><b>12. (Advanced) How do you decide where a rule should be enforced?</b></summary>

Put must-never-happen rules at the authoritative boundary that every path crosses (cloud guardrails for cloud configuration, admission for Kubernetes objects) and add early checks (pre-commit, pull request) for fast feedback. Consider bypass paths, the cost of false positives, and who can respond to failures.

</details>

<details><summary><b>13. (Advanced) What is the difference between security and compliance?</b></summary>

Compliance demonstrates that obligations from regulations, contracts, or certifications are met; security reduces actual risk. They overlap, but a compliant control can be weak and an important control may map to no framework. Good programs implement real controls that also produce compliance evidence.

</details>

<details><summary><b>14. (Senior) How would you build a policy-as-code program for 50 clusters and 200 cloud accounts?</b></summary>

A versioned, tested policy library owned as a product; delivery by GitOps and organization guardrails; shadow-mode evaluation against real resources before enforcement; staged rollout with audit modes; Git-based exceptions with expiry; policy engine reliability owned and monitored; dashboards of violations, coverage, and exceptions; and evidence exported automatically to compliance systems.

</details>

<details><summary><b>15. (Senior) How do you keep governance from becoming security theater?</b></summary>

Tie every control to a real risk and a decision; prefer automated, enforced controls at authoritative boundaries over manual approvals; measure whether controls prevent or detect anything; remove rubber-stamp steps; keep exceptions visible and expiring; and make the secure path the easiest one through paved roads.

</details>

## 17. Cheat sheet

| Task | Command or setting |
|---|---|
| Run Rego unit tests | `opa test policy/ -v` |
| Evaluate a policy | `opa eval -d policy/ -i input.json "data.kubernetes.workload.deny"` |
| Check files with Conftest | `conftest test FILES --policy policy/ --namespace NS --data exceptions.yaml` |
| Check a Terraform plan | `terraform show -json tfplan > plan.json && conftest test plan.json -p policy/` |
| Pod Security labels | `pod-security.kubernetes.io/enforce=baseline`, `warn=restricted`, `audit=restricted` |
| ValidatingAdmissionPolicy modes | Binding `validationActions`: `Deny`, `Warn`, `Audit` |
| Kyverno modes | `validate.failureAction: Audit` or `Enforce` |
| Who can do what? | `kubectl auth can-i VERB RESOURCE --as USER` |

| Idea | Remember |
|---|---|
| Threat modeling | Four questions; data-flow diagram; trust boundaries; STRIDE |
| Controls | Preventive, detective, corrective, compensating; defense in depth |
| Enforcement | Early for feedback; authoritative boundary for prevention |
| Rego pitfall | Undefined is not false: test every kind and malformed input |
| Rollout | Observe, explain, measure, enforce narrowly, expand |
| Exceptions | Scope, reason, compensating controls, owner, approver, expiry |
| Admission | A production dependency: failure policy, HA, exclusions, emergency path |
| Standards | Check version and draft status before claiming |

## References

- [OPA policy language](https://www.openpolicyagent.org/docs/policy-language)
- [OPA policy testing](https://www.openpolicyagent.org/docs/policy-testing)
- [Conftest](https://www.conftest.dev/)
- [Gatekeeper documentation](https://open-policy-agent.github.io/gatekeeper/website/docs/)
- [Kyverno documentation](https://kyverno.io/docs/)
- [Kubernetes admission controllers](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)
- [Kubernetes ValidatingAdmissionPolicy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)
- [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [OWASP threat modeling](https://owasp.org/www-community/Threat_Modeling)
- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/)
- [NIST SSDF publications](https://csrc.nist.gov/Projects/ssdf/publications)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [CIS Controls](https://www.cisecurity.org/controls)

---

[Index](../../README.md) · [← 23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [25 Observability and OpenTelemetry →](../25-observability-opentelemetry/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

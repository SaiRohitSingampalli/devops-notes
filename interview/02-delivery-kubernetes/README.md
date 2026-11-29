# Interview preparation — Delivery and Kubernetes

[Interview index](../README.md) · [Topic index](../../README.md)

These are answer anchors, not scripts to memorize. Add an example, a failure mode, and a tradeoff. Consult the linked topic chapters and their official references for depth.

### 021. Why build once and promote by digest?

It connects testing and approval to the exact deployed content. Rebuilding may change dependencies or toolchains even when source is unchanged; mutable tags can point elsewhere later.

### 022. What is a pipeline trust boundary?

A transition between code or data of different trust and execution with greater authority. Identify pull-request code, caches, artifacts, credentials, publication, and deployment privileges.

### 023. How should GitHub Actions dependencies be controlled?

Use supported workflow dependency lockfiles where appropriate, or reviewed full commit pins for actions. Pin reusable workflows separately, audit dependencies, and maintain updates. Verify hosting and runner compatibility.

### 024. Why is privileged pull-request execution dangerous?

Untrusted code can read secrets or use deployment authority. Event choice, checkout revision, runner isolation, token permissions, and artifact handoffs determine the actual exposure.

### 025. How does OIDC improve CI cloud authentication?

It can replace stored long-lived credentials with short-lived federation. Security still depends on issuer, audience, subject, repository/environment restrictions, and narrowly scoped cloud permissions.

### 026. How would you investigate a slow pipeline?

Separate queue time from execution and map the critical path. Examine flaky tests, duplicated jobs, caches, artifact transfer, and approval waits before reducing test coverage.

### 027. What does a Kubernetes controller do?

It reconciles observed state toward desired state. API acceptance is not application readiness, and multiple controllers need explicit ownership to avoid conflicting updates.

### 028. Why is a Pod not a permanent server?

Pods can be replaced and rescheduled; addresses and local state may change. Use controllers, stable service access, and explicit persistent storage for enduring requirements.

### 029. How do requests and limits differ?

Requests inform scheduling/resource allocation; limits constrain runtime use. Explain CPU throttling, memory termination, startup peaks, and the impact of requests on utilization-based autoscaling.

### 030. How do startup, readiness, and liveness probes differ?

Startup accommodates initialization; readiness controls traffic eligibility; liveness requests restart for a recoverable unhealthy process. Avoid dependency-driven restart storms.

### 031. How do you diagnose Pending Pods?

Read scheduling events and inspect capacity, requests, taints, affinity, topology, quotas, and storage binding. Increasing replicas cannot create suitable node capacity by itself.

### 032. How do you diagnose CrashLoopBackOff?

Inspect current and previous logs, exit reason, startup configuration, secrets, dependencies, probes, and limits. The backoff is a retry behavior, not the underlying cause.

### 033. Why can a Service have no endpoints?

Selectors may not match labels, Pods may be unready, or endpoint/controller behavior may differ. Check EndpointSlices, ports, namespace, and actual Pod state before changing networking.

### 034. What does a PodDisruptionBudget protect?

It limits supported voluntary evictions according to availability requirements. It does not prevent involuntary failures or every deletion, and can block maintenance without spare capacity.

### 035. Why can NetworkPolicy fail to restrict traffic?

The CNI may not enforce it, selectors may be wrong, or the policy may not cover the relevant ingress/egress path. Test behavior from real sources and destinations.

### 036. How do you plan a Kubernetes upgrade?

Inventory versions and API removals, check provider/add-on compatibility and skew, rehearse, protect data, reserve capacity, roll gradually, and validate user behavior after each stage.

### 037. How do Helm and Kustomize differ?

Helm packages parameterized charts and releases; Kustomize transforms resources through bases/overlays. Choose for the configuration contract and reviewability, then validate rendered resources.

### 038. Does GitOps automatically make deployments safe?

No. It provides reviewed desired state and reconciliation, but bad configuration, broad controller permissions, unsafe pruning, and incompatible data changes can still cause outages.

### 039. What should happen to an emergency manual GitOps fix?

Identify the authoritative controller, scope any temporary reconciliation pause, preserve the recovery change in source, and restore normal ownership with an audit trail.

### 040. Why can application rollback fail after a database change?

The old code may not understand new data/schema, and new writes may be lost by a restore. Use compatibility windows, expand/contract, and explicit roll-forward or reconciliation.

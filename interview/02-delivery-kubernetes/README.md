# Interview preparation: delivery and Kubernetes

[Interview index](../README.md) · [Home](../../README.md)

Questions 021–040: pipelines, pipeline security, Kubernetes workloads, packaging, and GitOps. Core for **DevOps** and **platform** engineers; SREs need the Kubernetes questions. Answer in your own words, add an example, and use the **Read more** links to go deeper.

### 021. Why build once and promote the same artifact by digest?

So that what you tested is exactly what you deploy. Rebuilding for each environment can pull different dependency versions or tools, even from identical source code. Tags such as `latest` or `v1` can be moved to other content; a digest (`sha256:...`) identifies the content exactly. Promote the digest through environments and record which digest runs where.

**Read more:** [06 · Builds and artifacts](../../topics/06-builds-artifacts-dependencies/README.md) · [11 · CI/CD design](../../topics/11-ci-cd-design/README.md)

### 022. What is a trust boundary in a pipeline?

A point where something less trusted meets something more powerful. Examples: pull-request code from a fork running on a runner that holds secrets; a cache written by an untrusted job and read by a deployment job; a build job that can push to the production registry. At each boundary, decide what may cross, with which credentials, and what is checked. Keep untrusted code away from secrets and deployment permissions.

**Read more:** [11 · CI/CD design](../../topics/11-ci-cd-design/README.md) · [12 · GitHub Actions](../../topics/12-github-actions/README.md) · [23 · Supply chain](../../topics/23-devsecops-supply-chain/README.md)

### 023. How should you control GitHub Actions dependencies?

Third-party actions run with your workflow's permissions and secrets, and their tags can be moved to new code. Pin each action to a full commit SHA, or use GitHub's workflow dependency lockfile; pin reusable workflows separately; keep pins current with Dependabot or Renovate; review new actions before use; and set minimal `permissions` for the job token.

**Read more:** [12 · GitHub Actions](../../topics/12-github-actions/README.md)

### 024. Why is running pull-request code with privileges dangerous?

Anyone who can open a pull request controls the code the pipeline runs. If that run has secrets or a write token (for example, a `pull_request_target` workflow that checks out the pull request's code, or a self-hosted runner shared with deployment jobs), an attacker can steal the secrets or push malicious changes. Run untrusted code without secrets, with read-only tokens, on isolated short-lived runners, and pass its results to privileged jobs only as data that is checked.

**Read more:** [12 · GitHub Actions](../../topics/12-github-actions/README.md)

### 025. How does OIDC improve CI authentication to the cloud?

Instead of storing a long-lived cloud key as a secret, the job receives a signed OIDC token that describes it (repository, branch, environment). The cloud trusts the CI provider and exchanges the token for short-lived credentials. The security depends on the trust conditions: restrict the audience and subject (for example, only the `main` branch of this repository, deploying to the production environment) and keep the role's permissions narrow.

**Read more:** [12 · GitHub Actions](../../topics/12-github-actions/README.md) · [22 · IAM and secrets](../../topics/22-iam-secrets/README.md)

### 026. How would you investigate a slow pipeline?

Separate time spent waiting for a runner from time spent running. Find the critical path: the chain of jobs that sets the total duration. Then check cache hit rates, flaky tests and retries, duplicated work, artifact transfers, and waits for manual approval. Fix the largest contributor first, and do not cut tests blindly. Question 103 has a longer walk-through.

**Read more:** [11 · CI/CD design](../../topics/11-ci-cd-design/README.md) · [45 · Developer experience](../../topics/45-developer-experience/README.md)

### 027. What does a Kubernetes controller do?

A controller is a loop that compares the desired state (objects stored in the API server) with the actual state, and acts to make them match, again and again. For example, the Deployment controller manages ReplicaSets, and the ReplicaSet controller creates or deletes pods until the count is right. Controllers react to the current state rather than to single events, so they recover even if they miss an event.

**Read more:** [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md) · [54 · Operators and CRDs](../../topics/54-kubernetes-operators-crds/README.md)

### 028. Why is a pod not a permanent server?

Pods are disposable. They are replaced during rollouts, node failures, evictions, and scaling, each time with a new IP address and usually a new name (StatefulSets keep stable names and storage). Do not keep important data on a pod's filesystem or hard-code pod IPs: use Services for stable addresses, volumes for data, and controllers to recreate pods.

**Read more:** [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md)

### 029. How do resource requests and limits differ?

- **Requests** are what the scheduler reserves for a container on a node. They decide placement and the CPU share a container gets when the node is busy.
- **Limits** are the maximum. A container above its CPU limit is throttled; a container above its memory limit is killed (OOMKilled).

Requests set too low overload nodes; limits set too tight cause throttling or OOM kills. Requests and limits together also set the pod's QoS class (Guaranteed, Burstable, or BestEffort), which affects eviction order.

**Read more:** [09 · Kubernetes production](../../topics/09-kubernetes-production/README.md) · [53 · Autoscaling](../../topics/53-autoscaling/README.md)

### 030. How do startup, readiness, and liveness probes differ?

| Probe | Question | When it fails |
|---|---|---|
| Startup | Has the application finished starting? | The other probes wait; after too many failures the container restarts |
| Readiness | Can the pod receive traffic now? | The pod is removed from Service endpoints but not restarted |
| Liveness | Is the container stuck? | The kubelet restarts the container |

A liveness probe should not check dependencies: a database outage would then restart every pod and make the incident worse.

**Read more:** [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md)

### 031. How do you diagnose pods stuck in Pending?

`Pending` means the pod was accepted but is not running yet. Run `kubectl describe pod` and read the events. Common causes: no node has enough free CPU or memory for the requests; node selectors, affinity rules, or taints that no node satisfies; a PersistentVolumeClaim that is not bound (often a zone mismatch); a quota that is exhausted; or a slow image pull. Fix the constraint or add capacity; a node autoscaler, if configured, should react to unschedulable pods.

**Read more:** [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md) · [09 · Kubernetes production](../../topics/09-kubernetes-production/README.md) · [53 · Autoscaling](../../topics/53-autoscaling/README.md)

### 032. How do you diagnose CrashLoopBackOff?

The container keeps starting and exiting, and the kubelet waits longer between each restart. Read `kubectl describe pod` (exit code, reason, events) and `kubectl logs POD --previous`. Common causes: an application error at startup, missing configuration or secrets, an unavailable dependency, OOMKilled, a wrong command, or a liveness probe that is too strict. Question 107 has a full walk-through.

**Read more:** [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md) · [44 · Troubleshooting](../../topics/44-troubleshooting-method/README.md)

### 033. Why might a Service have no endpoints?

- The Service's selector does not match the pods' labels (a typo, or the wrong namespace).
- Pods exist but are not ready, so they are left out.
- No pods are running at all.

Compare `kubectl get endpointslices -l kubernetes.io/service-name=NAME` with `kubectl get pods --show-labels`. A wrong `targetPort` is a different problem: endpoints exist, but connections fail.

**Read more:** [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md) · [51 · Kubernetes networking](../../topics/51-kubernetes-networking/README.md)

### 034. What does a PodDisruptionBudget protect against?

**Voluntary** disruptions: node drains during upgrades, autoscaler consolidation, and other evictions through the eviction API. It sets how many pods must stay available (or how many may be unavailable), so a drain waits instead of removing too many replicas at once. It does not protect against involuntary failures such as a node crash, and a budget that is too strict (for example, `minAvailable` equal to the replica count) blocks upgrades.

**Read more:** [09 · Kubernetes production](../../topics/09-kubernetes-production/README.md)

### 035. Why might a NetworkPolicy fail to restrict traffic?

- The cluster's network plugin (CNI) does not enforce NetworkPolicy, so policies are silently ignored.
- The policy does not select the pods you think it does (labels, namespace).
- Policies only add allowed traffic. A pod is isolated only in the directions (ingress or egress) listed by a policy that selects it, and another policy may allow the traffic.
- Pods on the host network behave differently.

Test with real connections from a debug pod.

**Read more:** [51 · Kubernetes networking](../../topics/51-kubernetes-networking/README.md) · [56 · Network security](../../topics/56-network-security-zero-trust/README.md)

### 036. How do you plan a Kubernetes upgrade?

Read the release notes; find removed APIs used by your manifests and charts; check add-on and provider compatibility; upgrade a non-production cluster first; upgrade the control plane before node pools, within the supported version skew; protect workloads with PodDisruptionBudgets and surge capacity; monitor; and have a fallback plan. Question 146 covers fleets of clusters.

**Read more:** [09 · Kubernetes production](../../topics/09-kubernetes-production/README.md)

### 037. How do Helm and Kustomize differ?

**Helm** is a package manager: charts are templates filled with values, versioned, shared through repositories, and installed as releases that Helm can upgrade and roll back. **Kustomize** works with plain YAML plus overlays and patches, with no template language, and is built into `kubectl` (`kubectl apply -k`). Helm suits distributing software to others; Kustomize suits environment variations of your own manifests. Many teams combine them.

**Read more:** [10 · Helm and Kustomize](../../topics/10-helm-kustomize/README.md)

### 038. Does GitOps automatically make deployments safe?

No. It makes deployments reviewed, recorded, and reproducible, but a bad change merged into Git is applied just as faithfully as a good one. You still need tests, policy checks, progressive delivery, health checks, and a rollback path, plus care with secrets and database migrations.

**Read more:** [15 · GitOps](../../topics/15-gitops/README.md) · [14 · Release engineering](../../topics/14-release-engineering/README.md)

### 039. What should happen to an emergency manual fix in a GitOps setup?

Either make the fix through Git using a fast review path, or pause automatic syncing for that application, apply the fix, commit the same change to Git straight away, and resume syncing. Otherwise the GitOps agent reverts the fix, or Git stops describing reality. Record the step in the incident timeline.

**Read more:** [15 · GitOps](../../topics/15-gitops/README.md) · [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md)

### 040. Why can rolling back an application fail after a database change?

Rolling back code does not roll back the schema or the data. The old code may not understand the new schema (a dropped or renamed column, a new required field), or it may not read data written by the new version. Use expand and contract, so old and new code both work during the transition, and plan to fix forward.

**Read more:** [14 · Release engineering](../../topics/14-release-engineering/README.md) · [32 · Databases](../../topics/32-databases-data-reliability/README.md)

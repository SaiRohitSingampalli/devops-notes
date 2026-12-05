# 09 · Kubernetes production operations

[Index](../../README.md) · [← 08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [10 Helm and Kustomize →](../10-helm-kustomize/README.md)

> **In short:** Running Kubernetes in production means more than having replicas. This chapter covers keeping workloads available through node failures and maintenance, sizing resources, managing nodes and add-ons, monitoring clusters, upgrading safely, backing up and recovering, capacity and cost, control-plane health at scale, and running Kubernetes as a platform for other teams.

**Before you start:** Kubernetes fundamentals (chapter 08). Prometheus basics (chapter 26) help for the monitoring section.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [15 GitOps](../15-gitops/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [53 Autoscaling](../53-autoscaling/README.md) · [54 Operators and CRDs](../54-kubernetes-operators-crds/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Rollouts, resource settings, and upgrades |
| SRE | Core | Capacity, disruptions, and cluster failure modes |
| Platform engineer | Core | Running clusters as a product for many teams |

## Contents

- [1. What "production-ready" means for a cluster](#1-what-production-ready-means-for-a-cluster)
- [2. Cluster inventory and ownership](#2-cluster-inventory-and-ownership)
- [3. Keeping workloads available](#3-keeping-workloads-available)
- [4. Right-sizing resources](#4-right-sizing-resources)
- [5. Nodes: pools, maintenance, and health](#5-nodes-pools-maintenance-and-health)
- [6. Cluster add-ons and their lifecycle](#6-cluster-add-ons-and-their-lifecycle)
- [7. Observability for clusters](#7-observability-for-clusters)
- [8. Upgrades](#8-upgrades)
- [9. Backup and disaster recovery](#9-backup-and-disaster-recovery)
- [10. Capacity management](#10-capacity-management)
- [11. Security operations](#11-security-operations)
- [12. Control-plane health and scale (advanced)](#12-control-plane-health-and-scale-advanced)
- [13. DNS, connection tracking, and IP addresses at scale (advanced)](#13-dns-connection-tracking-and-ip-addresses-at-scale-advanced)
- [14. Multi-cluster and fleet management (advanced)](#14-multi-cluster-and-fleet-management-advanced)
- [15. Cost management (advanced)](#15-cost-management-advanced)
- [16. Running Kubernetes as a platform (for senior engineers)](#16-running-kubernetes-as-a-platform-for-senior-engineers)
- [17. Troubleshooting guide](#17-troubleshooting-guide)
- [18. Practice labs](#18-practice-labs)
- [19. Interview questions](#19-interview-questions)
- [20. Cheat sheet](#20-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–11 are what every team running production workloads on Kubernetes needs. Sections 12–15 cover control-plane health, networking at scale, fleets, and cost. Section 16 is for senior engineers running Kubernetes as a platform. Sections 17–20 are for practice.

## 1. What "production-ready" means for a cluster

A cluster is production-ready when people can **change it safely, see problems quickly, recover from failures, and explain who can do what**. Multiple replicas are only the start.

| Question | Evidence of readiness |
|---|---|
| Who owns this cluster and each workload on it? | Inventory with owners, on-call, and escalation (section 2) |
| Will a node or zone failure take an app down? | Replicas spread across zones, PodDisruptionBudgets, spare capacity (section 3) |
| Are resources sized from real data? | Requests based on measured usage; quotas; no BestEffort production pods (section 4) |
| Can nodes be patched and replaced without outages? | Drains tested; node pools with clear purposes (section 5) |
| Do we know when something breaks? | Cluster and workload alerts that page the right team (section 7) |
| Can we upgrade on schedule? | A tested upgrade process within the supported version window (section 8) |
| Can we recover from losing the cluster? | Rebuild from code plus data restores, rehearsed (section 9) |
| Is access controlled and audited? | RBAC reviewed, audit logs kept, Pod Security enforced (section 11) |

## 2. Cluster inventory and ownership

Keep a living inventory (ideally generated from code, not a spreadsheet):

| Item | Example |
|---|---|
| Cluster name, purpose, environment | `prod-eu-1`, customer-facing workloads |
| Owner and on-call | Platform team, PagerDuty schedule "k8s-platform" |
| Kubernetes version and upgrade window | 1.36.x, upgrade by the end of next quarter |
| Node pools | `system` (on-demand), `general` (on-demand), `batch` (spot) |
| Add-ons and versions | CNI, CoreDNS, ingress/gateway, cert-manager, autoscaler, policy engine, monitoring agents |
| Identities | Who has cluster-admin, how CI deploys, how workloads reach cloud APIs |
| Dependencies for recovery | Git repositories, image registry, secret manager, DNS, identity provider |
| Tenants | Namespaces with owning teams, quotas, and contacts |

An unowned namespace or add-on is a future incident with nobody to call.

## 3. Keeping workloads available

### Replicas and spreading

Run at least two replicas of anything users depend on, and **spread them across failure domains** (nodes and zones) so one failure cannot take all of them:

```yaml
spec:
  replicas: 3
  template:
    spec:
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: topology.kubernetes.io/zone
          whenUnsatisfiable: DoNotSchedule
          labelSelector:
            matchLabels: { app: checkout }
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: ScheduleAnyway
          labelSelector:
            matchLabels: { app: checkout }
```

Spreading only helps if the rest of the system survives too: losing a zone also removes a third of your **capacity**, so the remaining nodes need room for the displaced pods (section 10), and zonal disks can keep stateful pods pinned to the failed zone.

### PodDisruptionBudgets (PDBs)

A PDB limits how many pods of an app can be taken down **voluntarily** at once: node drains, cluster autoscaler scale-down, and upgrades that use the eviction API.

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: checkout
spec:
  maxUnavailable: 1            # or minAvailable: 2
  selector:
    matchLabels: { app: checkout }
```

| What a PDB does | What it does not do |
|---|---|
| Makes drains wait until enough replicas are healthy elsewhere | Protect against node crashes, hardware failures, or OOM kills |
| Protects quorum-based systems (keep 2 of 3 members) | Stop someone running `kubectl delete pod` directly |
| Slows autoscaler scale-down safely | Create capacity for evicted pods |

**PDB mistakes that block maintenance forever:**
- `minAvailable` equal to the replica count (for example `minAvailable: 3` with 3 replicas): nothing can ever be evicted.
- A PDB on a single-replica app with `minAvailable: 1`.
- A PDB on an app whose pods are already unhealthy: the budget is already "used up". Newer Kubernetes versions support `unhealthyPodEvictionPolicy: AlwaysAllow` so unhealthy pods can still be evicted.

### Priority classes

Mark what matters most so it wins when capacity runs out:

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: business-critical
value: 100000
preemptionPolicy: PreemptLowerPriority
description: "Customer-facing services"
```

Pods with higher priority are scheduled first and can preempt (evict) lower-priority pods. Use a few clear levels; if everything is "critical", nothing is. Never use the built-in `system-cluster-critical` and `system-node-critical` classes for applications.

### Graceful shutdown

Every production workload needs readiness probes, SIGTERM handling, a preStop delay, and a grace period long enough for in-flight work (chapter 08, section 16). Without these, every deployment and every node drain causes errors.

## 4. Right-sizing resources

Requests decide scheduling, node count, autoscaling, and cost. Wrong requests cause both outages and waste.

**Set requests from measurements, not guesses:**

```promql
# Peak-ish CPU per container over a week (cores)
quantile_over_time(0.95, rate(container_cpu_usage_seconds_total{namespace="shop", container!=""}[5m])[7d:5m])

# Highest memory working set per container over a week (bytes)
max_over_time(container_memory_working_set_bytes{namespace="shop", container!=""}[7d])
```

A common starting point: CPU request near typical-busy usage, memory request and limit at peak usage plus headroom (for example 20–30%), revisited after each major change. The **Vertical Pod Autoscaler in recommendation mode** (`updateMode: "Off"`) produces suggestions without changing anything (chapter 53).

**Defaults for teams that forget:** a `LimitRange` per namespace sets default requests and limits, so nothing runs as BestEffort by accident:

```yaml
apiVersion: v1
kind: LimitRange
metadata:
  name: defaults
  namespace: shop
spec:
  limits:
    - type: Container
      defaultRequest: { cpu: 100m, memory: 128Mi }
      default: { memory: 256Mi }
      max: { memory: 4Gi }
```

**Budgets per team:** a `ResourceQuota` caps total requests and object counts per namespace.

**The CPU-limit decision.** CPU limits cause throttling that hurts latency even at modest average use (chapter 02, section 16). Many platforms set CPU requests on everything, omit CPU limits for latency-sensitive services, and always set memory limits. Whatever you choose, monitor throttling:

```promql
sum by (namespace, pod) (rate(container_cpu_cfs_throttled_periods_total[5m]))
/
sum by (namespace, pod) (rate(container_cpu_cfs_periods_total[5m]))
```

## 5. Nodes: pools, maintenance, and health

### Node pools

Group nodes by purpose, with taints and labels so workloads land where they should:

| Pool | Purpose | Typical setup |
|---|---|---|
| System | Cluster add-ons (DNS, ingress, monitoring) | On-demand, tainted so only system pods run there |
| General | Most application workloads | On-demand, several instance sizes |
| Spot or preemptible | Interruptible batch and stateless work | Cheaper; tainted; workloads must tolerate interruption |
| Specialized | GPUs, high memory, local NVMe | Tainted; only matching workloads tolerate them |

### What a node can actually run

```bash
kubectl describe node NODE     # look at Capacity, Allocatable, Allocated resources, Conditions
```

- **Capacity**: the machine's total CPU, memory, and pod slots.
- **Allocatable**: what is left for pods after the kubelet reserves resources for the OS and Kubernetes itself (`kube-reserved`, `system-reserved`) and an eviction threshold.
- **Allocated**: the sum of requests (and limits) of pods on the node. A node is "full" for the scheduler when requests reach allocatable, even if real usage is low.
- **Conditions**: `Ready`, `MemoryPressure`, `DiskPressure`, `PIDPressure`, `NetworkUnavailable`.

The default limit is 110 pods per node; cloud network plugins may impose lower limits based on available IP addresses (section 13).

### Node pressure and eviction

When a node runs low on memory or disk, the kubelet **evicts** pods to protect the node (BestEffort first, then Burstable pods using more than their requests). Disk pressure often comes from container logs, images, or `emptyDir` volumes. Set `ephemeral-storage` requests and limits for pods that write a lot locally. The kubelet also garbage-collects unused images when disk usage passes a high threshold (85% by default).

### Maintenance: cordon, drain, uncordon

```bash
kubectl cordon NODE                                   # no new pods
kubectl drain NODE --ignore-daemonsets --delete-emptydir-data --timeout=10m
#   evicts pods through the eviction API, so PodDisruptionBudgets are respected
# ...patch, reboot, or replace the node...
kubectl uncordon NODE
```

`drain` refuses to evict pods not managed by a controller (they would be lost) unless forced, and waits on PDBs. **Do not bypass PDBs** (`--disable-eviction`) as a first resort; find out why the budget blocks (section 17).

Most cloud platforms replace nodes rather than patch them: managed node groups and node auto-provisioners roll nodes by creating new ones and draining old ones. Configure **surge** settings so capacity stays available during the roll.

### Node health

Run the **node problem detector** (or your provider's node auto-repair) to detect kernel issues, runtime failures, and hardware faults and report them as node conditions. Unhealthy nodes should be drained and replaced automatically.

## 6. Cluster add-ons and their lifecycle

Add-ons are production software with their own versions, upgrades, and failure modes:

| Add-on | Job | If it breaks |
|---|---|---|
| CNI plugin | Pod networking (chapter 51) | New pods get no IP; cross-node traffic fails |
| CoreDNS | Cluster DNS | Almost every service call fails |
| kube-proxy (or eBPF replacement) | Service routing | Services stop routing |
| CSI drivers | Attach and mount volumes | Stateful pods cannot start |
| metrics-server | Resource metrics for `kubectl top` and autoscaling | Autoscalers stop scaling |
| Ingress or Gateway controller | External HTTP traffic (chapter 38) | Sites go down |
| cert-manager | Certificate issuance and renewal (chapter 60) | Certificates silently expire later |
| external-dns | DNS records for services | New services are not reachable by name |
| Cluster autoscaler or Karpenter | Node scaling (chapter 53) | Pending pods; no scale-down |
| Policy engine (Kyverno, Gatekeeper) | Admission policies (chapter 24) | Can block **all** deployments if its webhook fails |
| GitOps controller (Argo CD, Flux) | Applies desired state (chapter 15) | Changes stop deploying; or wrong changes keep being applied |
| Monitoring and logging agents | Telemetry (chapters 25–27) | You are blind during incidents |

Manage add-ons like applications: versioned, deployed through GitOps, upgraded on a schedule, with compatibility checked against the Kubernetes version, and monitored. Prefer the provider's managed add-ons where they meet your needs.

## 7. Observability for clusters

### Where the data comes from

| Source | Provides |
|---|---|
| kube-state-metrics | Object state: desired versus available replicas, pod phases, restarts, PVC status |
| kubelet and cAdvisor | Container CPU, memory, throttling, filesystem, network |
| node-exporter | Node CPU, memory, disk, network, PSI |
| Control plane metrics | API server request rates, latency, errors; scheduler; etcd (if visible) |
| Kubernetes events | Scheduling failures, image pulls, probe failures (short-lived: export them) |
| Container logs | Application and add-on logs (chapter 27) |
| Audit logs | Who did what through the API (section 11) |

The `kube-prometheus-stack` Helm chart bundles Prometheus, Alertmanager, Grafana, exporters, and a well-tested set of alert rules, and is a common starting point (chapter 26).

### Alerts every cluster needs

| Alert | Example PromQL | Why |
|---|---|---|
| Pod crash-looping | `increase(kube_pod_container_status_restarts_total[15m]) > 3` | App or config broken |
| Deployment not at desired replicas | `kube_deployment_status_replicas_available < kube_deployment_spec_replicas` (for 15m) | Rollout stuck or capacity issue |
| Pods pending too long | `sum by (namespace) (kube_pod_status_phase{phase="Pending"}) > 0` (for 15m) | Scheduling or capacity problem |
| Node not ready | `kube_node_status_condition{condition="Ready",status="true"} == 0` (for 5m) | Node failure |
| Volume filling up | `kubelet_volume_stats_available_bytes / kubelet_volume_stats_capacity_bytes < 0.10` | Data loss risk |
| API server errors | `sum(rate(apiserver_request_total{code=~"5.."}[5m])) / sum(rate(apiserver_request_total[5m])) > 0.01` | Control plane trouble |
| API server latency | `histogram_quantile(0.99, sum by (le, verb) (rate(apiserver_request_duration_seconds_bucket{verb!~"WATCH\|CONNECT"}[5m]))) > 1` | Slow deploys and controllers |
| Certificates expiring | Client and serving certificate expiry metrics, or blackbox probes | Sudden cluster-wide failure |
| Job failed | `kube_job_status_failed > 0` | Batch work not done |

Route workload alerts to the **owning team** (use namespace labels for routing), and platform alerts to the platform team. Base user-facing paging on SLOs (chapter 28), not on every pod restart.

**Events disappear** (they are kept for about an hour by default). Ship them to your logging system with an event exporter so you can investigate yesterday's incident.

## 8. Upgrades

Kubernetes releases about three minor versions a year, and each is supported for roughly a year. Staying current is mandatory work, not optional maintenance: falling behind means no security patches and a series of forced upgrades later.

### The version skew rules

| Component | Allowed relative to the API server |
|---|---|
| Other API server instances (HA) | Within one minor version |
| kube-controller-manager, kube-scheduler, cloud-controller-manager | Not newer; up to one minor older |
| kubelet | Not newer; up to three minor versions older |
| kube-proxy | Same rules as the kubelet |
| kubectl | One minor version newer or older |

This means: **upgrade the control plane first, one minor version at a time, then the nodes.** Managed providers may be stricter; follow their documentation.

### Before the upgrade

1. **Read the changelog and deprecation guide** for every version you will pass through.
2. **Find removed APIs** you still use: scan manifests and Helm releases with tools such as `kubent` or `pluto`, check the API server metric `apiserver_requested_deprecated_apis`, and use your provider's upgrade insights.
3. **Check every add-on's compatibility** with the target version (CNI, CSI, ingress, policy engines, operators). Upgrade add-ons first if needed.
4. **Back up** what you will need to recover (section 9).
5. **Rehearse** on a non-production cluster with representative workloads.

### During the upgrade

1. Upgrade the control plane (managed: one API call or click; self-managed: `kubeadm upgrade plan` and `kubeadm upgrade apply` on control-plane nodes in turn).
2. Upgrade add-ons that must match the new version.
3. Roll the nodes: create new nodes on the new version, drain old ones respecting PDBs, verify, repeat. Use surge capacity so the cluster never runs short.
4. After each step, check: nodes `Ready`, system pods healthy, DNS working, a test deployment succeeds, SLO dashboards normal.

### Blue/green clusters

For high-risk upgrades or major platform changes, build a new cluster on the new version, deploy everything to it through GitOps, shift traffic gradually (DNS or a global load balancer), and keep the old cluster until confident. It costs more and requires stateless workloads or a data plan, but makes rollback simple.

**You usually cannot downgrade a control plane in place.** Your rollback plan is "restore" or "move traffic to another cluster", decided before you start.

## 9. Backup and disaster recovery

### What needs protecting

| Item | How to protect it |
|---|---|
| Kubernetes objects (Deployments, Services, CRDs, RBAC) | **Git** (GitOps), the source of truth for rebuilding; optionally Velero backups of live objects |
| Persistent volume data | Volume snapshots, application-level backups (databases), Velero with snapshots or file-system backup (chapter 47) |
| Secrets and keys | External secret manager with its own backup; for sealed or encrypted secrets, the **decryption keys** stored outside the cluster |
| etcd (self-managed clusters only) | Regular encrypted snapshots stored off-cluster |
| External dependencies | DNS records, cloud load balancers, IAM roles, certificates: managed as code (chapter 16) |

### Velero

Velero backs up Kubernetes objects to object storage and volume data through snapshots or file-system copies:

```bash
velero backup create shop-daily --include-namespaces shop --snapshot-volumes
velero schedule create shop-nightly --schedule="0 2 * * *" --include-namespaces shop --ttl 720h
velero backup describe shop-daily --details
velero restore create --from-backup shop-daily --namespace-mappings shop:shop-restore-test
```

### etcd snapshots (self-managed control planes)

```bash
ETCDCTL_API=3 etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /var/backups/etcd-$(date +%F).db
```

Restoring etcd rolls the **entire cluster** back to that moment, which confuses controllers and anything that changed since. It is for disasters, not for undoing one bad change.

### Rebuild or restore?

For most clusters, the fastest and most reliable recovery is **rebuilding**: create a fresh cluster from infrastructure code, bootstrap GitOps to redeploy everything, and restore data from backups. This only works if you have practiced it. Measure it: "we can rebuild production in 2 hours" is a number you should know from a drill, not a guess (chapter 30).

## 10. Capacity management

| Question | How to answer |
|---|---|
| Can we lose a zone? | With N zones, keep enough spare allocatable capacity in the remaining zones for the lost zone's requests (often about 1/N extra) |
| Can we run an upgrade? | Surge nodes and drains need temporary headroom |
| How fast can we scale? | Node provisioning takes minutes; pre-provision headroom or keep low-priority placeholder pods (chapter 53) |
| Are we running out of quota? | Cloud quotas (vCPUs, IPs, load balancers, disks) and Kubernetes ResourceQuotas |
| Are we running out of IP addresses? | Pod IP ranges and subnet sizes (section 13) |

Track **requested capacity versus allocatable** (what scheduling sees) and **actual usage versus requests** (efficiency) separately. A cluster can be "full" for the scheduler while CPUs sit idle, because requests are inflated.

## 11. Security operations

Chapter 52 covers Kubernetes security in depth. Production essentials:

- **RBAC**: separate identities for humans, CI/CD, and workloads; no routine use of `cluster-admin`; quarterly access reviews; `kubectl auth can-i --list --as=...` to verify.
- **Pod Security Admission**: `restricted` for application namespaces, with documented exceptions for system components.
- **NetworkPolicies**: default deny with explicit allows, enforced by a capable network plugin. Creating a policy object proves nothing if the plugin does not enforce it.
- **Audit logging**: keep API audit logs (who changed what, who read Secrets) in central, tamper-resistant storage.
- **Image policy**: only images from approved registries, signed by your CI (verified at admission).
- **Runtime detection**: tools such as Falco alert on shells in containers, unexpected processes, or sensitive file access.
- **Admission webhooks are part of your availability**: give them replicas, PDBs, short timeouts, and explicit failure policies, and exclude system namespaces, so a broken webhook cannot block emergency fixes (section 12).
- **CIS benchmark** checks (for example with `kube-bench`) and your provider's security posture tools.

## 12. Control-plane health and scale (advanced)

### The API server

Everything goes through it, so its latency and errors affect deployments, autoscaling, and controllers.

| Problem | Symptom | Cause and fix |
|---|---|---|
| Expensive list requests | High API latency and memory; slow `kubectl get` | Clients listing all objects cluster-wide repeatedly; use informers (watch-based caches), pagination, label selectors |
| A misbehaving client floods the API | Others get HTTP 429 | **API Priority and Fairness** queues and limits requests per client class; check `apiserver_flowcontrol_rejected_requests_total` |
| Slow admission webhooks | Every create and update is slow; deploys time out | Webhook latency; set short `timeoutSeconds`, run enough replicas, scope with `namespaceSelector` and `matchConditions` |
| Webhook down with `failurePolicy: Fail` | Matching requests (often all pod creation) fail | Restore the webhook or, with care, remove or scope its configuration |
| Too many objects | Slow lists, large etcd | Clean up completed Jobs (`ttlSecondsAfterFinished`), old ReplicaSets (`revisionHistoryLimit`), events |

### etcd (where you run it)

- Needs fast, dedicated disks: write latency (WAL fsync) directly sets API write latency.
- Watch database size against its quota; the API server compacts old revisions automatically, but disk space is reclaimed only by **defragmentation**.
- Keep an odd number of members (3 or 5) for quorum; losing a majority makes the cluster read-only.
- Back it up (section 9) and monitor leader changes and fsync durations.

### Large clusters

Kubernetes documents tested limits for a single cluster: up to about 5,000 nodes, 110 pods per node, 150,000 total pods, and 300,000 total containers. Long before those numbers, controllers, DNS, networking, and observability tools become bottlenecks. Many organizations prefer more, smaller clusters.

## 13. DNS, connection tracking, and IP addresses at scale (advanced)

- **DNS load.** Every pod's lookups go to CoreDNS. With the default `ndots:5`, a lookup of an external name such as `api.example.com` first tries several cluster suffixes, multiplying queries (chapter 51). Scale CoreDNS with the cluster, consider **NodeLocal DNSCache** (a caching agent on each node), and lower `ndots` for pods that mostly call external names:

  ```yaml
  dnsConfig:
    options:
      - name: ndots
        value: "2"
  ```

- **Connection tracking.** Service traffic and NAT use the kernel's conntrack table; busy nodes can fill it, causing dropped connections (`nf_conntrack: table full` in `dmesg`). A known Linux race with UDP DNS packets also caused intermittent 5-second DNS delays on some clusters; node-local DNS caches, TCP to upstream, and newer kernels mitigate it.
- **IP address exhaustion.** Cloud network plugins that give pods real VPC addresses can run out of IPs or of per-node address slots. Symptoms: pods stuck in `ContainerCreating` with "failed to assign an IP address". Fixes depend on the provider: prefix delegation, extra (secondary) CIDR ranges for pods, overlay networking modes, or larger subnets. Plan pod IP ranges with the address plan (chapter 03).

## 14. Multi-cluster and fleet management (advanced)

Once you have more than a handful of clusters, manage them as a fleet:

- **Declarative cluster creation**: Terraform modules or Cluster API define clusters as code, so a new cluster is a pull request.
- **A standard blueprint**: the same add-ons, policies, monitoring, and RBAC on every cluster, delivered by GitOps (for example Argo CD ApplicationSets that target every registered cluster, chapter 15).
- **Fleet upgrades in waves**: non-production clusters first, then production clusters region by region, with health gates between waves.
- **Central visibility**: one place to see versions, health, and policy compliance across clusters.
- **Traffic across clusters**: global load balancing or DNS for active-active services (chapter 46), and service meshes or multi-cluster networking only where needed (chapters 38 and 51).

## 15. Cost management (advanced)

Kubernetes cost is driven by **requested** resources (they decide how many nodes you need), not by what pods actually use.

| Lever | How |
|---|---|
| Right-size requests | Compare requests with measured usage (section 4); VPA recommendations |
| Bin packing | Node autoscalers that consolidate underused nodes (chapter 53) |
| Spot capacity | Interruptible pools for batch and stateless work |
| Scale down idle environments | Schedules for non-production namespaces and clusters |
| Cheaper CPU architectures | ARM nodes, where workloads support them |
| Showback | Allocate cost per namespace or team with tools such as OpenCost (chapter 36) |
| Hidden costs | Load balancers per Service, cross-zone traffic, logging volume, persistent disks left behind by deleted claims with `Retain` |

A useful efficiency number per namespace: **actual usage ÷ requests**. Values far below 1 mean you pay for reserved capacity nobody uses.

## 16. Running Kubernetes as a platform (for senior engineers)

### Define the platform's service

| Platform SLO | Example target |
|---|---|
| API availability | 99.9% of requests succeed over 30 days |
| Pod start time (image cached) | 99% of pods running within 30 s of creation |
| DNS | 99.99% of lookups succeed; p99 under 50 ms |
| Ingress availability | Matches the most demanding tenant's needs |
| Upgrade currency | Every cluster on a supported minor version; upgrades completed within an agreed window after release |

### Clarify responsibilities

| Area | Platform team | Application teams |
|---|---|---|
| Cluster lifecycle, upgrades, add-ons | Owns | Tests their apps on new versions in time |
| Node pools and capacity | Owns | Sets accurate requests |
| Namespaces, quotas, base policies | Owns | Requests changes through a defined process |
| Workload manifests, probes, PDBs | Provides templates and guardrails | Owns |
| Application alerts and on-call | Provides tooling | Owns |
| Incident response for platform failures | Owns | Reports and helps diagnose |

### Make the right way the easy way

Provide templates (Helm charts or Kustomize bases) with probes, resources, PDBs, security settings, and spreading already filled in (chapter 10); validate them with admission policies; publish runbooks; and measure tenant friction (chapter 34). Communicate upgrades and deprecations early, with automated reports listing which teams still use APIs that will be removed.

## 17. Troubleshooting guide

| Symptom | Likely cause | Check and fix |
|---|---|---|
| Node `NotReady` | kubelet stopped, container runtime down, network to the API server lost, disk or memory pressure, expired kubelet certificate | `kubectl describe node`; node `journalctl -u kubelet`; runtime status; replace the node if unsure |
| Drain hangs on a pod | PDB cannot be satisfied (too few healthy replicas, `minAvailable` too high), pod without a controller, very long termination | `kubectl get pdb -A`; fix the app or the budget; do not just force it |
| Pods `Evicted` with `DiskPressure` | Logs, images, or `emptyDir` filling the node disk | Node disk usage; log rotation; `ephemeral-storage` limits; image cleanup |
| Pods evicted for memory pressure | Pods without memory requests or using far more than requested | Set requests and limits; check node memory |
| Intermittent DNS timeouts | CoreDNS overloaded, `ndots` lookup storms, conntrack issues, a NetworkPolicy blocking DNS | CoreDNS metrics and logs; NodeLocal DNSCache; allow UDP and TCP 53 |
| `kubectl` and deploys are slow | Slow webhooks, expensive list calls, etcd latency | API server latency by verb and resource; webhook latency; APF rejections |
| Every pod creation fails with a webhook error | An admission webhook is down and set to fail closed | Restore it; scope `namespaceSelector` to exclude system namespaces; review `failurePolicy` |
| After an upgrade, a chart or manifest fails | A removed API version | Update manifests to supported API versions; rerun deprecation scans |
| Pods stuck `ContainerCreating`: "failed to assign an IP address" | Pod IPs exhausted | Network plugin capacity settings, subnet sizes, prefix delegation |
| `Multi-Attach error` for a volume | A ReadWriteOnce disk is still attached to the old node | Wait for detach after the old pod is gone; check the node; avoid forcing unless the old node is truly dead |
| Pending pods but the autoscaler adds no nodes | Node group at maximum, pod fits no node type, taints, zone-pinned volume, cloud quota | Autoscaler logs and events; pod's `describe` events |
| Cluster certificates expired (self-managed) | Control-plane certificates not renewed | `kubeadm certs check-expiration`; renew; automate |
| A namespace cannot be deleted | Finalizers on objects inside, or an unavailable API extension | `kubectl api-resources` for failing APIs; check remaining objects and finalizers |

## 18. Practice labs

### Lab 1: drain a node and watch PDBs work (basic)

```bash
cat > kind-3.yaml <<'EOF'
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
  - role: worker
  - role: worker
EOF
kind create cluster --name prod-lab --config kind-3.yaml
kubectl create deployment web --image=nginx:stable --replicas=3
kubectl create pdb web --selector=app=web --min-available=2
kubectl get pods -o wide
kubectl drain prod-lab-worker --ignore-daemonsets --delete-emptydir-data --timeout=2m
kubectl get pods -o wide        # pods moved; never fewer than 2 ready
kubectl uncordon prod-lab-worker
```

Now set `--min-available=3`, try the drain again, and explain why it never finishes.

### Lab 2: simulate a node failure (intermediate)

```bash
docker stop prod-lab-worker2          # the "node" disappears
kubectl get nodes -w                  # NotReady after about 40 s
kubectl get pods -o wide -w           # pods are recreated elsewhere only after the default 5-minute toleration
docker start prod-lab-worker2
```

Find the default `node.kubernetes.io/unreachable` toleration in a pod's YAML (`tolerationSeconds: 300`) and explain how lowering it changes recovery time and risk.

### Lab 3: a webhook that blocks everything (intermediate)

```bash
cat > broken-webhook.yaml <<'EOF'
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingWebhookConfiguration
metadata:
  name: lab-broken
webhooks:
  - name: broken.lab.example.com
    admissionReviewVersions: ["v1"]
    sideEffects: None
    failurePolicy: Fail
    timeoutSeconds: 5
    clientConfig:
      service:
        name: does-not-exist
        namespace: default
        path: /validate
    rules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE"]
        resources: ["pods"]
EOF
kubectl apply -f broken-webhook.yaml
kubectl run test --image=nginx:stable     # fails: the webhook cannot be called
kubectl delete -f broken-webhook.yaml
```

Change `failurePolicy` to `Ignore` and repeat. Write down which policy you would choose for a security webhook and for a cost-labeling webhook, and why.

### Lab 4: right-size from data (intermediate)

Install metrics-server in kind (it needs the `--kubelet-insecure-tls` argument in kind clusters), run `kubectl top pods` for a deployment under some load, and propose new requests and limits. Compare them with what the manifest currently asks for.

### Lab 5: deprecated API scan (advanced)

Write a manifest using a removed API (for example `apiVersion: policy/v1beta1` for a PodDisruptionBudget) and try to apply it: the API server rejects it. Then run a scanner such as `pluto detect-files -d .` (if installed) on a folder of manifests and fix what it reports.

### Lab 6: back up and restore a namespace (advanced)

Install MinIO as an S3-compatible store and Velero in a kind cluster (follow Velero's documentation), back up a namespace with a ConfigMap and a Deployment, delete the namespace, restore it, and record how long each step took.

### Lab 7: write the platform SLO document (senior)

Using section 16, write SLOs for a shared cluster, including how each is measured (which metric or probe), who is paged, and what happens to tenant deployments when the platform's error budget is exhausted.

## 19. Interview questions

<details><summary><b>1. (Basic) What is a PodDisruptionBudget, and what does it not protect against?</b></summary>

It limits how many pods of an app can be voluntarily disrupted at once through the eviction API: drains, autoscaler scale-down, upgrades. It does not protect against node crashes, OOM kills, or direct pod deletion, and it does not create capacity. Misconfigured (for example `minAvailable` equal to replicas) it blocks maintenance indefinitely.

</details>

<details><summary><b>2. (Basic) What does <code>kubectl drain</code> do?</b></summary>

It cordons the node (no new pods), then evicts its pods through the eviction API, respecting PodDisruptionBudgets and grace periods, so controllers recreate them elsewhere. DaemonSet pods are skipped with `--ignore-daemonsets`, and pods using `emptyDir` need `--delete-emptydir-data`. Afterward you maintain the node and `uncordon` it.

</details>

<details><summary><b>3. (Basic) What is the difference between node capacity and allocatable?</b></summary>

Capacity is the machine's total resources. Allocatable subtracts what the kubelet reserves for the operating system and Kubernetes components plus the eviction threshold. The scheduler places pods against allocatable, using requests, not real usage.

</details>

<details><summary><b>4. (Intermediate) A cluster upgrade is stuck draining a node. What do you check?</b></summary>

Which pod blocks it and why: a PDB with no slack (too few healthy replicas, `minAvailable` too high, a single replica), pods failing readiness elsewhere so the budget cannot be met, no capacity for replacement pods, pods without controllers, very long termination grace periods, or local storage. Fix the cause; bypassing the budget is a risk decision, not the first command.

</details>

<details><summary><b>5. (Intermediate) Describe a safe Kubernetes minor-version upgrade.</b></summary>

Read the changelog and deprecations, scan for removed APIs, confirm add-on compatibility, back up, rehearse in non-production. Then upgrade the control plane one minor version at a time, update add-ons, roll nodes with surge capacity while respecting PDBs, and verify node health, DNS, a test deployment, and SLOs after each stage. Plan rollback as restore or traffic shift, since in-place downgrades are not supported.

</details>

<details><summary><b>6. (Intermediate) What are the version skew rules between the API server and kubelets?</b></summary>

Kubelets must never be newer than the API server and may be up to three minor versions older. Controller manager and scheduler may not be newer and may be one minor older. So you upgrade the control plane first, then nodes, one minor version at a time for the control plane.

</details>

<details><summary><b>7. (Intermediate) Which cluster alerts would you set up first?</b></summary>

Nodes not ready, pods crash-looping, deployments below desired replicas, pods pending too long, persistent volumes filling up, API server errors and latency, certificate expiry, and failing jobs, routed to the owning teams. User-facing paging should be SLO-based; infrastructure alerts often become tickets.

</details>

<details><summary><b>8. (Intermediate) Should you set CPU limits on production pods?</b></summary>

It is a trade-off. CPU limits cause throttling that increases tail latency even at modest average use; without them a pod can use idle CPU beyond its request, while requests still guarantee fair shares under contention. Many platforms require CPU requests and memory limits but omit CPU limits for latency-sensitive services. Measure throttling and decide per workload class.

</details>

<details><summary><b>9. (Advanced) An admission webhook outage blocked all deployments during an incident. How do you prevent a repeat?</b></summary>

Run the webhook highly available (replicas, PDB, spread), keep its timeout short, exclude system and emergency namespaces with `namespaceSelector` and `matchConditions`, choose `failurePolicy` per webhook deliberately, monitor its latency and errors, and document a tested emergency procedure for scoping or removing the configuration. Policy engines are part of the control plane's availability.

</details>

<details><summary><b>10. (Advanced) How would you recover from losing an entire cluster?</b></summary>

Recreate the cluster from infrastructure code, bootstrap GitOps to redeploy add-ons and workloads from Git, restore secrets from the external secret manager (or decryption keys kept outside the cluster), restore persistent data from backups, then verify and shift traffic. Rehearse it and measure the time. etcd restores are for self-managed disasters, and they roll back all state.

</details>

<details><summary><b>11. (Advanced) Pods intermittently see 5-second DNS delays. What could it be?</b></summary>

Classic causes: CoreDNS overloaded, query amplification from `ndots:5` search-domain lookups, packet loss, or a Linux conntrack race affecting parallel UDP DNS queries, which shows up as a 5-second resolver retry. Mitigate with NodeLocal DNSCache, scaling CoreDNS, lowering `ndots` or using fully qualified names, and updated kernels.

</details>

<details><summary><b>12. (Advanced) Why might a cluster be "full" while CPU usage is 20%?</b></summary>

The scheduler places pods by requests, not usage. Inflated requests reserve capacity nobody uses, so new pods stay pending. Right-size requests from measured usage, use VPA recommendations, and consolidate nodes; track usage-to-request efficiency per namespace.

</details>

<details><summary><b>13. (Advanced) What does API Priority and Fairness do?</b></summary>

It classifies API requests into flows and priority levels, gives each level a share of the API server's concurrency, and queues or rejects (HTTP 429) excess requests from one flow, so a misbehaving controller or script cannot starve system components and other users.

</details>

<details><summary><b>14. (Senior) How do you decide between one large cluster and many smaller ones?</b></summary>

Weigh blast radius, tenant isolation, compliance boundaries, upgrade risk, regional needs, and noisy-neighbor concerns against operating overhead and utilization. Many organizations standardize on a few clusters per environment and region, created from code and managed as a fleet with GitOps, so adding clusters is cheap and each one has a limited blast radius.

</details>

<details><summary><b>15. (Senior) What SLOs would you give a Kubernetes platform?</b></summary>

API server availability and latency, pod startup time, DNS success and latency, ingress availability, and upgrade currency (every cluster within the supported window). Each needs a measurement, an owner, and an error-budget policy, for example pausing risky platform changes when the budget is spent.

</details>

## 20. Cheat sheet

| Task | Command |
|---|---|
| Node details, allocatable, pressure | `kubectl describe node NODE` |
| Node resource use | `kubectl top nodes` |
| Stop scheduling / drain / resume | `kubectl cordon NODE` / `kubectl drain NODE --ignore-daemonsets --delete-emptydir-data --timeout=10m` / `kubectl uncordon NODE` |
| Disruption budgets | `kubectl get pdb -A` |
| Pods on one node | `kubectl get pods -A -o wide --field-selector spec.nodeName=NODE` |
| Pending pods everywhere | `kubectl get pods -A --field-selector status.phase=Pending` |
| Events for one object | `kubectl events --for pod/POD -n NS` |
| Admission webhooks | `kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations` |
| Server version | `kubectl version` |
| Available API versions | `kubectl api-versions` / `kubectl api-resources` |
| Who am I / what can I do | `kubectl auth whoami` / `kubectl auth can-i --list -n NS` |
| kubeadm certificate expiry | `kubeadm certs check-expiration` |
| etcd snapshot | `etcdctl snapshot save FILE` (with endpoint and TLS flags) |
| Velero backup / restore | `velero backup create NAME --include-namespaces NS` / `velero restore create --from-backup NAME` |

| Rule of thumb | Detail |
|---|---|
| Spread replicas | Across zones and nodes with topology spread constraints |
| PDB with slack | `maxUnavailable: 1`, never `minAvailable` equal to replicas |
| Capacity for zone loss | Spare allocatable roughly equal to one zone's requests |
| Upgrade order | Control plane, then add-ons, then nodes; one minor version at a time |
| Webhooks | HA, short timeouts, scoped, deliberate failure policy |
| Recovery | Rebuild from Git plus restore data, rehearsed |

## References

- [Disruptions and PodDisruptionBudgets](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Specifying a disruption budget](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)
- [Safely drain a node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)
- [Version skew policy](https://kubernetes.io/releases/version-skew-policy/)
- [Deprecated API migration guide](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)
- [Considerations for large clusters](https://kubernetes.io/docs/setup/best-practices/cluster-large/)
- [API Priority and Fairness](https://kubernetes.io/docs/concepts/cluster-administration/flow-control/)
- [Node-pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/)
- [Reserve compute resources for system daemons](https://kubernetes.io/docs/tasks/administer-cluster/reserve-compute-resources/)
- [Operating etcd clusters for Kubernetes](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)
- [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [Using NodeLocal DNSCache](https://kubernetes.io/docs/tasks/administer-cluster/nodelocaldns/)
- [Velero documentation](https://velero.io/docs/)
- [Cluster API](https://cluster-api.sigs.k8s.io/)
- [OpenCost](https://www.opencost.io/docs/)

---

[Index](../../README.md) · [← 08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [10 Helm and Kustomize →](../10-helm-kustomize/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

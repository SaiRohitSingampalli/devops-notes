# 53 · Autoscaling: HPA, VPA, KEDA, Cluster Autoscaler, and Karpenter

[Index](../../README.md) · [← 52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [54 Operators and CRDs →](../54-kubernetes-operators-crds/README.md)

> **In short:** Autoscaling adds and removes capacity automatically so services stay fast during peaks and cheap during quiet periods. This chapter covers the layers of autoscaling, why resource requests are the foundation, the Horizontal Pod Autoscaler in depth, custom and external metrics, event-driven scaling with KEDA, vertical scaling with VPA and in-place resize, node autoscaling with Cluster Autoscaler and Karpenter, scaling speed and headroom, scaling safely, scheduled scaling, observability, and autoscaling strategy.

**Before you start:** Kubernetes fundamentals and production (chapters 08 and 09), especially requests and limits. Capacity planning (chapter 31) helps.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [09 Kubernetes production](../09-kubernetes-production/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [37 Serverless](../37-serverless-event-driven/README.md) · [40 MLOps and LLMOps](../40-mlops-llmops-gpu/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Autoscaling your workloads |
| SRE | Core | Scaling for load, cost, and resilience |
| Platform engineer | Core | Cluster autoscaling as a platform capability |

## Contents

- [1. The layers of autoscaling](#1-the-layers-of-autoscaling)
- [2. Requests are the foundation](#2-requests-are-the-foundation)
- [3. The Horizontal Pod Autoscaler](#3-the-horizontal-pod-autoscaler)
- [4. Custom and external metrics](#4-custom-and-external-metrics)
- [5. Event-driven scaling with KEDA](#5-event-driven-scaling-with-keda)
- [6. Vertical scaling: VPA and in-place resize](#6-vertical-scaling-vpa-and-in-place-resize)
- [7. Node autoscaling](#7-node-autoscaling)
- [8. Scaling speed and headroom](#8-scaling-speed-and-headroom)
- [9. Scaling safely](#9-scaling-safely)
- [10. Scheduled and predictive scaling](#10-scheduled-and-predictive-scaling)
- [11. Observing autoscaling](#11-observing-autoscaling)
- [12. Autoscaling strategy (for senior engineers)](#12-autoscaling-strategy-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain the layers and requests. Sections 3–5 cover the Horizontal Pod Autoscaler, custom metrics, and KEDA. Section 6 covers vertical scaling. Section 7 covers node autoscaling. Sections 8–10 cover speed, safety, and scheduled scaling. Section 11 covers observability. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. The layers of autoscaling

| Layer | What changes | Tools |
|---|---|---|
| Pods, horizontally | Number of replicas | Horizontal Pod Autoscaler (HPA), KEDA |
| Pods, vertically | CPU and memory requests of each pod | Vertical Pod Autoscaler (VPA), in-place pod resize |
| Nodes | Number and type of nodes | Cluster Autoscaler, Karpenter, managed node auto-provisioning |
| Cloud capacity | Quotas, reservations, regions | Quota management, capacity reservations (chapter 31) |

```mermaid
flowchart LR
  L[Load rises] --> M[Metrics: CPU, queue length, requests per second]
  M --> H[HPA or KEDA raises replicas]
  H --> P{Room on existing nodes?}
  P -->|yes| R[Pods start and become ready]
  P -->|no: pods Pending| N[Node autoscaler adds nodes]
  N --> R
  R --> S[Load spread; latency recovers]
```

Each layer reacts to the one before it, so the total reaction time is the **sum** of all of them (section 8).

## 2. Requests are the foundation

Every autoscaler depends on **resource requests** (chapter 08):

| Component | How it uses requests |
|---|---|
| Scheduler | Places pods on nodes with enough unrequested capacity |
| HPA (CPU and memory utilization) | Utilization is measured **as a percentage of requests** |
| Node autoscalers | Add nodes when pending pods' requests do not fit; remove nodes whose pods' requests fit elsewhere |
| VPA | Recommends better requests |

**Wrong requests break autoscaling.** If requests are far too high, HPA sees low utilization and never scales out, while nodes fill up with reserved but unused capacity. If they are far too low, HPA scales out aggressively and pods get packed onto nodes that cannot actually serve them. Set requests from measured usage (chapter 09, section 4) before tuning autoscalers.

## 3. The Horizontal Pod Autoscaler

**How it works.** Every 15 seconds (by default) the HPA controller reads metrics and computes:

```text
desiredReplicas = ceil(currentReplicas × currentMetricValue / targetMetricValue)
```

It ignores differences within a **tolerance** (10% by default), clamps the result between `minReplicas` and `maxReplicas`, and applies **behavior** rules that limit how fast it scales and how long it waits before scaling down.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api
  namespace: shop
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 3                    # at least one per zone
  maxReplicas: 40                   # protects downstream systems and budgets
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 60    # percent of CPU requests
    - type: Pods
      pods:
        metric:
          name: http_requests_per_second
        target:
          type: AverageValue
          averageValue: "50"        # requires a custom metrics adapter (section 4)
  behavior:
    scaleUp:
      stabilizationWindowSeconds: 0
      policies:
        - type: Percent
          value: 100                # at most double every 30 seconds
          periodSeconds: 30
        - type: Pods
          value: 4
          periodSeconds: 30
      selectPolicy: Max
    scaleDown:
      stabilizationWindowSeconds: 300   # use the highest recommendation of the last 5 minutes
      policies:
        - type: Percent
          value: 20
          periodSeconds: 60
```

With several metrics, the HPA computes a replica count for each and uses the **largest**.

### Why stabilization matters

```python
"""Simulate the Horizontal Pod Autoscaler's core formula with and without a scale-down
stabilization window, and show the effect of slow pod startup. One step = 15 seconds.

desired = ceil(current * current_utilization / target_utilization)
Utilization is measured against the pods' CPU *requests*.
"""
import math

TARGET = 0.60                      # target average CPU utilization of requests
CPU_PER_RPS = 0.01                 # cores used per request/s (measured)
REQUEST_CORES = 0.5                # CPU request per pod
STARTUP_STEPS = 4                  # a new pod needs 60 s before it takes traffic

# Requests per second each 15 s: a spiky morning ramp
load = [100] * 4 + [300, 120, 320, 110, 330, 100, 600, 650, 700, 700, 700, 650, 300, 280, 260, 250]


def simulate(stabilization_steps):
    ready, starting, history = 4, [], []
    out = []
    for rps in load:
        starting = [s - 1 for s in starting]
        ready += sum(1 for s in starting if s == 0)
        starting = [s for s in starting if s > 0]
        utilization = rps * CPU_PER_RPS / (ready * REQUEST_CORES)
        desired = max(2, math.ceil(ready * utilization / TARGET))
        if abs(utilization / TARGET - 1) <= 0.10:          # default tolerance: ignore small differences
            desired = ready + len(starting)
        history.append(desired)
        # scale down only to the highest recommendation within the stabilization window
        recommended = max(history[-(stabilization_steps + 1):])
        total = ready + len(starting)
        if recommended > total:
            starting += [STARTUP_STEPS] * (recommended - total)
        elif recommended < total:
            ready -= min(total - recommended, ready - 2)
        out.append((rps, ready, len(starting), utilization))
    return out


for name, window in (("no stabilization", 0), ("5-minute stabilization", 20)):
    run = simulate(window)
    changes = sum(1 for a, b in zip(run, run[1:]) if (a[1] + a[2]) != (b[1] + b[2]))
    worst = max(u for _, _, _, u in run)
    print(f"{name:<24} scaling changes: {changes:>2}   worst utilization of ready pods: {worst:.0%}")
print("\nstep  rps  ready  starting  utilization   (5-minute stabilization)")
for i, (rps, ready, starting, util) in enumerate(simulate(20)):
    if i % 2 == 0:
        print(f"{i:>4} {rps:>4} {ready:>6} {starting:>9} {util:>11.0%}")
```

Without stabilization the HPA removes pods during each dip and is caught with too few ready pods when the big spike arrives: demand reaches 433% of the ready pods' CPU requests. With a 5-minute scale-down window it keeps capacity through the dips, makes fewer changes, and the worst demand is 160%. The table also shows **startup lag**: for a minute after each scale-up decision, new pods are still starting while the existing pods carry the load.

### HPA pitfalls

| Pitfall | Effect | Fix |
|---|---|---|
| No CPU requests set | HPA cannot compute utilization (`FailedGetResourceMetric`) | Set requests |
| CPU target for I/O-bound services | CPU stays low while latency explodes | Scale on requests per second, concurrency, or queue depth |
| HPA and VPA both acting on CPU or memory | They fight: VPA changes requests, which changes HPA's utilization | VPA in recommendation mode, or HPA on other metrics |
| `replicas` set in the Deployment manifest with GitOps | Every sync resets the replica count | Remove `replicas` from the manifest when an HPA owns it (chapter 15) |
| Slow startup (JVM warm-up, cache loading) | New pods overloaded or not ready for minutes | Startup probes, warm-up, earlier scaling, headroom |
| `minReplicas: 1` | No redundancy; one pod in one zone | At least 2–3, spread across zones |
| Unbounded `maxReplicas` | Overloads databases and budgets | Cap at what dependencies can handle (chapter 37) |

## 4. Custom and external metrics

CPU is a proxy. Often better signals exist:

| Workload | Better scaling signal |
|---|---|
| Web APIs | Requests per second per pod, in-flight requests (concurrency) |
| Queue workers | Queue length or message age |
| Stream consumers | Consumer lag (chapter 33) |
| LLM servers | Requests waiting, KV cache usage (chapter 40) |
| Batch jobs | Pending jobs |

The HPA reads such metrics through the **custom metrics API** (metrics about Kubernetes objects, for example requests per second per pod) and the **external metrics API** (metrics from outside, for example a cloud queue). Adapters provide these APIs: the Prometheus Adapter, cloud-specific adapters, or KEDA (section 5).

## 5. Event-driven scaling with KEDA

**KEDA** (Kubernetes Event-Driven Autoscaling) scales workloads on dozens of event sources (Kafka lag, cloud queues, Prometheus queries, databases, cron schedules) and can scale **to zero** and back. Under the hood it manages an HPA for each scaled workload and serves the external metrics.

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: order-worker
  namespace: shop
spec:
  scaleTargetRef:
    name: order-worker              # a Deployment
  minReplicaCount: 0                # scale to zero when idle
  maxReplicaCount: 30
  cooldownPeriod: 300               # seconds of inactivity before scaling to zero
  triggers:
    - type: kafka
      metadata:
        bootstrapServers: kafka.shop.svc:9092
        consumerGroup: order-worker
        topic: orders
        lagThreshold: "500"         # target lag per replica
---
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: api-rps
  namespace: shop
spec:
  scaleTargetRef:
    name: api
  minReplicaCount: 3
  maxReplicaCount: 40
  triggers:
    - type: prometheus
      metadata:
        serverAddress: http://prometheus.monitoring.svc:9090
        query: sum(rate(http_requests_total{namespace="shop", service="api"}[2m]))
        threshold: "50"             # requests per second per replica
```

| KEDA feature | Notes |
|---|---|
| Scale to zero | Saves money for idle workers; the first event waits for a pod to start (a cold start, chapter 37) |
| `ScaledJob` | Starts a Kubernetes Job per batch of events instead of scaling a Deployment: good for long, independent tasks |
| Partition limits | More Kafka consumers than partitions sit idle; KEDA's Kafka scaler caps replicas at the partition count by default |
| Fallback | Configure a fallback replica count for when the metric source is unavailable |

## 6. Vertical scaling: VPA and in-place resize

The **Vertical Pod Autoscaler** watches actual usage and recommends (or applies) CPU and memory requests.

| VPA mode | Behavior |
|---|---|
| `Off` | Only recommendations, shown in the VPA status: the safe way to start |
| `Initial` | Sets requests when pods are created; never changes running pods |
| `Recreate` | Evicts pods to apply new requests |
| `InPlaceOrRecreate` (beta in recent VPA releases) | Resizes running pods in place when possible, evicts otherwise |

**In-place pod resize** (generally available since Kubernetes 1.35, requires cgroup v2) lets CPU and memory of a running container change without recreating the pod; each container's `resizePolicy` says whether a change needs a restart.

```yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: api
  namespace: shop
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  updatePolicy:
    updateMode: "Off"               # recommendations only
  resourcePolicy:
    containerPolicies:
      - containerName: api
        controlledResources: ["cpu", "memory"]
        minAllowed:
          cpu: 100m
          memory: 128Mi
        maxAllowed:
          cpu: "2"
          memory: 2Gi
```

```bash
kubectl describe vpa api -n shop     # look at "Target", "Lower Bound", and "Upper Bound" recommendations
```

**Good uses:** right-sizing requests (recommendation mode feeding your manifests), workloads that cannot scale horizontally (single-instance databases, some stateful systems), and batch jobs with variable needs. **Avoid** letting VPA and HPA both act on the same CPU or memory signal.

## 7. Node autoscaling

### Cluster Autoscaler

Works with **node groups** (auto scaling groups, managed node groups, node pools):

- **Scale up:** when pods are `Pending` because they do not fit, it simulates which node group would fit them and increases that group.
- **Scale down:** nodes whose pods could fit elsewhere and that stay underutilized for a while (about 10 minutes by default) are drained and removed, respecting PodDisruptionBudgets.
- **Expanders** decide which group to grow (random, least waste, priority, and others).
- Some pods block scale-down: pods with local storage, pods not managed by a controller, pods whose PDB allows no disruption, and pods annotated `cluster-autoscaler.kubernetes.io/safe-to-evict: "false"`.

### Karpenter

Karpenter provisions nodes **directly**, without fixed node groups: it looks at pending pods' requirements (CPU, memory, architecture, zones, capacity type) and launches the cheapest instance types that fit, then **consolidates** by replacing or removing underused nodes. It started on AWS and now has other providers; some managed services build node auto-provisioning on it.

```yaml
apiVersion: karpenter.sh/v1
kind: NodePool
metadata:
  name: general
spec:
  template:
    spec:
      requirements:
        - key: karpenter.sh/capacity-type
          operator: In
          values: ["spot", "on-demand"]
        - key: kubernetes.io/arch
          operator: In
          values: ["amd64", "arm64"]
        - key: karpenter.k8s.aws/instance-category
          operator: In
          values: ["c", "m", "r"]
      nodeClassRef:
        group: karpenter.k8s.aws
        kind: EC2NodeClass
        name: default
      expireAfter: 720h             # replace nodes regularly (fresh images, no drift)
  limits:
    cpu: "1000"                     # never more than 1,000 vCPUs in this pool
  disruption:
    consolidationPolicy: WhenEmptyOrUnderutilized
    consolidateAfter: 5m
    budgets:
      - nodes: "10%"                # disrupt at most 10% of nodes at a time
```

| Aspect | Cluster Autoscaler | Karpenter |
|---|---|---|
| Node types | Fixed per node group | Chosen per need from a flexible set |
| Speed | Through node group APIs | Launches instances directly; usually faster |
| Bin-packing and cost | Limited by group shapes | Consolidation picks cheaper or fewer nodes |
| Spot handling | Through group configuration | Diversifies instance types; handles interruption notices |
| Maturity and portability | Works with most providers | Provider support varies |

**Managed options** (for example GKE Autopilot and node auto-provisioning, AKS node auto-provisioning, EKS Auto Mode) run node autoscaling for you.

## 8. Scaling speed and headroom

```text
Time until new capacity serves traffic =
    metric collection and HPA decision (15–60 s)
  + scheduling; if no room: node provisioning (often 1–3 minutes or more)
  + image pull (seconds to minutes for large images)
  + application startup and warm-up
  + readiness and load balancer registration
```

For sudden spikes this can be several minutes, so autoscaling alone cannot absorb a spike that arrives in seconds.

| Technique | Effect |
|---|---|
| Headroom (lower utilization targets) | Existing pods absorb the spike while new ones start |
| Overprovisioning with placeholder pods | Low-priority "balloon" pods hold spare node capacity; real pods preempt them instantly, and the node autoscaler replaces the placeholders in the background |
| Small images and pre-pulling | Faster pod starts on new nodes |
| Fast startup and startup probes | Pods ready sooner, without being killed during warm-up |
| Scheduled scaling for known peaks | Capacity ready before the peak (section 10) |
| Load shedding | Protects the service while capacity catches up (chapter 30) |

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: placeholder
value: -10                          # lower than every real workload
preemptionPolicy: Never
globalDefault: false
description: "Spare capacity holders; preempted by any real pod"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: capacity-placeholder
  namespace: platform
spec:
  replicas: 5
  selector:
    matchLabels:
      app: capacity-placeholder
  template:
    metadata:
      labels:
        app: capacity-placeholder
    spec:
      priorityClassName: placeholder
      terminationGracePeriodSeconds: 0
      containers:
        - name: pause
          image: registry.k8s.io/pause:3.10
          resources:
            requests:
              cpu: "1"
              memory: 2Gi
```

## 9. Scaling safely

| Risk | Control |
|---|---|
| Scale-down removes too much at once | HPA scale-down policies, node autoscaler disruption budgets, PodDisruptionBudgets (chapter 09) |
| Scale-in concentrates pods in one zone | Topology spread constraints; `minReplicas` of at least one per zone |
| Long-running work killed during scale-down | Graceful shutdown handling, long enough termination grace periods, and do-not-disrupt annotations for critical pods (`karpenter.sh/do-not-disrupt: "true"` or the Cluster Autoscaler's safe-to-evict annotation) |
| Scale-out overloads dependencies | `maxReplicas` from dependency limits; connection pooling (chapter 32) |
| Runaway scaling from a bad metric | Caps, alerts on replica counts near the maximum, fallback values |
| Cost surprises | Node pool limits, budgets, and cost alerts (chapter 36) |
| Quota exhaustion | Cloud quotas sized for the maximum scale, monitored (chapter 31) |

## 10. Scheduled and predictive scaling

- **Known events** (a sale at 09:00, a marketing email, end-of-month batch jobs): raise `minReplicas` and pre-provision nodes beforehand, with KEDA's cron scaler or a scheduled change through GitOps.
- **Daily patterns:** predictive scaling (offered by some cloud autoscalers) forecasts load from history.
- **After the event:** return to normal automatically, and review how the system behaved.

## 11. Observing autoscaling

| What to watch | Why |
|---|---|
| HPA status and conditions (`AbleToScale`, `ScalingActive`, `ScalingLimited`) | Whether it can read metrics and whether it hit min or max |
| Current versus desired replicas over time | Flapping or lagging |
| Replicas at `maxReplicas` | Capacity limit reached: user impact may follow |
| Pending pods and how long they stay pending | Node scaling delays or limits |
| Node provisioning time | Part of the reaction time |
| Utilization versus requests per workload | Whether requests (and so all scaling) are accurate |
| Scaling events and Karpenter or Cluster Autoscaler logs | Why decisions were made |
| Cost per workload | Whether autoscaling saves money (chapter 36) |

```bash
kubectl get hpa -A
kubectl describe hpa api -n shop                 # metrics, conditions, recent events
kubectl get events -A --field-selector reason=TriggeredScaleUp
kubectl get pods -A --field-selector status.phase=Pending
```

## 12. Autoscaling strategy (for senior engineers)

| Topic | Guidance |
|---|---|
| Per workload type | Web APIs: HPA on request rate or concurrency with headroom; queue workers: KEDA on lag; batch: Jobs plus node autoscaling; stateful: VPA recommendations and manual planning |
| Platform defaults | Templates with sensible HPA behavior, minimum replicas across zones, PDBs, and requests from VPA recommendations |
| Load-test the scaling | Test the full reaction time under realistic ramps, not just steady-state capacity (chapter 31) |
| Reliability versus cost | Headroom and placeholders cost money; outages cost more for critical services; decide per tier |
| Node strategy | Diversified instance types, spot for tolerant workloads, on-demand base for critical ones (chapter 36) |
| Special capacity | GPUs and large instances may not be available on demand: reservations and queues (chapter 40) |
| Review | Regularly check workloads stuck at `maxReplicas`, scaling flaps, and request accuracy |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| HPA shows `<unknown>` targets | metrics-server or adapter missing, no requests set, metric name wrong | Install or fix the metrics pipeline; set requests; check `kubectl describe hpa` |
| HPA never scales out while latency is high | Scaling on CPU for an I/O-bound service; requests too high | Scale on request rate, concurrency, or queue depth; fix requests |
| Replicas flap up and down | No scale-down stabilization; noisy metric | Stabilization window, smoother metrics, policies |
| Replica count resets after every deploy | GitOps applies `replicas` from the manifest | Remove `replicas` when an HPA manages the workload |
| Pods stay Pending, no nodes added | Node group at maximum, quota, instance types unavailable, constraints no node type can satisfy | Check autoscaler logs and events; raise limits or quotas; relax constraints |
| Nodes never scale down | PDBs allowing no disruption, pods with local storage, safe-to-evict annotations, system pods | Fix PDBs; review annotations; move system pods to dedicated nodes |
| Service degraded during scale-down | Pods killed without graceful shutdown; too many removed at once | Graceful shutdown; scale-down policies; disruption budgets |
| Database overloaded after scaling out | Connections grow with replicas | Connection pooling; `maxReplicas` limits |
| KEDA workload never scales to zero | Metric never reaches the activation threshold; cooldown | Check the trigger's activation threshold and cooldown |

## 14. Practice labs

### Lab 1: HPA simulation (basic)

Run the simulation in section 3. Change the startup time to 8 steps (2 minutes) and observe the worst utilization; then lower the target to 45% and see how headroom helps. Write down the trade-off in cost.

### Lab 2: HPA on CPU (basic)

In a kind cluster with metrics-server, deploy the sample service with CPU requests, create an HPA at 60%, and generate load with the project's `load.py` (or `hey`). Watch `kubectl get hpa -w` and record how long scaling takes.

### Lab 3: requests and scaling (intermediate)

Repeat Lab 2 with CPU requests 4 times too high and 4 times too low. Explain the HPA's behavior in each case and how it would affect node autoscaling.

### Lab 4: KEDA on a queue (intermediate)

Install KEDA and a small Redis or RabbitMQ in kind. Deploy a worker scaled by queue length with `minReplicaCount: 0`. Push 1,000 messages, watch it scale from zero and back, and measure the time to the first message being processed.

### Lab 5: VPA recommendations (intermediate)

Install VPA in recommendation mode for a workload, run a realistic load for an hour, and compare the recommendations with the current requests. Update the manifests and explain the effect on cost and scheduling.

### Lab 6: node autoscaling (advanced)

In a cloud test cluster with Cluster Autoscaler or Karpenter, deploy pods that do not fit on the current nodes, measure the time from Pending to Running, then remove them and watch scale-down or consolidation. Add a PDB that blocks eviction and observe the difference.

### Lab 7: overprovisioning (advanced)

Add the placeholder pods from section 8 and repeat the node scaling test with a sudden burst. Measure how much faster real pods start when they preempt placeholders.

### Lab 8: autoscaling standard (senior)

Write the platform's autoscaling standard: default HPA behavior per workload type, minimum replicas and zones, metrics to use, KEDA usage, VPA policy, node pool and spot strategy, headroom per service tier, and how autoscaling is load-tested before peak events.

## 15. Interview questions

<details><summary><b>1. (Basic) How does the Horizontal Pod Autoscaler decide how many replicas to run?</b></summary>

It computes `ceil(currentReplicas × current metric ÷ target)` for each metric, takes the largest, ignores small differences within a tolerance, clamps between minimum and maximum replicas, and applies behavior rules such as scale-down stabilization.

</details>

<details><summary><b>2. (Basic) Why do resource requests matter for autoscaling?</b></summary>

CPU and memory utilization for the HPA are percentages of requests, the scheduler places pods by requests, and node autoscalers add or remove nodes based on pending pods' requests. Wrong requests make every autoscaler make wrong decisions.

</details>

<details><summary><b>3. (Intermediate) When is CPU a poor scaling metric?</b></summary>

For I/O-bound services (waiting on databases or other services), where latency rises while CPU stays low; for queue workers, where the backlog matters; and for GPU workloads. Use request rate, concurrency, queue length or age, or consumer lag instead.

</details>

<details><summary><b>4. (Intermediate) What does KEDA add to the HPA?</b></summary>

Scalers for many event sources (queues, streams, Prometheus, cron), scale to zero and back, and ScaledJobs for event-driven Jobs. It manages HPAs and provides the external metrics they need.

</details>

<details><summary><b>5. (Intermediate) Why shouldn't HPA and VPA act on the same CPU metric?</b></summary>

VPA changes requests, which changes the utilization the HPA sees, so the two controllers react to each other's changes and fight. Use VPA in recommendation mode, or let the HPA scale on a different metric.

</details>

<details><summary><b>6. (Advanced) Cluster Autoscaler or Karpenter?</b></summary>

Cluster Autoscaler scales predefined node groups and works across many providers. Karpenter chooses instance types per need, launches nodes directly, and consolidates for cost, which usually means faster scaling and better bin-packing where it is supported. Choose by provider support, flexibility needs, and operational experience.

</details>

<details><summary><b>7. (Advanced) Why can't autoscaling absorb a sudden traffic spike?</b></summary>

Reaction time is the sum of metric collection, decisions, node provisioning, image pulls, startup, and readiness, often several minutes. Use headroom, placeholder pods, faster startup, scheduled scaling for known events, and load shedding while capacity catches up.

</details>

<details><summary><b>8. (Senior) How would you design autoscaling for a platform with many teams?</b></summary>

Provide defaults per workload type in templates (HPA behavior, minimum replicas across zones, PDBs, metrics), VPA recommendations to keep requests accurate, KEDA for event-driven workers, node autoscaling with diversified instance types and limits, headroom by service tier, observability for scaling, and load tests of scaling behavior before peaks.

</details>

## 16. Cheat sheet

| Topic | Remember |
|---|---|
| Layers | HPA/KEDA (replicas), VPA (requests), node autoscalers (nodes), quotas |
| Foundation | Accurate requests |
| HPA formula | `ceil(current × metric ÷ target)`; max across metrics; 10% tolerance |
| Behavior | Fast scale-up, slow scale-down (stabilization window) |
| Metrics | Request rate, concurrency, queue length or lag beat CPU for many services |
| KEDA | Event sources, scale to zero, ScaledJobs |
| VPA | Start with `Off`; in-place resize GA in 1.35; do not fight the HPA |
| Nodes | Cluster Autoscaler (groups) or Karpenter (flexible, consolidation) |
| Speed | Decision + nodes + pull + startup + readiness = minutes; keep headroom |
| Safety | PDBs, zone spread, caps, graceful shutdown, disruption budgets |

| Command | Purpose |
|---|---|
| `kubectl get hpa -A` | Current and target metrics, replicas |
| `kubectl describe hpa NAME -n NS` | Conditions and scaling events |
| `kubectl describe vpa NAME -n NS` | Recommendations |
| `kubectl get pods -A --field-selector status.phase=Pending` | Pods waiting for capacity |
| `kubectl top pods -n NS` | Current usage versus requests |

## References

- [Kubernetes: Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [Kubernetes: autoscaling workloads](https://kubernetes.io/docs/concepts/workloads/autoscaling/)
- [Kubernetes blog: in-place pod resize graduates to stable](https://kubernetes.io/blog/2025/12/19/kubernetes-v1-35-in-place-pod-resize-ga/)
- [Vertical Pod Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler)
- [Cluster Autoscaler FAQ](https://github.com/kubernetes/autoscaler/blob/master/cluster-autoscaler/FAQ.md)
- [Karpenter documentation](https://karpenter.sh/docs/)
- [KEDA documentation](https://keda.sh/docs/)
- [Kubernetes: node autoscaling](https://kubernetes.io/docs/concepts/cluster-administration/node-autoscaling/)

---

[Index](../../README.md) · [← 52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [54 Operators and CRDs →](../54-kubernetes-operators-crds/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

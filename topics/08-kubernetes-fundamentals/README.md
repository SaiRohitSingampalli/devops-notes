# 08 · Kubernetes fundamentals and workload modeling

[Index](../../README.md) · [← 07 Containers](../07-containers-docker/README.md) · [09 Kubernetes production →](../09-kubernetes-production/README.md)

> **In short:** Kubernetes runs containers across many machines and keeps them in the state you describe: the right number running, healthy, reachable, and updated safely. This chapter explains its architecture, the core objects (Pods, Deployments, Services, ConfigMaps, Secrets, volumes, Jobs), health checks, resources, scheduling, graceful shutdown, how the API works underneath, and how to troubleshoot failing workloads.

**Before you start:** Containers (chapter 07), Linux processes and cgroups (chapter 02), basic networking (chapter 03), and YAML. For labs, install kubectl and kind (Kubernetes in Docker).  
**Related topics:** [07 Containers](../07-containers-docker/README.md) · [09 Kubernetes production](../09-kubernetes-production/README.md) · [10 Helm and Kustomize](../10-helm-kustomize/README.md) · [15 GitOps](../15-gitops/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [53 Autoscaling](../53-autoscaling/README.md) · [54 Operators and CRDs](../54-kubernetes-operators-crds/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Deploying and configuring workloads |
| SRE | Core | Probes, scheduling, and debugging pods |
| Platform engineer | Core | The API and objects you build a platform on |

## Contents

- [1. What Kubernetes is and when to use it](#1-what-kubernetes-is-and-when-to-use-it)
- [2. Architecture: the control plane and the nodes](#2-architecture-the-control-plane-and-the-nodes)
- [3. The declarative model: desired state and reconciliation](#3-the-declarative-model-desired-state-and-reconciliation)
- [4. Objects and YAML](#4-objects-and-yaml)
- [5. kubectl essentials](#5-kubectl-essentials)
- [6. Pods: the smallest unit](#6-pods-the-smallest-unit)
- [7. Deployments: running and updating stateless apps](#7-deployments-running-and-updating-stateless-apps)
- [8. StatefulSets, DaemonSets, Jobs, and CronJobs](#8-statefulsets-daemonsets-jobs-and-cronjobs)
- [9. Services: stable networking for pods](#9-services-stable-networking-for-pods)
- [10. Getting traffic in: Ingress and Gateway API](#10-getting-traffic-in-ingress-and-gateway-api)
- [11. Configuration: ConfigMaps and Secrets](#11-configuration-configmaps-and-secrets)
- [12. Storage: volumes, PersistentVolumes, and claims](#12-storage-volumes-persistentvolumes-and-claims)
- [13. Health checks: startup, readiness, and liveness probes](#13-health-checks-startup-readiness-and-liveness-probes)
- [14. Resources: requests, limits, and QoS](#14-resources-requests-limits-and-qos)
- [15. Scheduling: controlling where pods run](#15-scheduling-controlling-where-pods-run)
- [16. Graceful shutdown: how pods stop](#16-graceful-shutdown-how-pods-stop)
- [17. Security basics](#17-security-basics)
- [18. How the API works underneath (advanced)](#18-how-the-api-works-underneath-advanced)
- [19. A complete example application](#19-a-complete-example-application)
- [20. Choosing and running Kubernetes (for senior engineers)](#20-choosing-and-running-kubernetes-for-senior-engineers)
- [21. Troubleshooting guide](#21-troubleshooting-guide)
- [22. Practice labs](#22-practice-labs)
- [23. Interview questions](#23-interview-questions)
- [24. Cheat sheet](#24-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–5 explain what Kubernetes is and how to talk to it. Sections 6–17 cover each workload building block. Section 18 explains what happens inside the API. Section 19 is a complete example application. Section 20 is for senior engineers deciding whether and how to run Kubernetes. Sections 21–24 are for practice.

## 1. What Kubernetes is and when to use it

**What it is.** Kubernetes (often "K8s") is a **container orchestrator**. You tell it what you want ("run 3 copies of this image, reachable on port 80, with 256 MB of memory each") and it continuously works to make that true across a cluster of machines: it places containers on nodes, restarts them when they crash, replaces them when a node dies, routes traffic only to healthy copies, and rolls out new versions gradually.

**Why teams use it:**
- **Self-healing**: crashed containers are restarted; pods on a failed node are recreated elsewhere.
- **Scaling**: change a number, or let an autoscaler do it (chapter 53).
- **Service discovery and load balancing** built in.
- **Safe rollouts and rollbacks** of new versions.
- **One standard API** for every workload, with a huge ecosystem of tools.

**When it is overkill.** Kubernetes has real operating costs: upgrades, networking, security, and skills. For a few services, a managed container service (Cloud Run, AWS ECS/Fargate, Azure Container Apps) or a platform-as-a-service is often simpler. Section 20 discusses the decision.

## 2. Architecture: the control plane and the nodes

```mermaid
flowchart TB
  subgraph CP[Control plane]
    API[kube-apiserver] --- ETCD[(etcd)]
    SCH[kube-scheduler] --> API
    CM[kube-controller-manager] --> API
    CCM[cloud-controller-manager] --> API
  end
  subgraph N1[Worker node]
    K1[kubelet] --> CR1[container runtime: containerd]
    KP1[kube-proxy or eBPF networking]
    P1[Pods]
  end
  U[kubectl and CI tools] --> API
  K1 --> API
```

| Component | Where | Job |
|---|---|---|
| **kube-apiserver** | Control plane | The front door. Every read and change goes through it; it is the only component that talks to etcd |
| **etcd** | Control plane | A consistent key-value database holding all cluster state |
| **kube-scheduler** | Control plane | Chooses a node for each new pod |
| **kube-controller-manager** | Control plane | Runs the built-in controllers (Deployments, ReplicaSets, Jobs, nodes, endpoints) |
| **cloud-controller-manager** | Control plane | Talks to the cloud: load balancers, node lifecycle, routes |
| **kubelet** | Every node | Starts and watches the pods assigned to its node, runs health probes, reports status |
| **Container runtime** | Every node | containerd or CRI-O: pulls images and runs containers (chapter 07) |
| **kube-proxy** | Every node | Implements Service virtual IPs (some network plugins replace it with eBPF) |
| **CNI plugin** | Every node | Gives pods IP addresses and connects them (chapter 51) |
| **CSI drivers** | Nodes and control plane | Attach and mount storage volumes |
| **Add-ons** | In the cluster | CoreDNS (cluster DNS), metrics-server, ingress or gateway controllers |

With managed Kubernetes (EKS, AKS, GKE), the provider runs the control plane; you still own your workloads, node configuration (partly), add-ons, security, and upgrades of everything you deploy.

## 3. The declarative model: desired state and reconciliation

**The central idea.** You do not tell Kubernetes *what to do* ("start a container"). You tell it *what you want* ("3 replicas should exist"), and **controllers** run loops that compare the desired state with the actual state and act to close the gap:

```mermaid
flowchart LR
  A[Desired state in the API] --> B{Controller compares}
  C[Observed state] --> B
  B -->|different| D[Act: create, delete, update]
  D --> C
  B -->|same| E[Do nothing, check again later]
```

**What happens when you apply a Deployment:**

1. `kubectl apply` sends the Deployment to the API server, which authenticates, authorizes, validates, and stores it in etcd.
2. The **Deployment controller** sees it and creates a **ReplicaSet**.
3. The **ReplicaSet controller** sees that 3 pods should exist and 0 do, and creates 3 **Pod** objects.
4. The **scheduler** sees unscheduled pods and assigns each to a node.
5. The **kubelet** on each node sees a pod assigned to it, pulls the image, and starts the containers.
6. When a pod's **readiness probe** passes, the **EndpointSlice controller** adds its IP to the Service, and traffic starts flowing.

**A successful `kubectl apply` only means the API accepted your request.** It does not mean the pods are running or healthy. Use `kubectl rollout status` and probes to know.

## 4. Objects and YAML

Every Kubernetes object has the same shape:

```yaml
apiVersion: apps/v1          # which API group and version defines this kind
kind: Deployment             # the type of object
metadata:
  name: web                  # unique within the namespace and kind
  namespace: shop
  labels:                    # key/value tags used for selection
    app.kubernetes.io/name: web
  annotations:               # extra metadata for tools and people
    team: storefront
spec:                        # what you want (written by you)
  replicas: 3
  # ...
status:                      # what exists (written by Kubernetes; do not edit)
  readyReplicas: 3
```

**Labels and selectors** are how objects find each other: a Service finds its pods, a Deployment finds its ReplicaSets, all by matching labels. Recommended labels:

| Label | Example |
|---|---|
| `app.kubernetes.io/name` | `web` |
| `app.kubernetes.io/instance` | `web-prod` |
| `app.kubernetes.io/version` | `1.4.0` |
| `app.kubernetes.io/component` | `frontend` |
| `app.kubernetes.io/part-of` | `shop` |
| `app.kubernetes.io/managed-by` | `helm` |

```bash
kubectl get pods -l app.kubernetes.io/name=web               # equality selector
kubectl get pods -l 'environment in (staging,prod),tier!=db' # set-based selector
```

**Annotations** hold non-identifying data (build info, tool settings); you cannot select by them.

**Namespaces** group objects, scope names, and are where RBAC permissions and resource quotas apply. Built-in ones: `default`, `kube-system` (cluster components), `kube-public`, `kube-node-lease`. A namespace is **not** a strong security boundary on its own; network policies, RBAC, and Pod Security settings make it one (chapter 52).

## 5. kubectl essentials

### Know where you are

```bash
kubectl config get-contexts                  # clusters you can talk to; * marks the current one
kubectl config use-context staging
kubectl config set-context --current --namespace=shop   # default namespace for this context
kubectl cluster-info
```

**Always check the context before changing anything.** Running a delete against production instead of staging is a classic incident.

### Read

```bash
kubectl get pods                             # in the current namespace
kubectl get pods -A -o wide                  # all namespaces, with node and IP
kubectl get deploy,rs,pods,svc,endpointslices -n shop
kubectl get pod web-7d9c -o yaml             # full object, including status
kubectl describe pod web-7d9c                # human-readable details plus recent events
kubectl get events -n shop --sort-by=.lastTimestamp
kubectl explain deployment.spec.strategy     # built-in API documentation
kubectl get pods -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName,PHASE:.status.phase
kubectl get pods -o jsonpath='{.items[*].status.podIP}'
```

### Change

```bash
kubectl apply -f app.yaml                    # create or update from files (declarative)
kubectl diff -f app.yaml                     # what apply would change
kubectl apply -f app.yaml --dry-run=server   # validate against the cluster without saving
kubectl delete -f app.yaml
kubectl scale deployment web --replicas=5
kubectl set image deployment/web web=registry.example.com/web:1.5.0
kubectl rollout status deployment/web
kubectl rollout history deployment/web
kubectl rollout undo deployment/web
kubectl rollout restart deployment/web       # restart pods gradually, for example to pick up a Secret change
kubectl create deployment web --image=nginx --dry-run=client -o yaml > web.yaml   # generate YAML to edit
```

Prefer `apply` with files kept in Git (chapter 15) over imperative commands, which leave no record.

### Debug

```bash
kubectl logs web-7d9c                        # current container logs
kubectl logs web-7d9c --previous             # logs from the last crashed run
kubectl logs -l app.kubernetes.io/name=web --all-containers --since=10m
kubectl exec -it web-7d9c -- sh              # shell inside (if the image has one)
kubectl port-forward svc/web 8080:80         # reach a Service from your laptop
kubectl debug -it web-7d9c --image=busybox --target=web   # ephemeral debug container sharing the process namespace
kubectl top pods                             # CPU and memory use (needs metrics-server)
kubectl auth can-i delete pods -n shop       # check your permissions
```

## 6. Pods: the smallest unit

**What a Pod is.** A pod is one or more containers that are always scheduled together on one node and share:
- a **network namespace**: one IP address; containers talk to each other on `localhost`;
- **volumes**: shared folders;
- a lifecycle.

Usually a pod has one main container. Extra containers are for tightly coupled helpers.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
  labels:
    app: web
spec:
  initContainers:
    - name: wait-for-config               # runs to completion before the app starts
      image: busybox:1.36
      command: ["sh", "-c", "until [ -f /config/app.yaml ]; do sleep 1; done"]
      volumeMounts:
        - name: config
          mountPath: /config
  containers:
    - name: web
      image: registry.example.com/web:1.4.0
      ports:
        - containerPort: 8080
      volumeMounts:
        - name: config
          mountPath: /config
  volumes:
    - name: config
      emptyDir: {}
```

**Container roles in a pod:**

| Kind | Runs | Example |
|---|---|---|
| App container | For the pod's whole life | Your service |
| Init container | Before app containers, one at a time, each to completion | Database migrations, waiting for a dependency, fetching config |
| Sidecar | Alongside the app for its whole life | Log shippers, proxies, certificate refreshers |

Recent Kubernetes versions support **native sidecars**: an init container with `restartPolicy: Always` starts before the app, keeps running alongside it, and stops after it. This fixes old problems such as Jobs that never finished because a sidecar kept running.

You rarely create bare pods. If a bare pod's node dies, nothing recreates it. Use a controller (Deployment, StatefulSet, Job).

### Pod and container status

| Pod phase | Meaning |
|---|---|
| `Pending` | Accepted, but not running yet: waiting for scheduling, image pulls, or volumes |
| `Running` | Bound to a node and at least one container is running |
| `Succeeded` | All containers finished successfully (Jobs) |
| `Failed` | All containers finished and at least one failed |
| `Unknown` | The node is not reporting |

Within a pod, each container is `Waiting` (with a reason such as `ContainerCreating`, `ImagePullBackOff`, `CrashLoopBackOff`), `Running`, or `Terminated` (with a reason such as `Completed`, `Error`, `OOMKilled` and an exit code).

**`restartPolicy`** (`Always`, `OnFailure`, `Never`) controls restarts. When a container keeps crashing, the kubelet waits longer between restarts (10 s, 20 s, 40 s, up to 5 minutes): that waiting state is **CrashLoopBackOff**. It is a symptom, not a cause; read the previous logs.

## 7. Deployments: running and updating stateless apps

A **Deployment** manages a set of identical pods through **ReplicaSets**. Each change to the pod template creates a new ReplicaSet; the Deployment shifts pods from the old one to the new one.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: shop
spec:
  replicas: 3
  revisionHistoryLimit: 5
  selector:
    matchLabels:
      app: web                       # must match the template labels; cannot be changed later
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1                    # at most 1 extra pod during the update
      maxUnavailable: 0              # never go below 3 ready pods
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: web
          image: registry.example.com/web:1.4.0
          ports:
            - containerPort: 8080
          readinessProbe:
            httpGet:
              path: /readyz
              port: 8080
```

**A rolling update, step by step** (with `maxSurge: 1`, `maxUnavailable: 0`): start one new pod → wait until it is ready → remove one old pod → repeat. If a new pod never becomes ready, the rollout stops there and old pods keep serving. After `progressDeadlineSeconds` (default 600) the Deployment reports `ProgressDeadlineExceeded`.

| Setting | Effect |
|---|---|
| `maxSurge` | How many pods above `replicas` may exist during an update (default 25%) |
| `maxUnavailable` | How many pods below `replicas` may be unavailable (default 25%) |
| `minReadySeconds` | How long a new pod must stay ready before it counts as available |
| `strategy: Recreate` | Delete all old pods first, then create new ones (downtime; used when two versions cannot run together) |

```bash
kubectl set image deploy/web web=registry.example.com/web:1.5.0
kubectl rollout status deploy/web --timeout=5m
kubectl rollout undo deploy/web               # back to the previous ReplicaSet
kubectl rollout undo deploy/web --to-revision=3
```

**Rollback rolls back the pods, not your data.** If version 1.5.0 ran a database migration, undoing the Deployment does not undo the migration (chapter 14).

## 8. StatefulSets, DaemonSets, Jobs, and CronJobs

### StatefulSet: pods with stable identity

For workloads where each replica is distinct: databases, Kafka, ZooKeeper, Elasticsearch.

| Property | What you get |
|---|---|
| Stable names | `db-0`, `db-1`, `db-2`, kept across restarts and rescheduling |
| Stable DNS | `db-0.db.shop.svc.cluster.local` through a **headless Service** |
| Stable storage | `volumeClaimTemplates` create one PersistentVolumeClaim per pod, which follows it |
| Ordered operations | Created in order 0, 1, 2; updated in reverse order (default `OrderedReady`) |
| Staged updates | `updateStrategy.rollingUpdate.partition: 2` updates only pods with ordinal ≥ 2 |

A StatefulSet gives identity and storage; it does **not** give replication, failover, or backups. The database software (or a specialized operator, chapter 54) must handle those.

### DaemonSet: one pod per node

Runs a copy on every node (or every node matching a selector): log collectors, monitoring agents, network and storage plugins. Each one consumes resources on every node, so keep them small, and add tolerations if they must run on tainted nodes.

### Job: run to completion

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: export-report
spec:
  completions: 1
  parallelism: 1
  backoffLimit: 3                   # retries before the Job is marked failed (default 6)
  activeDeadlineSeconds: 900        # kill the whole Job after 15 minutes
  ttlSecondsAfterFinished: 86400    # delete it a day after it finishes
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: export
          image: registry.example.com/report:2.1.0
          args: ["--date", "yesterday"]
```

Jobs retry failed pods, so a Job can run more than once. **Make the work idempotent** (chapter 05). Indexed Jobs (`completionMode: Indexed`) give each pod a number for splitting work.

### CronJob: Jobs on a schedule

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: nightly-export
spec:
  schedule: "30 2 * * *"
  timeZone: "Etc/UTC"
  concurrencyPolicy: Forbid          # skip a run if the previous one is still going
  startingDeadlineSeconds: 600       # if missed by more than 10 minutes, skip it
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 3
  jobTemplate:
    spec:
      backoffLimit: 2
      template:
        spec:
          restartPolicy: OnFailure
          containers:
            - name: export
              image: registry.example.com/report:2.1.0
```

`concurrencyPolicy`: `Allow` (overlaps allowed), `Forbid` (skip if running), `Replace` (stop the old one). A CronJob is not exactly-once: runs can be missed or, rarely, doubled.

## 9. Services: stable networking for pods

Pods come and go and get new IPs every time. A **Service** gives a stable name and virtual IP, and load-balances to the pods that match its selector **and are ready**.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
  namespace: shop
spec:
  type: ClusterIP
  selector:
    app: web                  # sends traffic to ready pods with this label
  ports:
    - name: http
      port: 80                # the port clients use on the Service
      targetPort: 8080        # the port the container listens on
```

| Type | Reachable from | How |
|---|---|---|
| `ClusterIP` (default) | Inside the cluster | A virtual IP and a DNS name |
| `NodePort` | Outside, via any node's IP | A port (by default 30000–32767) on every node |
| `LoadBalancer` | Outside | The cloud creates a load balancer in front of the Service |
| `ExternalName` | Inside | A DNS alias (CNAME) to an outside name |
| Headless (`clusterIP: None`) | Inside | No virtual IP; DNS returns the pod IPs directly (used by StatefulSets) |

**DNS names.** CoreDNS gives every Service a name: `web.shop.svc.cluster.local`. Pods in the same namespace can just use `web`; from another namespace, `web.shop`.

**EndpointSlices** list the IPs of the ready pods behind a Service. An empty list means the Service has nowhere to send traffic, which is the first thing to check when a Service "does not work":

```bash
kubectl get endpointslices -n shop -l kubernetes.io/service-name=web
```

Chapter 51 explains how traffic actually reaches pods (kube-proxy, iptables/IPVS/nftables, eBPF), DNS details, and network policies.

## 10. Getting traffic in: Ingress and Gateway API

A Service of type `LoadBalancer` per application gets expensive and gives only layer-4 routing. For HTTP, a single entry point routes by hostname and path:

- **Ingress**: the original HTTP routing API. It does nothing by itself; a **controller** (an implementation) must run in the cluster. The widely used community Ingress NGINX controller had its maintenance end announced for March 2026, so many clusters are migrating (chapter 38).
- **Gateway API**: the newer, more expressive set of APIs (`GatewayClass`, `Gateway`, `HTTPRoute`), with a clearer split between platform and application teams. It also needs an implementation.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: web
  namespace: shop
spec:
  parentRefs:
    - name: public-gateway
      namespace: infra
  hostnames: ["shop.example.com"]
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /
      backendRefs:
        - name: web
          port: 80
```

## 11. Configuration: ConfigMaps and Secrets

**ConfigMaps** hold non-secret configuration; **Secrets** hold sensitive values. Both can be used as environment variables or as files.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: web-config
data:
  LOG_LEVEL: info
  app.yaml: |
    cache_ttl_seconds: 60
    features:
      new_checkout: false
---
apiVersion: v1
kind: Secret
metadata:
  name: web-db
type: Opaque
stringData:                     # written as plain text; stored base64-encoded
  DATABASE_PASSWORD: change-me
```

```yaml
# In the pod template:
containers:
  - name: web
    envFrom:
      - configMapRef:
          name: web-config          # every key becomes an environment variable
    env:
      - name: DATABASE_PASSWORD
        valueFrom:
          secretKeyRef:
            name: web-db
            key: DATABASE_PASSWORD
    volumeMounts:
      - name: config
        mountPath: /etc/web         # app.yaml appears as /etc/web/app.yaml
        readOnly: true
volumes:
  - name: config
    configMap:
      name: web-config
```

| | As environment variables | As mounted files |
|---|---|---|
| Updates when the ConfigMap or Secret changes | No: only after the pod restarts | Yes, eventually (usually within a minute or two), except with `subPath` mounts |
| Leak risk | Higher: visible to child processes, crash dumps, debug output | Lower |
| Best for | Simple settings | Config files, certificates, secrets |

**Secrets are only base64-encoded, not encrypted.** Anyone who can read the Secret object, or exec into the pod, can read the value. Protect them with RBAC, enable encryption at rest in etcd, and consider an external secret manager (chapters 22 and 60).

**Rolling out config changes.** Changing a ConfigMap does not restart pods. Common patterns: include a hash of the config in a pod annotation (Helm), use generated names with a hash suffix (Kustomize), or `kubectl rollout restart`. Marking ConfigMaps `immutable: true` protects against accidental edits and reduces API load.

## 12. Storage: volumes, PersistentVolumes, and claims

| Volume type | Lifetime | Use |
|---|---|---|
| `emptyDir` | As long as the pod | Scratch space, sharing files between containers (can be RAM-backed with `medium: Memory`) |
| `configMap`, `secret`, `projected` | As long as the pod | Configuration and credentials as files |
| `persistentVolumeClaim` | Independent of the pod | Databases and anything that must survive |
| `hostPath` | The node's disk | Node agents only; a security risk for applications |

**The persistent storage model:**
- A **StorageClass** describes a kind of storage (for example "SSD, encrypted, expandable") and which driver creates it.
- A **PersistentVolumeClaim (PVC)** is an app's request: "10 GiB of class `fast-ssd`, mountable by one node".
- A **PersistentVolume (PV)** is the actual disk, created automatically by the CSI driver (dynamic provisioning) and bound to the claim.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data
spec:
  accessModes: ["ReadWriteOnce"]
  storageClassName: fast-ssd
  resources:
    requests:
      storage: 10Gi
```

| Access mode | Meaning |
|---|---|
| `ReadWriteOnce` (RWO) | Mounted read-write by one node at a time (most block storage) |
| `ReadWriteOncePod` (RWOP) | Mounted by a single pod only |
| `ReadOnlyMany` (ROX) | Read-only by many nodes |
| `ReadWriteMany` (RWX) | Read-write by many nodes (needs shared file storage such as NFS or cloud file services) |

Cloud disks usually live in one availability zone, so a pod using one can only run in that zone. StorageClasses with `volumeBindingMode: WaitForFirstConsumer` create the disk where the pod is scheduled. A PVC's `reclaimPolicy` (`Delete` or `Retain`) decides whether the disk is deleted with the claim. Chapter 47 covers storage and backups in depth.

## 13. Health checks: startup, readiness, and liveness probes

| Probe | Question it answers | When it fails |
|---|---|---|
| **Startup** | "Has the app finished starting?" | Keeps the other probes paused; after too many failures the container is restarted |
| **Readiness** | "Should this pod receive traffic right now?" | The pod is removed from Service endpoints. **No restart** |
| **Liveness** | "Is the process stuck beyond repair?" | The container is **restarted** |

```yaml
startupProbe:
  httpGet: { path: /healthz, port: 8080 }
  periodSeconds: 5
  failureThreshold: 24          # allows up to 24 x 5 s = 120 s to start
readinessProbe:
  httpGet: { path: /readyz, port: 8080 }
  periodSeconds: 5
  timeoutSeconds: 2
  failureThreshold: 3           # out of rotation after about 15 s of failures
livenessProbe:
  httpGet: { path: /healthz, port: 8080 }
  periodSeconds: 10
  timeoutSeconds: 2
  failureThreshold: 3           # restarted after about 30 s of failures
```

Probe types: `httpGet` (any 2xx or 3xx status passes), `tcpSocket`, `exec` (a command's exit code), and `grpc`. Defaults: `periodSeconds` 10, `timeoutSeconds` 1, `failureThreshold` 3.

**Design rules that prevent outages:**
- **Liveness must check only the process itself**, not the database or other services. If the database goes down and liveness depends on it, Kubernetes restarts every pod of every service that uses it, turning a database blip into a full outage.
- **Readiness can check whether this pod can do useful work** (warmed up, not overloaded), but be careful: if all replicas become unready at once, the Service has no endpoints and the app serves nothing, not even a helpful error page.
- **Use a startup probe for slow starters** instead of a long `initialDelaySeconds` on liveness.
- **Set timeouts longer than the endpoint's slow cases.** The default 1-second timeout is too short for endpoints that sometimes take longer under load.
- Health endpoints should be cheap and should not need authentication.

## 14. Resources: requests, limits, and QoS

```yaml
resources:
  requests:
    cpu: 250m          # 0.25 CPU reserved for scheduling
    memory: 256Mi
  limits:
    cpu: "1"           # throttled above 1 CPU
    memory: 512Mi      # OOM-killed above 512 MiB
```

| | Request | Limit |
|---|---|---|
| Used by | The **scheduler**: a pod only lands on a node with enough unreserved capacity | The **kubelet and kernel** at runtime |
| CPU | Guaranteed share under contention | Throttled at the limit (never killed for CPU) |
| Memory | Reserved for scheduling | The container is **OOM-killed** above it |

Units: CPU `1` = one core (vCPU); `250m` = a quarter. Memory `Mi`/`Gi` are binary units (1 Mi = 1,048,576 bytes); `M`/`G` are decimal.

**Quality of Service (QoS) classes** decide who gets evicted first when a node runs short of memory:

| Class | When | Evicted |
|---|---|---|
| `Guaranteed` | Every container has CPU and memory requests equal to limits | Last |
| `Burstable` | Some requests or limits set, but not equal | In the middle (those using more than their request first) |
| `BestEffort` | No requests or limits at all | First |

**Practical guidance:**
- **Always set memory requests and limits** from measured usage plus headroom.
- **Set CPU requests** so scheduling and autoscaling work. CPU *limits* cause throttling (chapter 02, section 16), so many teams leave them off for latency-sensitive services and rely on requests for fairness, while others keep them for strict isolation. Decide deliberately and measure throttling.
- **Bad requests produce bad scheduling and bad autoscaling.** Requests far above usage waste money; far below usage overload nodes.

**Namespace-level controls:**
- **LimitRange**: default requests and limits for containers that do not set them, plus minimums and maximums.
- **ResourceQuota**: a total budget per namespace (CPU, memory, storage, object counts). When a quota is full, new pods are rejected with `exceeded quota`.

## 15. Scheduling: controlling where pods run

The scheduler first **filters** out nodes that cannot run the pod (not enough resources, taints, affinity rules, volume zones), then **scores** the rest and picks the best.

| Tool | Use it to | Example |
|---|---|---|
| `nodeSelector` | Run only on nodes with a label | `disktype: ssd` |
| Node affinity | The same, with richer rules, required or preferred | Only `arm64` nodes; prefer zone `a` |
| Pod affinity / anti-affinity | Place pods near or away from other pods | Keep replicas on different nodes |
| **Taints and tolerations** | Keep pods *off* nodes unless they tolerate the taint | GPU nodes only for GPU jobs |
| **Topology spread constraints** | Spread replicas evenly across zones or nodes | No zone has more than one extra replica |
| Priority and preemption | Important pods can evict less important ones when full | System-critical components |

**Spread replicas across zones** so one zone failure cannot take all of them:

```yaml
topologySpreadConstraints:
  - maxSkew: 1
    topologyKey: topology.kubernetes.io/zone
    whenUnsatisfiable: DoNotSchedule
    labelSelector:
      matchLabels:
        app: web
```

**Taints and tolerations:**

```bash
kubectl taint nodes gpu-node-1 nvidia.com/gpu=true:NoSchedule
```

```yaml
tolerations:
  - key: nvidia.com/gpu
    operator: Equal
    value: "true"
    effect: NoSchedule
```

A toleration **allows** a pod onto a tainted node; it does not **force** it there. To dedicate nodes, combine a taint (keeps others off) with node affinity (pulls the right pods on). Taint effects: `NoSchedule` (no new pods), `PreferNoSchedule` (avoid if possible), `NoExecute` (also evicts running pods that do not tolerate it).

When a pod is stuck `Pending`, `kubectl describe pod` explains why in its events, for example: `0/6 nodes are available: 3 Insufficient memory, 3 node(s) had untolerated taint {dedicated: gpu}`.

## 16. Graceful shutdown: how pods stop

When a pod is deleted (scale-down, rollout, node drain), two things happen **at the same time**:

```mermaid
sequenceDiagram
  participant API as API server
  participant EP as Endpoints and proxies
  participant K as kubelet
  participant C as Container
  API->>EP: pod marked terminating: remove it from Service endpoints
  API->>K: pod marked terminating
  K->>C: run preStop hook (if any)
  K->>C: send SIGTERM
  Note over C: finish in-flight requests, then exit
  K->>C: SIGKILL if still running after terminationGracePeriodSeconds
```

Because endpoint removal is asynchronous, load balancers and other nodes may keep sending new requests for a few seconds after SIGTERM arrives. If the app stops accepting connections immediately, those requests fail.

**The standard fix:**
1. A short **preStop** delay, so traffic stops arriving before the app begins shutting down:

   ```yaml
   lifecycle:
     preStop:
       exec:
         command: ["sleep", "5"]     # requires a sleep binary; newer versions also offer a built-in sleep action
   ```

2. On SIGTERM, the app stops taking new work, finishes in-flight requests, closes connections, and exits.
3. `terminationGracePeriodSeconds` (default 30) must cover the preStop delay **plus** the longest request or job you want to finish.

Long-lived connections (WebSockets, gRPC streams) need explicit draining. Chapter 14 shows how this fits into zero-downtime deployments.

## 17. Security basics

Chapter 52 covers Kubernetes security fully. Every workload should at least:

```yaml
spec:
  automountServiceAccountToken: false     # unless the pod calls the Kubernetes API
  securityContext:
    runAsNonRoot: true
    runAsUser: 10001
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: web
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop: ["ALL"]
```

- **ServiceAccounts** are the identities pods use to call the Kubernetes API (and, through federation, cloud APIs). Give each app its own and grant only what it needs with **RBAC** (`Role` plus `RoleBinding`).
- **Pod Security Admission** enforces the Pod Security Standards (`privileged`, `baseline`, `restricted`) per namespace with labels such as `pod-security.kubernetes.io/enforce: restricted`.
- **NetworkPolicies** restrict which pods may talk to which, if your network plugin enforces them (chapter 51).

## 18. How the API works underneath (advanced)

### The life of an API request

```mermaid
flowchart LR
  A[Request] --> B[Authentication: who are you?]
  B --> C[Authorization: RBAC, are you allowed?]
  C --> D[Mutating admission: defaults, injected sidecars]
  D --> E[Schema validation]
  E --> F[Validating admission: policies]
  F --> G[(etcd)]
  G --> H[Watchers notified: controllers, kubelets]
```

- **Authentication**: client certificates, bearer tokens, service account tokens, OIDC from an identity provider. Kubernetes has no user database; users are just names in credentials.
- **Authorization**: usually RBAC. `kubectl auth can-i` tests it.
- **Admission control**: built-in plugins and webhooks can change requests (inject sidecars, set defaults) or reject them (policy engines, chapter 24). `ValidatingAdmissionPolicy` expresses rules in CEL without running a webhook.
- **etcd** stores everything. It is a consistent, Raft-replicated database; keep it healthy, backed up (if you run it), and within size limits (its default storage quota is 2 GiB, with 8 GiB as a commonly cited practical maximum).

### Watches, informers, and controllers

Controllers do not poll. They **list** objects once and then **watch** for changes, keeping a local cache (an "informer"). Each change puts an object key on a work queue, and a reconcile function compares desired and actual state. Reconcilers are **level-triggered**: they look at the current state, not at what event happened, so missed events do no harm. Chapter 54 shows how to write one.

### Concurrency and ownership

- Every object has a `resourceVersion`. An update carrying an old version is rejected with `409 Conflict`, so two writers cannot silently overwrite each other (optimistic concurrency).
- `metadata.generation` increases when `spec` changes; controllers report `status.observedGeneration` to show they have processed the latest spec.
- **Server-side apply** (`kubectl apply --server-side`) tracks which manager owns each field (`managedFields`) and reports conflicts when two tools fight over the same field.
- **Owner references** link objects to their owner (Pod → ReplicaSet → Deployment). Deleting an owner garbage-collects its dependents (`--cascade=background` by default; `foreground` or `orphan` also exist).
- **Finalizers** block deletion until a controller finishes cleanup (for example deleting a cloud load balancer). An object stuck in `Terminating` usually has a finalizer whose controller is gone or failing.

### API versions and deprecation

APIs move from `alpha` (off by default, may change) to `beta` to stable `v1`. Old versions are deprecated and later **removed**: for example `extensions/v1beta1` Ingress was removed in 1.22 and PodSecurityPolicy in 1.25. Manifests using removed APIs fail after an upgrade, so check deprecations before every upgrade (chapter 09).

## 19. A complete example application

The [Project 2](../../projects/02-kubernetes/README.md) manifests deploy the sample service with many of these settings. A condensed version:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: field-guide
  labels:
    pod-security.kubernetes.io/enforce: restricted
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: field-guide
  namespace: field-guide
spec:
  replicas: 2
  selector:
    matchLabels: { app: field-guide }
  strategy:
    rollingUpdate: { maxSurge: 1, maxUnavailable: 0 }
  template:
    metadata:
      labels: { app: field-guide }
    spec:
      automountServiceAccountToken: false
      terminationGracePeriodSeconds: 15
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile: { type: RuntimeDefault }
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: ScheduleAnyway
          labelSelector:
            matchLabels: { app: field-guide }
      containers:
        - name: app
          image: field-guide:local
          ports: [{ name: http, containerPort: 8080 }]
          env: [{ name: BIND, value: "0.0.0.0" }]
          resources:
            requests: { cpu: 50m, memory: 32Mi }
            limits: { memory: 64Mi }
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities: { drop: ["ALL"] }
          startupProbe:
            httpGet: { path: /healthz, port: http }
            periodSeconds: 2
            failureThreshold: 15
          readinessProbe:
            httpGet: { path: /readyz, port: http }
            periodSeconds: 3
          livenessProbe:
            httpGet: { path: /healthz, port: http }
            periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: field-guide
  namespace: field-guide
spec:
  selector: { app: field-guide }
  ports: [{ name: http, port: 80, targetPort: http }]
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: field-guide
  namespace: field-guide
spec:
  minAvailable: 1
  selector:
    matchLabels: { app: field-guide }
```

The PodDisruptionBudget keeps at least one replica running during voluntary disruptions such as node drains (chapter 09).

## 20. Choosing and running Kubernetes (for senior engineers)

### Should you use Kubernetes?

| Kubernetes is a good fit when | Consider something simpler when |
|---|---|
| You run many services, or many teams deploy independently | You run a handful of services |
| You need portability across clouds or on-premises | You are happy with one cloud's managed services |
| You want one platform for web services, workers, batch, and stateful add-ons | Your workloads fit a managed container or function service |
| You have (or will fund) a platform team to operate it | No one owns upgrades, security, and on-call for the platform |

Alternatives: Google Cloud Run, AWS ECS/Fargate and App Runner, Azure Container Apps, classic platform-as-a-service offerings, HashiCorp Nomad, or plain VMs with good automation.

### Managed or self-managed?

| | Managed (EKS, AKS, GKE) | Self-managed (kubeadm, k3s, RKE2, OpenShift, Talos) |
|---|---|---|
| Control plane | Run, scaled, and patched by the provider | You run etcd, the API server, and upgrades |
| Effort | Lower | Much higher |
| Control | Less (provider versions and options) | Full |
| Typical use | Most cloud workloads | On-premises, edge, air-gapped, special requirements |

### How many clusters?

| Model | Benefit | Cost |
|---|---|---|
| One big shared cluster | Efficient, one thing to operate | Large blast radius; noisy neighbors; hard upgrades |
| Cluster per environment (dev, staging, prod) | Changes tested before production | More clusters to operate |
| Cluster per team or tenant | Strong isolation | Many clusters; needs fleet automation |
| Cluster per region | Regional independence | Multi-cluster traffic and deployment tooling |

Most organizations use a few clusters per environment and region, standardized and managed as a fleet with GitOps (chapter 15). Whatever you choose, plan for **upgrades about every few months**: Kubernetes releases roughly three minor versions a year, and each is supported for about a year (chapter 09).

## 21. Troubleshooting guide

### Start with these three commands

```bash
kubectl get pods -n NS -o wide                      # status, restarts, node
kubectl describe pod POD -n NS                      # events at the bottom explain most problems
kubectl logs POD -n NS --previous                   # why the last run crashed
```

### Pod status → cause → fix

| What you see | Usual cause | Check and fix |
|---|---|---|
| `Pending` | No node fits: insufficient CPU or memory, taints, affinity rules, quota, unbound PVC | `describe` events; lower requests or add capacity; fix tolerations or affinity; check the PVC |
| `ContainerCreating` for a long time | Image still pulling, volume not attaching, network plugin cannot assign an IP, missing Secret or ConfigMap for a volume | `describe` events; node and CNI logs; storage events |
| `ErrImagePull` / `ImagePullBackOff` | Wrong image name or tag, private registry without `imagePullSecrets`, rate limits, wrong CPU architecture | Fix the image reference; add pull credentials; use a mirror |
| `CrashLoopBackOff` | The app keeps exiting: bad configuration, missing environment variable, failing migration, crash at startup, liveness probe killing it | `logs --previous`; exit code in `describe`; check the liveness settings |
| `CreateContainerConfigError` | A referenced ConfigMap, Secret, or key does not exist | Create it or fix the name |
| `RunContainerError` | The command cannot start: wrong path, not executable, read-only filesystem issues | Check `command`/`args` and the image |
| `OOMKilled` (in last state) | Memory limit too low or a leak | Measure usage; raise the limit or fix the leak |
| `Running` but `0/1` ready | Readiness probe failing | Probe path, port, timeout; app logs; dependencies the probe checks |
| `Terminating` forever | Finalizer not removed, or the node is unreachable | Check `metadata.finalizers` and the responsible controller; force deletion only after understanding the cause |
| `Evicted` | The node ran out of memory or disk | Node conditions; set requests; clean up disk use |
| `Completed` in a Deployment | The container's command exited successfully | Long-running services must not exit; check the command |

### "The Service does not work"

1. **Are there endpoints?** `kubectl get endpointslices -n NS -l kubernetes.io/service-name=SVC`. Empty means no **ready** pods match the selector.
2. **Do the labels match?** Compare `kubectl get svc SVC -o jsonpath='{.spec.selector}'` with `kubectl get pods --show-labels`.
3. **Are the ports right?** The Service `targetPort` must be the port the container really listens on, and the app must listen on `0.0.0.0`.
4. **Does it work from inside the cluster?**

   ```bash
   kubectl run tmp --rm -it --image=busybox:1.36 --restart=Never -- \
     sh -c 'nslookup SVC.NS && wget -qO- -T 3 http://SVC.NS/healthz'
   ```

5. **Is something blocking it?** NetworkPolicies, Gateway or Ingress configuration, cloud firewall rules (chapters 38 and 51).

`kubectl port-forward` connects to a single pod directly, so it can keep working after a Service selector breaks. A working port-forward does not prove the Service works.

## 22. Practice labs

### Lab 1: create a cluster and deploy (basic)

```bash
kind create cluster --name lab
kubectl cluster-info --context kind-lab
kubectl create deployment web --image=nginx:stable --replicas=2
kubectl expose deployment web --port=80
kubectl get deploy,rs,pods,svc,endpointslices
kubectl port-forward svc/web 8080:80      # then open http://127.0.0.1:8080
```

Delete one pod (`kubectl delete pod NAME`) and watch a new one appear (`kubectl get pods -w`). Explain which controller recreated it.

### Lab 2: rolling update and rollback (basic)

```bash
kubectl set image deployment/web nginx=nginx:does-not-exist
kubectl rollout status deployment/web --timeout=60s    # stalls
kubectl get pods                                       # old pods still serving; new pod in ImagePullBackOff
kubectl rollout undo deployment/web
kubectl rollout history deployment/web
```

### Lab 3: deploy the sample service (intermediate)

Follow [Project 2](../../projects/02-kubernetes/README.md): build `field-guide:local`, load it into kind (`kind load docker-image field-guide:local --name lab`), apply the manifests, and call the Service through `port-forward`.

### Lab 4: break the Service on purpose (intermediate)

Change the Service selector to `app: wrong`, apply, and observe: endpoints become empty, requests through the Service fail, but a `port-forward` to a pod still works. Restore the selector. Then change `targetPort` to a wrong port and compare the symptoms.

### Lab 5: probes that help and probes that hurt (intermediate)

1. Set the readiness probe path to `/nope`: pods run but never become ready, and the rollout stalls.
2. Restore it. Now point the liveness probe at `/work` with `timeoutSeconds: 1`, and set the environment variable `LATENCY_MS=1500`, which makes the sample app answer `/work` slowly. Watch the pods restart in a loop even though the app is working. Explain why liveness must use a cheap endpoint and generous timeouts.

### Lab 6: Jobs and CronJobs (intermediate)

Create the Job from section 8 with an image that exits 1 (`busybox` with `command: ["sh", "-c", "exit 1"]`). Watch `backoffLimit` in action. Then create a CronJob that runs every minute with `concurrencyPolicy: Forbid` and a 90-second sleep, and observe skipped runs.

### Lab 7: ConfigMap updates (intermediate)

Mount a ConfigMap both as an environment variable and as a file. Change the ConfigMap. Check both from inside the pod every 30 seconds (`kubectl exec ... -- printenv KEY` and `cat FILE`). The file updates; the variable does not until `kubectl rollout restart`.

### Lab 8: scheduling rules (advanced)

```bash
kind delete cluster --name lab
cat > kind-3.yaml <<'EOF'
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
  - role: worker
  - role: worker
EOF
kind create cluster --name lab --config kind-3.yaml
kubectl taint nodes lab-worker2 dedicated=batch:NoSchedule
```

Deploy 4 replicas of `web` and see that none land on `lab-worker2`. Add a matching toleration and see that pods *may* now land there but are not forced to. Add node affinity to force them, then remove the taint and clean up.

### Lab 9: look at the API directly (advanced)

```bash
kubectl get --raw /api/v1/namespaces/default/pods | python3 -m json.tool | head -40
kubectl get pods -w -o wide &            # watch changes stream in
kubectl scale deployment web --replicas=4
kubectl get deployment web -o jsonpath='{.metadata.generation} {.status.observedGeneration}{"\n"}'
kill %1
```

Then create a ConfigMap with a finalizer (`metadata.finalizers: ["example.com/cleanup"]`), delete it, see it stuck in deletion, and remove the finalizer with `kubectl patch configmap NAME --type=merge -p '{"metadata":{"finalizers":null}}'`.

## 23. Interview questions

<details><summary><b>1. (Basic) What is Kubernetes, and what problems does it solve?</b></summary>

A container orchestrator that runs containers across a cluster and keeps them in a declared desired state: it schedules them onto nodes, restarts and replaces failed ones, provides service discovery and load balancing, rolls out new versions gradually, and scales workloads. It gives teams one standard API for deploying and operating applications.

</details>

<details><summary><b>2. (Basic) What are the main control plane components?</b></summary>

The API server (front door, the only component that talks to etcd), etcd (stores all state), the scheduler (assigns pods to nodes), the controller manager (built-in reconciliation loops), and in clouds the cloud controller manager. Each node runs the kubelet, a container runtime, usually kube-proxy, and a network plugin.

</details>

<details><summary><b>3. (Basic) What is a Pod, and why not just run containers directly?</b></summary>

The smallest deployable unit: one or more containers that share a network namespace (one IP, talk over localhost), volumes, and a lifecycle, always scheduled together. It lets tightly coupled helpers (init containers, sidecars) run with the main container. You normally create pods through controllers like Deployments so they are recreated when they fail.

</details>

<details><summary><b>4. (Basic) What is the difference between a Deployment and a StatefulSet?</b></summary>

A Deployment manages interchangeable replicas with random names, ideal for stateless services. A StatefulSet gives each replica a stable name, DNS entry, and its own persistent volume, with ordered creation and updates, for databases and clustered systems. A StatefulSet does not provide replication or backups; the software or an operator must.

</details>

<details><summary><b>5. (Basic) How does a Service find its pods?</b></summary>

By its label selector. Kubernetes continuously lists pods whose labels match **and that are ready**, and publishes their IPs in EndpointSlices. kube-proxy or the network plugin load-balances the Service's virtual IP to those endpoints. A wrong selector or failing readiness means empty endpoints and no traffic.

</details>

<details><summary><b>6. (Intermediate) Explain startup, readiness, and liveness probes.</b></summary>

Startup gives slow apps time to start before other probes begin. Readiness decides whether a pod receives traffic; failing removes it from endpoints without restarting it. Liveness detects a stuck process and restarts the container. Liveness should never depend on external systems, or a dependency outage restarts every pod and makes things worse.

</details>

<details><summary><b>7. (Intermediate) What is the difference between requests and limits?</b></summary>

Requests are what the scheduler reserves for the container and the share it gets under contention. Limits are runtime caps: above the CPU limit the container is throttled, above the memory limit it is OOM-killed. Requests drive scheduling and autoscaling, so they should reflect real usage.

</details>

<details><summary><b>8. (Intermediate) What are QoS classes?</b></summary>

Guaranteed (requests equal limits for CPU and memory in every container), Burstable (some requests or limits), and BestEffort (none). Under node memory pressure the kubelet evicts BestEffort pods first, then Burstable pods exceeding their requests, and Guaranteed pods last.

</details>

<details><summary><b>9. (Intermediate) A pod is stuck in Pending. How do you investigate?</b></summary>

`kubectl describe pod` shows scheduler events explaining which nodes were rejected and why: insufficient CPU or memory, untolerated taints, affinity rules, an unbound PersistentVolumeClaim, volume zone conflicts, or a full namespace quota. Fix the specific constraint; with an autoscaler, check why it did not add a node.

</details>

<details><summary><b>10. (Intermediate) What does CrashLoopBackOff mean, and how do you debug it?</b></summary>

The container keeps exiting and the kubelet is waiting longer between restarts. Read `kubectl logs --previous`, check the exit code and reason in `describe` (Error, OOMKilled), verify configuration, Secrets, and environment variables, and check whether a liveness probe is killing a healthy but slow app.

</details>

<details><summary><b>11. (Intermediate) Why can a Deployment with three replicas still have an outage?</b></summary>

All replicas may share a failure: the same node or zone, a bad configuration or image rolled out to all of them, a dependency (database, DNS, identity) that fails, a readiness check that removes them all, or insufficient capacity when one zone is lost. Spread replicas, roll out gradually, and design probes and dependencies carefully.

</details>

<details><summary><b>12. (Intermediate) Taints and tolerations versus node affinity?</b></summary>

Taints repel pods from nodes unless the pod tolerates the taint; tolerations only permit scheduling there. Node affinity attracts pods to nodes with matching labels. To dedicate nodes to a workload, use both: a taint to keep others off and affinity to put the right pods on.

</details>

<details><summary><b>13. (Advanced) Walk through what happens when you run <code>kubectl apply</code> on a Deployment.</b></summary>

The API server authenticates and authorizes the request, runs mutating admission, validates the schema, runs validating admission, and stores the object in etcd. The Deployment controller creates or updates a ReplicaSet; the ReplicaSet controller creates Pods; the scheduler binds them to nodes; kubelets start the containers through the runtime; readiness probes pass; the EndpointSlice controller adds the pod IPs, and traffic flows.

</details>

<details><summary><b>14. (Advanced) How do you achieve zero-downtime shutdowns?</b></summary>

Endpoint removal and SIGTERM happen in parallel, so add a short preStop delay to let load balancers stop sending traffic, handle SIGTERM by finishing in-flight requests before exiting, set `terminationGracePeriodSeconds` to cover both, use rolling updates with `maxUnavailable: 0`, readiness probes, and a PodDisruptionBudget for drains.

</details>

<details><summary><b>15. (Advanced) An object is stuck in Terminating. Why?</b></summary>

Usually a finalizer: a controller must finish cleanup (deleting a cloud resource, removing a volume attachment) before the object can go, and that controller is missing, failing, or lacks permission. For pods, the node may be unreachable. Find which finalizer remains and fix its controller; removing finalizers by hand can leave orphaned external resources.

</details>

<details><summary><b>16. (Advanced) What is level-triggered reconciliation, and why does it matter?</b></summary>

Controllers compare the *current* desired and actual state each time they run, instead of reacting to individual events. If they miss an event, restart, or run twice, they still converge, because they act on what is true now. That makes the system robust, and is why reconcile functions must be idempotent.

</details>

<details><summary><b>17. (Advanced) How do ConfigMap changes reach running pods?</b></summary>

Environment variables are set at container start and never change until the pod restarts. Mounted ConfigMap volumes are updated by the kubelet after a short delay (not for `subPath` mounts), and the app must re-read the file. To roll out config changes reliably, trigger a new rollout (hash annotation, generated names, or `rollout restart`).

</details>

<details><summary><b>18. (Senior) When would you advise against adopting Kubernetes?</b></summary>

When the organization runs few services, has no team to own the platform's upgrades, security, and on-call, or when a managed container or serverless service meets the needs. Kubernetes pays off with many services and teams, portability requirements, or diverse workloads, provided someone funds and operates it as a product.

</details>

## 24. Cheat sheet

| Task | Command |
|---|---|
| Current context / switch | `kubectl config current-context` / `kubectl config use-context NAME` |
| Default namespace | `kubectl config set-context --current --namespace=NS` |
| Everything in a namespace | `kubectl get all -n NS` (does not include every kind) |
| Pods with nodes and IPs | `kubectl get pods -o wide` |
| Details and events | `kubectl describe pod POD` |
| Recent events | `kubectl get events --sort-by=.lastTimestamp` |
| Logs / previous / follow | `kubectl logs POD` / `--previous` / `-f` |
| Logs by label | `kubectl logs -l app=web --all-containers --since=10m` |
| Shell / debug container | `kubectl exec -it POD -- sh` / `kubectl debug -it POD --image=busybox --target=CONTAINER` |
| Port-forward | `kubectl port-forward svc/SVC 8080:80` |
| Apply / diff / dry run | `kubectl apply -f F` / `kubectl diff -f F` / `--dry-run=server` |
| Rollout status / undo / restart | `kubectl rollout status deploy/D` / `undo` / `restart` |
| Scale | `kubectl scale deploy/D --replicas=N` |
| Resource use | `kubectl top pods` / `kubectl top nodes` |
| Service endpoints | `kubectl get endpointslices -l kubernetes.io/service-name=SVC` |
| Explain a field | `kubectl explain pod.spec.containers.resources` |
| Check permissions | `kubectl auth can-i VERB RESOURCE -n NS` |
| Generate YAML | `kubectl create deployment D --image=I --dry-run=client -o yaml` |
| Temporary test pod | `kubectl run tmp --rm -it --image=busybox:1.36 --restart=Never -- sh` |

| Object | One line |
|---|---|
| Pod | Containers scheduled together, sharing network and volumes |
| Deployment | Replicated stateless pods with rolling updates |
| StatefulSet | Pods with stable names and per-pod storage |
| DaemonSet | One pod per node |
| Job / CronJob | Run to completion / on a schedule |
| Service | Stable virtual IP and DNS for ready pods |
| ConfigMap / Secret | Configuration / sensitive values |
| PersistentVolumeClaim | A request for persistent storage |
| PodDisruptionBudget | Minimum availability during voluntary disruptions |
| Namespace | Scope for names, permissions, and quotas |

## References

- [Kubernetes components](https://kubernetes.io/docs/concepts/overview/components/)
- [Kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
- [Workload resources](https://kubernetes.io/docs/concepts/workloads/controllers/)
- [Pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)
- [Sidecar containers](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)
- [Liveness, readiness, and startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [Resource management for pods and containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Assigning pods to nodes](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)
- [Taints and tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)
- [Pod topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)
- [Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [ConfigMaps](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [Kubernetes API concepts](https://kubernetes.io/docs/reference/using-api/api-concepts/)
- [kubectl quick reference](https://kubernetes.io/docs/reference/kubectl/quick-reference/)
- [Debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
- [kind quick start](https://kind.sigs.k8s.io/docs/user/quick-start/)

---

[Index](../../README.md) · [← 07 Containers](../07-containers-docker/README.md) · [09 Kubernetes production →](../09-kubernetes-production/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

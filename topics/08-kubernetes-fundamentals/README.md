# Kubernetes fundamentals and workload modeling

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Containers, networking, YAML, and Linux processes.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Reconciliation is the central idea

Kubernetes stores desired state through an API. Controllers compare observed state with desired state and act to reduce the difference. A successful API request means a change was accepted; it does not mean the workload is ready or healthy.

The control plane includes the API server, state storage, scheduler, and controllers. Nodes run a kubelet and a container runtime. Networking and storage depend on implementations such as CNI and CSI drivers. Managed Kubernetes reduces some control-plane work while leaving workload design and many operational responsibilities with you.

## Objects you must understand

| Object | Purpose | Common mistake |
|---|---|---|
| Pod | One scheduled workload unit with shared network/storage context | Treating it as a permanent server |
| Deployment | Reconciles replicated, usually stateless Pods | Assuming application or data rollback is automatic |
| StatefulSet | Stable identities and ordered behavior where configured | Assuming it supplies database correctness or backups |
| DaemonSet | Runs node-level workloads on eligible nodes | Ignoring resource cost on every node |
| Job / CronJob | Finite or scheduled work | Assuming exactly-once execution |
| Service | Stable access to selected endpoints | Incorrect selectors or ports |
| ConfigMap / Secret | Configuration data | Treating base64 encoding as encryption |
| PVC | Request for persistent storage | Ignoring reclaim and backup behavior |

Namespaces organize and scope resources; they are not a complete security boundary on their own. Labels select objects; annotations carry additional metadata. Resource names, labels, and ownership references serve different purposes.

## Scheduling and resource management

Requests inform scheduling and resource allocation. Limits constrain runtime use through the applicable mechanisms. CPU limits can cause throttling; memory limits can trigger termination. Include application startup peaks, sidecars, and system overhead in capacity planning.

Learn taints/tolerations, node affinity, topology spread, priority, quotas, and disruption. A toleration permits scheduling onto a tainted node; it does not force placement there. Persistent volumes can constrain placement by zone.

## Health signals

- **Startup probe:** gives a slow-starting application time before ordinary probe handling begins.
- **Readiness probe:** controls whether a Pod should receive Service traffic.
- **Liveness probe:** identifies a condition where restarting the container is expected to help.

Do not make liveness depend on every downstream service. A database outage can otherwise restart all callers and make recovery harder. Readiness must also be designed carefully: withdrawing every replica may eliminate a useful degraded mode.

## The first diagnostic workflow

```bash
kubectl config current-context
kubectl -n field-guide get pods,svc,endpointslices
kubectl -n field-guide get events --sort-by=.metadata.creationTimestamp
kubectl -n field-guide describe pod POD_NAME
kubectl -n field-guide logs POD_NAME --previous
kubectl -n field-guide rollout status deployment/field-guide --timeout=120s
```

Replace `POD_NAME`; `--previous` needs a prior terminated container instance. First inspect scheduling, then image retrieval, initialization, process state, probes, and traffic routing. Events expire, so production systems need durable telemetry.

## Version-aware operations

Read the current release and component-skew policies before upgrading. Managed providers can impose narrower rules and different availability windows. Test API removals, controllers, CRDs, CNI/CSI, admission webhooks, and application behavior. The repository's [status notes](../../CURRENT-STATUS.md) record the reviewed release information without pretending a static guide is a live compatibility database.

## Practice and interview

Use [Project 2](../../projects/02-kubernetes/README.md) to deploy the sample, break a Service selector, inspect missing endpoints, and restore routing. Distinguish Pending, ImagePullBackOff, CrashLoopBackOff, and Running-but-not-Ready.

**Interview:** Why can a Deployment with three replicas still have an outage? All replicas may share a failed node/zone, bad configuration, dependency, identity, storage system, or incompatible release.

## Official references and further study

- [Kubernetes components](https://kubernetes.io/docs/concepts/overview/components/)
- [Kubernetes workload resources](https://kubernetes.io/docs/concepts/workloads/controllers/)
- [Kubernetes probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [Kubernetes resource management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

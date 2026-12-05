# 38 · Gateway API, service mesh, and traffic policy

[Index](../../README.md) · [← 37 Serverless](../37-serverless-event-driven/README.md) · [39 Testing →](../39-testing-quality/README.md)

> **In short:** Gateways control traffic entering a cluster or platform, and service meshes control traffic between services. This chapter covers traffic directions and layers, Ingress and the Ingress NGINX retirement, the Gateway API in depth (resources, roles, routing, TLS, status, implementations), API gateways, service mesh architectures (sidecar and sidecarless), mTLS and workload identity, traffic policy (timeouts, retries, circuit breaking, load balancing), progressive delivery, observability, and operating gateways and meshes safely.

**Before you start:** Kubernetes core (chapter 08) and networking basics (chapter 03). Kubernetes networking (chapter 51) helps.  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [14 Release engineering](../14-release-engineering/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [56 Network security](../56-network-security-zero-trust/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Ingress, routing, and TLS for your services |
| SRE | Useful | Timeouts, retries, and traffic policy |
| Platform engineer | Core | Ingress and service-to-service networking as a platform |

## Contents

- [1. Traffic directions and layers](#1-traffic-directions-and-layers)
- [2. Ingress and why it is being replaced](#2-ingress-and-why-it-is-being-replaced)
- [3. The Gateway API](#3-the-gateway-api)
- [4. API gateways](#4-api-gateways)
- [5. Service mesh](#5-service-mesh)
- [6. Mutual TLS and workload identity](#6-mutual-tls-and-workload-identity)
- [7. Traffic policy: timeouts, retries, and circuit breaking](#7-traffic-policy-timeouts-retries-and-circuit-breaking)
- [8. Progressive delivery through gateways and meshes](#8-progressive-delivery-through-gateways-and-meshes)
- [9. Observability](#9-observability)
- [10. Operating gateways and meshes](#10-operating-gateways-and-meshes)
- [11. Traffic platform design (for senior engineers)](#11-traffic-platform-design-for-senior-engineers)
- [12. Troubleshooting guide](#12-troubleshooting-guide)
- [13. Practice labs](#13-practice-labs)
- [14. Interview questions](#14-interview-questions)
- [15. Cheat sheet](#15-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 explains traffic directions and layers. Sections 2–4 cover Ingress, the Gateway API, and API gateways. Sections 5–7 cover service meshes, mTLS, and traffic policy. Sections 8–10 cover progressive delivery, observability, and operations. Section 11 is for senior engineers. Sections 12–15 are for practice.

## 1. Traffic directions and layers

| Term | Meaning | Typical tools |
|---|---|---|
| **North-south** | Traffic entering or leaving the cluster or platform | Cloud load balancers, Ingress controllers, Gateway API implementations, API gateways |
| **East-west** | Traffic between services inside the platform | Kubernetes Services, service meshes, client libraries |
| **Layer 4 (L4)** | TCP and UDP: addresses and ports only | Network load balancers, kube-proxy, ztunnel |
| **Layer 7 (L7)** | HTTP, gRPC: paths, headers, methods, status codes | Ingress controllers, Gateway API, Envoy, NGINX, meshes |

L7 proxies can route by path or header, retry, split traffic by percentage, and record per-route metrics. They cost more CPU and latency than L4 forwarding and must terminate or inspect TLS to see requests.

```mermaid
flowchart LR
  U[Users] --> LB[Cloud load balancer: L4 or L7]
  LB --> GW[Gateway: L7 routing, TLS]
  GW --> A[Service A]
  A -->|east-west, optional mesh mTLS| B[Service B]
  A --> C[Service C]
```

## 2. Ingress and why it is being replaced

**What it is.** `Ingress` is the original Kubernetes API for HTTP routing into a cluster: hostnames and paths mapped to Services, plus TLS. An **Ingress controller** (a proxy such as NGINX, HAProxy, Traefik, or a cloud load balancer integration) implements it.

**Its limits.**

| Problem | Effect |
|---|---|
| Only host and path routing in the API | Everything else (timeouts, rewrites, canaries, auth) lives in controller-specific annotations |
| Annotations are strings | No validation, not portable between controllers, easy to misconfigure |
| One resource mixes concerns | Platform teams (TLS, listeners) and app teams (routes) edit the same object |
| HTTP only | No standard for TCP, UDP, or gRPC routing |

### The Ingress NGINX retirement

Kubernetes SIG Network retired the community **Ingress NGINX** controller (`kubernetes/ingress-nginx`) in **March 2026**: no further releases, bug fixes, or security patches. Existing installations keep running, but any new vulnerability stays unfixed, which is a real risk for internet-facing clusters. (F5's separately maintained "NGINX Ingress Controller" is a different project.)

**Migration plan:**

1. **Inventory**: find every cluster running it and every Ingress object, especially annotations such as rewrites, snippets, auth, and rate limits.
2. **Choose the target**: a Gateway API implementation (preferred for new work) or another maintained Ingress controller.
3. **Translate**: tools such as `ingress2gateway` convert Ingress objects to Gateway API resources; review every annotation by hand, because many have no direct equivalent.
4. **Run both side by side**: a new load balancer address for the new controller, test with real traffic (header-based or a small DNS weight), then shift DNS gradually (chapter 42).
5. **Remove** the old controller and its permissions.

## 3. The Gateway API

**What it is.** The Gateway API is the newer, standard Kubernetes API for traffic routing. It is role-oriented, expressive, typed (validated by the API server), and portable across implementations. It covers north-south traffic and, through the GAMMA initiative, east-west mesh traffic too.

### Resources and roles

| Resource | Purpose | Usually owned by |
|---|---|---|
| `GatewayClass` | A kind of gateway, backed by a controller (like a StorageClass) | Infrastructure provider |
| `Gateway` | An actual traffic entry point: listeners (ports, protocols, hostnames, TLS) | Platform or cluster operators |
| `HTTPRoute`, `GRPCRoute` | Routing rules attached to a Gateway (or to a Service, for mesh) | Application teams |
| `TLSRoute`, `TCPRoute`, `UDPRoute` | Non-HTTP routing (experimental channel; check your implementation) | Application teams |
| `ReferenceGrant` | Permission for a resource in one namespace to reference one in another | Owner of the target namespace |
| `BackendTLSPolicy` | TLS from the gateway to the backend (standard since v1.4) | Application or platform teams |

**Release channels.** The **standard** channel contains GA resources and fields; the **experimental** channel adds features still being designed. Install the channel your implementation supports, and check its conformance report for which features it implements.

### A Gateway owned by the platform team

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: public
  namespace: infra
spec:
  gatewayClassName: eg
  listeners:
    - name: http
      protocol: HTTP
      port: 80
      allowedRoutes:
        namespaces:
          from: Same
    - name: https
      protocol: HTTPS
      port: 443
      hostname: "*.example.com"
      tls:
        mode: Terminate
        certificateRefs:
          - name: wildcard-example-com
      allowedRoutes:
        namespaces:
          from: Selector
          selector:
            matchLabels:
              gateway-access: public
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: redirect-to-https
  namespace: infra
spec:
  parentRefs:
    - name: public
      sectionName: http
  rules:
    - filters:
        - type: RequestRedirect
          requestRedirect:
            scheme: https
            statusCode: 301
```

Only namespaces labeled `gateway-access: public` can attach routes to the HTTPS listener: the platform team controls **who** can expose services, and application teams control **how** their routes work.

### An HTTPRoute owned by the application team

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: shop
  namespace: shop
spec:
  parentRefs:
    - name: public
      namespace: infra
      sectionName: https
  hostnames:
    - shop.example.com
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /api
          headers:
            - name: x-canary
              value: "true"
      backendRefs:
        - name: shop-api-v2
          port: 8080
    - matches:
        - path:
            type: PathPrefix
            value: /api
      backendRefs:
        - name: shop-api-v1
          port: 8080
          weight: 90
        - name: shop-api-v2
          port: 8080
          weight: 10
      timeouts:
        request: 10s
        backendRequest: 3s
```

Requests with `x-canary: true` always reach v2 (for testers); everyone else gets a 90/10 split. The request has 10 seconds in total and each backend attempt 3 seconds.

### Common routing features

| Feature | Field |
|---|---|
| Match on path, headers, query parameters, method | `matches` |
| Weighted traffic splitting | `backendRefs[].weight` |
| Redirects and URL rewrites | `RequestRedirect`, `URLRewrite` filters |
| Add, set, or remove headers | `RequestHeaderModifier`, `ResponseHeaderModifier` filters |
| Request mirroring (send a copy to another backend) | `RequestMirror` filter |
| Timeouts | `timeouts.request`, `timeouts.backendRequest` |
| Retries, session persistence, external authorization | Experimental or implementation-specific: check your implementation |

### Cross-namespace references

A route in namespace `shop` cannot send traffic to a Service in namespace `payments`, and a Gateway cannot use a certificate Secret in another namespace, unless the target namespace allows it with a `ReferenceGrant`. This prevents one team from exposing another team's services or secrets.

```yaml
apiVersion: gateway.networking.k8s.io/v1beta1
kind: ReferenceGrant
metadata:
  name: allow-infra-gateway-certs
  namespace: certs
spec:
  from:
    - group: gateway.networking.k8s.io
      kind: Gateway
      namespace: infra
  to:
    - group: ""
      kind: Secret
```

### Reading status: the first debugging step

```bash
kubectl get gateway -n infra public -o yaml        # look at status.conditions and listeners
kubectl get httproute -n shop shop -o yaml         # look at status.parents[].conditions
kubectl describe httproute -n shop shop
```

| Condition | Meaning when False |
|---|---|
| Gateway `Accepted` | The controller rejected the Gateway (unsupported field, bad class) |
| Gateway `Programmed` | Configuration not yet applied to the data plane (or no address assigned) |
| Route `Accepted` | The route could not attach: wrong `sectionName`, hostname mismatch, namespace not allowed |
| Route `ResolvedRefs` | A backend Service or port does not exist, or a cross-namespace reference lacks a ReferenceGrant |

### Implementations

Envoy Gateway, Istio, Cilium, NGINX Gateway Fabric, Traefik, Kong, HAProxy, and cloud controllers (for example the GKE Gateway controller, the AWS Gateway API Controller for VPC Lattice, and Application Gateway for Containers on Azure). Choose by conformance, the features you need (often in extended or experimental support), operational model, and support.

## 4. API gateways

An **API gateway** is an L7 proxy focused on managing APIs as products.

| Capability | Examples |
|---|---|
| Authentication | API keys, OAuth 2.0 and OIDC token validation, mTLS for partners (chapter 22) |
| Rate limiting and quotas | Per client, per plan, per route |
| Request and response transformation | Header changes, protocol translation |
| Developer experience | API catalog, developer portal, keys and usage reports |
| Analytics | Usage per consumer and per API |

Examples: AWS API Gateway, Azure API Management, Google Apigee and API Gateway, and Kong, Tyk, or Envoy-based gateways on Kubernetes.

| Need | Typical choice |
|---|---|
| Route HTTP traffic to services in a cluster | Gateway API implementation |
| Publish APIs to external developers with keys, plans, and portals | API gateway |
| Both | An API gateway at the edge in front of a cluster gateway, or a Gateway API implementation with API-management extensions |

Keep business logic **out** of gateways: transformations and scripts in gateway configuration are hard to test and easy to break.

## 5. Service mesh

**What it is.** A service mesh adds a layer of proxies that handle service-to-service traffic, configured by a central control plane. Services get features without code changes.

| Feature | What the mesh provides |
|---|---|
| Security | Mutual TLS between workloads, workload identity, authorization policies |
| Traffic management | Timeouts, retries, circuit breaking, traffic splitting, fault injection |
| Observability | Request metrics per service pair, access logs, trace spans from proxies |

### Architectures

| Model | How it works | Trade-offs |
|---|---|---|
| **Sidecar** | A proxy container (usually Envoy) in every pod intercepts traffic | Full L7 features per pod; extra CPU and memory per pod; restarts needed to upgrade proxies; startup ordering issues |
| **Sidecarless, node-level L4** (Istio ambient `ztunnel`, Cilium) | A per-node component provides mTLS and L4 policy | Lower overhead and no pod changes; L7 features need another component |
| **Waypoint proxies** (Istio ambient) | Optional L7 proxies per namespace or service account, only where L7 features are needed | Pay for L7 only where used |
| **Proxyless gRPC** | gRPC libraries receive configuration from the control plane directly (xDS) | No proxy hop; only for gRPC clients |

Istio (sidecar and ambient modes), Linkerd (lightweight sidecars written in Rust), and Cilium (eBPF-based) are common choices.

### Do you need a mesh?

| You probably need one | You probably do not |
|---|---|
| Many services with mTLS and identity-based authorization requirements | A few services that can use TLS in client libraries |
| Consistent traffic policy and telemetry across many languages | One language with a good shared library |
| Zero-trust requirements inside the cluster (chapter 56) | NetworkPolicy and TLS at the gateway meet the requirements |
| A platform team able to operate and upgrade it | No team to own it |

A mesh is a critical, complex dependency: every request passes through it. Adopt it for specific requirements, not because it is popular.

## 6. Mutual TLS and workload identity

**What it is.** With mutual TLS (mTLS) both sides of a connection present certificates. The mesh issues each workload a short-lived certificate for its identity, typically a **SPIFFE ID** derived from its service account:

```text
spiffe://cluster.local/ns/checkout/sa/checkout
```

| Benefit | Explanation |
|---|---|
| Encryption | Traffic between pods is encrypted |
| Authentication | Each side knows which workload it is talking to, not just an IP address |
| Authorization | Policies like "only checkout may call payments `POST /v1/charges`" |
| Automatic rotation | Short-lived certificates renewed by the mesh (chapter 60) |

```yaml
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: default
  namespace: istio-system
spec:
  mtls:
    mode: STRICT
---
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: payments-allow-checkout
  namespace: payments
spec:
  selector:
    matchLabels:
      app: payments
  action: ALLOW
  rules:
    - from:
        - source:
            principals: ["cluster.local/ns/checkout/sa/checkout"]
      to:
        - operation:
            methods: ["POST"]
            paths: ["/v1/charges"]
```

**Rolling out mTLS safely:** start in **permissive** mode (accept both plaintext and mTLS), check telemetry that all callers use mTLS, then switch namespaces to **strict** one at a time. Workloads outside the mesh (jobs, legacy VMs, health checkers) break when strict mode arrives unless planned for.

## 7. Traffic policy: timeouts, retries, and circuit breaking

These are the same resilience patterns as in chapter 30, enforced by proxies.

| Policy | Purpose | Guidance |
|---|---|---|
| Timeouts | Stop waiting for slow responses | Total request timeout plus per-try timeout; shorter than the caller's timeout |
| Retries | Recover from transient failures | Only idempotent requests; small attempt counts; backoff; retry budgets |
| Circuit breaking (connection limits) | Stop overloading a struggling backend | Limits on connections and pending requests per destination |
| Outlier detection | Eject unhealthy endpoints from load balancing | Eject after consecutive errors, limit the share ejected |
| Load balancing | Spread requests well | Least-request often beats round robin; locality-aware routing keeps traffic in-zone |
| Rate limiting | Protect services from overload or abuse | Local (per proxy) or global (shared service) |
| Fault injection | Test resilience by adding delays and errors | Only in test environments or controlled experiments (chapter 30) |

### Retry amplification

Retries at several layers multiply. Meshes may retry by default (Istio retries some failures twice unless configured otherwise), so check what each layer does.

```python
"""How retries at several layers multiply load on the last service."""
layers = [("edge gateway", 2), ("mesh proxy", 3), ("client library", 3)]
total = 1
for name, attempts in layers:
    total *= attempts
    print(f"{name:<15} {attempts} attempts -> up to {total} calls reach the backend per user request")
```

During an outage the backend receives up to **18 times** the normal load, which keeps it down. Retry at **one** layer (usually the one closest to the failure that knows whether the request is idempotent), and use retry budgets.

```yaml
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: payments
  namespace: checkout
spec:
  host: payments.payments.svc.cluster.local
  trafficPolicy:
    connectionPool:
      tcp:
        maxConnections: 200
      http:
        http2MaxRequests: 500
    outlierDetection:
      consecutive5xxErrors: 5
      interval: 10s
      baseEjectionTime: 30s
      maxEjectionPercent: 50
---
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: payments
  namespace: checkout
spec:
  hosts:
    - payments.payments.svc.cluster.local
  http:
    - timeout: 3s
      retries:
        attempts: 2
        perTryTimeout: 1s
        retryOn: connect-failure,refused-stream,unavailable
      route:
        - destination:
            host: payments.payments.svc.cluster.local
```

### gRPC and long-lived connections

HTTP/2 and gRPC reuse a few long-lived connections. A Kubernetes Service (L4) balances **connections**, not requests, so one pod can receive most of the traffic. Fix it with L7 load balancing (a mesh or proxy), client-side load balancing with headless Services, or limited connection lifetimes (chapter 51).

## 8. Progressive delivery through gateways and meshes

Gateways and meshes make traffic shifting precise (chapter 14):

| Technique | How |
|---|---|
| Weighted canary | Shift 1% → 10% → 50% → 100% using route weights |
| Header-based routing | Send internal testers or a beta cohort to the new version |
| Mirroring | Copy real traffic to a new version and discard its responses (watch side effects: mirrored writes are real writes) |
| Automated analysis | Argo Rollouts or Flagger change weights and roll back based on metrics |

## 9. Observability

| Signal | Source |
|---|---|
| Requests, errors, latency per route and per service pair | Gateway and mesh proxy metrics, scraped by Prometheus (chapter 26) |
| Access logs with response flags | Proxy access logs (chapter 27) |
| Traces | Proxies create spans, **but applications must forward trace headers** (`traceparent`) from incoming to outgoing requests, or each hop starts a new trace (chapter 25) |
| Configuration state | `istioctl proxy-status`, `istioctl analyze`, Envoy admin endpoints, Gateway API status conditions |

### Envoy response flags

Envoy-based gateways and meshes log a response flag explaining failures:

| Flag | Meaning | Look at |
|---|---|---|
| `UH` | No healthy upstream | Endpoints, readiness, outlier ejection |
| `UF` | Upstream connection failure | Pod listening port, NetworkPolicy, mTLS mode mismatch |
| `UO` | Upstream overflow (circuit breaker tripped) | Connection pool limits, backend capacity |
| `NR` | No route configured | Route matching, hostnames, attachment status |
| `UT` | Upstream request timeout | Backend latency, timeout settings |
| `URX` | Retry limit exceeded | Underlying failure cause, retry policy |
| `UC` | Upstream connection terminated | Backend crashes, idle timeout mismatch |
| `DC` | Downstream (client) connection terminated | Client timeouts, users leaving |

## 10. Operating gateways and meshes

| Area | Practice |
|---|---|
| High availability | Several gateway replicas across zones; PodDisruptionBudgets; enough capacity for a zone loss |
| Control plane failures | Data planes keep their last configuration if the control plane is down, but new pods and certificate renewals may fail: monitor the control plane like production |
| Upgrades | Canary upgrades of the control plane (for example Istio revisions), then move namespaces gradually; read release notes for behavior changes |
| Configuration validation | Validate in CI (schema checks, `istioctl analyze`, policy as code, chapter 24) |
| Certificates | Gateway certificates from cert-manager with expiry alerts; mesh root and intermediate CA rotation planned in advance (chapter 60) |
| Resource use | Sidecars add CPU and memory to every pod; size them and include them in cost reports |
| Startup and shutdown | Make sure the application starts after its sidecar is ready and the sidecar drains after the application (native sidecar containers in Kubernetes help) |
| Applications binding to localhost | Some meshes forward traffic to the pod IP, so apps must listen on all interfaces |
| Multi-cluster | Shared trust roots and service discovery across clusters add complexity; adopt only with a clear need (chapter 46) |

## 11. Traffic platform design (for senior engineers)

| Decision | Guidance |
|---|---|
| Standard API | Gateway API for new routing; plan migration off Ingress NGINX and annotation-heavy Ingress |
| Ownership | Platform team owns GatewayClasses, Gateways, certificates, and mesh control planes; application teams own routes and service-level policy, within guardrails |
| Shared or dedicated gateways | Shared gateways are cheaper; dedicated gateways isolate noisy or critical tenants and blast radius |
| Default policies | Platform-wide defaults for timeouts, mTLS mode, and allowed route attachment; teams override within limits |
| Mesh adoption | Start with the requirement (mTLS, authorization, telemetry); consider sidecarless modes to reduce overhead; adopt namespace by namespace |
| Retry ownership | Decide which layer retries for each path; disable default retries elsewhere |
| Failure domains | Gateways per zone or per cell; avoid one global configuration push that can break every route at once |
| Change safety | Configuration changes to gateways and meshes are production deploys: review, validate, canary, and roll back like code |

## 12. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| HTTPRoute exists but traffic returns 404 | Route not attached (wrong `sectionName`, hostname mismatch, namespace not allowed) | Check route `status.parents` conditions; fix the listener or labels |
| `ResolvedRefs` is False | Backend Service or port missing; cross-namespace reference without a ReferenceGrant | Fix the reference or add a ReferenceGrant |
| 503 with `UH` | No ready endpoints, or all ejected | Check endpoints, readiness probes, outlier detection |
| 503 with `UF` after enabling strict mTLS | A caller is outside the mesh or not using mTLS | Add the caller to the mesh, or use permissive mode while migrating |
| 503 with `UO` | Circuit breaker limits too low for normal load | Raise limits based on capacity; scale the backend |
| Requests time out at exactly the same duration | A default timeout at some layer (load balancer, gateway, proxy) | Find each layer's timeout; align them (caller longer than callee) |
| One pod gets most gRPC traffic | L4 load balancing of long-lived HTTP/2 connections | L7 load balancing, client-side balancing, connection lifetime limits |
| Traces break at every hop | Application does not forward trace headers | Propagate `traceparent` in code or with instrumentation libraries |
| Pod not reachable after joining the mesh | Application listens only on localhost; sidecar not ready at start | Listen on all interfaces; native sidecars or hold application start until the proxy is ready |
| Load spike after a backend hiccup | Retries at several layers | One retry layer, budgets, backoff with jitter |
| TLS errors at the gateway | Wrong certificate Secret, missing SAN for the hostname, expired certificate | Check the listener status and certificate; automate renewal |

## 13. Practice labs

### Lab 1: Gateway API with a local cluster (basic)

Create a kind cluster, install the Gateway API standard CRDs and an implementation (for example Envoy Gateway), and apply the Gateway and HTTPRoute from section 3 with two small echo deployments as v1 and v2. Send 100 requests and count the split; send requests with `x-canary: true`.

### Lab 2: read status conditions (basic)

Break the route on purpose three ways: wrong `sectionName`, a backend Service that does not exist, and a namespace without the `gateway-access` label. For each, find the condition that explains the problem before fixing it.

### Lab 3: migrate an Ingress (intermediate)

Take an Ingress with TLS and two paths (and an annotation such as a rewrite). Convert it with `ingress2gateway`, review the output, translate the annotation by hand, and run both side by side. Verify identical responses for each path.

### Lab 4: timeouts and retries (intermediate)

Deploy a backend that sleeps for a configurable time and fails a configurable percentage of requests. Configure route timeouts and (where your implementation supports it) retries. Measure the backend request rate with and without retries during a 50% failure period, and explain the amplification.

### Lab 5: mTLS rollout (advanced)

Install Istio (sidecar or ambient mode) in a test cluster. Enable permissive mode, confirm with telemetry that traffic uses mTLS, then switch to strict mode. Deploy a pod outside the mesh, observe its calls fail, and fix it. Add the AuthorizationPolicy from section 6 and test allowed and denied calls.

### Lab 6: gRPC load balancing (advanced)

Deploy a gRPC server with three replicas and a client that opens one connection. Observe the uneven load per pod, then fix it with a mesh or client-side load balancing over a headless Service, and compare.

### Lab 7: safe mesh upgrade (advanced)

Install a second control plane revision of your mesh, move one namespace to it, run traffic and checks, then move the rest and remove the old revision. Write the runbook, including rollback.

### Lab 8: traffic platform design (senior)

Design the traffic platform for 40 teams: gateway topology (shared and dedicated), who owns which resources, default timeouts and mTLS, route attachment rules, certificate management, observability, upgrade process, and the migration plan from Ingress NGINX with milestones and risks.

## 14. Interview questions

<details><summary><b>1. (Basic) What is the difference between north-south and east-west traffic?</b></summary>

North-south traffic enters or leaves the platform (users to services); east-west traffic flows between services inside it. Gateways and load balancers handle the first; Services, meshes, and client libraries handle the second.

</details>

<details><summary><b>2. (Basic) Why is the Gateway API replacing Ingress?</b></summary>

Ingress only standardizes host and path routing, so everything else lives in untyped, controller-specific annotations. The Gateway API is typed and validated, supports richer routing (headers, weights, timeouts, redirects, mirroring), more protocols, cross-namespace safety with ReferenceGrant, and separates platform and application roles.

</details>

<details><summary><b>3. (Basic) What happened to Ingress NGINX?</b></summary>

The community controller was retired in March 2026: no more releases or security patches. Existing installs still run, but new vulnerabilities stay unfixed, so clusters should migrate to a Gateway API implementation or another maintained controller.

</details>

<details><summary><b>4. (Intermediate) How do you debug an HTTPRoute that does not work?</b></summary>

Read status: the Gateway's `Accepted` and `Programmed` conditions and the route's `status.parents` conditions (`Accepted`, `ResolvedRefs`). Common causes are a wrong `sectionName` or hostname, a namespace not allowed by the listener, a missing backend, or a missing ReferenceGrant. Then check the proxy's access logs.

</details>

<details><summary><b>5. (Intermediate) What does a service mesh give you, and what does it cost?</b></summary>

mTLS and workload identity, authorization policies, consistent traffic policy, and telemetry without code changes. It costs CPU, memory, and latency per request, operational complexity (upgrades, certificates, debugging), and adds a critical dependency.

</details>

<details><summary><b>6. (Intermediate) Sidecar versus sidecarless mesh?</b></summary>

Sidecars put a full L7 proxy in every pod: rich features but more overhead and pod lifecycle issues. Sidecarless modes provide mTLS and L4 policy per node (for example Istio ambient's ztunnel) and add L7 proxies only where needed (waypoints), lowering cost and avoiding pod changes.

</details>

<details><summary><b>7. (Advanced) How do you roll out strict mTLS without an outage?</b></summary>

Start in permissive mode, use telemetry to confirm every caller uses mTLS, handle workloads outside the mesh (jobs, VMs, probes), then enable strict mode namespace by namespace with a quick rollback path.

</details>

<details><summary><b>8. (Advanced) Why is one pod overloaded behind a Kubernetes Service with gRPC?</b></summary>

gRPC uses long-lived HTTP/2 connections, and Services balance connections, not requests. A client with one connection sends everything to one pod. Use L7 load balancing (mesh or proxy), client-side load balancing over a headless Service, or connection age limits.

</details>

<details><summary><b>9. (Advanced) What do Envoy response flags UH, UF, and UO mean?</b></summary>

`UH`: no healthy upstream endpoints. `UF`: failed to connect to the upstream (wrong port, policy, mTLS mismatch). `UO`: upstream overflow, the circuit breaker limits rejected the request. They point directly to where to look.

</details>

<details><summary><b>10. (Senior) Where should retries live in a system with a gateway, a mesh, and client libraries?</b></summary>

In one deliberate layer per path, usually the one that knows whether the operation is idempotent, with small attempt counts, backoff with jitter, and budgets. Disable or align default retries at other layers, because retries multiply across layers and can turn a small failure into an overload.

</details>

<details><summary><b>11. (Senior) Shared or dedicated gateways for tenants?</b></summary>

Shared gateways are cheaper and simpler; dedicated gateways isolate blast radius, noisy neighbors, and configuration risk for critical or high-volume tenants. Many platforms use shared gateways by default with dedicated ones for specific tiers, all managed through the same templates.

</details>

## 15. Cheat sheet

| Resource | Purpose |
|---|---|
| GatewayClass | Which controller implements gateways |
| Gateway | Listeners: ports, protocols, hostnames, TLS, which namespaces may attach |
| HTTPRoute / GRPCRoute | Matches, filters, weighted backends, timeouts |
| ReferenceGrant | Allow cross-namespace references |
| BackendTLSPolicy | TLS from gateway to backend |

| Command | Purpose |
|---|---|
| `kubectl get gateway,httproute -A` | List gateways and routes |
| `kubectl get httproute NAME -o yaml` | Read `status.parents` conditions |
| `istioctl analyze -n NAMESPACE` | Find mesh configuration problems |
| `istioctl proxy-status` | Is every proxy in sync with the control plane? |
| `istioctl proxy-config routes POD -n NAMESPACE` | Routes a proxy actually has |

| Policy | Rule of thumb |
|---|---|
| Timeouts | Every hop; caller longer than callee |
| Retries | One layer, idempotent only, budgeted |
| Circuit breaking | Limits from measured capacity |
| mTLS | Permissive → verify → strict, per namespace |

## References

- [Gateway API documentation](https://gateway-api.sigs.k8s.io/)
- [Gateway API: BackendTLSPolicy](https://gateway-api.sigs.k8s.io/api-types/backendtlspolicy/)
- [Kubernetes blog: Ingress NGINX retirement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/)
- [Kubernetes blog: Gateway API 1.4](https://kubernetes.io/blog/2025/11/06/gateway-api-v1-4/)
- [ingress2gateway](https://github.com/kubernetes-sigs/ingress2gateway)
- [Envoy Gateway documentation](https://gateway.envoyproxy.io/docs/)
- [Istio documentation](https://istio.io/latest/docs/)
- [Istio ambient mode overview](https://istio.io/latest/docs/ambient/overview/)
- [Linkerd documentation](https://linkerd.io/docs/)
- [Envoy access log response flags](https://www.envoyproxy.io/docs/envoy/latest/configuration/observability/access_log/usage)
- [SPIFFE concepts](https://spiffe.io/docs/latest/spiffe-about/spiffe-concepts/)

---

[Index](../../README.md) · [← 37 Serverless](../37-serverless-event-driven/README.md) · [39 Testing →](../39-testing-quality/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

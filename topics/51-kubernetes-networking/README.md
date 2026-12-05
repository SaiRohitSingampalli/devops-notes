# 51 · Kubernetes networking, CNI, Services, DNS, and NetworkPolicy

[Index](../../README.md) · [← 50 On-prem, virtualization, Windows](../50-onprem-virtualization-windows/README.md) · [52 Kubernetes security →](../52-kubernetes-security-multitenancy/README.md)

> **In short:** Kubernetes networking connects pods to each other, to Services, to DNS names, and to the outside world, and NetworkPolicy decides who may talk to whom. This chapter covers the Kubernetes network model, CNI plugins and IP address planning, Services and EndpointSlices in depth, kube-proxy and eBPF data planes, traffic policies and topology-aware routing, cluster DNS and its pitfalls, NetworkPolicy (including the most common mistakes), egress control, multi-cluster networking, scale limits, and a step-by-step method for debugging cluster networking.

**Before you start:** Kubernetes fundamentals (chapter 08, especially sections 9 and 10) and networking basics (chapter 03).  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [09 Kubernetes production](../09-kubernetes-production/README.md) · [38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [53 Autoscaling](../53-autoscaling/README.md) · [55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [56 Network security](../56-network-security-zero-trust/README.md) · [59 Linux performance](../59-linux-performance-tuning/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Services, Ingress, and DNS inside clusters |
| SRE | Core | Debugging cluster networking |
| Platform engineer | Core | CNI choices, network policy, and cluster network design |

## Contents

- [1. The Kubernetes network model](#1-the-kubernetes-network-model)
- [2. CNI plugins and IP address planning](#2-cni-plugins-and-ip-address-planning)
- [3. Services and EndpointSlices](#3-services-and-endpointslices)
- [4. kube-proxy and eBPF data planes](#4-kube-proxy-and-ebpf-data-planes)
- [5. Traffic policies and topology-aware routing](#5-traffic-policies-and-topology-aware-routing)
- [6. Cluster DNS](#6-cluster-dns)
- [7. NetworkPolicy](#7-networkpolicy)
- [8. Egress from the cluster](#8-egress-from-the-cluster)
- [9. Multi-cluster networking](#9-multi-cluster-networking)
- [10. Scale and performance limits](#10-scale-and-performance-limits)
- [11. Debugging cluster networking, step by step](#11-debugging-cluster-networking-step-by-step)
- [12. Designing cluster networking (for senior engineers)](#12-designing-cluster-networking-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain the network model and CNI. Sections 3–5 cover Services, kube-proxy, and traffic policies. Section 6 covers DNS. Sections 7–8 cover NetworkPolicy and egress. Sections 9–10 cover multi-cluster networking and scale. Section 11 is a debugging method. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. The Kubernetes network model

Kubernetes sets a few simple rules and leaves the implementation to plugins:

1. **Every pod gets its own IP address.** Containers in a pod share it (and talk over `localhost`).
2. **Pods can reach all other pods directly**, across nodes, without NAT.
3. **Agents on a node** (kubelet, system daemons) can reach all pods on that node.

On top of that, Kubernetes adds **Services** (stable virtual addresses for groups of pods), **DNS** (names for Services), **ingress and gateways** (traffic from outside, chapter 38), and **NetworkPolicy** (restrictions).

```mermaid
flowchart LR
  subgraph Node1[Node 1]
    P1[Pod A 10.244.1.5] --- V1[veth] --- B1[Bridge or eBPF datapath]
  end
  subgraph Node2[Node 2]
    P2[Pod B 10.244.2.7] --- V2[veth] --- B2[Bridge or eBPF datapath]
  end
  B1 <-->|overlay tunnel or native routing| B2
  DNS[CoreDNS] -.name to Service IP.-> P1
  SVC[Service 10.96.0.20] -.kube-proxy or eBPF rewrites to a pod IP.-> P2
```

| Component | Responsibility |
|---|---|
| CNI plugin | Gives pods network interfaces and IP addresses; connects pods across nodes; often enforces NetworkPolicy |
| kube-proxy (or an eBPF replacement) | Implements Services: rewrites Service IPs to pod IPs |
| CoreDNS | Resolves Service and pod names |
| Ingress controllers, Gateway API implementations, load balancer controllers | Bring traffic from outside (chapter 38) |

## 2. CNI plugins and IP address planning

**What CNI does.** When a pod starts, the container runtime calls the CNI plugin, which creates a network interface in the pod (usually one end of a **veth pair**), assigns an IP address from its address management (IPAM), and sets up routes so other nodes can reach it.

### Overlay versus native routing

| Approach | How it works | Trade-offs |
|---|---|---|
| Overlay (VXLAN, Geneve) | Pod traffic is wrapped in packets between node IPs | Works on any network; extra header lowers the usable MTU; small CPU cost |
| Native routing (BGP or cloud routes) | Pod IP ranges are routed by the network | No encapsulation; requires network integration |
| VPC-native (cloud) | Pods get IP addresses directly from the cloud network (AWS VPC CNI, Azure CNI, GKE VPC-native) | Pods are first-class network citizens; consumes subnet addresses quickly |

### Common CNI plugins

| Plugin | Notes |
|---|---|
| Cilium | eBPF data plane; can replace kube-proxy; L3–L7 policies; Hubble flow observability; also used by some managed offerings |
| Calico | Mature; BGP or overlay; rich policy; eBPF or iptables data planes |
| Flannel | Simple overlay; no NetworkPolicy by itself |
| AWS VPC CNI | Pod IPs from VPC subnets; prefix delegation increases pod density |
| Azure CNI (including the Cilium-powered option) | VPC-native or overlay modes on AKS |
| Antrea | Open vSwitch based |
| kindnet | Default in kind clusters for local testing |

**Choose a plugin that enforces NetworkPolicy.** Applying a NetworkPolicy on a cluster whose CNI ignores it is accepted by the API server and silently does nothing.

### IP address planning

| Range | Purpose | Plan for |
|---|---|---|
| Node network | Node IP addresses | Node count growth |
| Pod CIDR (cluster or per node) | Pod IP addresses | Pods per node × nodes, plus headroom; VPC-native modes use real subnet space |
| Service CIDR | Virtual Service IPs | Number of Services |
| Must not overlap | With each other, with peered VPCs, on-premises networks, and VPN clients | Address plans across the whole organization (chapters 18 and 50) |

Running out of pod IP addresses blocks scheduling with errors about IP allocation, often long after the cluster was created. Plan large ranges early; changing them later is hard.

**MTU:** overlays and tunnels add headers. If the pod interface MTU is larger than what the path carries, small requests work and large responses hang. CNI plugins usually configure this; check it when crossing VPNs or custom networks.

## 3. Services and EndpointSlices

A **Service** gives a stable name and virtual IP to a changing set of pods selected by labels. Kubernetes tracks the matching, **ready** pods in **EndpointSlices**.

| Type | What it provides | Typical use |
|---|---|---|
| `ClusterIP` (default) | A virtual IP reachable inside the cluster | Service-to-service traffic |
| Headless (`clusterIP: None`) | No virtual IP; DNS returns the pod IPs directly | StatefulSets, client-side load balancing, gRPC |
| `NodePort` | A port on every node forwarding to the Service | Building block for external load balancers |
| `LoadBalancer` | A cloud (or MetalLB) load balancer in front of the Service | Exposing a Service outside the cluster |
| `ExternalName` | A DNS alias (CNAME) to an external name | Pointing at external dependencies by a cluster name |

```yaml
apiVersion: v1
kind: Service
metadata:
  name: api
  namespace: shop
spec:
  selector:
    app: api
  ports:
    - name: http
      port: 80            # the Service port clients use
      targetPort: http    # the container port, by name
      protocol: TCP
  trafficDistribution: PreferClose   # prefer endpoints in the client's zone (section 5)
---
apiVersion: v1
kind: Service
metadata:
  name: db
  namespace: shop
spec:
  clusterIP: None         # headless: DNS returns individual pod addresses
  selector:
    app: db
  ports:
    - name: postgres
      port: 5432
```

**The three ports:** `port` is what clients connect to on the Service, `targetPort` is the container port (use the container port's **name** so it can change without editing the Service), and `nodePort` is the port opened on every node for `NodePort` and `LoadBalancer` Services.

**Only ready pods receive traffic.** A pod failing its readiness probe is removed from EndpointSlices (it stays listed with `ready: false`), so a Service "with no endpoints" usually means a selector mismatch or no ready pods.

```bash
kubectl get endpointslices -n shop -l kubernetes.io/service-name=api -o wide
kubectl get pods -n shop -l app=api -o wide        # do labels match the selector? are they Ready?
```

## 4. kube-proxy and eBPF data planes

kube-proxy watches Services and EndpointSlices and programs each node so that traffic to a Service IP goes to one of its pods.

| Mode | How | Notes |
|---|---|---|
| iptables | One chain of rules per Service, random selection of endpoints | Still the default in most clusters; rule updates and first-packet latency degrade with thousands of Services |
| nftables | Uses nftables maps for near-constant-time lookups | Generally available since Kubernetes 1.33; must be selected explicitly; check CNI compatibility |
| IPVS | Kernel load balancer with several algorithms | An older alternative for large clusters |
| eBPF replacement (for example Cilium) | Service translation in eBPF programs | No kube-proxy; efficient; requires a compatible CNI |

**Important consequence:** Service load balancing happens per **connection**, not per request. Long-lived connections (HTTP/2, gRPC, database pools) stick to one pod; new pods get no traffic from existing connections (chapter 38).

**Connection tracking:** Service translation uses the kernel's connection tracking table. High connection churn can fill it (`nf_conntrack: table full, dropping packet` in `dmesg`), causing random drops (chapter 59).

## 5. Traffic policies and topology-aware routing

| Setting | Values | Effect |
|---|---|---|
| `externalTrafficPolicy` (NodePort and LoadBalancer) | `Cluster` (default) | Any node forwards to any pod: even spread, but client source IP is replaced (SNAT) and traffic may take an extra hop |
| | `Local` | Only nodes with a local pod receive traffic: keeps the client source IP and avoids the extra hop, but load can be uneven and the load balancer must health-check nodes |
| `internalTrafficPolicy` | `Cluster` or `Local` | `Local` keeps traffic on the same node (for node-local agents) and fails if no local pod exists |
| `trafficDistribution` | `PreferClose`, and in recent versions `PreferSameZone` and `PreferSameNode` | Prefer nearby endpoints to reduce latency and cross-zone data transfer costs, falling back when none are available |
| `sessionAffinity: ClientIP` | Sticky by client IP | Rarely what you want; uneven load |

**Watch out:** zone preference can overload a zone that has fewer pods than its share of clients. Spread pods evenly across zones (topology spread constraints, chapter 08) before enabling it.

## 6. Cluster DNS

CoreDNS answers names like these:

| Name | Resolves to |
|---|---|
| `api` (from the same namespace) | The `api` Service in the caller's namespace |
| `api.shop` | Service `api` in namespace `shop` |
| `api.shop.svc.cluster.local` | The fully qualified Service name |
| `db-0.db.shop.svc.cluster.local` | Pod `db-0` behind the headless Service `db` (StatefulSets) |

### Search domains and `ndots`

A pod's `/etc/resolv.conf` usually looks like this:

```text
search shop.svc.cluster.local svc.cluster.local cluster.local
nameserver 10.96.0.10
options ndots:5
```

With `ndots:5`, any name with fewer than five dots is tried with each search domain **first**. That makes short in-cluster names work, but external names cost extra lookups:

```python
"""How ndots and search domains multiply DNS queries inside a Kubernetes pod.

A pod's /etc/resolv.conf typically has `options ndots:5` and search domains for its
namespace. A name with fewer than 5 dots is tried with each search domain first.
Each attempt is usually sent twice (A and AAAA records).
"""
SEARCH = ["shop.svc.cluster.local", "svc.cluster.local", "cluster.local", "eu-west-1.compute.internal"]
NDOTS = 5
EXISTING = {"payments.shop.svc.cluster.local.", "ledger.billing.svc.cluster.local.",
            "api.partner.example.com."}                 # names that actually resolve


def candidates(name):
    if name.endswith("."):                              # fully qualified: no search list
        return [name]
    expanded = [f"{name}.{domain}." for domain in SEARCH]
    return [name + "."] + expanded if name.count(".") >= NDOTS else expanded + [name + "."]


for name in ("payments", "ledger.billing", "api.partner.example.com", "api.partner.example.com."):
    tries = candidates(name)
    attempts = next(i for i, candidate in enumerate(tries, 1) if candidate in EXISTING)
    print(f"{name:<26} resolved on attempt {attempts} -> {attempts * 2:>2} queries (A + AAAA): {tries[attempts - 1]}")
print("\nExternal names without a trailing dot cost several failed lookups before the real one.")
```

`api.partner.example.com` needs 10 queries before it resolves, while the same name with a trailing dot needs 2. Busy services calling external APIs can multiply DNS load several times over.

| Fix | How |
|---|---|
| Fully qualified external names | Add a trailing dot (`api.partner.example.com.`) where the client library allows it |
| Lower `ndots` for specific workloads | `dnsConfig.options: [{name: ndots, value: "2"}]` in the pod spec, after checking which short names the app uses |
| NodeLocal DNSCache | A caching DNS agent on every node: fewer queries to CoreDNS and fewer connection-tracking problems with UDP |
| Scale CoreDNS | Enough replicas (autoscaled with the cluster) spread across nodes and zones |
| Cache in the application | Respect TTLs; avoid resolving on every request |

**DNS policies** (`dnsPolicy`): `ClusterFirst` (default: cluster DNS, then upstream), `Default` (the node's resolver), `None` with a custom `dnsConfig`, and `ClusterFirstWithHostNet` for host-network pods.

```bash
# A throwaway debugging pod with DNS and network tools
kubectl run -it --rm netdebug --image=nicolaka/netshoot --restart=Never -- bash
# inside: dig api.shop.svc.cluster.local ; cat /etc/resolv.conf ; curl -sv http://api.shop/healthz
```

## 7. NetworkPolicy

**What it is.** NetworkPolicy restricts pod traffic at L3/L4 (IP addresses and ports). By default **all traffic is allowed**. Once any policy **selects** a pod for a direction (ingress or egress), that pod only accepts traffic that some policy explicitly allows for that direction. Policies are **additive allow-lists**: there is no "deny" rule in the standard API.

### A baseline: default deny plus explicit allows

```yaml
# 1. Deny all ingress and egress for every pod in the namespace
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: shop
spec:
  podSelector: {}
  policyTypes: ["Ingress", "Egress"]
---
# 2. Allow DNS lookups to the cluster DNS (otherwise everything breaks in confusing ways)
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns-egress
  namespace: shop
spec:
  podSelector: {}
  policyTypes: ["Egress"]
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
          podSelector:
            matchLabels:
              k8s-app: kube-dns
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
---
# 3. Frontend may call the API on its HTTP port; Prometheus may scrape metrics
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: api-ingress
  namespace: shop
spec:
  podSelector:
    matchLabels:
      app: api
  policyTypes: ["Ingress"]
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app: frontend
      ports:
        - port: 8080
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: monitoring
          podSelector:
            matchLabels:
              app: prometheus
      ports:
        - port: 9090
---
# 4. Frontend may call the API (egress side of the same connection)
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: frontend-egress-to-api
  namespace: shop
spec:
  podSelector:
    matchLabels:
      app: frontend
  policyTypes: ["Egress"]
  egress:
    - to:
        - podSelector:
            matchLabels:
              app: api
      ports:
        - port: 8080
```

With default deny in both directions, **a connection needs an egress allow on the client side and an ingress allow on the server side**. Replies to allowed connections are permitted automatically.

### The AND versus OR trap

In a `from` (or `to`) list, **one element** containing both `namespaceSelector` and `podSelector` means "pods matching both" (AND). **Two separate elements** (two dashes) mean "either" (OR). One misplaced dash opens access widely.

```python
"""A tiny NetworkPolicy evaluator for ingress rules (a teaching subset of the real rules).

Shows the most common NetworkPolicy mistake: in a `from` list, one element with both
namespaceSelector and podSelector means AND; two separate elements mean OR.
"""
PODS = {
    "shop/frontend":   {"ns": "shop", "labels": {"app": "frontend"}},
    "shop/api":        {"ns": "shop", "labels": {"app": "api"}},
    "monitoring/prom": {"ns": "monitoring", "labels": {"app": "prometheus"}},
    "monitoring/debug": {"ns": "monitoring", "labels": {"app": "debug-shell"}},
    "shop/debug":      {"ns": "shop", "labels": {"app": "debug-shell"}},
}
NAMESPACE_LABELS = {"shop": {"team": "shop"}, "monitoring": {"team": "observability"}}


def matches(selector, labels):
    return all(labels.get(k) == v for k, v in selector.items())


def peer_allows(peer, source, policy_ns):
    pod = PODS[source]
    ns_ok = matches(peer["namespaceSelector"], NAMESPACE_LABELS[pod["ns"]]) \
        if "namespaceSelector" in peer else pod["ns"] == policy_ns
    pod_ok = matches(peer.get("podSelector", {}), pod["labels"])
    return ns_ok and pod_ok


def allowed(policy, source, target, port):
    if PODS[target]["ns"] != policy["ns"] or not matches(policy["podSelector"], PODS[target]["labels"]):
        return True                                   # pod not selected: not isolated by this policy
    return any(port in rule["ports"] and any(peer_allows(p, source, policy["ns"]) for p in rule["from"])
               for rule in policy["ingress"])


AND_POLICY = {"ns": "shop", "podSelector": {"app": "api"}, "ingress": [
    {"ports": [8080], "from": [{"podSelector": {"app": "frontend"}}]},
    {"ports": [9090], "from": [{"namespaceSelector": {"team": "observability"},
                                "podSelector": {"app": "prometheus"}}]},        # one element: AND
]}
OR_POLICY = {"ns": "shop", "podSelector": {"app": "api"}, "ingress": [
    {"ports": [8080], "from": [{"podSelector": {"app": "frontend"}}]},
    {"ports": [9090], "from": [{"namespaceSelector": {"team": "observability"}},
                               {"podSelector": {"app": "prometheus"}}]},         # two elements: OR
]}

for name, policy in (("AND (one element)", AND_POLICY), ("OR (two elements)", OR_POLICY)):
    print(name)
    for source, port in (("shop/frontend", 8080), ("shop/debug", 8080),
                         ("monitoring/prom", 9090), ("monitoring/debug", 9090)):
        verdict = "allowed" if allowed(policy, source, "shop/api", port) else "denied"
        print(f"  {source:<17} -> shop/api:{port}  {verdict}")
```

With the AND form only Prometheus can scrape; with the OR form **any pod** in the monitoring namespace (here a debug shell) can reach the metrics port.

### Other NetworkPolicy facts

| Fact | Consequence |
|---|---|
| Namespaces are selected by labels | Use the automatic `kubernetes.io/metadata.name` label to select a namespace by name |
| `ipBlock` selects IP ranges | For traffic outside the cluster; pod IPs are not stable, so do not use `ipBlock` for pods |
| Ports can be numbers or names | Named ports must match container port names |
| No L7 rules in the standard API | Paths and methods need CNI extensions (Cilium, Calico) or a service mesh (chapter 38) |
| No FQDN rules in the standard API | "Allow egress to api.partner.com" needs CNI extensions |
| No cluster-wide or priority rules in the standard API | Cluster-scoped admin policies (the SIG Network policy API, or CNI-specific global policies) let platform teams set rules namespaces cannot override |

### Rolling out default deny safely

1. Turn on **flow visibility** (for example Cilium Hubble or Calico flow logs) to see real traffic.
2. Write allow policies from observed flows, namespace by namespace.
3. Use **audit or log-only modes** where the CNI supports them.
4. Apply default deny to one namespace, watch for drops, fix, continue.
5. Add policy tests to CI (chapter 39) and require new services to ship their policies (chapter 52).

## 8. Egress from the cluster

| Topic | Notes |
|---|---|
| Source NAT | Pod traffic to the internet usually leaves with the node's address or through a NAT gateway; external parties see that address, not the pod's |
| Fixed egress IPs | Partners often allow-list IP addresses: use NAT gateways or CNI egress gateways so specific workloads leave from known addresses |
| Egress control | Default-deny egress plus allows to specific namespaces, CIDRs, or (with CNI extensions) FQDNs; or route through an egress proxy |
| Cloud metadata endpoint | Block pod access to the instance metadata service (for example `169.254.169.254`) unless needed, to protect node credentials (chapter 52) |
| Costs | NAT gateway processing and cross-zone traffic add up (chapter 36) |

## 9. Multi-cluster networking

| Approach | Examples | Notes |
|---|---|---|
| Separate clusters behind gateways | Each cluster exposes services through load balancers | Simple; traffic leaves and re-enters |
| Flat networking between clusters | Cilium ClusterMesh, Submariner | Pods reach pods across clusters; requires non-overlapping pod ranges |
| Multi-cluster Services API | `ServiceExport` and `ServiceImport` resources (implemented by several vendors) | Standard way to share Services across a cluster set |
| Service mesh across clusters | Istio multi-cluster, Linkerd multi-cluster | mTLS and traffic policy across clusters (chapter 38) |

Adopt multi-cluster networking for a clear reason (isolation with shared services, multi-region, migrations); it adds failure modes and operational work (chapter 46).

## 10. Scale and performance limits

| Limit | Symptom | Mitigation |
|---|---|---|
| Pod IP addresses | Pods stuck with IP allocation errors | Larger ranges, prefix delegation, overlay modes |
| Conntrack table | Random packet drops; `table full` in kernel logs | Raise limits, reduce connection churn, NodeLocal DNSCache, eBPF data planes |
| iptables rule count | Slow rule updates; first-packet latency with thousands of Services | nftables mode or eBPF |
| DNS query volume | CoreDNS CPU, timeouts, 5-second delays | NodeLocal DNSCache, `ndots` tuning, more replicas |
| EndpointSlice churn | API server and kube-proxy load during big rollouts | Fewer, larger Services; rollout pacing |
| Cross-zone traffic | Latency and data transfer cost | Topology-aware routing, zone-balanced replicas |
| MTU mismatches | Large transfers hang | Consistent MTU along the path |

## 11. Debugging cluster networking, step by step

Work along the path, verifying each step before moving on:

| Step | Question | Commands |
|---|---|---|
| 1. Name | Does the name resolve, to the right IP? | `dig api.shop.svc.cluster.local` from a debug pod; check `/etc/resolv.conf` |
| 2. Service | Does the Service exist with the right ports? | `kubectl get svc api -n shop -o yaml` |
| 3. Endpoints | Does it have ready endpoints? | `kubectl get endpointslices -n shop -l kubernetes.io/service-name=api` |
| 4. Pod | Is the app listening on the target port, on all interfaces? | `kubectl exec POD -- ss -tlnp` (or a debug container), `curl` the pod IP directly |
| 5. Policy | Do NetworkPolicies allow this source, destination, and port in both directions? | `kubectl get networkpolicy -A`; CNI flow logs (`hubble observe`) |
| 6. Node and CNI | Are the CNI pods healthy? Is cross-node traffic working? | `kubectl get pods -n kube-system`; test pod-to-pod on different nodes |
| 7. Data plane | Are Service rules programmed? Conntrack full? MTU? | kube-proxy logs, `dmesg -T`, packet captures in the pod's network namespace |

```bash
# An ephemeral debug container that shares the target pod's network namespace
kubectl debug -it -n shop pod/api-7d9f8 --image=nicolaka/netshoot --target=api -- bash
# inside: ss -tlnp ; curl -sv localhost:8080/healthz ; tcpdump -ni eth0 port 8080 -c 20

# CNI-specific tools (if installed)
cilium status
hubble observe --namespace shop --verdict DROPPED
```

**Test the real path.** A successful `curl` inside the pod proves the app listens; it does not prove the Service, policy, or ingress path works. Test from a pod in the caller's namespace, through the Service name.

## 12. Designing cluster networking (for senior engineers)

| Decision | Guidance |
|---|---|
| CNI choice | NetworkPolicy enforcement, performance (eBPF), observability (flow logs), cloud integration, team skills, and support |
| IP planning | Generous non-overlapping ranges for pods, Services, and nodes across all clusters and sites; documented allocation |
| Service data plane | nftables or eBPF for large clusters; verify compatibility of CNI and tooling |
| Policy model | Default deny per namespace with paved-road policies in templates; platform-level policies for cluster-wide rules (block metadata endpoints, allow DNS) |
| Egress | Known egress IPs for partners; egress control for sensitive namespaces |
| DNS | NodeLocal DNSCache, CoreDNS autoscaling, guidance on `ndots` and trailing dots |
| Observability | Flow logs, DNS metrics, conntrack usage, and drop counters on dashboards (chapter 26) |
| Zones and cost | Topology-aware routing with zone-balanced workloads; measure cross-zone traffic |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Service has no endpoints | Selector does not match pod labels; pods not ready | Fix labels or selector; fix readiness |
| Works by pod IP, not by Service name | DNS problem, wrong Service port or targetPort | `dig` from a debug pod; check port mapping |
| Connection refused to a pod | App listening on another port or only on `127.0.0.1` | Listen on `0.0.0.0` (or the pod IP) and the declared port |
| Everything broke after default deny | DNS egress not allowed; missing egress or ingress side | Allow DNS; allow both directions |
| Access wider than intended | `namespaceSelector` and `podSelector` in separate list elements (OR) | Put both in one element (AND); test with real pods |
| NetworkPolicy has no effect | CNI does not enforce policies | Use an enforcing CNI; verify with a deny test |
| Occasional 5-second delays | DNS timeouts and retries (UDP conntrack races, overloaded CoreDNS) | NodeLocal DNSCache; scale CoreDNS; reduce queries |
| Random drops under load | Conntrack table full | Raise limits; reduce churn; eBPF data plane |
| Large responses hang, small ones work | MTU mismatch on overlay or VPN | Fix MTU along the path |
| One pod gets most traffic | Long-lived connections balanced per connection | L7 balancing, client-side balancing, connection lifetimes |
| Client IP missing in logs | `externalTrafficPolicy: Cluster` SNAT | `Local` policy, proxy protocol, or forwarded headers |
| New pods cannot start: IP allocation errors | Pod CIDR or subnet exhausted | Larger ranges, prefix delegation, more subnets |

## 14. Practice labs

### Lab 1: DNS query costs (basic)

Run the DNS script in section 6. In a kind cluster, start a debug pod, look at `/etc/resolv.conf`, and use `dig` with and without a trailing dot to an external name while watching CoreDNS logs (enable the `log` plugin in a test cluster) to see the extra queries.

### Lab 2: the AND/OR trap (basic)

Run the NetworkPolicy evaluator in section 7. Then reproduce it for real in a kind cluster with a CNI that enforces policies (for example Calico or Cilium): deploy the pods, apply each policy version, and test with `curl` from each pod.

### Lab 3: Service internals (intermediate)

Create a Deployment with three replicas and a ClusterIP Service. Inspect EndpointSlices, make one pod fail readiness, and watch it leave the ready endpoints. On a node, find the kube-proxy rules for the Service (`iptables-save` or `nft list ruleset`).

### Lab 4: default deny rollout (intermediate)

Deploy the sample service, a frontend, and Prometheus in separate namespaces. Apply the default-deny baseline from section 7 to the service's namespace and add allows until everything works again. Record each failure and the policy that fixed it.

### Lab 5: externalTrafficPolicy (intermediate)

Expose a service with `type: LoadBalancer` (MetalLB in kind, or a cloud test cluster) and compare `externalTrafficPolicy: Cluster` and `Local`: client IP seen by the app, distribution of requests across pods, and health checks on nodes without pods.

### Lab 6: packet capture in a pod (advanced)

Use `kubectl debug` with a netshoot image to capture traffic in a pod's network namespace while making requests through the Service. Identify the DNS queries, the TCP handshake to the Service IP (translated to a pod IP), and the HTTP exchange.

### Lab 7: flow observability (advanced)

Install Cilium with Hubble in a kind cluster, generate traffic between namespaces, apply a deny policy, and use `hubble observe` to find dropped flows and their policy verdicts. Write the runbook step for "a service suddenly cannot reach another service".

### Lab 8: networking design (senior)

Design the networking for a platform with 10 clusters in two regions and an on-premises data center: CNI choice, IP plan for nodes, pods, and Services with growth, DNS architecture, policy model, egress with fixed IPs for partners, multi-cluster service access, observability, and the migration path from the current setup.

## 15. Interview questions

<details><summary><b>1. (Basic) What does the Kubernetes network model require?</b></summary>

Every pod has its own IP address, pods can reach each other across nodes without NAT, and node agents can reach pods on their node. CNI plugins implement it; Services, DNS, ingress, and NetworkPolicy build on top.

</details>

<details><summary><b>2. (Basic) What is the difference between port, targetPort, and nodePort?</b></summary>

`port` is what clients use on the Service, `targetPort` is the container port traffic is forwarded to (preferably by name), and `nodePort` is the port opened on every node for NodePort and LoadBalancer Services.

</details>

<details><summary><b>3. (Basic) A Service has no endpoints. What do you check?</b></summary>

Whether the Service selector matches the pods' labels (and namespace), and whether the pods are ready; failing readiness removes them from ready endpoints. Check with `kubectl get endpointslices` and `kubectl get pods --show-labels`.

</details>

<details><summary><b>4. (Intermediate) How does NetworkPolicy work by default, and what changes when a policy selects a pod?</b></summary>

By default all traffic is allowed. Once a policy selects a pod for ingress or egress, only traffic allowed by some policy for that direction is permitted. Policies are additive allow-lists, and enforcement depends on the CNI.

</details>

<details><summary><b>5. (Intermediate) Explain the NetworkPolicy AND versus OR mistake.</b></summary>

In a `from` or `to` list, one element with both `namespaceSelector` and `podSelector` requires both to match (AND); two separate elements allow either (OR). A misplaced dash can let every pod in a namespace through instead of one specific workload.

</details>

<details><summary><b>6. (Intermediate) Why can DNS lookups be slow or numerous in Kubernetes?</b></summary>

`ndots:5` with several search domains means names with fewer than five dots are tried with each search domain first, often for both A and AAAA records. External names can cost about ten queries. Use trailing dots, tune `ndots`, run NodeLocal DNSCache, and scale CoreDNS.

</details>

<details><summary><b>7. (Advanced) What is the trade-off of externalTrafficPolicy Local?</b></summary>

It preserves the client source IP and avoids an extra hop because only nodes with local pods receive traffic, but load spreads by node rather than by pod, so it can be uneven, and the load balancer must health-check nodes correctly.

</details>

<details><summary><b>8. (Advanced) What causes random packet drops in busy clusters?</b></summary>

Often a full connection tracking table from high connection churn (look for "table full" in kernel logs), along with DNS UDP races, MTU problems, or overloaded nodes. Raise conntrack limits, reduce churn with connection reuse and DNS caching, and consider eBPF data planes.

</details>

<details><summary><b>9. (Senior) How would you roll out default-deny network policies across an existing cluster?</b></summary>

Enable flow visibility, derive allow policies from observed traffic, add DNS and platform allows first, use audit modes where available, enable default deny one namespace at a time while watching drops, put policies in service templates, and test them in CI. Use cluster-level admin policies for rules teams must not override.

</details>

## 16. Cheat sheet

| Topic | Remember |
|---|---|
| Model | Pod IP per pod, no NAT between pods, CNI implements it |
| Services | Selector → ready EndpointSlices; balance per connection |
| Ports | `port` (Service), `targetPort` (container, by name), `nodePort` (node) |
| kube-proxy | iptables default; nftables GA since 1.33; eBPF replacements |
| Traffic policies | `externalTrafficPolicy: Local` keeps client IP; `trafficDistribution` prefers nearby endpoints |
| DNS | `svc.ns.svc.cluster.local`; `ndots:5` costs; trailing dots; NodeLocal DNSCache |
| NetworkPolicy | Allow-lists; selecting a pod isolates it; DNS egress; both directions; AND vs OR |
| Debug path | Name → Service → endpoints → pod port → policy → node/CNI → data plane |

| Command | Purpose |
|---|---|
| `kubectl get svc,endpointslices -n NS` | Services and their endpoints |
| `kubectl get pods -o wide --show-labels` | Pod IPs, nodes, labels |
| `kubectl run -it --rm netdebug --image=nicolaka/netshoot --restart=Never -- bash` | Debug pod with network tools |
| `kubectl debug -it POD --image=nicolaka/netshoot --target=CONTAINER` | Tools inside a pod's network namespace |
| `dig NAME`, `cat /etc/resolv.conf` | DNS checks |
| `kubectl get networkpolicy -A` | All policies |
| `hubble observe --verdict DROPPED` | Dropped flows (Cilium) |

## References

- [Kubernetes: cluster networking](https://kubernetes.io/docs/concepts/cluster-administration/networking/)
- [Kubernetes: Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Kubernetes: DNS for Services and Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Kubernetes: Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Kubernetes: virtual IPs and service proxies](https://kubernetes.io/docs/reference/networking/virtual-ips/)
- [Kubernetes: NodeLocal DNSCache](https://kubernetes.io/docs/tasks/administer-cluster/nodelocaldns/)
- [Kubernetes blog: nftables mode for kube-proxy](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/)
- [Cilium documentation](https://docs.cilium.io/en/stable/)
- [Calico documentation](https://docs.tigera.io/calico/latest/about/)
- [Network Policy API (SIG Network)](https://network-policy-api.sigs.k8s.io/)

---

[Index](../../README.md) · [← 50 On-prem, virtualization, Windows](../50-onprem-virtualization-windows/README.md) · [52 Kubernetes security →](../52-kubernetes-security-multitenancy/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

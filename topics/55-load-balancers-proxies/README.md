# 55 · Load balancers, reverse proxies, and web servers

[Index](../../README.md) · [← 54 Operators and CRDs](../54-kubernetes-operators-crds/README.md) · [56 Network security →](../56-network-security-zero-trust/README.md)

> **In short:** Load balancers and reverse proxies sit in front of almost every service, spreading traffic, checking health, terminating TLS, and protecting backends from overload. This chapter covers L4 and L7 load balancing, balancing algorithms and why they matter when backends differ, health checks and connection draining, connection handling and timeouts, TLS termination, configuring NGINX and HAProxy, web servers, overload protection, keeping the load balancer itself highly available, observability, load balancers in Kubernetes, and a troubleshooting guide for the classic 502, 503, and 504 problems.

**Before you start:** Networking and TLS basics (chapter 03) and HTTP (chapter 48).  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [56 Network security](../56-network-security-zero-trust/README.md) · [60 PKI and secrets platforms](../60-pki-certificates-secrets-platforms/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Configuring load balancers and reverse proxies |
| SRE | Core | Health checks, connection behavior, and overload |
| Platform engineer | Useful | Shared ingress and proxy services |

## Contents

- [1. What load balancers and reverse proxies do](#1-what-load-balancers-and-reverse-proxies-do)
- [2. Balancing algorithms](#2-balancing-algorithms)
- [3. Health checks and draining](#3-health-checks-and-draining)
- [4. Connections and timeouts](#4-connections-and-timeouts)
- [5. TLS at the load balancer](#5-tls-at-the-load-balancer)
- [6. NGINX and HAProxy in practice](#6-nginx-and-haproxy-in-practice)
- [7. Web servers](#7-web-servers)
- [8. Protecting backends from overload](#8-protecting-backends-from-overload)
- [9. High availability of the load balancer itself](#9-high-availability-of-the-load-balancer-itself)
- [10. Observability](#10-observability)
- [11. Load balancers in Kubernetes](#11-load-balancers-in-kubernetes)
- [12. Designing the traffic edge (for senior engineers)](#12-designing-the-traffic-edge-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 cover what load balancers do and how they pick backends. Sections 3–5 cover health checks, connections, and TLS. Sections 6–7 cover NGINX, HAProxy, and web servers. Sections 8–9 cover overload protection and high availability. Sections 10–11 cover observability and Kubernetes. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. What load balancers and reverse proxies do

| Function | Why |
|---|---|
| Distribute requests or connections | Use all backends; scale horizontally |
| Health checking | Stop sending traffic to broken backends |
| TLS termination | Certificates in one place; backends see plain or re-encrypted traffic |
| Connection management | Keep-alive pools to backends; protect them from connection storms |
| Routing (L7) | By host, path, header: one entry point for many services (chapter 38) |
| Protection | Rate limits, request size limits, timeouts against slow clients |
| Observability | Access logs and metrics for every request |

| Layer | Sees | Can do | Examples |
|---|---|---|---|
| **L4** (TCP/UDP) | Addresses and ports | Very fast forwarding, TLS pass-through, any protocol | AWS Network Load Balancer, Azure Load Balancer, Google Cloud passthrough load balancers, HAProxy in TCP mode, IPVS, kube-proxy |
| **L7** (HTTP) | Methods, paths, headers, cookies | Routing, retries, header changes, per-request balancing, HTTP metrics | AWS Application Load Balancer, Azure Application Gateway, Google Cloud application load balancers, NGINX, HAProxy, Envoy, Traefik, Caddy |

**A reverse proxy** is an L7 server that accepts client requests and forwards them to backends; most L7 load balancers are reverse proxies. Each proxy terminates the client connection and opens its own connection to the backend (chapter 48, section 4).

## 2. Balancing algorithms

| Algorithm | How | Good for | Weakness |
|---|---|---|---|
| Round robin (weighted) | Each backend in turn | Identical backends, short requests | Ignores how busy each backend is |
| Random | Pick any backend | Simplicity, many load balancers without shared state | Same as round robin |
| Least connections / least outstanding requests | Pick the backend with the fewest active requests | Varying request costs, uneven backends | Needs accurate counts (per load balancer instance) |
| Power of two choices | Pick two at random, use the less busy | Large fleets, many load balancer instances | Slightly worse than perfect least-load, far better than random |
| Consistent hashing | Same key (user, URL) → same backend | Caches, sticky state | Hot keys overload one backend; uneven spread |
| Sticky sessions (cookies) | Pin a client to a backend | Legacy apps with local session state | Uneven load; lost sessions when a backend dies |

### Why it matters when one backend is slow

```python
"""Compare load-balancing algorithms when one backend is slower than the others.

Five backends; one is three times slower (a noisy neighbor, an old instance type, or a
bad deploy). Requests arrive randomly at 70% of total capacity. Each backend serves one
request at a time, in order. Standard library only; times are in milliseconds.
"""
import heapq
import random

SERVICE_MS = [10, 10, 10, 10, 30]                       # mean service time per backend
CAPACITY_PER_MS = sum(1 / s for s in SERVICE_MS)
ARRIVAL_RATE = 0.7 * CAPACITY_PER_MS
REQUESTS = 60_000


def run(choose, seed=1):
    rng = random.Random(seed)
    free_at = [0.0] * len(SERVICE_MS)                  # when each backend finishes its queue
    in_flight = [[] for _ in SERVICE_MS]                # completion times of assigned requests
    now, latencies, rr = 0.0, [], [0]
    for _ in range(REQUESTS):
        now += rng.expovariate(ARRIVAL_RATE)
        for queue in in_flight:                         # forget finished requests
            while queue and queue[0] <= now:
                heapq.heappop(queue)
        outstanding = [len(q) for q in in_flight]
        b = choose(outstanding, rng, rr)
        start = max(now, free_at[b])
        free_at[b] = start + rng.expovariate(1 / SERVICE_MS[b])
        heapq.heappush(in_flight[b], free_at[b])
        latencies.append(free_at[b] - now)
    latencies.sort()
    return latencies[len(latencies) // 2], latencies[int(len(latencies) * 0.99)]


def round_robin(outstanding, rng, rr):
    rr[0] = (rr[0] + 1) % len(outstanding)
    return rr[0]


def random_choice(outstanding, rng, rr):
    return rng.randrange(len(outstanding))


def least_outstanding(outstanding, rng, rr):
    low = min(outstanding)
    return rng.choice([i for i, n in enumerate(outstanding) if n == low])


def two_choices(outstanding, rng, rr):
    a, b = rng.sample(range(len(outstanding)), 2)      # pick two at random, use the less busy
    return a if outstanding[a] <= outstanding[b] else b


for name, algorithm in (("round robin", round_robin), ("random", random_choice),
                        ("power of two choices", two_choices), ("least outstanding", least_outstanding)):
    p50, p99 = run(algorithm)
    print(f"{name:<22} p50 {p50:7.1f} ms   p99 {p99:8.1f} ms")
```

| Algorithm | p50 | p99 |
|---|---|---|
| Round robin | 16.6 ms | about 150 **seconds** |
| Random | 24.5 ms | about 156 **seconds** |
| Power of two choices | 15.2 ms | 147 ms |
| Least outstanding | 10.9 ms | 103 ms |

Round robin and random send the slow backend 20% of requests, more than it can handle, so its queue grows without limit and the unlucky requests wait minutes: the "healthy" backend is quietly ruining the tail. Load-aware algorithms send it less. **Use least-request or power-of-two-choices balancing for HTTP services**, and remove persistently slow backends (outlier detection, chapter 38).

## 3. Health checks and draining

| Type | How | Notes |
|---|---|---|
| Active health checks | The load balancer probes each backend (TCP connect, or an HTTP path) on an interval | Catches dead backends; adds probe traffic |
| Passive health checks (outlier detection) | Observe real traffic; eject backends with repeated errors or timeouts | Catches "up but failing" backends quickly |

**Design health endpoints carefully:**

- Point the load balancer at a **readiness** endpoint (chapter 08): can this instance serve traffic now?
- Keep it cheap and fast; do not let it fail when an optional dependency is down, or a dependency blip takes every backend out at once.
- Tune interval and thresholds: `interval × unhealthy threshold` is how long a dead backend keeps receiving traffic.
- Know the **fail-open** behavior: many load balancers send traffic to all backends when every backend looks unhealthy, assuming the health check itself is wrong.

### Connection draining and slow start

- **Draining (deregistration delay):** when a backend is removed (deployment, scale-in), the load balancer stops new requests but lets in-flight requests finish. The backend must keep serving during this time and shut down gracefully on `SIGTERM` (chapter 08).
- **Slow start:** a new backend gets traffic gradually, so cold caches and JIT warm-up do not cause a latency spike.

## 4. Connections and timeouts

| Setting | Guidance |
|---|---|
| Keep-alive to clients | Reuse client connections; idle timeout appropriate for clients |
| Keep-alive pools to backends | Reuse backend connections; avoid a TCP and TLS handshake per request |
| Idle timeouts | Each hop's idle timeout shorter than the next hop's, so nobody reuses a connection the other side just closed (chapter 48) |
| Connect timeout | Short (a few seconds or less) |
| Request or read timeout | Longer than the backend's normal worst case, shorter than the client's |
| Limits on headers, bodies, and connection counts | Protect backends and the proxy itself |
| Long-lived connections (WebSockets, server-sent events, gRPC streams) | Longer idle timeouts for those routes; plan for reconnects during deployments |

### Preserving the client's address

| Method | Layer | Notes |
|---|---|---|
| `X-Forwarded-For` / `Forwarded` headers | L7 | Trust only values added by your own proxies (chapter 48) |
| PROXY protocol | L4 | A small header at the start of the TCP connection carrying the original addresses; both sides must enable it |
| No address translation | L4 | Some network load balancers preserve source IPs; then return traffic must flow back through them |

## 5. TLS at the load balancer

| Mode | How | Use when |
|---|---|---|
| Termination | The load balancer decrypts, then forwards plain HTTP | Simple; backends inside a trusted network |
| Termination and re-encryption | Decrypts, inspects, then opens TLS to the backend | Encryption everywhere (zero trust, compliance) with L7 features |
| Pass-through | Forwards encrypted TCP, routing by SNI (the requested hostname) only | End-to-end encryption to the backend; no L7 features at the load balancer |
| Mutual TLS | Clients present certificates | Partner APIs, service-to-service (chapter 38) |

**Practices:** TLS 1.2 minimum (prefer 1.3), automated certificate renewal with expiry alerts (chapter 60), HSTS for websites, ALPN to negotiate HTTP/2, and certificates covering every hostname served (SNI).

## 6. NGINX and HAProxy in practice

### NGINX as a reverse proxy

```nginx
worker_processes auto;

events {
    worker_connections 4096;
}

http {
    # Timing fields make 5xx and latency debugging much easier
    log_format timing '$remote_addr "$request" $status rt=$request_time '
                      'uct=$upstream_connect_time urt=$upstream_response_time ua=$upstream_addr';
    access_log /var/log/nginx/access.log timing;

    upstream api_backend {
        least_conn;
        server 10.0.1.11:8080 max_fails=3 fail_timeout=10s;
        server 10.0.1.12:8080 max_fails=3 fail_timeout=10s;
        server 10.0.1.13:8080 max_fails=3 fail_timeout=10s;
        keepalive 64;                          # idle connections kept open to the backends
    }

    limit_req_zone $binary_remote_addr zone=per_client:10m rate=20r/s;

    server {
        listen 443 ssl;
        http2 on;                              # NGINX 1.25.1+; older versions: "listen 443 ssl http2;"
        server_name api.example.com;
        ssl_certificate     /etc/nginx/tls/api.crt;
        ssl_certificate_key /etc/nginx/tls/api.key;
        ssl_protocols TLSv1.2 TLSv1.3;

        client_max_body_size 10m;
        client_header_timeout 10s;             # protects against slow clients
        client_body_timeout 10s;
        keepalive_timeout 75s;

        location / {
            limit_req zone=per_client burst=40 nodelay;
            limit_req_status 429;
            proxy_pass http://api_backend;
            proxy_http_version 1.1;            # required for keep-alive to backends...
            proxy_set_header Connection "";    # ...together with clearing this header
            proxy_set_header Host $host;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_connect_timeout 2s;
            proxy_read_timeout 30s;
            proxy_next_upstream error timeout; # try another backend on connection errors and timeouts
            proxy_next_upstream_tries 2;
        }
    }
}
```

| NGINX detail | Why it matters |
|---|---|
| `proxy_http_version 1.1` + `Connection ""` | Without both, NGINX opens a new backend connection for every request |
| `proxy_next_upstream` | Retries on another backend; NGINX does not retry non-idempotent requests (such as POST) unless told to, which is the safe default |
| Trailing slash in `proxy_pass` | `proxy_pass http://backend/;` replaces the matched location prefix, while `proxy_pass http://backend;` passes the URI unchanged: a common source of 404s |
| `$request_time` versus `$upstream_response_time` | Total time including the client versus time spent waiting for the backend |
| `nginx -t` then reload | Validate before applying; reload without dropping connections |

### HAProxy

```haproxy
global
    log stdout format raw local0
    maxconn 20000

defaults
    mode http
    log global
    option httplog
    timeout connect 2s
    timeout client 60s
    timeout server 30s
    timeout http-keep-alive 10s
    timeout http-request 10s

frontend https_in
    bind :443 ssl crt /etc/haproxy/certs/api.pem alpn h2,http/1.1
    option forwardfor
    http-request set-header X-Forwarded-Proto https
    default_backend api

backend api
    balance leastconn
    option httpchk
    http-check send meth GET uri /readyz
    http-check expect status 200
    default-server inter 2s fall 3 rise 2 slowstart 30s
    server api1 10.0.1.11:8080 check
    server api2 10.0.1.12:8080 check
    server api3 10.0.1.13:8080 check
```

Both configurations above pass the tools' own validators (`nginx -t` and `haproxy -c -f`). HAProxy's runtime API and stats page expose per-backend health, queue lengths, and connection counts, which are very useful during incidents. **Envoy** follows the same concepts (listeners, routes, clusters, endpoints) with dynamic configuration through xDS, and is the data plane of many gateways and meshes (chapter 38).

## 7. Web servers

| Task | Practice |
|---|---|
| Static files | Serve directly from the web server or a CDN, with long cache lifetimes for versioned assets (chapter 46) |
| Compression | gzip or Brotli for text responses; not for already compressed images or archives |
| HTTP/2 and HTTP/3 | Enable at the edge; check client support and UDP access for HTTP/3 |
| Security headers | HSTS, `Content-Security-Policy`, `X-Content-Type-Options` |
| Automatic certificates | Caddy and ACME integrations obtain and renew certificates automatically (chapter 60) |
| Apache httpd | Still common; same principles (virtual hosts, modules, reverse proxy with `mod_proxy`) |

## 8. Protecting backends from overload

| Control | Effect |
|---|---|
| Rate limiting (per client or key) | Fair use; returns 429 (chapter 48) |
| Connection and request concurrency limits per backend | Excess requests wait briefly or are rejected quickly instead of overloading backends |
| Queue limits and timeouts at the load balancer | Requests do not wait forever; fail fast with 503 |
| Request size and header limits | Protects memory and parsing |
| Client timeouts | Defeats slow-client attacks that hold connections open |
| Load shedding by priority | Health checks and critical paths keep working under overload (chapter 30) |
| Retry limits at the proxy | Proxy retries must not multiply load (chapter 38) |

## 9. High availability of the load balancer itself

| Approach | How | Notes |
|---|---|---|
| Managed cloud load balancers | The provider scales and replicates them across zones | Enable all zones; watch for limits (connections, rules, certificates); very sudden huge spikes may need provider coordination |
| Active-passive pair with a floating IP | VRRP (for example keepalived) moves a virtual IP to the standby when the active fails | Classic on-premises setup; failover takes seconds; standby capacity sits idle |
| Active-active with ECMP or anycast | Several load balancers announce the same address over BGP; routers spread flows | Scales out; needs network integration |
| DNS with several addresses | Clients pick from several load balancer IPs | Clients and resolvers handle failures inconsistently; combine with health-checked DNS (chapter 46) |

Remember the configuration is also a single point of failure: a bad config pushed to every load balancer at once breaks everything. Validate, stage, and roll out load balancer configuration like code.

## 10. Observability

| Metric | Why |
|---|---|
| Requests and errors by status, **split by who generated the error** | A 502 generated by the load balancer means "backend misbehaved"; a 500 from the backend is the backend's own error |
| Backend response time (p50, p95, p99) | Backend latency versus total latency |
| Healthy and unhealthy backend counts | Capacity and health at a glance |
| Active connections, new connections per second | Connection storms, keep-alive problems |
| Queued or rejected requests | Overload |
| TLS handshake errors | Certificate and client compatibility problems |

**Access logs** should include total time, upstream connect time, upstream response time, the chosen backend, both status codes (client-facing and upstream), bytes, and a request ID.

## 11. Load balancers in Kubernetes

| Need | Option |
|---|---|
| Expose a Service on a cloud load balancer | `type: LoadBalancer` with the cloud's load balancer controller (for example the AWS Load Balancer Controller), configured with annotations or Gateway API resources |
| Bare metal | MetalLB or BGP-capable CNIs announce Service addresses |
| HTTP routing for many services | Gateway API implementations or ingress controllers (chapter 38) |
| Preserve client IPs | `externalTrafficPolicy: Local` or PROXY protocol (chapter 51) |
| Health checks | Cloud load balancers check nodes or pods, depending on the mode; target pods directly (IP mode) where supported to avoid an extra hop |

## 12. Designing the traffic edge (for senior engineers)

| Topic | Guidance |
|---|---|
| Layers | CDN → global load balancing → regional load balancers → gateways → services; each layer with a clear job and owner (chapters 38 and 46) |
| Standard configuration | Templates with sane timeouts, limits, headers, logging, and TLS policy; changes reviewed and staged |
| Timeouts end to end | A documented timeout budget from the client to the deepest dependency |
| Capacity | Load balancer limits (connections, rules, certificates, bandwidth) tracked like any other capacity |
| Failure domains | Load balancers per zone or region; no global single configuration push without staging |
| Security | WAF and DDoS protection at the edge; origins reachable only through the edge (chapter 56) |
| Migration | Plan moves between load balancer products (for example off a retired ingress controller) as migrations with parallel runs (chapter 42) |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Intermittent 502 | Backend keep-alive timeout shorter than the load balancer's idle timeout; backend crashes; protocol mismatch | Align idle timeouts; graceful shutdown; correct target protocol and port |
| 503 with no healthy backends | Health check path, port, or expectations wrong; dependency in the health check failing | Check health check config and backend logs; make readiness checks focused |
| 504 | Backend slower than the proxy's read timeout | Fix latency, or adjust timeouts end to end |
| One backend overloaded, others idle | Round robin with uneven backends; sticky sessions; long-lived connections | Least-request balancing; remove stickiness; L7 balancing for HTTP/2 and gRPC |
| Errors during every deployment | No connection draining; pods exit before deregistration | Deregistration delay; `preStop` delay; graceful shutdown |
| Health checks flapping | Thresholds too tight; backend overloaded; health check depends on slow dependencies | Tune thresholds; fix capacity; simplify the endpoint |
| Client IP is the load balancer's | Address translation | Forwarded headers, PROXY protocol, or preserving modes |
| WebSockets disconnect after a fixed time | Idle timeouts on proxies | Longer timeouts for those routes; keep-alive pings |
| 413 or 431 | Body or header limits at one hop | Align limits across hops |
| 404 only through the proxy | Path rewriting (for example NGINX `proxy_pass` trailing slash) or Host header | Check rewrite rules and the `Host` header forwarded |
| TLS handshake failures for some clients | Old clients without TLS 1.2, missing intermediate certificate, wrong SNI | Serve the full chain; check client support; certificate names |

## 14. Practice labs

### Lab 1: balancing algorithms (basic)

Run the simulation in section 2. Make the slow backend only 1.5 times slower and see whether round robin still breaks. Then raise the load to 85% of capacity and compare again.

### Lab 2: NGINX reverse proxy (basic)

Run two copies of the sample service on different ports and put NGINX in front with the configuration from section 6 (adapted to local addresses and a self-signed certificate). Validate it with `nginx -t`, then check the timing fields in the access log while sending requests.

### Lab 3: health checks and draining (intermediate)

With HAProxy in front of three backends, stop one backend and measure how many requests fail before it is marked down. Then tune `inter` and `fall`, and test a graceful shutdown that completes in-flight requests.

### Lab 4: keep-alive to backends (intermediate)

Remove `proxy_http_version 1.1` and `Connection ""` from the NGINX configuration, generate load, and count TCP connections to the backends (`ss -tan | grep 8080 | wc -l`). Restore them and compare.

### Lab 5: reproduce a 502 (intermediate)

Configure a backend with a 2-second keep-alive timeout behind NGINX with a longer upstream keep-alive, send bursty traffic with idle gaps, and catch the occasional 502 in the logs. Fix it by aligning timeouts (chapter 48's stale-connection lab shows the mechanism).

### Lab 6: rate limiting (advanced)

Add per-client rate limiting to the proxy, write a client that respects `Retry-After` and one that does not, and compare their success rates and the backend load.

### Lab 7: active-passive load balancers (advanced)

In two VMs or containers with keepalived, set up a floating IP in front of NGINX. Stop the active node and measure the failover time and the requests lost during it.

### Lab 8: edge architecture review (senior)

Draw your organization's request path from client to database, listing every proxy, its timeouts, retries, limits, TLS mode, health checks, and owner. Find inconsistencies (timeouts in the wrong order, retries at several layers) and propose a standard.

## 15. Interview questions

<details><summary><b>1. (Basic) What is the difference between L4 and L7 load balancing?</b></summary>

L4 balances TCP or UDP connections by address and port: fast, protocol-agnostic, and able to pass TLS through. L7 understands HTTP: it can route by host, path, or header, balance per request, retry, change headers, and report per-request metrics, at more cost per request.

</details>

<details><summary><b>2. (Basic) Why use least-request balancing instead of round robin?</b></summary>

Round robin ignores how busy each backend is, so a slow or overloaded backend keeps getting its full share, and its queue (and tail latency) can grow without limit. Least-request or power-of-two-choices balancing sends less work to busy backends.

</details>

<details><summary><b>3. (Intermediate) What makes a good health check endpoint?</b></summary>

A cheap readiness check that answers "can this instance serve traffic now", without failing because an optional dependency is down, with interval and thresholds tuned to remove dead backends quickly without flapping.

</details>

<details><summary><b>4. (Intermediate) How do you avoid errors during deployments behind a load balancer?</b></summary>

Use connection draining (deregistration delay), make backends keep serving until deregistration completes (for example a `preStop` delay), handle `SIGTERM` gracefully, and use readiness checks plus slow start for new instances.

</details>

<details><summary><b>5. (Intermediate) How does a backend learn the client's real IP address?</b></summary>

From `X-Forwarded-For` or `Forwarded` headers added by trusted L7 proxies, the PROXY protocol at L4, or load balancer modes that preserve source addresses. Only trust headers added by your own proxies.

</details>

<details><summary><b>6. (Advanced) Why does NGINX need `proxy_http_version 1.1` and an empty Connection header for upstream keep-alive?</b></summary>

By default NGINX talks HTTP/1.0 to backends and sends `Connection: close`, so every request opens a new connection. HTTP/1.1 plus clearing the Connection header lets it reuse connections from the `keepalive` pool.

</details>

<details><summary><b>7. (Advanced) How do you make a self-managed load balancer highly available?</b></summary>

An active-passive pair sharing a floating IP through VRRP (keepalived), or active-active instances announcing the same address with ECMP or anycast over BGP, plus staged configuration rollouts so one bad config cannot take all instances down.

</details>

<details><summary><b>8. (Senior) What would you standardize about load balancers across an organization?</b></summary>

Timeout budgets and idle timeout ordering, retry policy, health check conventions, TLS policy and certificate automation, header handling (forwarded headers, request IDs), limits, logging fields, metrics, and a staged change process for configuration, owned by a platform team with templates.

</details>

## 16. Cheat sheet

| Topic | Remember |
|---|---|
| L4 vs L7 | Connections and ports vs HTTP-aware routing and per-request balancing |
| Algorithms | Least-request or two choices for HTTP; consistent hashing for caches |
| Health | Readiness endpoints, tuned thresholds, outlier detection, know fail-open behavior |
| Draining | Deregistration delay + graceful shutdown + slow start |
| Timeouts | Idle: client < LB < backend; connect short; read longer than backend worst case |
| TLS | Terminate, re-encrypt, or pass through; TLS 1.2+; automate certificates |
| NGINX | `proxy_http_version 1.1` + `Connection ""` + `keepalive`; mind the `proxy_pass` slash |
| HA | Managed multi-zone, VRRP pairs, or ECMP/anycast; stage config changes |
| Logs | Total time, upstream time, backend, both statuses, request ID |

| Command | Purpose |
|---|---|
| `nginx -t` / `nginx -s reload` | Validate and apply NGINX config |
| `haproxy -c -f haproxy.cfg` | Validate HAProxy config |
| `curl -sv --resolve HOST:443:IP https://HOST/` | Test one backend or LB node |
| `ss -tan state established '( dport = :8080 )'` | Connections to backends |
| `openssl s_client -connect HOST:443 -servername HOST` | Inspect TLS at the load balancer |

## References

- [NGINX: reverse proxy](https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/)
- [NGINX: HTTP load balancing](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/)
- [HAProxy documentation](https://docs.haproxy.org/)
- [Envoy: load balancing overview](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/overview)
- [AWS Elastic Load Balancing documentation](https://docs.aws.amazon.com/elasticloadbalancing/)
- [Google Cloud load balancing overview](https://docs.cloud.google.com/load-balancing/docs/load-balancing-overview)
- [Azure load balancing options](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/load-balancing-overview)
- [The PROXY protocol specification](https://www.haproxy.org/download/2.8/doc/proxy-protocol.txt)
- [keepalived documentation](https://keepalived.readthedocs.io/)

---

[Index](../../README.md) · [← 54 Operators and CRDs](../54-kubernetes-operators-crds/README.md) · [56 Network security →](../56-network-security-zero-trust/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

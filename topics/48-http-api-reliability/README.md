# 48 · HTTP, APIs, proxies, and application reliability contracts

[Index](../../README.md) · [← 47 Storage and backup](../47-storage-backup/README.md) · [49 DataOps →](../49-dataops-pipelines/README.md)

> **In short:** Most production traffic is HTTP, and most outages show up as HTTP errors, timeouts, or overload, so understanding HTTP and API contracts is a core operations skill. This chapter covers HTTP methods, status codes, and headers, HTTP/1.1, HTTP/2, and HTTP/3, connections and timeouts, proxies and load balancers in the request path, API design for reliability (idempotency, pagination, errors, long-running operations), client retries, rate limiting and overload protection, versioning and deprecation, API security, gRPC, observability, and debugging tools.

**Before you start:** Networking, DNS, and TLS basics (chapter 03). Resilience patterns (chapter 30) for retries and timeouts.  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [37 Serverless](../37-serverless-event-driven/README.md) · [38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md) · [55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [56 Network security](../56-network-security-zero-trust/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | HTTP behavior, proxies, and timeouts |
| SRE | Core | Retries, overload protection, and API reliability contracts |
| Platform engineer | Useful | API gateways and contracts |

## Contents

- [1. HTTP essentials](#1-http-essentials)
- [2. HTTP versions](#2-http-versions)
- [3. Connections and timeouts](#3-connections-and-timeouts)
- [4. Proxies and load balancers in the request path](#4-proxies-and-load-balancers-in-the-request-path)
- [5. API design for reliability](#5-api-design-for-reliability)
- [6. Client retries](#6-client-retries)
- [7. Rate limiting and overload protection](#7-rate-limiting-and-overload-protection)
- [8. Versioning and deprecation](#8-versioning-and-deprecation)
- [9. API security](#9-api-security)
- [10. gRPC](#10-grpc)
- [11. Observability for APIs](#11-observability-for-apis)
- [12. Debugging tools](#12-debugging-tools)
- [13. API reliability at scale (for senior engineers)](#13-api-reliability-at-scale-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 cover HTTP basics, versions, and connections. Section 4 covers proxies in the request path. Sections 5–7 cover API design, retries, and rate limiting. Sections 8–10 cover versioning, security, and gRPC. Sections 11–12 cover observability and debugging tools. Section 13 is for senior engineers. Sections 14–17 are for practice.

## 1. HTTP essentials

An HTTP exchange is a **request** (method, target, headers, optional body) and a **response** (status code, headers, optional body).

```text
POST /v1/orders HTTP/1.1
Host: api.example.com
Content-Type: application/json
Authorization: Bearer eyJ...
Idempotency-Key: 7f3c9d2a-5b1e-4f0a-9c6d-2e8b1a4f7c30
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01

{"items": [{"sku": "A-1", "qty": 2}]}

HTTP/1.1 201 Created
Location: /v1/orders/A-1042
Content-Type: application/json

{"id": "A-1042", "status": "pending"}
```

### Methods

| Method | Meaning | Safe (no changes) | Idempotent (repeat = same effect) |
|---|---|---|---|
| `GET`, `HEAD` | Read | Yes | Yes |
| `OPTIONS` | Ask what is allowed (CORS preflight) | Yes | Yes |
| `PUT` | Replace a resource at a known URL | No | Yes |
| `DELETE` | Remove | No | Yes |
| `POST` | Create or trigger an action | No | **No** (make it idempotent with keys, section 5) |
| `PATCH` | Partial update | No | Not necessarily |

Method semantics describe **intent**; the implementation must honor them. A `GET` that changes state breaks caches and crawlers; a retried `POST` without an idempotency key can create two orders.

### Status codes that matter in operations

| Code | Meaning | Operational reading |
|---|---|---|
| 200, 201, 204 | Success | — |
| 202 Accepted | Work queued, not done | Needs a way to check the result (section 5) |
| 301, 308 / 302, 307 | Permanent / temporary redirect | 307 and 308 keep the method and body |
| 304 Not Modified | Cached copy still valid | Conditional request with `ETag` |
| 400 Bad Request | Invalid request | Client bug or validation; do not retry unchanged |
| 401 Unauthorized | Not authenticated | Missing or expired credentials |
| 403 Forbidden | Authenticated but not allowed | Permissions, WAF, or policy |
| 404 Not Found | No such resource (or hidden from this caller) | Also returned instead of 403 to avoid revealing existence |
| 408 Request Timeout | Client too slow to send the request | Slow clients or network |
| 409 Conflict | State conflict | Concurrent update, duplicate key with different body |
| 412 Precondition Failed | `If-Match` did not match | Optimistic concurrency conflict |
| 413 / 431 | Body / headers too large | Proxy or server size limits |
| 422 Unprocessable Content | Valid syntax, invalid semantics | Business validation |
| 429 Too Many Requests | Rate limited | Back off; respect `Retry-After` |
| 499 (nginx-specific) | Client closed the connection first | Clients timing out or users leaving: often latency |
| 500 Internal Server Error | Unhandled server error | Bug or unexpected state |
| 502 Bad Gateway | A proxy got an invalid or no response from upstream | Backend crashed, closed the connection, wrong port or protocol |
| 503 Service Unavailable | Server or proxy cannot handle it now | Overload, no healthy backends, maintenance |
| 504 Gateway Timeout | A proxy waited too long for upstream | Slow backend, timeouts misaligned |

**A status code tells you which boundary reported the failure, not the root cause.** A 502 from a load balancer means "my upstream misbehaved"; the investigation starts there.

### Headers worth knowing

| Header | Purpose |
|---|---|
| `Host` | Which site (virtual hosting, routing) |
| `Content-Type`, `Content-Length`, `Transfer-Encoding` | Body format and framing |
| `Connection`, `Keep-Alive` | Connection reuse (HTTP/1.1) |
| `Authorization` | Credentials |
| `Cache-Control`, `ETag`, `If-None-Match`, `If-Match` | Caching and conditional requests (chapter 46) |
| `Retry-After` | When to retry after 429 or 503 |
| `Forwarded`, `X-Forwarded-For`, `X-Forwarded-Proto` | Original client information added by proxies |
| `traceparent`, `tracestate` | W3C trace context (chapter 25) |
| `Idempotency-Key` | Deduplicate retried requests (section 5) |

## 2. HTTP versions

| Version | How it works | Operational effects |
|---|---|---|
| HTTP/1.1 | One request at a time per connection; keep-alive reuses connections | Clients open several connections; head-of-line blocking per connection |
| HTTP/2 | Many concurrent streams multiplexed on one TCP connection; header compression | Few long-lived connections, so L4 load balancing becomes uneven (chapter 38); one lost packet stalls all streams (TCP head-of-line blocking) |
| HTTP/3 | HTTP over QUIC (UDP), with streams that do not block each other; faster handshakes; connections survive network changes | Needs UDP 443 allowed; different tooling; usually terminated at the CDN or edge |

Different hops can use different versions: browser → CDN over HTTP/3, CDN → load balancer over HTTP/2, load balancer → backend over HTTP/1.1. Each hop has its own connections and timeouts.

## 3. Connections and timeouts

### Connection reuse and idle timeouts

Opening a connection costs a TCP handshake plus a TLS handshake: one or more round trips. Clients keep **connection pools** and reuse idle connections. Every side also closes connections that stay idle too long.

**The classic intermittent error:** the server (or load balancer) closes an idle connection at the same moment the client reuses it. The request fails with a reset or "connection closed", or the load balancer returns 502, although nothing is down.

```python
"""Reproduce a classic intermittent error: a client reuses a pooled keep-alive connection
that the server has already closed because it was idle too long.

The server closes idle connections after 1 second. The client reuses its connection
after 1.5 seconds: the request fails even though the server is healthy. The fix is to
make the client's idle timeout shorter than the server's (or retry idempotent requests
once on a fresh connection). Runs locally on 127.0.0.1 only.
"""
import http.client
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVER_IDLE_TIMEOUT = 1.0


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"          # keep-alive
    timeout = SERVER_IDLE_TIMEOUT           # close the connection after this much idle time

    def do_GET(self):
        body = b"ok\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
port = server.server_address[1]


def call(conn):
    conn.request("GET", "/")
    response = conn.getresponse()
    response.read()
    return response.status


conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
print("first request on a new connection:", call(conn))
time.sleep(1.5)                           # idle longer than the server allows
try:
    print("reused after 1.5 s idle:", call(conn))
except (http.client.RemoteDisconnected, ConnectionResetError, BrokenPipeError) as error:
    print("reused after 1.5 s idle: FAILED with", type(error).__name__)

CLIENT_IDLE_TIMEOUT = 0.5                 # shorter than the server's idle timeout
conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
last_used = time.monotonic()
print("fixed client, first request:", call(conn))
time.sleep(1.5)
if time.monotonic() - last_used > CLIENT_IDLE_TIMEOUT:
    conn.close()                          # discard the idle connection instead of reusing it
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
print("fixed client after 1.5 s idle:", call(conn))
server.shutdown()
```

The reused connection fails with `RemoteDisconnected` while the server is perfectly healthy; the fixed client succeeds. **Rule: each side's idle timeout must be shorter than the next hop's.** The client pool closes idle connections before the load balancer does, and the load balancer closes before the backend does. A frequent real example: an application server with a short default keep-alive timeout (some frameworks default to a few seconds) behind a load balancer with a 60-second idle timeout produces occasional 502s; raise the backend's keep-alive timeout above the load balancer's.

### Kinds of timeouts

| Timeout | Protects against |
|---|---|
| Connect | Unreachable hosts (keep it short: a few seconds or less inside a data center) |
| TLS handshake | Stuck handshakes |
| Request or read (per try) | Slow responses |
| Idle | Connections held open without traffic |
| Total deadline | The whole operation, including retries |

**Layer timeouts from the outside in:** each caller's timeout must be longer than the work it waits for, and the user-facing deadline bounds everything. Propagate deadlines (gRPC does this natively; for HTTP, pass a remaining-time header or use a budget per hop). Without timeouts, slow dependencies exhaust threads and connections (chapter 30).

## 4. Proxies and load balancers in the request path

A reverse proxy (load balancer, ingress, API gateway, CDN, service mesh sidecar) terminates the client's connection and opens a **new** connection to the backend. Each hop has its own protocol version, TLS, timeouts, size limits, and buffering.

```mermaid
flowchart LR
  C[Client] -->|HTTP/3 + TLS| CDN[CDN]
  CDN -->|HTTP/2 + TLS| LB[Load balancer]
  LB -->|HTTP/1.1| P[Ingress proxy]
  P -->|HTTP/1.1 or HTTP/2| S[Service]
```

### Debugging "the load balancer returns 502"

1. Read the **load balancer's logs**: which backend, and what error (connection refused, reset, invalid response, TLS failure)?
2. Check that the backend **listens on the configured port and protocol** (HTTP versus HTTPS, HTTP/1.1 versus HTTP/2).
3. Check backend **crashes or restarts** at those times.
4. Check **idle timeout alignment** (section 3).
5. Check **response validity**: oversized headers, malformed responses, closing the connection mid-response.
6. Check **health routing**: are requests sent to instances that are starting or shutting down? (Readiness and graceful shutdown, chapter 08.)

### Forwarded headers and trust

Proxies add the original client address to `X-Forwarded-For` (or the standard `Forwarded` header). Clients can send fake values, so **trust these headers only from proxies you control**: configure the application or proxy with the list of trusted proxy addresses and take the address added by the last trusted hop. Never use a client-supplied address for security decisions without that check.

### Other proxy behaviors that cause surprises

| Behavior | Effect | Check |
|---|---|---|
| Size limits on bodies and headers | 413 or 431 errors, often from one hop only | Align limits along the path |
| Request buffering | Large uploads held in the proxy before the backend sees them | Streaming settings for uploads |
| Response buffering | Server-sent events and streaming responses delayed | Disable buffering for streaming routes |
| WebSockets and long-lived streams | Cut by idle timeouts | Longer timeouts or keep-alive pings for those routes |
| Different parsing between hops | Request smuggling: front and back proxies disagree on where a request ends | Keep proxies patched; reject ambiguous requests; prefer HTTP/2 to backends where supported |
| Retries at the proxy | Duplicate non-idempotent requests | Disable proxy retries for non-idempotent methods (chapter 38) |

## 5. API design for reliability

An API is a **behavioral contract**: resources, authentication and authorization, validation, response formats, errors, pagination, rate limits, timeouts, and compatibility, including what happens when a caller times out or retries.

### Idempotency keys

For operations that create or change things (payments, orders), the client sends a unique **idempotency key** per logical operation and **reuses it on every retry**. The server stores the key with the result and returns the same result for repeats; if the same key arrives with a different request body, it returns 409. Store keys durably for a defined period (for example 24 hours). See the queue-based version of this pattern in chapter 37.

### Errors that help

Use one structured format across services, such as **Problem Details** (RFC 9457, media type `application/problem+json`):

```json
{
  "type": "https://api.example.com/problems/insufficient-stock",
  "title": "Not enough stock for one or more items",
  "status": 409,
  "detail": "Only 1 unit of A-1 is available; 2 were requested.",
  "instance": "/v1/orders",
  "request_id": "req_8c1d2f",
  "retryable": false
}
```

| Situation | What the error should communicate |
|---|---|
| Invalid input | Which field or rule failed, without internals |
| Unauthenticated | How to obtain valid credentials |
| Unauthorized | Access denied, without revealing protected details |
| Rate limited | When to retry, and the limit's scope |
| Temporary dependency failure | Whether a retry is safe and useful |
| Accepted asynchronous work | An operation ID and where to check status |

Always include a **request ID** for correlation with logs and traces. Never return stack traces, SQL, or credentials.

### Pagination

| Style | How | Trade-off |
|---|---|---|
| Offset (`?offset=1000&limit=100`) | Skip N rows | Simple; slow on large offsets; items shift when data changes |
| Cursor (`?after=opaque-token&limit=100`) | Continue from a position | Stable and fast; cannot jump to page 50 |

Always cap `limit`, and return the next cursor rather than making clients compute it.

### Long-running operations

Do not hold an HTTP request open for minutes. Accept the work, return **202** with an operation resource, and let clients poll it (or receive a webhook).

```yaml
openapi: 3.1.0
info:
  title: Reports API
  version: 1.4.0
paths:
  /v1/exports:
    post:
      summary: Start an export job
      parameters:
        - name: Idempotency-Key
          in: header
          required: true
          schema: {type: string, maxLength: 64}
      responses:
        "202":
          description: Accepted; poll the operation URL in the Location header
          headers:
            Location:
              description: URL of the export operation
              schema: {type: string}
        "409": {description: Same key reused with a different request body}
        "429": {description: Rate limited; see Retry-After}
  /v1/exports/{id}:
    get:
      summary: Export status and result link
      parameters:
        - {name: id, in: path, required: true, schema: {type: string}}
      responses:
        "200": {description: "status is queued, running, succeeded (with a download URL), failed, or expired"}
        "404": {description: Unknown export, or not visible to this caller}
    delete:
      summary: Cancel an export
      parameters:
        - {name: id, in: path, required: true, schema: {type: string}}
      responses:
        "204": {description: Cancelled, or already finished}
```

A 202 must be backed by **durable** work (a queue or database record), or it hides lost work.

### Concurrency control

Return an `ETag` (a version) with resources; clients send `If-Match` with updates. If someone else changed the resource in between, the server returns **412** instead of silently overwriting their change (optimistic concurrency).

## 6. Client retries

| Failure | Retry? |
|---|---|
| Connection refused or reset before sending | Yes, usually safe |
| Connect timeout | Yes |
| 502, 503, 504 | Yes for idempotent requests, with backoff |
| 429 | Yes, after `Retry-After` |
| Read timeout after the request was sent | **Outcome unknown**: only if the operation is idempotent or has an idempotency key |
| 400, 401, 403, 404, 409, 422 | No, not without changing something |

**Rules:** exponential backoff with jitter, a small attempt limit, a **total deadline** across all attempts, retry budgets so retries never exceed a fraction of traffic, and one retrying layer per path (chapters 30 and 38).

## 7. Rate limiting and overload protection

| Technique | Purpose |
|---|---|
| Rate limits per client or API key | Fairness and abuse protection; return 429 with `Retry-After` |
| Quotas (per day or month) | Commercial plans and cost control |
| Concurrency limits | Cap in-flight requests per instance; excess requests are rejected fast instead of queueing |
| Load shedding with priorities | Under overload, drop low-priority work first (health checks and critical paths keep working) |
| Adaptive limits | Adjust concurrency limits from measured latency |

### The token bucket

```python
"""A token bucket rate limiter: allows short bursts up to the bucket size and a
steady rate after that. Rejected requests should get 429 with Retry-After."""


class TokenBucket:
    def __init__(self, rate_per_s, burst, now=0.0):
        self.rate, self.capacity = rate_per_s, burst
        self.tokens, self.updated = float(burst), now

    def allow(self, now):
        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
        self.updated = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True, 0.0
        return False, (1 - self.tokens) / self.rate          # seconds until a token is available


bucket = TokenBucket(rate_per_s=5, burst=10)
results = []
for i in range(30):                       # a client sends 20 requests per second for 1.5 s
    now = i * 0.05
    allowed, retry_after = bucket.allow(now)
    if not allowed and all(results):      # print the first rejection only
        print(f"t={now:.2f}s first rejection: 429, Retry-After about {retry_after:.2f}s")
    results.append(allowed)
print(f"allowed {sum(results)} of {len(results)}: 10 from the burst, then about 5 per second")
assert sum(results) == 17, sum(results)
```

The client bursting at 20 requests per second gets its 10-request burst, then about 5 per second; the first rejection tells it to retry in 0.15 seconds. In a fleet, limits are enforced per instance (simple, approximate) or through a shared store or the gateway (accurate, one more dependency).

## 8. Versioning and deprecation

**Compatible changes** (usually safe): adding optional request fields, adding response fields, adding endpoints. Verify anyway: strict clients can reject unknown fields.

**Breaking changes:** removing or renaming fields, changing types or meanings, new required inputs, changed error behavior, tighter validation.

| Versioning style | Example |
|---|---|
| URL path | `/v1/orders`, `/v2/orders` (most visible and common) |
| Header or media type | `Accept: application/vnd.example.v2+json` |
| Date-based versions | A version header with a release date |

### Deprecating safely

1. Announce with a timeline; publish migration guides.
2. Signal it in responses: the `Deprecation` header (RFC 9745), the `Sunset` header (RFC 8594), and a link to documentation.
3. **Measure usage per client** and contact the remaining users directly.
4. Remove only after usage reaches zero or the agreed date passes, with a brownout period (temporary planned failures) to flush out forgotten clients if needed.

```text
Deprecation: @1767225600
Sunset: Wed, 30 Jun 2027 23:59:59 GMT
Link: <https://developer.example.com/migrate-to-v2>; rel="deprecation"; type="text/html"
```

## 9. API security

The OWASP API Security Top 10 lists the most common failures. The top item is **broken object level authorization**: an attacker changes `/v1/orders/1042` to `/v1/orders/1043` and sees someone else's order.

| Area | Practice |
|---|---|
| Authentication | OAuth 2.0 and OpenID Connect for users, workload identity or mTLS for services, scoped API keys for partners (chapter 22) |
| Object-level authorization | Check on **every** request that the caller may access **this specific** object and property |
| Function-level authorization | Admin operations checked separately, not hidden by obscurity |
| Input validation | Schemas, size limits, and types at the edge and in the service |
| Resource consumption | Rate limits, pagination caps, timeouts, payload limits |
| Server-side request forgery | Features that fetch URLs must block internal addresses and metadata endpoints |
| CORS | A browser policy, not authentication: servers must still check every request |
| Inventory | Know every API, version, and environment you expose; old forgotten versions are a common gap |
| Consuming other APIs | Validate and time-limit responses from third parties too |

## 10. gRPC

gRPC uses Protocol Buffers contracts over HTTP/2.

| Topic | What to know |
|---|---|
| Contracts | `.proto` files are the API; check breaking changes with `buf breaking` (chapter 39) |
| Deadlines | Clients set a deadline that propagates to downstream calls; always set one |
| Status codes | `UNAVAILABLE` (often retryable), `DEADLINE_EXCEEDED`, `RESOURCE_EXHAUSTED` (rate limited), `INVALID_ARGUMENT`, `PERMISSION_DENIED`, `UNAUTHENTICATED`, `INTERNAL` |
| Streaming | Server, client, and bidirectional streams; long-lived streams need keepalives and reconnect logic |
| Message size limits | Default maximum receive sizes are small (often 4 MiB); large payloads need streaming or raised limits |
| Load balancing | Long-lived HTTP/2 connections need L7 or client-side balancing (chapter 38) |
| Health checking | The standard `grpc.health.v1.Health` service; a TCP connection proves nothing about RPC health |
| Debugging | `grpcurl` with server reflection or the `.proto` files |

```bash
# List services, call the health check, and call a method with a deadline
grpcurl -plaintext localhost:50051 list
grpcurl -plaintext -d '{"service": ""}' localhost:50051 grpc.health.v1.Health/Check
grpcurl -plaintext -max-time 2 -d '{"order_id": "A-1042"}' localhost:50051 shop.v1.Orders/GetOrder
```

## 11. Observability for APIs

| Signal | Practice |
|---|---|
| RED per route | Rate, errors, duration by **route template** (`/v1/orders/{id}`), never raw paths (cardinality, chapter 26) |
| Errors by class | Separate 4xx (client issues, though spikes can signal your bugs) from 5xx (your failures) |
| Client-side and server-side latency | The difference reveals network, proxy, and queueing time |
| Per-consumer metrics | Usage, errors, and limits per API key or client: needed for deprecations and capacity |
| Access logs | Method, route, status, duration, bytes, client, request ID, upstream timing |
| SLOs | Availability and latency per critical endpoint (chapter 28) |
| Synthetic checks | Critical endpoints tested from outside (chapter 26) |

## 12. Debugging tools

```bash
# Where does the time go? DNS, TCP connect, TLS, time to first byte, total
curl -so /dev/null -w 'dns %{time_namelookup}s  connect %{time_connect}s  tls %{time_appconnect}s  first byte %{time_starttransfer}s  total %{time_total}s  status %{http_code}\n' https://example.com/

# Full request and response headers, including TLS details
curl -v https://example.com/health

# Test a specific backend while keeping the right Host header and certificate name
curl -v --resolve api.example.com:443:10.0.3.17 https://api.example.com/health

# Force an HTTP version
curl --http1.1 -sI https://example.com/
curl --http2 -sI https://example.com/
```

| Tool | Use |
|---|---|
| `curl -v`, `-w` timing, `--resolve` | Most HTTP debugging |
| `openssl s_client` | TLS handshake and certificates (chapter 03) |
| Browser developer tools and HAR exports | What the browser actually did |
| `grpcurl` | gRPC services |
| Proxy access logs and response flags | Which hop failed (chapter 38) |
| Traces | The path across services (chapter 25) |
| `tcpdump` | Last resort for connection-level problems; avoid capturing sensitive data |

## 13. API reliability at scale (for senior engineers)

| Topic | Guidance |
|---|---|
| API standards | A style guide (naming, errors, pagination, idempotency, versioning) checked automatically with linters such as Spectral |
| Contracts between teams | OpenAPI or Protobuf as the source of truth; compatibility checks in CI; consumer contract tests (chapter 39) |
| Reliability contracts | Published SLOs per API, rate limits, and support expectations; error budgets shared with major consumers |
| Gateways | Consistent authentication, rate limiting, and observability at the edge (chapter 38) |
| Lifecycle | Deprecation policy with minimum notice periods; usage tracking per consumer; brownouts before removal |
| Inventory | A catalog of all APIs and versions with owners, exposure, and data classification |
| Defaults in platforms | Client libraries and templates with timeouts, retries with budgets, idempotency keys, and trace propagation built in |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Occasional 502s from the load balancer | Backend keep-alive timeout shorter than the load balancer's idle timeout; backend restarts; wrong protocol | Align idle timeouts (backend longer than the LB); graceful shutdown; check target protocol |
| 504s at a consistent duration | A timeout at some hop; slow backend | Find each hop's timeout; fix latency; align timeouts outside-in |
| Spike of 499s (nginx) | Clients giving up before responses | Latency problem upstream; check client timeouts |
| Intermittent connection resets | Stale pooled connections; NAT or firewall idle timeouts | Client idle timeout shorter than the next hop; TCP keepalives; retry idempotent requests once |
| 413 or 431 from one environment only | Different size limits on one proxy | Align body and header limits along the path |
| Duplicate orders or payments | Retries of non-idempotent requests | Idempotency keys end to end; disable proxy retries for those routes |
| Wrong client IP in logs or rate limits | Untrusted or missing forwarded headers | Configure trusted proxies; use the address added by the last trusted hop |
| CORS errors in the browser | Missing or wrong CORS headers for that origin, method, or header | Correct server-side CORS configuration; remember CORS is not access control |
| Streaming responses arrive all at once | Proxy response buffering | Disable buffering for streaming routes |
| gRPC load concentrated on one pod | Long-lived HTTP/2 connections with L4 balancing | L7 or client-side load balancing |
| Clients broke after a "compatible" change | Strict deserialization or changed semantics | Contract tests with real consumers; versioning for semantic changes |

## 15. Practice labs

### Lab 1: stale connections (basic)

Run the stale-connection script in section 3. Change the server idle timeout to 3 seconds and confirm the first client now succeeds. Then write a client helper that retries a `GET` once on `RemoteDisconnected` and explain why the same retry would be unsafe for a `POST` without an idempotency key.

### Lab 2: timing breakdown (basic)

Use the `curl -w` command from section 12 against three public sites and against the sample service. Explain each phase and which one dominates for each target.

### Lab 3: token bucket (intermediate)

Run the token bucket script in section 7. Put it in front of the sample service as a small proxy or middleware that returns 429 with `Retry-After`, then write a client that respects `Retry-After` and compare its success rate with a client that retries immediately.

### Lab 4: idempotent order API (intermediate)

Implement `POST /orders` with an `Idempotency-Key` header in a small service with SQLite. Show that retries return the same order, that reusing a key with a different body returns 409, and that concurrent duplicate requests create only one order.

### Lab 5: proxy timeout alignment (intermediate)

Put nginx (or Envoy) in front of the sample service. Configure the proxy's upstream keep-alive and the backend's timeouts so that 502s appear under light, bursty load, then fix them by aligning idle timeouts. Record the configuration before and after.

### Lab 6: an asynchronous export API (advanced)

Implement the export API from section 5: submit with an idempotency key, poll, download, expiry, and cancellation, backed by a durable job table. Document how a proxy should treat each endpoint (timeouts, retries, caching).

### Lab 7: deprecate a version (advanced)

Add `Deprecation`, `Sunset`, and `Link` headers to a v1 endpoint, record usage per client API key, and build a report of remaining v1 consumers. Plan a brownout schedule before removal.

### Lab 8: API standards for an organization (senior)

Write an API style guide covering resource naming, errors (RFC 9457), pagination, idempotency, versioning and deprecation, rate limiting, timeouts and retries for clients, security requirements, and observability. Add automated checks (for example Spectral rules) for three of the rules.

## 16. Interview questions

<details><summary><b>1. (Basic) What is the difference between 502, 503, and 504?</b></summary>

502: a proxy received an invalid response or none (connection refused or reset) from its upstream. 503: the server or proxy cannot handle the request now (overload, no healthy backends, maintenance). 504: a proxy timed out waiting for its upstream. Each tells you which boundary failed, not the root cause.

</details>

<details><summary><b>2. (Basic) Which HTTP methods are idempotent, and why does it matter?</b></summary>

GET, HEAD, OPTIONS, PUT, and DELETE are idempotent by definition; POST and PATCH are not. Idempotent requests can be retried safely after ambiguous failures; non-idempotent ones need idempotency keys to avoid duplicates such as double payments.

</details>

<details><summary><b>3. (Intermediate) Why do intermittent 502s appear behind a load balancer when the backend is healthy?</b></summary>

Usually idle timeout mismatches: the backend closes keep-alive connections sooner than the load balancer expects, and the load balancer reuses a connection the backend just closed. Other causes include backend restarts without graceful shutdown and protocol mismatches. Make each hop's idle timeout shorter than the next hop's.

</details>

<details><summary><b>4. (Intermediate) How do idempotency keys work?</b></summary>

The client generates a unique key per logical operation and sends it with every retry. The server stores the key with the result in the same transaction as the effect, returns the stored result for repeats, and rejects reuse with a different body. Keys are kept for a defined period.

</details>

<details><summary><b>5. (Intermediate) When should a client retry an HTTP request?</b></summary>

For connection failures, 502, 503, and 504 on idempotent requests, and 429 after `Retry-After`, using exponential backoff with jitter, few attempts, a total deadline, and retry budgets. After a read timeout the outcome is unknown, so only idempotent or keyed requests should be retried. Never retry 4xx errors unchanged.

</details>

<details><summary><b>6. (Intermediate) How should a long-running operation be exposed over HTTP?</b></summary>

Accept it with 202 and a durable operation resource (Location header), let clients poll or receive webhooks, support cancellation and expiry, and use idempotency keys on submission. Do not hold HTTP requests open for minutes.

</details>

<details><summary><b>7. (Advanced) What is broken object level authorization?</b></summary>

When an API checks that a caller is authenticated but not that they may access the specific object requested, so changing an ID in the URL exposes other users' data. Every request must check the caller's rights to that particular object and its properties.

</details>

<details><summary><b>8. (Advanced) How do you deprecate an API version safely?</b></summary>

Announce with a timeline and migration guide, signal deprecation in responses (`Deprecation`, `Sunset`, documentation links), measure usage per consumer, contact remaining users, use brownouts to find forgotten clients, and remove only when usage reaches zero or the agreed date passes.

</details>

<details><summary><b>9. (Senior) How do you make API reliability consistent across many teams?</b></summary>

A style guide checked by linters, contracts as code with compatibility checks and consumer tests, platform client libraries with timeouts, retries with budgets, idempotency keys, and tracing built in, gateways for authentication and rate limits, published SLOs per API, a deprecation policy, and an API inventory with owners.

</details>

## 17. Cheat sheet

| Topic | Remember |
|---|---|
| Status codes | 502 bad upstream response, 503 cannot serve now, 504 upstream timeout, 429 slow down |
| Idempotency | GET/PUT/DELETE yes; POST needs idempotency keys |
| Timeouts | Connect, TLS, per try, idle, total deadline; outside-in |
| Idle timeouts | Client < load balancer < backend |
| Retries | Transient failures only, backoff + jitter, deadline, budget, one layer |
| Errors | RFC 9457 problem details + request ID; no internals |
| Long work | 202 + durable operation resource |
| Rate limits | Token bucket; 429 + `Retry-After` |
| Deprecation | `Deprecation` + `Sunset` headers, usage tracking, brownouts |
| Security | Object-level authorization on every request; CORS is not auth |

| Command | Purpose |
|---|---|
| `curl -v URL` | Full exchange with headers and TLS |
| `curl -w '...%{time_starttransfer}...'` | Timing breakdown |
| `curl --resolve HOST:443:IP URL` | Test one backend with the right name |
| `grpcurl -plaintext HOST:PORT list` | Discover gRPC services |

## References

- [RFC 9110: HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 9111: HTTP caching](https://www.rfc-editor.org/rfc/rfc9111)
- [RFC 9114: HTTP/3](https://www.rfc-editor.org/rfc/rfc9114)
- [RFC 9457: Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457)
- [RFC 9745: the Deprecation HTTP response header field](https://www.rfc-editor.org/rfc/rfc9745)
- [RFC 8594: the Sunset HTTP header field](https://www.rfc-editor.org/rfc/rfc8594)
- [OWASP API Security Top 10](https://owasp.org/API-Security/)
- [gRPC core concepts](https://grpc.io/docs/what-is-grpc/core-concepts/)
- [gRPC health checking](https://grpc.io/docs/guides/health-checking/)
- [OpenAPI specification](https://spec.openapis.org/oas/latest.html)

---

[Index](../../README.md) · [← 47 Storage and backup](../47-storage-backup/README.md) · [49 DataOps →](../49-dataops-pipelines/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

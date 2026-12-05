# 25 · Observability architecture and OpenTelemetry

[Index](../../README.md) · [← 24 Policy and governance](../24-policy-security-governance/README.md) · [26 Prometheus and Grafana →](../26-prometheus-grafana/README.md)

> **In short:** Observability is the ability to explain what your systems are doing from the evidence they emit. This chapter explains monitoring versus observability, the signals (metrics, logs, traces, profiles) and what to measure, OpenTelemetry's parts (API, SDK, semantic conventions, OTLP, the Collector), instrumenting code automatically and by hand, context propagation, Collector pipelines and deployment patterns, sampling, cardinality and cost, privacy and security of telemetry, monitoring the monitoring, choosing backends, and designing an observability platform.

**Before you start:** Linux and networking basics (chapters 02 and 03), containers and Kubernetes basics (chapters 07 and 08), and some Python for the labs.  
**Related topics:** [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [27 Logging, tracing, profiling](../27-logging-tracing-profiling/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [41 AI-assisted operations](../41-ai-assisted-operations/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Instrumenting services and deployments |
| SRE | Core | Designing telemetry that shortens diagnosis |
| Platform engineer | Core | Observability as a platform service |

## Contents

- [1. Monitoring and observability](#1-monitoring-and-observability)
- [2. The signals](#2-the-signals)
- [3. What to measure](#3-what-to-measure)
- [4. OpenTelemetry: what it is](#4-opentelemetry-what-it-is)
- [5. Instrumenting applications](#5-instrumenting-applications)
- [6. Context propagation](#6-context-propagation)
- [7. Resource attributes and semantic conventions](#7-resource-attributes-and-semantic-conventions)
- [8. The OpenTelemetry Collector](#8-the-opentelemetry-collector)
- [9. Sampling](#9-sampling)
- [10. Telemetry for queues, jobs, and events](#10-telemetry-for-queues-jobs-and-events)
- [11. Cardinality, volume, and cost](#11-cardinality-volume-and-cost)
- [12. Privacy and security of telemetry](#12-privacy-and-security-of-telemetry)
- [13. Monitoring the monitoring](#13-monitoring-the-monitoring)
- [14. Choosing backends](#14-choosing-backends)
- [15. Designing an observability platform (for senior engineers)](#15-designing-an-observability-platform-for-senior-engineers)
- [16. Troubleshooting guide](#16-troubleshooting-guide)
- [17. Practice labs](#17-practice-labs)
- [18. Interview questions](#18-interview-questions)
- [19. Cheat sheet](#19-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 explain the ideas: what observability is, the signals, and what to measure. Sections 4–7 teach OpenTelemetry: its parts, instrumentation, context propagation, and resources and semantic conventions. Sections 8–10 cover the Collector and sampling. Sections 11–14 cover running telemetry well: cardinality and cost, privacy, monitoring the pipeline, and choosing backends. Section 15 is for senior engineers designing a platform. Sections 16–19 are for practice. Chapters 26 and 27 go deeper into metrics, logs, traces, and profiles.

## 1. Monitoring and observability

| | Monitoring | Observability |
|---|---|---|
| Question | "Is the known thing broken?" | "Why is it behaving like this?", including questions nobody predicted |
| Built from | Checks, thresholds, dashboards for known failure modes | Rich, correlated telemetry you can slice in new ways |
| Example | Alert: error rate above 2% | Explore: errors are only for one tenant, one region, one app version, after a feature flag change |

You need both. Monitoring tells you **that** something is wrong (ideally from the user's point of view); observability helps you find **why**, quickly.

**Start from questions, not tools.** Write down the user journeys (sign in, search, checkout), the service boundaries, and the questions on-call engineers ask during incidents ("Is it us or a dependency?", "Which version?", "Which customers?"). Then design telemetry that answers them. More data does not automatically mean faster diagnosis.

## 2. The signals

| Signal | What it is | Strength | Weakness |
|---|---|---|---|
| **Metrics** | Numbers aggregated over time (request count, latency histogram, memory) | Cheap to store and query; ideal for alerts, trends, SLOs | Lose detail; high-cardinality labels are expensive |
| **Logs** | Timestamped records of events | Rich detail and context; easy to start | Volume and cost; unstructured logs are hard to query |
| **Traces** | The path of one request through services, as a tree of **spans** with timing | Show where time goes and which dependency failed | Need instrumentation and context propagation; usually sampled |
| **Profiles** | Where CPU time, memory allocation, or locks are spent in code | Explain *why* code is slow or expensive | Newer tooling; language-specific |
| Events | Discrete changes: deployments, configuration changes, feature flags, incidents | Explain *what changed* | Often missing; must be recorded deliberately |

**Correlation is the superpower.** A latency spike on a metric dashboard should lead (through **exemplars**) to example traces, and a trace should link to the logs of each span (through shared `trace_id` and `span_id` fields), and to profiles. Consistent identifiers (service name, version, environment, trace ID) across all signals make this possible.

## 3. What to measure

### Frameworks that help

| Framework | For | Measure |
|---|---|---|
| **Four golden signals** | User-facing services | Latency, traffic, errors, saturation |
| **RED** | Request-driven services | Rate, Errors, Duration |
| **USE** | Resources (CPU, disks, queues, connection pools) | Utilization, Saturation, Errors |

### Measure user success, not only machine health

A service can be "up" (process running, health check passing) while users fail. The sample application in this guide shows this: `/healthz` stays healthy while `/work` fails one request in ten. Measure the **user path**: the share of checkout requests that succeed fast enough is a better signal than CPU usage.

### A question-to-signal map for the sample service

| Question during an incident | Signal |
|---|---|
| Are users failing? How many? | Request rate and error ratio per route (metrics) |
| Is it slow for everyone or a few? | Latency histogram percentiles (metrics) |
| Which dependency is slow? | Traces with spans for database and HTTP calls |
| What error did the user see? | Structured logs with `trace_id` |
| Did something change? | Deployment and configuration events, `service.version` on all telemetry |
| Are we running out of something? | Saturation metrics: connection pool usage, queue depth, CPU throttling |

## 4. OpenTelemetry: what it is

**OpenTelemetry (OTel)** is a vendor-neutral, open-source standard and toolset (a CNCF project) for generating, collecting, and exporting telemetry. It is **not** a storage or query backend: you send its data to backends such as Prometheus, Jaeger, Grafana Tempo and Loki, Elasticsearch, or commercial services.

| Part | Role |
|---|---|
| **API** | What instrumentation code calls (create spans, record metrics); safe to use in libraries |
| **SDK** | The implementation configured by the application: sampling, processing, exporting |
| **Instrumentation libraries** | Ready-made instrumentation for frameworks and clients (HTTP servers and clients, database drivers, messaging) |
| **Automatic (zero-code) instrumentation** | Agents or launchers that instrument common libraries without code changes |
| **Semantic conventions** | Standard names for attributes (`http.request.method`, `http.response.status_code`, `service.name`) so data from different services and vendors lines up |
| **OTLP** | The OpenTelemetry Protocol for sending telemetry (gRPC on port 4317, HTTP on 4318) |
| **Collector** | A standalone service that receives, processes, and exports telemetry |
| **Kubernetes Operator** | Manages Collectors and injects auto-instrumentation into pods |

**Maturity is per component.** The specification lists traces, metrics, and logs separately, and profiles are newer. Each language SDK, Collector component, and semantic convention group has its own stability status. Check the parts you actually use instead of calling the whole ecosystem "stable".

## 5. Instrumenting applications

### Automatic instrumentation first

It gives broad coverage quickly: incoming and outgoing HTTP, database calls, messaging.

```bash
# Python example
pip install opentelemetry-distro opentelemetry-exporter-otlp
opentelemetry-bootstrap -a install        # installs instrumentation for libraries it finds
OTEL_SERVICE_NAME=shop-api \
OTEL_RESOURCE_ATTRIBUTES=service.version=1.4.2,deployment.environment.name=prod \
OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4318 \
OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf \
opentelemetry-instrument python app.py
```

Java, .NET, Node.js, Python, PHP, and Go (with eBPF-based options) have zero-code approaches. In Kubernetes, the OpenTelemetry Operator can inject them with a pod annotation (for example `instrumentation.opentelemetry.io/inject-python: "true"`) after you create an `Instrumentation` resource.

### Manual instrumentation for what matters to the business

Automatic instrumentation sees HTTP and SQL, not "checkout" or "payment authorized". Add spans and attributes for important business operations:

```python
"""Manual OpenTelemetry instrumentation: a span per operation, attributes, events, errors, and propagation.
Requires: pip install opentelemetry-sdk"""
import time
from opentelemetry import trace, propagate
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.trace import Status, StatusCode

# 1. Identify the service once, with resource attributes (semantic conventions)
resource = Resource.create({
    "service.name": "shop-api",
    "service.version": "1.4.2",
    "deployment.environment.name": "dev",
})
provider = TracerProvider(resource=resource)
provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))   # use an OTLP exporter in real systems
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("shop.checkout")

def charge_card(order_id: str, amount_cents: int) -> None:
    with tracer.start_as_current_span("charge_card") as span:
        span.set_attribute("shop.order.id", order_id)          # your own attributes: namespaced, low risk
        span.set_attribute("shop.payment.amount_cents", amount_cents)
        time.sleep(0.02)
        if amount_cents > 100_000:
            raise ValueError("amount above limit")

def checkout(order_id: str, amount_cents: int) -> dict:
    with tracer.start_as_current_span("checkout") as span:
        span.add_event("cart.validated", {"shop.cart.items": 3})
        try:
            charge_card(order_id, amount_cents)
        except ValueError as err:
            span.record_exception(err)
            span.set_status(Status(StatusCode.ERROR, str(err)))
        headers = {}
        propagate.inject(headers)          # what an HTTP client would send to the next service
        return headers

headers = checkout("A1B2", 4999)
checkout("C3D4", 250_000)
print("outgoing headers:", headers)
provider.shutdown()                        # flush the batch processor before exit
```

**Span design guidance:**
- Name spans after the **operation** (`checkout`, `GET /orders/{id}`), not the specific values (`GET /orders/123`), so names stay low-cardinality.
- Put details in **attributes**; namespace your own (`shop.order.id`).
- Record errors with `record_exception` and an `ERROR` status; do not mark expected outcomes (a 404 for a missing item) as errors unless they are failures for your service.
- Use **events** for points in time inside a span ("cart validated", "retry scheduled").
- Use **span kinds**: `SERVER` for incoming requests, `CLIENT` for outgoing calls, `PRODUCER` and `CONSUMER` for messaging, `INTERNAL` otherwise.

### Metrics and logs from OpenTelemetry

The same SDK provides **metrics** (counters, histograms, gauges, up-down counters) and a **logs bridge** that attaches trace context to records from existing logging libraries. Many teams keep Prometheus client libraries for metrics (chapter 26) and use OpenTelemetry for traces first; both can coexist, and the Collector can translate between them.

## 6. Context propagation

**What it is.** Passing the trace identity from one service to the next, so spans in different processes join one trace.

The **W3C Trace Context** standard uses the `traceparent` header:

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
             │  │                                │                └ flags (01 = sampled)
             │  │                                └ parent span ID (16 hex characters)
             │  └ trace ID (32 hex characters)
             └ version
```

Recent SDKs may print the flags as `03`: the extra bit (from Level 2 of the standard) says the trace ID was generated randomly. An optional `tracestate` header carries vendor-specific data, and the **`baggage`** header carries key-value pairs to downstream services.

| Where context must travel | How |
|---|---|
| HTTP and gRPC | Headers, handled by instrumentation libraries |
| Message queues and streams | Message headers or attributes; consumers continue the trace (or link to it) |
| Background jobs and thread pools | Pass the context object explicitly when scheduling work |
| Proxies, gateways, and meshes | Must forward (not strip) trace headers |
| Batch processing | **Span links** connect one batch span to the many traces that produced its inputs |

**Common reasons traces break:** a proxy strips headers, a custom HTTP client is not instrumented, work moves to another thread without its context, a message queue client does not propagate headers, services use different propagation formats (configure `OTEL_PROPAGATORS=tracecontext,baggage` consistently), or header names are compared case-sensitively.

**Baggage is not a safe place for secrets or personal data.** It is sent to every downstream service, including third parties, and can be forged by callers. Treat incoming baggage as untrusted input, and do not propagate it across trust boundaries without filtering.

## 7. Resource attributes and semantic conventions

**Resource attributes** describe the entity producing telemetry and should be on **every** signal:

| Attribute | Example | Why |
|---|---|---|
| `service.name` | `shop-api` | The most important attribute: groups all telemetry of a service |
| `service.version` | `1.4.2` or a commit SHA | "Did the new version cause this?" |
| `deployment.environment.name` | `prod` | Separate environments in shared backends |
| `service.namespace`, `service.instance.id` | `shop`, pod name | Team grouping; distinguishing instances |
| Cloud and Kubernetes attributes | `cloud.region`, `k8s.namespace.name`, `k8s.pod.name` | Where it runs; added automatically by resource detectors and the Collector |

**Semantic conventions** give standard names to common attributes: HTTP (`http.request.method`, `http.route`, `http.response.status_code`, `url.path`), databases (`db.system.name`, `db.operation.name`), messaging, RPC, errors (`error.type`), and more. Using them means dashboards, queries, and vendor features work across services. Conventions evolve; pin the version your instrumentation emits and plan migrations when names change.

## 8. The OpenTelemetry Collector

The Collector receives telemetry, processes it, and exports it. It decouples applications from backends: you can change vendors, add scrubbing, or adjust sampling without redeploying every service.

### Pipeline building blocks

| Component | Role | Examples |
|---|---|---|
| **Receivers** | Accept or pull data | `otlp`, `prometheus` (scraping), `filelog`, `hostmetrics`, `k8s_cluster` |
| **Processors** | Transform data in the pipeline | `memory_limiter`, `batch`, `k8sattributes`, `resourcedetection`, `attributes`, `filter`, `transform`, `tail_sampling` |
| **Exporters** | Send data out | `otlp`, `otlphttp`, `prometheusremotewrite`, `debug` |
| **Connectors** | Connect pipelines, often producing one signal from another | `spanmetrics` (request metrics from spans), `routing` |
| **Extensions** | Supporting features | `health_check`, `file_storage` (persistent queues), authentication |

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  memory_limiter:                 # first: protect the Collector from running out of memory
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 20
  k8sattributes: {}               # add pod, namespace, and workload names
  attributes/scrub:               # remove or hash sensitive attributes before export
    actions:
      - key: http.request.header.authorization
        action: delete
      - key: user.email
        action: hash
  batch:
    send_batch_size: 8192
    timeout: 5s

exporters:
  otlp/gateway:
    endpoint: otel-gateway.observability.svc:4317
    sending_queue:
      enabled: true
      queue_size: 5000
      storage: file_storage       # survive Collector restarts
    retry_on_failure:
      enabled: true
      max_elapsed_time: 300s

extensions:
  health_check: {}
  file_storage:
    directory: /var/lib/otelcol/queue

service:
  extensions: [health_check, file_storage]
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, k8sattributes, attributes/scrub, batch]
      exporters: [otlp/gateway]
    metrics:
      receivers: [otlp]
      processors: [memory_limiter, k8sattributes, batch]
      exporters: [otlp/gateway]
    logs:
      receivers: [otlp]
      processors: [memory_limiter, k8sattributes, attributes/scrub, batch]
      exporters: [otlp/gateway]
```

Order processors deliberately: `memory_limiter` first, enrichment and scrubbing next, batching last. Newer Collector versions can also batch inside exporters' sending queues. Use the **contrib** distribution (or build your own with the Collector builder, `ocb`) for components beyond the core set, and include only what you need.

### Deployment patterns

```mermaid
flowchart LR
  subgraph Nodes[Each node or pod]
    APP[Applications] --> AG[Agent Collector: DaemonSet or sidecar]
  end
  AG --> GW[Gateway Collectors: Deployment behind a load balancer]
  GW --> M[Metrics backend]
  GW --> T[Traces backend]
  GW --> L[Logs backend]
```

| Pattern | What runs where | Good for |
|---|---|---|
| **Agent** (DaemonSet or sidecar) | A Collector on each node or beside each pod | Low-latency local export, host metrics, log files, adding node and pod metadata |
| **Gateway** (Deployment) | A central pool of Collectors | Central policy (scrubbing, sampling, routing), credentials to backends in one place, tail sampling |
| Agent plus gateway | Both | Most production setups |
| Direct export | Applications send straight to a backend | Small systems; less control |

**Reliability trade-offs:** batching improves efficiency but adds delay and in-memory data that can be lost; queues and retries tolerate short backend outages; persistent queues survive restarts but not disk loss or very long outages; bounded limits keep telemetry from consuming all resources. **Telemetry must never block the application**: SDKs should drop data rather than stall requests when the Collector is unavailable.

## 9. Sampling

Storing every trace of a busy service is expensive and rarely useful. **Sampling** keeps a representative or interesting subset.

| Type | How | Strengths | Weaknesses |
|---|---|---|---|
| **Head sampling** | Decide at the start of the trace (for example keep 10%), and propagate the decision in the `sampled` flag | Cheap, simple, consistent across services | Cannot know in advance which traces will be slow or fail |
| **Tail sampling** | Buffer complete traces in the Collector and decide afterward (keep all errors, all slow traces, a small share of the rest) | Keeps the interesting traces | Needs memory, a waiting period, and all spans of a trace routed to the same Collector |

```bash
# Head sampling in the SDK: keep 10% of new traces, follow the parent's decision otherwise
OTEL_TRACES_SAMPLER=parentbased_traceidratio
OTEL_TRACES_SAMPLER_ARG=0.1
```

```yaml
processors:
  tail_sampling:
    decision_wait: 10s
    num_traces: 50000
    policies:
      - name: keep-errors
        type: status_code
        status_code: {status_codes: [ERROR]}
      - name: keep-slow
        type: latency
        latency: {threshold_ms: 1000}
      - name: sample-the-rest
        type: probabilistic
        probabilistic: {sampling_percentage: 5}
```

For tail sampling across several gateway Collectors, put a first layer with the **`loadbalancing` exporter** (routing by trace ID) in front, so every span of a trace reaches the same sampling Collector.

**Sampling biases what you can conclude.** Compute rates, error ratios, and SLOs from **unsampled metrics** (application metrics, or the `spanmetrics` connector applied *before* sampling), and use sampled traces for examples and diagnosis.

## 10. Telemetry for queues, jobs, and events

- **Producers and consumers**: create `PRODUCER` and `CONSUMER` spans; propagate context in message headers; for batches, use span links.
- **Queue health**: measure depth, age of the oldest message, processing rate, and dead-letter counts (chapter 33).
- **Scheduled jobs**: emit start, success, and failure events plus a "last success time" metric, and alert when a job has not succeeded within its expected interval (absence of success is the signal).
- **Change events**: send deployments, feature-flag changes, and configuration changes to your observability tools as annotations or events. "What changed?" is the first question in most incidents.

## 11. Cardinality, volume, and cost

**Cardinality** is the number of unique combinations of label (attribute) values. In metrics, every combination is a separate time series:

| Labels on `http_requests_total` | Series |
|---|---|
| `route` (20) × `status` (5) × `method` (4) | 400 |
| …plus `pod` (50) | 20,000 |
| …plus `user_id` (1,000,000) | 20 billion: the backend falls over |

**Rules:**
- Never use unbounded values (user IDs, emails, request IDs, full URLs with IDs, timestamps) as **metric** labels. Put them in traces and logs, which handle high cardinality better (at a cost).
- Set **budgets** per team or service: active series, log gigabytes per day, spans per second, and retention.
- Reduce volume at the source and in the Collector: drop debug logs in production, filter health-check spans, aggregate where detail adds nothing.
- Keep **short retention** for raw, detailed data and longer retention for aggregates and SLO data.
- Show teams what their telemetry costs; unexplained growth is a signal in itself.

## 12. Privacy and security of telemetry

Telemetry often contains more sensitive data than people expect: user identifiers, emails, IP addresses, tokens in URLs or headers, SQL with literal values, request bodies.

| Practice | How |
|---|---|
| Do not collect what you do not need | Avoid logging bodies and full headers; use allowlists of attributes |
| Scrub before export | Collector processors that delete, hash, or redact attributes; SDK-level filters |
| Watch for secrets | Authorization headers, API keys in query strings, connection strings in errors |
| Control access | Telemetry backends need role-based access; production logs are sensitive data |
| Retention and deletion | Retain only as long as needed; plan how to honor deletion requests |
| Secure transport | TLS and authentication between SDKs, Collectors, and backends |
| Treat incoming context as untrusted | Do not trust baggage or trace headers from the internet for decisions |

## 13. Monitoring the monitoring

A quiet dashboard can mean a healthy service **or** a broken telemetry path. Monitor the pipeline itself:

| Signal | Why |
|---|---|
| Collector exporter send failures and retries | The backend is rejecting or unreachable |
| Queue size compared with capacity | Data will be dropped soon |
| Data refused or dropped by receivers and the memory limiter | The Collector is overloaded |
| Collector CPU, memory, restarts | Capacity of the pipeline |
| Prometheus scrape failures (`up == 0`) | Targets not being collected (chapter 26) |
| End-to-end delay (time from event to queryable) | Stale data misleads during incidents |
| Clock synchronization on hosts | Wrong timestamps break correlation |
| "Heartbeat" or synthetic signals expected every minute | Absence detection |

Where possible, alert on pipeline health through a **separate path** (a different backend or a simple external check), so the failure of the observability system does not silence its own alarms. Test it: stop the backend in a staging environment and confirm that you notice and that applications are unaffected.

## 14. Choosing backends

| Signal | Common open-source options | Notes |
|---|---|---|
| Metrics | Prometheus; Thanos, Grafana Mimir, or VictoriaMetrics for scale and long retention | Chapter 26 |
| Logs | Grafana Loki, OpenSearch or Elasticsearch, ClickHouse-based stores | Chapter 27 |
| Traces | Jaeger (its current major version is built on the OpenTelemetry Collector), Grafana Tempo, Zipkin | Chapter 27 |
| Profiles | Grafana Pyroscope, Parca | Chapter 27 |
| Visualization | Grafana | Dashboards across many backends |
| All-in-one | SigNoz, Uptrace, and others | Simpler start, one system to run |

Commercial services (Datadog, New Relic, Honeycomb, Dynatrace, Grafana Cloud, Splunk, Elastic Cloud, and the cloud providers' own tools) trade cost for less operational work and richer features.

**Decision factors:** volume and cost model (per host, per gigabyte, per series), query capabilities you need (high-cardinality exploration, SQL, PromQL), retention and data residency, who will operate it, and lock-in. Sending everything through OpenTelemetry and the Collector keeps the option to change backends later.

## 15. Designing an observability platform (for senior engineers)

| Topic | Guidance |
|---|---|
| Paved road | Service templates with OpenTelemetry configured: resource attributes, propagation, exporters to the local agent, standard metrics and log format, dashboards and alerts generated from the service definition |
| Conventions | A short, published convention: required resource attributes, attribute naming, log fields, metric naming, span naming; linting in CI where possible |
| Pipeline | Agents on every node, gateways per region or cluster, scrubbing and routing at the gateway, tail sampling where justified, and backends chosen per signal |
| Tenancy and access | Separate tenants or projects per team or data classification; role-based access; audit of production log access |
| Budgets | Per-team budgets for series, logs, and spans, with dashboards and automated alerts on growth; chargeback or showback |
| Reliability | SLOs for the observability platform itself (ingestion delay, query availability), meta-monitoring through an independent path, game days |
| Adoption | Start with the most critical user journeys; measure time to detect and time to diagnose in incidents; remove dashboards and alerts nobody uses |
| Migration | Move to OpenTelemetry incrementally: Collector first (accepting existing formats), then SDKs service by service, keeping both paths during the transition |

**"We have dashboards, so why was diagnosis slow?"** Typical answers: dashboards show infrastructure, not user journeys; missing dimensions (version, tenant, region); broken correlation between signals; sampling hid the failing requests; stale or missing data no one noticed; and unclear ownership of services and telemetry.

## 16. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| No telemetry arrives from a service | Wrong endpoint or protocol (gRPC on 4317 versus HTTP on 4318), network policy, TLS mismatch | Check `OTEL_EXPORTER_OTLP_ENDPOINT` and `..._PROTOCOL`; test connectivity; read SDK debug logs |
| Spans from two services do not connect | Context not propagated (stripped headers, uninstrumented client, thread hop, mismatched propagators) | Check `traceparent` on the wire; configure the same propagators; propagate context across threads and messages |
| Service shows as `unknown_service` | `service.name` not set | Set `OTEL_SERVICE_NAME` or resource attributes |
| Traces missing for errors | Head sampling dropped them | Tail sampling for errors, or keep error metrics and logs unsampled |
| Collector restarts or drops data under load | Memory limit reached; no `memory_limiter`; exporter backpressure | Add `memory_limiter` first; scale gateways; tune batch and queue sizes |
| Backend bills or storage explode | High-cardinality attributes, verbose logs, no sampling | Budgets, label hygiene, filtering in the Collector, sampling |
| Metric names or attributes changed after an upgrade | Semantic convention changes in instrumentation libraries | Pin versions; read migration notes; update dashboards and alerts |
| Personal data found in traces | Auto-instrumentation captured URLs, headers, or SQL values | Scrub in the Collector; configure instrumentation to drop sensitive fields |
| Timestamps out of order across services | Clock drift | Fix time synchronization (NTP or chrony) on hosts |

## 17. Practice labs

### Lab 1: your first instrumented code (basic)

Install the SDK (`pip install opentelemetry-sdk`) and run the manual instrumentation example from section 5. In the console output, find the two traces, the parent-child relationship between `checkout` and `charge_card`, the event, and the error status with the recorded exception. Explain each field of the printed `traceparent` header.

### Lab 2: questions before signals (basic)

For the sample service from [Project 1](../../projects/01-local-service/README.md), write the five questions an on-call engineer would ask during an outage of `/work`, and for each, the signal, the exact metric or attribute, and the dashboard panel or query that answers it. Compare with what the service emits today (`/metrics`).

### Lab 3: context propagation between two services (intermediate)

This script runs a tiny downstream HTTP service and a caller in one process, records spans in memory, and shows what happens with and without propagation:

```python
"""Context propagation between two services over HTTP, using only the OpenTelemetry SDK and the standard library.
Requires: pip install opentelemetry-sdk"""
import threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from opentelemetry import trace, propagate
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind

exporter = InMemorySpanExporter()              # keep spans in memory so we can inspect them
provider = TracerProvider(resource=Resource.create({"service.name": "lab"}))
provider.add_span_processor(SimpleSpanProcessor(exporter))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("propagation-lab")

class Inventory(BaseHTTPRequestHandler):
    """The downstream service: continues the caller's trace if a traceparent header arrives."""
    def do_GET(self):
        carrier = {k.lower(): v for k, v in self.headers.items()}   # header names are case-insensitive
        ctx = propagate.extract(carrier)                        # read traceparent (and baggage)
        with tracer.start_as_current_span("GET /stock", context=ctx, kind=SpanKind.SERVER):
            time.sleep(0.01)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")
    def log_message(self, *args):
        pass

server = HTTPServer(("127.0.0.1", 0), Inventory)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/stock"

def call(propagate_context: bool):
    with tracer.start_as_current_span("checkout", kind=SpanKind.SERVER):
        with tracer.start_as_current_span("GET inventory", kind=SpanKind.CLIENT):
            headers = {}
            if propagate_context:
                propagate.inject(headers)                      # adds the traceparent header
            urllib.request.urlopen(urllib.request.Request(url, headers=headers)).read()

for flag in (True, False):
    exporter.clear()
    call(flag)
    spans = exporter.get_finished_spans()
    trace_ids = {format(s.context.trace_id, "032x") for s in spans}
    print(f"propagation={'on ' if flag else 'off'}: {len(spans)} spans in {len(trace_ids)} trace(s)")
    for s in sorted(spans, key=lambda s: s.start_time):
        parent = format(s.parent.span_id, "016x") if s.parent else "-"
        print(f"   {s.name:15} trace={format(s.context.trace_id, '032x')[:8]}... parent={parent}")
server.shutdown()
```

Expected: with propagation, three spans in **one** trace (the server span's parent is the client span); without it, the downstream span starts a separate trace. Then remove the `.lower()` in the handler and run again: the lookup of `traceparent` fails because `urllib` sends `Traceparent`. Header names are case-insensitive, and code that forgets this breaks traces.

### Lab 4: run a Collector locally (intermediate)

Run the OpenTelemetry Collector (contrib distribution, pinned by digest) with Docker, using a configuration with an `otlp` receiver, a `batch` processor, and the `debug` exporter (`verbosity: detailed`). Install `opentelemetry-exporter-otlp`, change Lab 1 to export with `OTLPSpanExporter` to `http://localhost:4318/v1/traces`, and watch the spans appear in the Collector's logs. Add the `attributes/scrub` processor from section 8 and confirm the attribute is hashed.

### Lab 5: tail sampling decisions (advanced)

Extend the Lab 4 Collector with the `tail_sampling` processor from section 9. Generate 200 traces from a script where 5% fail and 5% are slow (sleep over one second). Count how many traces of each kind reach the debug exporter, and explain why the probabilistic policy alone would usually miss most failures.

### Lab 6: unsampled metrics from spans (advanced)

Add the `spanmetrics` connector to the Lab 4 Collector (traces pipeline exporting to the connector, metrics pipeline receiving from it, exported to Prometheus or the debug exporter). Confirm that request counts and latency histograms stay correct even when the traces pipeline samples heavily.

### Lab 7: break the pipeline on purpose (advanced)

With an application, an agent Collector, and a gateway, stop the gateway for five minutes while generating traffic. Watch the agent's queue grow, check whether the application stays healthy, and measure how much data arrives after the gateway returns. Then design an alert on pipeline health that would still fire if the whole observability backend were down.

### Lab 8: an observability platform proposal (senior)

Write a two-page proposal for a company of 60 services: conventions, SDK and Collector topology, backends per signal, sampling strategy, budgets and cost reporting, access control and scrubbing, meta-monitoring, and a migration plan from today's mix of agents. Include how you would measure success after six months.

## 18. Interview questions

<details><summary><b>1. (Basic) What is the difference between monitoring and observability?</b></summary>

Monitoring checks known conditions and alerts when they break. Observability is the ability to understand any behavior, including unexpected ones, from rich, correlated telemetry. Monitoring tells you that something is wrong; observability helps you find why.

</details>

<details><summary><b>2. (Basic) Name the main telemetry signals and what each is good for.</b></summary>

Metrics for cheap aggregates, alerts, and trends; logs for detailed event records; traces for following a request across services and seeing where time goes; profiles for where code spends CPU and memory. Events such as deployments explain what changed. They work best correlated through shared identifiers.

</details>

<details><summary><b>3. (Basic) What are the golden signals, RED, and USE?</b></summary>

Golden signals: latency, traffic, errors, saturation for user-facing services. RED: rate, errors, duration for request-driven services. USE: utilization, saturation, errors for resources such as CPU, disks, and pools.

</details>

<details><summary><b>4. (Basic) What is OpenTelemetry, and what is it not?</b></summary>

A vendor-neutral standard and toolkit: APIs, SDKs, instrumentation, semantic conventions, the OTLP protocol, and the Collector. It is not a storage or query backend; telemetry is exported to backends of your choice.

</details>

<details><summary><b>5. (Intermediate) How does context propagation work, and why do traces break?</b></summary>

The caller injects trace context (the W3C `traceparent` header with trace ID, parent span ID, and flags) into outgoing requests or messages; the callee extracts it and creates child spans. Traces break when proxies strip headers, clients are not instrumented, context is lost across threads or queues, services use different propagators, or carriers mishandle header case.

</details>

<details><summary><b>6. (Intermediate) Why run an OpenTelemetry Collector instead of exporting directly to a backend?</b></summary>

It decouples applications from backends, centralizes scrubbing, enrichment, sampling, batching, retries, and routing, keeps backend credentials out of applications, and lets you change or add backends without redeploying services.

</details>

<details><summary><b>7. (Intermediate) Head sampling or tail sampling?</b></summary>

Head sampling decides at the start of a trace: cheap and consistent, but blind to which traces will be slow or fail. Tail sampling decides after the trace completes, keeping errors and slow traces, but needs buffering and routing all spans of a trace to the same Collector. Compute SLOs and rates from unsampled metrics either way.

</details>

<details><summary><b>8. (Intermediate) What is cardinality, and why does it matter?</b></summary>

The number of unique label value combinations; each is a separate metric time series. Unbounded labels such as user IDs or request IDs create millions of series, overwhelming backends and costs. Keep metric labels bounded and put high-cardinality details in traces and logs.

</details>

<details><summary><b>9. (Advanced) We have dashboards, so why was diagnosis slow?</b></summary>

Dashboards often show infrastructure rather than user journeys, lack key dimensions (version, tenant, region), and do not link to traces and logs. Sampling may have hidden failing requests, data may have been stale or missing without anyone noticing, and service and telemetry ownership may be unclear.

</details>

<details><summary><b>10. (Advanced) How do you keep sensitive data out of telemetry?</b></summary>

Collect only what is needed (attribute allowlists, no bodies or full headers), scrub at the SDK and Collector (delete, hash, redact), watch for tokens and personal data in URLs and SQL, control access to backends, set retention limits, and treat baggage and incoming trace headers as untrusted.

</details>

<details><summary><b>11. (Advanced) How do you monitor the observability pipeline itself?</b></summary>

Track exporter failures, queue usage, dropped or refused data, Collector resources, scrape failures, end-to-end delay, and clock synchronization, and use heartbeat signals to detect absence. Alert through an independent path, and test what happens when the backend is unavailable, including that applications are unaffected.

</details>

<details><summary><b>12. (Advanced) How should telemetry behave when the backend is down?</b></summary>

It must not harm the application: SDKs buffer a little and then drop data rather than block requests. Collectors queue (optionally on disk) and retry within limits, protected by memory limiters. Data loss during long outages is acceptable; application outages caused by telemetry are not.

</details>

<details><summary><b>13. (Senior) How would you introduce OpenTelemetry into an organization with mixed existing agents?</b></summary>

Deploy Collectors first, accepting existing formats and exporting to current backends; publish conventions and a paved-road SDK setup; migrate services incrementally starting with critical journeys; run old and new paths in parallel while validating data; then retire old agents. Measure diagnosis time and cost along the way.

</details>

<details><summary><b>14. (Senior) How do you control observability costs without losing visibility?</b></summary>

Set per-team budgets and show costs; enforce label hygiene; drop low-value data at the source or Collector; sample traces with tail policies that keep errors and slow requests; derive unsampled metrics from spans; use tiered retention; and review telemetry that nobody queries.

</details>

## 19. Cheat sheet

| Setting | Meaning |
|---|---|
| `OTEL_SERVICE_NAME` | The service name on all telemetry |
| `OTEL_RESOURCE_ATTRIBUTES` | Extra resource attributes, for example `service.version=1.4.2,deployment.environment.name=prod` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Where to send data (gRPC 4317, HTTP 4318) |
| `OTEL_EXPORTER_OTLP_PROTOCOL` | `grpc` or `http/protobuf` |
| `OTEL_TRACES_SAMPLER` / `..._ARG` | For example `parentbased_traceidratio` and `0.1` |
| `OTEL_PROPAGATORS` | For example `tracecontext,baggage` |

| Idea | Remember |
|---|---|
| Start from questions | User journeys and incident questions decide telemetry |
| Correlate | Same `service.name`, version, and trace IDs across signals |
| Span names | Operations, not values |
| Propagation | `traceparent`; forward headers; carry context across threads and queues |
| Collector order | `memory_limiter` first, scrub and enrich, `batch` last |
| Sampling | SLOs from unsampled metrics; tail sampling keeps errors and slow traces |
| Cardinality | No unbounded metric labels |
| Privacy | Scrub before export; baggage is not for secrets |
| Meta-monitoring | A quiet dashboard may be a broken pipeline |

## References

- [OpenTelemetry concepts](https://opentelemetry.io/docs/concepts/)
- [OpenTelemetry specification status](https://opentelemetry.io/docs/specs/status/)
- [OpenTelemetry semantic conventions](https://opentelemetry.io/docs/specs/semconv/)
- [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/)
- [Collector resiliency](https://opentelemetry.io/docs/collector/resiliency/)
- [Collector deployment patterns](https://opentelemetry.io/docs/collector/deployment/)
- [Sampling concepts](https://opentelemetry.io/docs/concepts/sampling/)
- [OpenTelemetry Operator for Kubernetes](https://opentelemetry.io/docs/platforms/kubernetes/operator/)
- [SDK environment variables](https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)
- [W3C Baggage](https://www.w3.org/TR/baggage/)
- [Google SRE book: monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

---

[Index](../../README.md) · [← 24 Policy and governance](../24-policy-security-governance/README.md) · [26 Prometheus and Grafana →](../26-prometheus-grafana/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

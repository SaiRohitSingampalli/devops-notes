# 26 · Metrics, PromQL, Prometheus, and Grafana

[Index](../../README.md) · [← 25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [27 Logging, tracing, profiling →](../27-logging-tracing-profiling/README.md)

> **In short:** Prometheus collects and stores metrics, PromQL queries them, Alertmanager routes alerts, and Grafana turns them into dashboards. This chapter teaches metric types and naming, instrumenting code, scraping and relabeling, PromQL from selectors to histograms, a query cookbook, recording and alerting rules with tests, Alertmanager routing, running Prometheus reliably at scale, Kubernetes monitoring, Grafana dashboards as code, and designing a metrics platform.

**Before you start:** Observability concepts (chapter 25), Kubernetes basics (chapter 08), and YAML. The labs use Docker Compose (Project 5), Python, and optionally a kind cluster.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [09 Kubernetes production](../09-kubernetes-production/README.md) · [25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [27 Logging, tracing, profiling](../27-logging-tracing-profiling/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Metrics, dashboards, and alerts for your services |
| SRE | Core | PromQL, alert quality, and SLO queries |
| Platform engineer | Core | Running metrics infrastructure at scale |

## Contents

- [1. Metrics: types, names, and labels](#1-metrics-types-names-and-labels)
- [2. Instrumenting code](#2-instrumenting-code)
- [3. Exporters: metrics for things you did not write](#3-exporters-metrics-for-things-you-did-not-write)
- [4. How Prometheus works](#4-how-prometheus-works)
- [5. Scraping and relabeling](#5-scraping-and-relabeling)
- [6. PromQL fundamentals](#6-promql-fundamentals)
- [7. A query cookbook](#7-a-query-cookbook)
- [8. Histograms and percentiles](#8-histograms-and-percentiles)
- [9. Recording rules](#9-recording-rules)
- [10. Alerting rules](#10-alerting-rules)
- [11. Alertmanager](#11-alertmanager)
- [12. Operating Prometheus](#12-operating-prometheus)
- [13. Monitoring Kubernetes](#13-monitoring-kubernetes)
- [14. Grafana](#14-grafana)
- [15. Designing a metrics platform (for senior engineers)](#15-designing-a-metrics-platform-for-senior-engineers)
- [16. Troubleshooting guide](#16-troubleshooting-guide)
- [17. Practice labs](#17-practice-labs)
- [18. Interview questions](#18-interview-questions)
- [19. Cheat sheet](#19-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 teach metrics themselves: types, naming, labels, and instrumenting code. Sections 4–5 cover how Prometheus collects data. Sections 6–8 teach PromQL, a cookbook, and histograms. Sections 9–11 cover recording rules, alerting rules, and Alertmanager. Sections 12–14 cover operating Prometheus, Kubernetes monitoring, and Grafana. Section 15 is for senior engineers. Sections 16–19 are for practice.

## 1. Metrics: types, names, and labels

### A time series

A **time series** is identified by a metric **name** and a set of **labels**, and holds samples (a timestamp and a number):

```text
shop_http_requests_total{route="/checkout", status="200", instance="10.0.1.7:8080"}  →  (t1, 1027), (t2, 1031), ...
```

Every unique combination of name and label values is a separate series. That is why labels must be **bounded** (section 1, labels).

### The four metric types

| Type | Meaning | Example | Query with |
|---|---|---|---|
| **Counter** | Only goes up (resets to zero on restart) | Requests served, errors, bytes sent | `rate()` / `increase()` |
| **Gauge** | Goes up and down | Memory in use, queue depth, in-flight requests, temperature | The value itself, `avg_over_time()`, `max_over_time()` |
| **Histogram** | Counts observations in buckets, plus their sum and count | Request durations, response sizes | `histogram_quantile()`, bucket ratios |
| **Summary** | Quantiles computed inside the application | Client-side p99 | Read directly; **cannot be aggregated** across instances |

Prefer **histograms** over summaries for anything you need to aggregate (all instances of a service), which is almost everything. Prometheus also supports **native histograms**: a newer, more precise representation with automatic buckets. Use them only when every part of your pipeline (client library, Prometheus, long-term storage, dashboards) supports them.

### Naming

| Rule | Example |
|---|---|
| `snake_case`, a namespace prefix for your application | `shop_http_requests_total` |
| Counters end in `_total` | `shop_orders_created_total` |
| Units in the name, in **base units** | `_seconds` (not milliseconds), `_bytes`, `_ratio` |
| One metric, one meaning; differences go in labels | `http_requests_total{status="500"}`, not `http_500_errors_total` |
| No label names inside the metric name | Not `requests_by_route_total` |

### Labels

Good labels are **bounded dimensions you will aggregate or filter by**: `route` (the template `/orders/{id}`, not the raw path), `status`, `method`, `region`, `version`.

Bad labels are **unbounded**: user IDs, emails, request IDs, raw URLs, session IDs, timestamps, full error messages. Each new value creates a new series; a busy service can create millions, exhausting Prometheus memory and your budget. Put those details in logs and traces (chapter 27).

**Estimate before you instrument:** series = product of the number of values of each label. 20 routes × 5 status codes × 4 methods × 30 pods = 12,000 series for one metric, before histogram buckets multiply it again (each bucket is a series).

## 2. Instrumenting code

Use the official client library for your language. A Python example:

```python
"""Instrument a function with the Prometheus Python client and print the exposition format.
Requires: pip install prometheus-client"""
import random, time
from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram, generate_latest

registry = CollectorRegistry()
REQUESTS = Counter("shop_http_requests", "Completed HTTP requests.",
                   ["route", "status"], registry=registry)          # exposed as shop_http_requests_total
LATENCY = Histogram("shop_http_request_duration_seconds", "Request duration.",
                    ["route"], buckets=[0.05, 0.1, 0.3, 0.5, 1, 2.5], registry=registry)
IN_FLIGHT = Gauge("shop_http_requests_in_flight", "Requests being served.", registry=registry)

# Create the series you will divide by, so error ratios exist (as zero) before the first error
for status in ("200", "500"):
    REQUESTS.labels(route="/checkout", status=status)

def handle_checkout():
    IN_FLIGHT.inc()
    start = time.perf_counter()
    try:
        time.sleep(random.choice([0.01, 0.02, 0.2]))             # pretend work
        status = "500" if random.random() < 0.1 else "200"
    finally:
        LATENCY.labels(route="/checkout").observe(time.perf_counter() - start)
        IN_FLIGHT.dec()
    REQUESTS.labels(route="/checkout", status=status).inc()

random.seed(7)
for _ in range(50):
    handle_checkout()
print(generate_latest(registry).decode())
# In a real service: from prometheus_client import start_http_server; start_http_server(8000)
```

**Instrumentation habits:**
- Measure at the **boundaries**: incoming requests, outgoing calls to each dependency, queue consumption, job runs.
- **Initialize** label combinations you will divide by (so `status="500"` exists as zero), or ratios will be missing instead of zero.
- Choose histogram **buckets around your targets**: if the latency objective is 300 ms, make `0.3` a bucket boundary so you can count "requests faster than 300 ms" exactly.
- Do not record health-check traffic in user-facing metrics (or label it so you can exclude it), or it dilutes your success ratio.
- Libraries and frameworks often have ready-made instrumentation (HTTP servers, gRPC, database pools); use it.

### The exposition format

Prometheus **pulls** (scrapes) metrics over HTTP, usually from `/metrics`:

```text
# HELP shop_http_requests_total Completed HTTP requests.
# TYPE shop_http_requests_total counter
shop_http_requests_total{route="/checkout",status="200"} 44.0
shop_http_requests_total{route="/checkout",status="500"} 6.0
# HELP shop_http_request_duration_seconds Request duration.
# TYPE shop_http_request_duration_seconds histogram
shop_http_request_duration_seconds_bucket{le="0.05",route="/checkout"} 31.0
shop_http_request_duration_seconds_bucket{le="0.1",route="/checkout"} 31.0
shop_http_request_duration_seconds_bucket{le="0.3",route="/checkout"} 50.0
shop_http_request_duration_seconds_bucket{le="+Inf",route="/checkout"} 50.0
shop_http_request_duration_seconds_count{route="/checkout"} 50.0
shop_http_request_duration_seconds_sum{route="/checkout"} 4.27
```

A classic histogram is several series: cumulative `_bucket` counters with an `le` ("less than or equal") label, plus `_sum` and `_count`. Here 31 of 50 requests took at most 50 ms, and all 50 took at most 300 ms.

### Push versus pull

| Method | Use |
|---|---|
| Scrape (pull) | The default: Prometheus finds targets and pulls; a failed scrape is itself a signal (`up == 0`) |
| **Pushgateway** | Only for short-lived **batch jobs** that finish before they can be scraped; it never forgets metrics unless deleted, so do not use it for services |
| Remote write and OTLP | Other systems (OpenTelemetry Collectors, agents) send samples to Prometheus or to long-term storage |

## 3. Exporters: metrics for things you did not write

| Exporter | Provides |
|---|---|
| `node_exporter` | Linux host metrics: CPU, memory, disks, file systems, network |
| `kube-state-metrics` | The state of Kubernetes objects: desired and available replicas, pod phases, restarts, resource requests |
| kubelet / cAdvisor (built into Kubernetes) | Container CPU, memory, throttling, network |
| `blackbox_exporter` | Probes from outside: HTTP, TCP, DNS, ICMP, TLS certificate expiry |
| Database and middleware exporters | PostgreSQL, MySQL, Redis, Kafka, RabbitMQ, NGINX, and many more |

Many applications and infrastructure components (Kubernetes components, etcd, CoreDNS, Envoy, ingress controllers) expose Prometheus metrics natively.

## 4. How Prometheus works

```mermaid
flowchart LR
  SD[Service discovery: Kubernetes, cloud, files] --> P[Prometheus server]
  T1[Application /metrics] -->|scrape| P
  T2[Exporters] -->|scrape| P
  P --> TSDB[(Local time-series database)]
  P -->|rules evaluate| P
  P -->|firing alerts| AM[Alertmanager]
  AM --> N[Pager, chat, email, webhooks]
  P -->|remote write| LTS[(Long-term storage: Thanos, Mimir, VictoriaMetrics)]
  G[Grafana] -->|PromQL| P
  G -->|PromQL| LTS
```

| Part | Job |
|---|---|
| Service discovery | Finds targets (pods, nodes, instances) and their metadata |
| Scraper | Pulls metrics every scrape interval (commonly 15–60 seconds) |
| TSDB | Stores samples on local disk (a write-ahead log plus compressed two-hour blocks) |
| Rule engine | Evaluates **recording rules** (precomputed queries) and **alerting rules** |
| HTTP API and UI | Queries, targets, rules, configuration, TSDB status |
| Alertmanager | A separate service that groups, routes, silences, and sends alerts |

Prometheus 3 added a new UI, support for UTF-8 metric and label names, OTLP ingestion (when enabled), and newer remote-write protocol support. Check the release notes for the version you run.

## 5. Scraping and relabeling

### A scrape configuration

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - /etc/prometheus/rules/*.yml

alerting:
  alertmanagers:
    - static_configs:
        - targets: ["alertmanager:9093"]

scrape_configs:
  - job_name: shop
    static_configs:
      - targets: ["shop-api:8080"]

  - job_name: kubernetes-pods
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      # Keep only pods that opt in with the annotation prometheus.io/scrape: "true"
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: "true"
      # Use the annotated port
      - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
        action: replace
        regex: ([^:]+)(?::\d+)?;(\d+)
        replacement: $1:$2
        target_label: __address__
      # Copy useful metadata into labels
      - source_labels: [__meta_kubernetes_namespace]
        target_label: namespace
      - source_labels: [__meta_kubernetes_pod_name]
        target_label: pod
    metric_relabel_configs:
      # Drop an expensive metric family you never query
      - source_labels: [__name__]
        regex: "go_gc_duration_seconds.*"
        action: drop
```

| Stage | Applies to | Use |
|---|---|---|
| `relabel_configs` | **Targets**, before scraping | Choose which targets to scrape; set address, path, and target labels from discovery metadata (`__meta_*`) |
| `metric_relabel_configs` | **Samples**, after scraping, before storage | Drop or rename metrics and labels (cardinality control) |

Labels starting with `__` are internal and dropped after relabeling. Every target automatically gets `job` and `instance` labels and synthetic series such as **`up`** (1 if the scrape succeeded), `scrape_duration_seconds`, and `scrape_samples_scraped`.

**Protect Prometheus from bad targets** with `sample_limit` and `label_limit` per job: a target exceeding them fails its scrape instead of flooding the database.

### The Prometheus Operator

On Kubernetes, the Prometheus Operator (often installed with the `kube-prometheus-stack` Helm chart) manages Prometheus and Alertmanager with custom resources:

| Resource | Purpose |
|---|---|
| `ServiceMonitor` | Scrape the endpoints behind a Service |
| `PodMonitor` | Scrape pods directly |
| `PrometheusRule` | Recording and alerting rules |
| `Prometheus`, `Alertmanager` | The servers themselves |

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: field-guide
  namespace: field-guide
  labels:
    release: kube-prometheus-stack     # must match the Prometheus resource's serviceMonitorSelector
spec:
  selector:
    matchLabels:
      app: field-guide
  endpoints:
    - port: http                       # the *name* of the Service port
      path: /metrics
      interval: 15s
```

Two classic reasons a ServiceMonitor scrapes nothing: its labels do not match the Prometheus `serviceMonitorSelector`, or the Service port has no `name` (endpoints refer to ports by name).

## 6. PromQL fundamentals

### Data types

| Type | Example | Meaning |
|---|---|---|
| Instant vector | `up` | The latest sample of each matching series |
| Range vector | `up[5m]` | All samples in the last 5 minutes, per series (input to functions such as `rate`) |
| Scalar | `0.95` | A single number |

### Selectors and matchers

```promql
shop_http_requests_total{route="/checkout", status=~"5..", method!="OPTIONS"}
```

`=` equal, `!=` not equal, `=~` regular expression match, `!~` regular expression non-match. Regular expressions are fully anchored.

### Counters need `rate()`

A counter's raw value is meaningless on its own (it depends on when the process started). Ask how fast it grows:

| Function | Returns | Use |
|---|---|---|
| `rate(c[5m])` | Average per-second increase over 5 minutes | Graphs and alerts |
| `irate(c[5m])` | Per-second increase between the last two samples | Spiky, fast-moving graphs only |
| `increase(c[1h])` | Total increase over the window | "How many in the last hour?" |

These functions handle **counter resets** (restarts) automatically. Use a range of **at least four scrape intervals** (with a 15-second interval, `[1m]` or more), or `rate` returns nothing when samples are sparse.

### Rate first, then aggregate

```promql
sum by (route) (rate(shop_http_requests_total[5m]))
```

Always apply `rate` to each raw series **before** summing. Summing counters first and then taking the rate breaks reset handling: one restarted pod makes the sum drop, which looks like a reset to `rate`.

### Aggregation

`sum`, `avg`, `min`, `max`, `count`, `topk`, `bottomk`, `quantile`, `stddev`, with `by (labels)` to keep labels or `without (labels)` to drop them:

```promql
topk(5, sum by (route) (rate(shop_http_requests_total[5m])))
```

### Arithmetic and matching

Binary operations between two vectors match series with **identical label sets**. Control matching with `on(...)` / `ignoring(...)`, and use `group_left` / `group_right` for many-to-one joins:

```promql
# Error ratio per route: both sides aggregated to the same labels first
sum by (route) (rate(shop_http_requests_total{status=~"5.."}[5m]))
/
sum by (route) (rate(shop_http_requests_total[5m]))
```

```promql
# Add the team label from an info metric to each request series
sum by (service) (rate(http_requests_total[5m]))
* on (service) group_left (team)
service_owner_info
```

### Missing data is not zero

If no request ever failed, the error series may not exist, and the ratio returns **nothing** instead of 0. Options: initialize the series in code (best), or explicitly fill zeros (`... or on() vector(0)`) **only** when the denominator exists. Never make a **failed scrape** look healthy: `up == 0`, "no data", and "zero errors" are different states.

### Other functions you will use

| Function | Use |
|---|---|
| `histogram_quantile(q, ...)` | Percentiles from histograms (section 8) |
| `avg_over_time`, `max_over_time`, `quantile_over_time` | Statistics of a gauge over a window |
| `predict_linear(v[6h], 4*3600)` | Linear forecast (disk full in 4 hours?) |
| `absent(...)`, `absent_over_time(...)` | Alert when a series disappears |
| `changes`, `resets` | How often a value changed or a counter reset |
| `label_replace`, `label_join` | Build or rename labels in queries |
| `clamp_min`, `clamp_max` | Bound values (avoid division by zero) |
| `offset 1w` | Compare with the same time last week |
| Subqueries `expr[7d:5m]` | Run a function over the results of another query |

## 7. A query cookbook

```promql
# Request rate per service
sum by (service) (rate(http_requests_total[5m]))
```

```promql
# Share of requests that failed (5xx) per service
sum by (service) (rate(http_requests_total{status=~"5.."}[5m]))
/
sum by (service) (rate(http_requests_total[5m]))
```

```promql
# Targets that cannot be scraped
up == 0
```

```promql
# Container CPU usage as a share of its limit
sum by (namespace, pod, container) (rate(container_cpu_usage_seconds_total{container!=""}[5m]))
/
sum by (namespace, pod, container) (kube_pod_container_resource_limits{resource="cpu"})
```

```promql
# CPU throttling: share of CPU periods in which the container was throttled
sum by (namespace, pod, container) (rate(container_cpu_cfs_throttled_periods_total[5m]))
/
sum by (namespace, pod, container) (rate(container_cpu_cfs_periods_total[5m]))
```

```promql
# Memory working set as a share of the limit (OOM risk)
sum by (namespace, pod, container) (container_memory_working_set_bytes{container!=""})
/
sum by (namespace, pod, container) (kube_pod_container_resource_limits{resource="memory"})
```

```promql
# Containers restarting
increase(kube_pod_container_status_restarts_total[1h]) > 3
```

```promql
# File systems predicted to fill within 4 hours
predict_linear(node_filesystem_avail_bytes{fstype!~"tmpfs|overlay"}[6h], 4 * 3600) < 0
```

```promql
# Deployments with fewer available replicas than desired
kube_deployment_status_replicas_available < kube_deployment_spec_replicas
```

```promql
# Certificates expiring within 14 days (blackbox exporter)
probe_ssl_earliest_cert_expiry - time() < 14 * 24 * 3600
```

## 8. Histograms and percentiles

### Percentiles across many instances

**Never average percentiles.** The average of each pod's p99 is not the fleet's p99. Aggregate the histogram **buckets**, then compute the quantile:

```promql
# Classic histogram: keep the le label when aggregating
histogram_quantile(
  0.99,
  sum by (le, service) (rate(http_request_duration_seconds_bucket[5m]))
)
```

```promql
# Native histogram: a single series per histogram, no le label
histogram_quantile(
  0.99,
  sum by (service) (rate(http_request_duration_seconds[5m]))
)
```

These query different stored representations; they are alternatives, not two names for the same data.

**Accuracy:** with classic histograms, quantiles are **estimated** by interpolating inside a bucket. If buckets are `0.1, 0.5, 1`, a p99 "of 0.42 seconds" only means "between 0.1 and 0.5". Choose buckets around the values you care about.

### Often better than percentiles: the share of good requests

For service level objectives (chapter 28), count requests faster than the threshold directly, which is exact when the threshold is a bucket boundary:

```promql
# Share of checkout requests completed within 300 ms
sum(rate(shop_http_request_duration_seconds_bucket{route="/checkout", le="0.3"}[5m]))
/
sum(rate(shop_http_request_duration_seconds_count{route="/checkout"}[5m]))
```

### Other cautions

- `histogram_quantile` returns **NaN** when there were no requests in the window, and the highest finite bucket boundary when most observations land in `+Inf`.
- Averages (`_sum / _count`) hide tail latency; use them only alongside percentiles or good-request ratios.
- Summaries' quantiles cannot be aggregated across instances; do not average them.

## 9. Recording rules

**What they are.** Queries evaluated on a schedule whose results are stored as new series. Use them for expensive queries used often (dashboards, alerts, SLOs) and to give important signals stable names.

**Naming convention:** `level:metric:operations`, for example `job_route:shop_http_requests:rate5m` (aggregated by job and route, a five-minute rate).

```yaml
groups:
  - name: shop.rules
    rules:
      - record: job_route:shop_http_requests:rate5m
        expr: sum by (job, route) (rate(shop_http_requests_total[5m]))

      - record: job_route:shop_http_request_errors:rate5m
        expr: sum by (job, route) (rate(shop_http_requests_total{status=~"5.."}[5m]))

      - record: job_route:shop_http_request_error_ratio:rate5m
        expr: |
          job_route:shop_http_request_errors:rate5m
            / job_route:shop_http_requests:rate5m

      - alert: ShopCheckoutHighErrorRatio
        expr: job_route:shop_http_request_error_ratio:rate5m{route="/checkout"} > 0.05
        for: 5m
        labels:
          severity: page
          team: shop
        annotations:
          summary: "More than 5% of checkout requests are failing"
          runbook_url: "https://runbooks.example.com/shop/checkout-errors"
```

Version rule files in Git, check them in CI, and **unit test** them with `promtool` (section 10).

## 10. Alerting rules

### Anatomy of an alert

| Field | Purpose |
|---|---|
| `expr` | The condition: every series the query returns is a firing (or pending) alert |
| `for` | How long the condition must hold before firing (filters brief blips) |
| `keep_firing_for` | Keeps the alert firing for a while after the condition clears (prevents flapping) |
| `labels` | Routing information: `severity`, `team`, `service` |
| `annotations` | Human information: `summary`, `description`, **`runbook_url`**, dashboard link |

### What makes a good alert

- **Pages are for user-visible symptoms that need a human now**: failing or slow requests, an SLO burning too fast (chapter 28), data loss risk.
- **Causes become tickets or dashboards**: high CPU, a single pod restarting, a disk at 70%. A CPU alert that pages every night during backups, with no user impact, should become a capacity signal or be removed.
- **Every page has a runbook** and an owner, and leads to a clear first action.
- **Alert on absence** of critical signals: `absent_over_time(up{job="shop"}[10m])` or a missing heartbeat.
- **Always-firing "watchdog" alert**: an alert that fires constantly, sent to an external service that pages if it **stops** arriving, proves the whole alerting path works.

### Test rules with promtool

```yaml
# tests/shop_rules_test.yml
rule_files:
  - ../rules/shop.rules.yml
evaluation_interval: 1m
tests:
  - interval: 1m
    input_series:
      - series: 'shop_http_requests_total{job="shop", route="/checkout", status="200"}'
        values: '0+90x30'           # +90 requests per minute for 30 minutes
      - series: 'shop_http_requests_total{job="shop", route="/checkout", status="500"}'
        values: '0+10x30'           # +10 errors per minute: a 10% error ratio
    alert_rule_test:
      - eval_time: 30m
        alertname: ShopCheckoutHighErrorRatio
        exp_alerts:
          - exp_labels:
              job: shop
              route: /checkout
              severity: page
              team: shop
            exp_annotations:
              summary: "More than 5% of checkout requests are failing"
              runbook_url: "https://runbooks.example.com/shop/checkout-errors"
```

```bash
promtool check config prometheus.yml
promtool check rules rules/shop.rules.yml
promtool test rules tests/shop_rules_test.yml
```

## 11. Alertmanager

Alertmanager receives firing alerts from Prometheus and decides **who** gets notified, **how**, and **how often**.

```yaml
route:
  receiver: default-chat
  group_by: [alertname, team, cluster]
  group_wait: 30s          # wait to batch related alerts into one notification
  group_interval: 5m       # wait before notifying about new alerts in an existing group
  repeat_interval: 4h      # re-notify if still firing
  routes:
    - matchers: ['severity="page"']
      receiver: oncall-pager
    - matchers: ['team="shop"']
      receiver: shop-chat

inhibit_rules:
  # If a whole cluster is unreachable, do not also page for every service in it
  - source_matchers: ['alertname="ClusterUnreachable"']
    target_matchers: ['severity=~"warning|page"']
    equal: [cluster]

receivers:
  - name: default-chat
    slack_configs:
      - api_url_file: /etc/alertmanager/secrets/slack-webhook
        channel: "#alerts"
        send_resolved: true
  - name: shop-chat
    slack_configs:
      - api_url_file: /etc/alertmanager/secrets/slack-webhook
        channel: "#shop-alerts"
  - name: oncall-pager
    pagerduty_configs:
      - routing_key: REPLACE_WITH_SECRET_REFERENCE    # inject from a secret store; never commit keys
```

| Feature | Purpose |
|---|---|
| **Routing tree** | Alerts go down the tree to the first matching route (or several, with `continue: true`) |
| **Grouping** | Many related alerts become one notification |
| **Inhibition** | A higher-level alert suppresses lower-level ones it explains |
| **Silences** | Temporarily mute matching alerts during maintenance (with an author, comment, and expiry) |
| **Time intervals** | Mute or activate routes by time (business-hours-only notifications) |
| **High availability** | Run several Alertmanagers as a cluster; Prometheus sends to all of them, and they deduplicate |

```bash
amtool check-config alertmanager.yml
amtool config routes test --config.file=alertmanager.yml severity=page team=shop   # which receiver?
amtool silence add alertname=ShopCheckoutHighErrorRatio --duration=1h --comment="planned DB failover test"
amtool alert query
```

Grouping, inhibition, and silences should **reduce duplicate pages without hiding distinct incidents**. Review the routing tree whenever teams or services change.

## 12. Operating Prometheus

### Capacity and storage

| Topic | What to know |
|---|---|
| Active series | The main driver of memory. Watch `prometheus_tsdb_head_series`; investigate jumps |
| Ingestion rate | Samples per second = series ÷ scrape interval |
| Retention | `--storage.tsdb.retention.time` and `--storage.tsdb.retention.size`; local storage is meant for days to weeks |
| Disk | Local SSD; the write-ahead log and blocks; plan for compaction overhead |
| Query cost | Long ranges over many series are expensive; use recording rules and step sizes |

**Find what is expensive:** the TSDB status page (`/tsdb-status` in the UI, or `/api/v1/status/tsdb`) lists the metrics and labels with the most series. Fix at the source (remove the label) or with `metric_relabel_configs`.

### High availability and scale

| Need | Approach |
|---|---|
| Survive one Prometheus failing | Two identical replicas scraping the same targets; Alertmanager deduplicates alerts; long-term storage deduplicates samples |
| More targets than one server handles | Split by function (one Prometheus per cluster or per team) or shard targets with `hashmod` relabeling |
| Global queries and long retention | Remote write or sidecars to **Thanos**, **Grafana Mimir**, **VictoriaMetrics**, or a managed service |
| Many clusters | One Prometheus (or agent-mode Prometheus) per cluster, sending to a central store |

### Monitor Prometheus itself

| Metric | Meaning |
|---|---|
| `up` and `prometheus_sd_discovered_targets` | Targets scraped and discovered |
| `prometheus_target_scrapes_exceeded_sample_limit_total` | Targets hitting `sample_limit` |
| `prometheus_rule_evaluation_failures_total` | Broken rules |
| `prometheus_rule_group_last_duration_seconds` vs interval | Rules taking longer than their interval |
| `prometheus_notifications_dropped_total` | Alerts not delivered to Alertmanager |
| Remote write pending and failed samples | Long-term storage falling behind |
| `prometheus_tsdb_head_series`, process memory, disk usage | Capacity |

## 13. Monitoring Kubernetes

The `kube-prometheus-stack` chart installs Prometheus, Alertmanager, Grafana, `kube-state-metrics`, `node_exporter`, default dashboards, and alert rules.

| Layer | Source | Watch |
|---|---|---|
| Nodes | `node_exporter` | CPU, memory, disk space and I/O, network, file descriptors |
| Containers | kubelet / cAdvisor | CPU usage and throttling, memory working set versus limits, OOM kills |
| Objects | `kube-state-metrics` | Replicas available versus desired, pod phases, restarts, pending pods, job failures |
| Control plane | API server, scheduler, etcd metrics | API request latency and errors (`apiserver_request_duration_seconds`), etcd latency and database size |
| Applications | ServiceMonitors and PodMonitors | RED metrics per service |

**Cardinality traps on Kubernetes:** pod names change with every rollout (each creates new series); avoid copying all pod labels into metrics; drop unused metric families from cAdvisor and the API server; and keep `kube-state-metrics` label allowlists tight.

## 14. Grafana

### Building blocks

| Concept | Meaning |
|---|---|
| Data source | A backend Grafana queries (Prometheus, Loki, Tempo, Elasticsearch, cloud monitoring, SQL databases) |
| Dashboard | Panels arranged in rows, with a time range and variables |
| Panel types | Time series, stat, gauge, bar chart, table, **heatmap** (great for histograms), logs, traces |
| Variables | Drop-downs such as `$namespace` or `$service`, filled by queries |
| Annotations | Events on graphs, such as deployments and incidents |
| Links | From panels to logs, traces, runbooks, and other dashboards |
| Alerting | Grafana-managed alert rules (an alternative to Prometheus rules; choose one home per alert) |

### Dashboard design

- **Start with user success**: request rate, error ratio, latency (good-request share or percentiles), then saturation. Infrastructure panels come after.
- **One question per panel**, written in its title: "Share of checkout requests faster than 300 ms".
- **Units, legends, and thresholds** on every panel; consistent colors (errors always red).
- State the aggregation and window ("5-minute rate"); show data freshness.
- **Annotate deployments** so changes line up with effects.
- **Link out**: logs filtered to the same service and time, example traces (exemplars), the runbook.
- Few dashboards that are maintained beat hundreds nobody trusts. Delete unused ones.

### Dashboards and data sources as code

```yaml
# provisioning/datasources/prometheus.yml
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    jsonData:
      timeInterval: 15s
```

```yaml
# provisioning/dashboards/default.yml
apiVersion: 1
providers:
  - name: default
    folder: Services
    type: file
    disableDeletion: true
    options:
      path: /var/lib/grafana/dashboards     # dashboard JSON files, kept in Git
```

Generate dashboards from code (Grafonnet/Jsonnet, the Grafana Terraform provider, or the Grafana Operator) so they are reviewed, versioned, and consistent. Control access with folders and teams.

## 15. Designing a metrics platform (for senior engineers)

| Topic | Guidance |
|---|---|
| Architecture | Prometheus (or agents) per cluster, remote write to a horizontally scalable store (Mimir, Thanos, VictoriaMetrics, or a managed service) for global queries and long retention |
| Tenancy and limits | Per-team tenants with series and ingestion limits; alerts when a team approaches its limit |
| Cardinality governance | Metric review in code review, CI checks for forbidden labels, `sample_limit` on scrapes, dashboards of top series by team |
| Standards | Metric naming conventions, standard RED metrics from service templates, standard bucket sets aligned with SLO thresholds |
| Alerting standards | SLO-based paging (chapter 28), runbooks required, alert ownership, weekly review of noisy alerts, a watchdog alert through an independent path |
| Rules as code | Recording and alerting rules in Git with `promtool` tests in CI, delivered by GitOps |
| Dashboards as code | Generated dashboards per service from templates; ownership and review |
| Cost | Series per team, retention tiers, downsampling for old data where supported |
| Evolution | Plan migrations (native histograms, OpenTelemetry metrics, UTF-8 names) behind compatibility layers; never break dashboards and alerts silently |

## 16. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Target shows `up == 0` / "context deadline exceeded" | Wrong port or path, network policy, TLS, target slow to respond | Open the Targets page for the error; `curl` the endpoint from the Prometheus pod; raise `scrape_timeout` only if justified |
| ServiceMonitor creates no targets | Labels do not match the Prometheus selector, Service port unnamed, namespace not selected | Check `serviceMonitorSelector` and `serviceMonitorNamespaceSelector`; name the Service port |
| `rate()` returns nothing | Range shorter than about four scrape intervals, or the series is new | Use a longer range (`[1m]` or more for 15-second scrapes) |
| Graph shows impossible spikes | Using `delta`/`deriv` on counters, or summing before `rate` | Use `rate`/`increase` per series, then aggregate |
| `many-to-many matching not allowed` / `found duplicate series` | Label sets do not uniquely match on both sides | Aggregate both sides to the same labels, or use `on(...)` with `group_left` |
| `histogram_quantile` returns NaN | No observations in the window | Treat as "no traffic" deliberately in dashboards and alerts |
| Quantiles look wrong or "stuck" | Buckets too coarse, or most data in `+Inf` | Add buckets around expected values |
| Prometheus runs out of memory | Cardinality explosion | TSDB status page; drop the offending label or metric; add `sample_limit` |
| Alert flaps between firing and resolved | Threshold at the noise level, no `for` | Add `for`, `keep_firing_for`, or longer windows; alert on SLO burn instead |
| Alert fired but nobody was notified | Routing tree mismatch, an active silence, inhibition, or a receiver error | `amtool config routes test`; check silences; Alertmanager logs and `alertmanager_notifications_failed_total` |
| Grafana says "No data" | Wrong data source, time range, variable values, or query | Run the query in Prometheus; check variables; check data freshness |
| Two dashboards show different numbers for "the same" thing | Different windows, steps, or aggregation | Use recording rules for shared definitions |

## 17. Practice labs

### Lab 1: metrics from the sample service (basic)

Start [Project 5](../../projects/05-observability/README.md) with Docker Compose. Open Prometheus, check that the target is `UP`, and generate traffic to `/work`. Query the request counter's rate per status, then the error ratio for `/work` only. Explain why including `/healthz` traffic would make the service look healthier than it is for users.

### Lab 2: instrument code and read the exposition format (basic)

Run the instrumentation example from section 2 (`pip install prometheus-client`). In the output, identify the counter, the histogram buckets, `_sum`, and `_count`. Compute by hand the share of requests faster than 100 ms. Then remove the initialization loop, run it with a seed that produces no errors, and explain what would happen to an error-ratio query.

### Lab 3: PromQL drills (intermediate)

In Project 5 (or any Prometheus with real traffic), write queries for: request rate per route; error ratio per route; p95 latency per route from the histogram (if available); the top three routes by error rate; the request rate compared with one hour earlier (`offset 1h`). For each, write one sentence explaining what a spike or a drop would mean.

### Lab 4: rules with tests (intermediate)

Save the rule file from section 9 and the test from section 10. Run `promtool check rules` and `promtool test rules` (from a Prometheus release or the `prom/prometheus` image). Change the input series so the error ratio is 4% and confirm the test now fails; then add a second test case asserting that no alert fires at 4%.

### Lab 5: Alertmanager routing (intermediate)

Save the Alertmanager configuration from section 11 (with a dummy routing key). Run `amtool check-config` and use `amtool config routes test` for: a `severity=page` alert from team `shop`; a warning from team `shop`; a warning from another team. Add an inhibition rule so that `NodeDown` suppresses pod alerts on the same `node`, and test it.

### Lab 6: a cardinality explosion (advanced)

Modify the Lab 2 script (or a small service) to add a `user_id` label with random values, serve it with `start_http_server`, and scrape it with Project 5's Prometheus. Watch `prometheus_tsdb_head_series` and the TSDB status page. Then add a `metric_relabel_configs` rule that drops the `user_id` label, and explain why fixing it in the code is still better.

### Lab 7: Kubernetes monitoring with the operator (advanced)

Install `kube-prometheus-stack` in a kind cluster, deploy [Project 2](../../projects/02-kubernetes/README.md), add `name: http` to the Service's port, and create the ServiceMonitor from section 5 (match the `release` label to your Helm release name). Confirm the target appears and build a Grafana panel with the request rate per pod. Then trigger restarts (kill the pod's process) and find them with the restarts query from section 7.

### Lab 8: a metrics platform design (senior)

Design the metrics platform for 15 Kubernetes clusters in three regions: where Prometheus runs, where data goes, retention tiers, tenancy and limits, cardinality governance, rule and dashboard delivery, alert routing standards, meta-monitoring, and the expected monthly cost drivers. Include how a team gets a new service monitored in under ten minutes.

## 18. Interview questions

<details><summary><b>1. (Basic) What are the four Prometheus metric types?</b></summary>

Counter (only increases, queried with `rate`/`increase`), gauge (goes up and down), histogram (bucketed observations with sum and count, aggregatable and used for percentiles), and summary (client-side quantiles that cannot be aggregated across instances).

</details>

<details><summary><b>2. (Basic) Why should you not use user IDs as metric labels?</b></summary>

Each unique label value creates a new time series. Unbounded values such as user IDs create millions of series, exhausting Prometheus memory and storage and making queries slow and expensive. Such details belong in logs and traces.

</details>

<details><summary><b>3. (Basic) Why use <code>rate()</code> on counters, and why apply it before <code>sum()</code>?</b></summary>

A counter's absolute value depends on process start time; the rate of increase is what matters, and `rate` handles counter resets. Rate must be applied per raw series before aggregation, because a reset in one series would make a pre-summed counter drop and corrupt the result.

</details>

<details><summary><b>4. (Basic) What does <code>up == 0</code> mean?</b></summary>

Prometheus failed to scrape that target in the last attempt: the target is down, unreachable, timing out, or returning invalid data. It is different from a target reporting zero errors.

</details>

<details><summary><b>5. (Intermediate) How do you compute a fleet-wide p99 latency?</b></summary>

Aggregate the histogram buckets across instances (keeping `le` for classic histograms), then apply `histogram_quantile(0.99, ...)`. Never average per-instance percentiles. For SLOs, the share of requests under a threshold bucket is often more precise and easier to reason about.

</details>

<details><summary><b>6. (Intermediate) What are recording rules for?</b></summary>

Precomputing expensive or frequently used queries on a schedule and storing them as new series, which speeds up dashboards and alerts, gives key signals stable names, and makes complex SLO calculations practical. They should be versioned and tested.

</details>

<details><summary><b>7. (Intermediate) Explain Alertmanager grouping, inhibition, and silences.</b></summary>

Grouping combines related alerts into one notification. Inhibition suppresses alerts explained by a higher-level alert (a cluster down suppresses its service alerts). Silences mute matching alerts temporarily during maintenance, with an author, comment, and expiry.

</details>

<details><summary><b>8. (Intermediate) A CPU alert pages every night during backups. What do you do?</b></summary>

Check whether users are affected and whether capacity is truly at risk. If not, the page is not actionable: replace it with a symptom-based alert (latency or errors for users) and, if needed, a capacity signal reviewed during working hours, or schedule and account for the backup load. Pages should be reserved for user impact or imminent risk.

</details>

<details><summary><b>9. (Intermediate) Why might a ServiceMonitor not produce any targets?</b></summary>

Its labels do not match the Prometheus resource's `serviceMonitorSelector`, its namespace is not selected, its selector does not match the Service's labels, or the endpoint refers to a Service port name that does not exist (unnamed ports).

</details>

<details><summary><b>10. (Advanced) Prometheus memory suddenly doubled. How do you investigate?</b></summary>

Look at `prometheus_tsdb_head_series` over time and the TSDB status page for metrics and labels with the most series; correlate with deployments. Typical causes are a new high-cardinality label, pod churn, or a new exporter. Fix at the source, drop with metric relabeling, and add `sample_limit` to protect the server.

</details>

<details><summary><b>11. (Advanced) How do you make Prometheus highly available?</b></summary>

Run two identical replicas scraping the same targets, send alerts from both to a clustered Alertmanager that deduplicates notifications, and use long-term storage (Thanos, Mimir, VictoriaMetrics) that deduplicates samples and provides global queries. Local Prometheus storage is not replicated.

</details>

<details><summary><b>12. (Advanced) How do you know your alerting pipeline works?</b></summary>

An always-firing watchdog alert routed to an external dead man's switch that pages when the alert stops arriving, plus monitoring of rule evaluation failures, dropped notifications, Alertmanager delivery errors, and regular tests of routes with `amtool`.

</details>

<details><summary><b>13. (Advanced) When would you use the Pushgateway?</b></summary>

Only for short-lived batch jobs that finish before Prometheus can scrape them, to report results such as last success time and records processed. Not for services: it keeps metrics forever unless deleted, hides whether the job is alive, and becomes a bottleneck.

</details>

<details><summary><b>14. (Senior) How would you design metrics for 15 clusters?</b></summary>

A Prometheus or agent per cluster scraping locally, remote write to a scalable central store with tenants and limits, standard service templates producing RED metrics with SLO-aligned buckets, rules and dashboards as code delivered by GitOps, SLO-based alerting with runbooks and ownership, cardinality governance, and meta-monitoring through an independent path.

</details>

## 19. Cheat sheet

| Need | PromQL |
|---|---|
| Rate of a counter | `rate(metric_total[5m])` |
| Total in a window | `increase(metric_total[1h])` |
| Per-label totals | `sum by (label) (rate(metric_total[5m]))` |
| Error ratio | `sum(rate(x{status=~"5.."}[5m])) / sum(rate(x[5m]))` |
| p99 from a classic histogram | `histogram_quantile(0.99, sum by (le) (rate(x_bucket[5m])))` |
| Share under a threshold | `sum(rate(x_bucket{le="0.3"}[5m])) / sum(rate(x_count[5m]))` |
| Top 5 | `topk(5, ...)` |
| Missing series | `absent_over_time(metric[10m])` |
| Forecast | `predict_linear(gauge[6h], 4 * 3600)` |
| Compare with last week | `... offset 1w` |

| Tool | Command |
|---|---|
| Check config / rules | `promtool check config prometheus.yml`, `promtool check rules rules.yml` |
| Test rules | `promtool test rules tests.yml` |
| Check Alertmanager config | `amtool check-config alertmanager.yml` |
| Which receiver? | `amtool config routes test --config.file=alertmanager.yml label=value` |
| Silence | `amtool silence add alertname=X --duration=1h --comment="why"` |

| Remember | Detail |
|---|---|
| Labels | Bounded values only |
| Counters | Rate first, then aggregate; range ≥ 4 scrape intervals |
| Percentiles | Aggregate buckets, never average percentiles |
| Missing ≠ zero | Initialize series; `up == 0` is not "healthy" |
| Pages | User-visible symptoms, runbooks, owners |
| Pushgateway | Batch jobs only |

## References

- [Prometheus overview](https://prometheus.io/docs/introduction/overview/)
- [Prometheus metric and label naming](https://prometheus.io/docs/practices/naming/)
- [Prometheus instrumentation practices](https://prometheus.io/docs/practices/instrumentation/)
- [Prometheus histograms and summaries](https://prometheus.io/docs/practices/histograms/)
- [PromQL basics](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [PromQL functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)
- [Recording rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/)
- [Alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [Unit testing rules with promtool](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/)
- [Alertmanager configuration](https://prometheus.io/docs/alerting/latest/configuration/)
- [Prometheus storage](https://prometheus.io/docs/prometheus/latest/storage/)
- [Prometheus Operator](https://prometheus-operator.dev/)
- [Grafana documentation](https://grafana.com/docs/grafana/latest/)
- [Grafana provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/)

---

[Index](../../README.md) · [← 25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [27 Logging, tracing, profiling →](../27-logging-tracing-profiling/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

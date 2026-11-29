# Metrics, PromQL, Prometheus, and Grafana

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Observability fundamentals and ratios/rates.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Design measurements before dashboards

Counters accumulate events; gauges represent current values; histograms describe distributions. Metric names should communicate quantity and units. Labels should be bounded dimensions useful for aggregation. User IDs, request IDs, raw URLs, and arbitrary error text are usually poor metric labels because they create unbounded cardinality.

A time series is identified by its metric name and label set. If a metric has many combinations across service, route, status, region, and tenant, storage and query cost can grow quickly. Estimate cardinality before instrumenting high-volume paths.

## PromQL essentials

Use `rate()` or `increase()` for counters over an appropriate window. Apply rate before aggregation so counter resets are handled per source series. Match label sets carefully in arithmetic and joins. Missing data, zero, and a failed scrape are different states.

Illustrative expressions for an application that emits these exact metrics:

```promql
sum by (service) (rate(http_requests_total[5m]))
```

```promql
sum(rate(http_requests_total{service="api",status=~"5.."}[5m]))
/
sum(rate(http_requests_total{service="api"}[5m]))
```

Define no-traffic handling separately. If the error series does not exist, the numerator may be absent rather than zero; instrument expected bounded series or use a deliberate zero-fill strategy aligned with the denominator. Never make a missing scrape appear healthy merely to simplify a dashboard.

## Latency distributions

Do not average per-instance p95 or p99 values to obtain a fleet percentile. Aggregate compatible histogram distributions, then calculate the quantile. The current Prometheus guidance favors native histograms when the full instrumentation and storage path supports them. Classic histograms remain common and require careful bucket selection.

Classic-histogram example:

```promql
histogram_quantile(
  0.99,
  sum by (le, service) (rate(http_request_duration_seconds_bucket[5m]))
)
```

Native-histogram example for a different metric representation:

```promql
histogram_quantile(
  0.99,
  sum by (service) (rate(http_request_duration_seconds[5m]))
)
```

These are alternatives, not interchangeable names for the same stored series. Quantile accuracy depends on the observed distribution and representation.

## Prometheus operations

Understand service discovery, scrape configuration, relabeling, recording rules, rule evaluation, Alertmanager routing, retention, and remote write. Monitor ingestion failures, disk usage, active series, query latency, rule failures, and remote-write queues. Prometheus local storage and a distributed long-term metrics system have different operational contracts.

Recording rules can simplify expensive repeated queries; version and test them. Alertmanager grouping, inhibition, silences, and routing should reduce duplicate pages without hiding distinct incidents.

## Grafana dashboard design

Start with user success, latency, traffic, and saturation. Provide links to logs, traces, deployments, and runbooks. State units, aggregation, time window, and data freshness. A graph without an operational question is often decoration.

**Practice:** Use [Project 5](../../projects/05-observability/README.md) to inspect the sample counter, generate traffic, and calculate an error ratio. Explain why health-check traffic must not dilute the user SLI.

**Interview:** A CPU alert pages every night during backups. Determine whether users are affected, whether capacity is threatened, and whether a symptom-based alert or scheduled-capacity signal would be more actionable.

## Official references and further study

- [Prometheus instrumentation practices](https://prometheus.io/docs/practices/instrumentation/)
- [Prometheus histograms](https://prometheus.io/docs/practices/histograms/)
- [PromQL functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)
- [Grafana documentation](https://grafana.com/docs/grafana/latest/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

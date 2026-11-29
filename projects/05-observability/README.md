# Project 5 — Observe user success with Prometheus

[All projects](../README.md) · [Metrics chapter](../../topics/26-prometheus-grafana/README.md)

**Goal:** collect application counters, query useful work, and distinguish health from user success.  
**Needs:** Docker with Compose; free local ports 8080 and 9090. Stop prior local service processes and port-forwards. This lab was not executed during authoring.

## 1. Resolve a Prometheus image

Review the [official release guidance](https://prometheus.io/download/). For a disposable lab, these commands resolve the registry's current tag to a concrete digest:

```bash
docker pull prom/prometheus:latest
export PROMETHEUS_IMAGE="$(docker image inspect --format '{{index .RepoDigests 0}}' prom/prometheus:latest)"
```

Inspect and record the selected image identity. The mutable tag is used only for discovery here; Compose receives its resolved digest. A production pipeline should select and approve a specific maintained release and update it deliberately.

```bash
docker compose --project-name field-guide-observe -f projects/05-observability/compose.yaml config
docker compose --project-name field-guide-observe -f projects/05-observability/compose.yaml up --build -d
```

Compose refuses to start without `PROMETHEUS_IMAGE`. The app deliberately fails every tenth `/work` request. Monitoring and application ports are bound to host loopback. The Prometheus data is disposable and retention is short.

## 2. Generate work and inspect collection

```bash
python3 projects/01-local-service/load.py --requests 200 --workers 4
curl --fail http://127.0.0.1:8080/metrics
```

Expected: 180 successful and 20 failed work responses if this is the first work traffic. Open `http://127.0.0.1:9090` locally, inspect target health, and allow several scrape intervals before rate queries. The scrape interval is five seconds.

## 3. Query the user path

```promql
sum(rate(field_guide_requests_total{job="field-guide",route="/work"}[1m]))
```

```promql
sum(rate(field_guide_requests_total{job="field-guide",route="/work",status="503"}[1m]))
/
sum(rate(field_guide_requests_total{job="field-guide",route="/work"}[1m]))
```

Generate repeated batches while inspecting rates. Once the window has no work, the ratio can become undefined; do not label no traffic as measured 100% success. The sample initializes both work-status counters so an unused error series exists at zero. Health requests are excluded by route selection.

The tiny finite load means results near window boundaries can differ from the exact lifetime ratio. Explain counter resets, sampling intervals, and the distinction between `rate` and total counts.

## 4. Design an alert and dashboard

Specify an SLO, burn-rate windows, no-data behavior, routing, and a runbook. Do not page solely on the intentional 10% lab failure without defining the response. Sketch a dashboard containing work traffic, error ratio, target availability, and deployment/fault annotations.

Optional: add Grafana using a reviewed release and provision the data source/dashboard as code. Grafana is an extension exercise, not included in this Compose stack.

## Acceptance and cleanup

Save queries, observations, and an explanation of why `/healthz` remains healthy. Stop and remove the lab stack:

```bash
docker compose --project-name field-guide-observe -f projects/05-observability/compose.yaml down --volumes
```

Keep the image digest recorded for reproducibility. Remove images only after other labs no longer need them.

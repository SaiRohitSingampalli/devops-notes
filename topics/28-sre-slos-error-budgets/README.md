# 28 · SRE, SLIs, SLOs, and error budgets

[Index](../../README.md) · [← 27 Logging, tracing, profiling](../27-logging-tracing-profiling/README.md) · [29 Incidents and on-call →](../29-incidents-oncall/README.md)

> **In short:** Site reliability engineering (SRE) treats reliability as a measurable product feature with a budget. This chapter teaches what SRE is and how SRE teams work, why 100% is the wrong target, SLIs, SLOs, and SLAs, choosing and specifying SLIs, error budgets and burn rates with worked arithmetic, measuring SLOs with Prometheus, multiwindow burn-rate alerts, error budget policies, toil, production readiness reviews, and building an SRE function.

**Before you start:** Metrics and PromQL (chapter 26) and observability basics (chapter 25). Basic arithmetic with percentages.  
**Related topics:** [01 DevOps culture](../01-devops-culture/README.md) · [25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [34 Platform engineering](../34-platform-engineering/README.md) · [35 System design](../35-system-design-architecture/README.md) · [44 Troubleshooting method](../44-troubleshooting-method/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Shipping within an error budget |
| SRE | Core | The central SRE practice: SLIs, SLOs, and burn-rate alerts |
| Platform engineer | Core | SLOs for the platform and its services |

## Contents

- [1. What SRE is](#1-what-sre-is)
- [2. Why 100% is the wrong target](#2-why-100-is-the-wrong-target)
- [3. SLI, SLO, and SLA](#3-sli-slo-and-sla)
- [4. Choosing SLIs](#4-choosing-slis)
- [5. Writing an SLI specification](#5-writing-an-sli-specification)
- [6. Setting SLO targets and windows](#6-setting-slo-targets-and-windows)
- [7. Error budgets: the arithmetic](#7-error-budgets-the-arithmetic)
- [8. Measuring SLOs with Prometheus](#8-measuring-slos-with-prometheus)
- [9. Alerting on SLOs](#9-alerting-on-slos)
- [10. The error budget policy](#10-the-error-budget-policy)
- [11. Toil](#11-toil)
- [12. Production readiness reviews](#12-production-readiness-reviews)
- [13. Building an SRE function (for senior engineers)](#13-building-an-sre-function-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain what SRE is and why reliability targets are a business decision. Sections 3–6 teach SLIs and SLOs: definitions, choosing indicators, writing a specification, and picking targets. Sections 7–10 cover error budgets: the arithmetic, measuring them, alerting on them, and the policy that makes them useful. Sections 11–12 cover toil and production readiness. Section 13 is for senior engineers building an SRE function. Sections 14–17 are for practice.

## 1. What SRE is

**What it is.** Site reliability engineering applies software engineering to operating production systems: you measure reliability against explicit objectives, automate operational work, and use engineering time to make systems more reliable instead of only reacting to failures. Google describes it as what happens when you ask software engineers to design an operations function.

**Core ideas:**

| Idea | Meaning |
|---|---|
| Reliability is a feature | It is decided with the product owner and has a cost, like any feature |
| Measure what users experience | Objectives (SLOs) based on user-visible indicators (SLIs), not on server health |
| Error budgets | The allowed amount of unreliability; it balances shipping speed against stability |
| Limit toil | Manual, repetitive work is capped (commonly at 50% of an SRE's time) and engineered away |
| Blameless learning | Incidents produce learning and fixes, not blame (chapter 29) |
| Simplicity | Simpler systems fail less and are easier to repair |

### How SRE teams engage

| Model | How it works | Fits |
|---|---|---|
| Embedded SRE | SREs sit in product teams | Teams with high reliability needs and unusual systems |
| Consulting SRE | SREs advise and review, teams operate their own services | Many teams, limited SRE headcount |
| Infrastructure or platform SRE | SREs run shared infrastructure (clusters, databases, networking) | Organizations with a platform (chapter 34) |
| Product SRE with shared on-call | SREs share on-call for critical services with the developers | Critical, high-traffic services |
| "You build it, you run it" with SRE practices | Developers operate their services; SREs provide tools, standards, and coaching | Common in DevOps organizations |

**A warning sign:** an "SRE team" that only receives pages and tickets, without the authority or time to fix causes, is an escalation queue, not SRE. Engagement needs a scope, clear expectations, and exit criteria (for example, a service that keeps exhausting its budget goes back to its developers' on-call).

Chapter 1 compares DevOps, SRE, and platform engineering.

## 2. Why 100% is the wrong target

- **Users cannot tell the difference** beyond a point: their phones, Wi-Fi, and ISPs are less reliable than a 99.99% service.
- **Each extra "nine" costs much more** (redundancy, testing, slower releases) while delivering less value.
- **Your dependencies cap you**: a service that needs three dependencies at 99.95% each cannot exceed about 99.85% from those alone.
- **A 100% target leaves no room for change**: every release is a risk, so the only way to never fail is to never ship.

| Availability target | Allowed downtime per 30 days | Per year |
|---|---|---|
| 99% | 7.2 hours | 3.65 days |
| 99.5% | 3.6 hours | 1.83 days |
| 99.9% | 43.2 minutes | 8.76 hours |
| 99.95% | 21.6 minutes | 4.38 hours |
| 99.99% | 4.3 minutes | 52.6 minutes |
| 99.999% | 26 seconds | 5.3 minutes |

**"Should every service target five nines?"** No. Ask what users actually need, what dependencies allow, what the extra nine costs (engineering time, infrastructure, slower change), whether you can even measure that precisely, and what the business gains. Many internal services are fine at 99.5%; a payment path may need 99.95%.

## 3. SLI, SLO, and SLA

| Term | What it is | Example |
|---|---|---|
| **SLI** (service level indicator) | A measurement of a user-visible quality, usually a ratio of good events to eligible events | Share of checkout requests that succeed in under 300 ms |
| **SLO** (service level objective) | A target for an SLI over a window | 99.9% of checkout requests over a rolling 30 days |
| **SLA** (service level agreement) | A contract with consequences (credits, penalties) if missed | 99.5% monthly availability or 10% credit |

Set internal SLOs **stricter** than any external SLA, so you react before contracts are breached. Not every SLO needs an SLA; most never have one.

## 4. Choosing SLIs

### Common SLI types

| Service kind | SLI | Good event example |
|---|---|---|
| Request-driven (APIs, websites) | **Availability** | Request completed without a server error |
| | **Latency** | Request completed faster than a threshold |
| | Quality / correctness | Response complete and correct (not a degraded fallback) |
| Pipelines and batch jobs | **Freshness** | Data updated within the last N minutes |
| | **Correctness** | Output passes validation |
| | Coverage / completeness | Share of expected records processed |
| | Throughput | Jobs finished per hour versus required |
| Storage | **Durability** | Data written can be read back |
| | Availability and latency | Reads and writes succeed fast enough |

**An HTTP 200 can still be wrong.** A search that returns empty results because a dependency failed silently, or a checkout that "succeeds" but never creates the order, is not a good event. Add correctness checks (validation counters, synthetic transactions) for critical journeys.

### Where to measure

| Measurement point | Strengths | Blind spots |
|---|---|---|
| Application metrics | Detailed, easy to segment | Misses failures before requests reach the app |
| Load balancer or gateway logs | Sees all requests, including app crashes | Misses client-side and DNS failures |
| Synthetic probes | Detects outages even with no traffic | A few scripted paths; not real users |
| Client-side (real user monitoring, mobile telemetry) | Closest to the user's experience | Noisy, delayed, affected by users' networks |

Most teams start at the load balancer or application and add synthetic probes; the closer to the user, the better the SLI, at the cost of noise.

### Avoid these mistakes

- Measuring **health checks** instead of real requests (they almost always succeed).
- **Averaging journeys**: a failing payment path hidden inside a healthy homepage. Give critical journeys their own SLOs.
- Counting client errors (400s caused by bad input) as failures of your service, or excluding them all when some are your bugs.
- Using averages for latency instead of the share of requests under a threshold.

## 5. Writing an SLI specification

Write each SLI down precisely, so everyone measures the same thing:

| Part | Checkout example | Asynchronous export example |
|---|---|---|
| User journey | Customer completes checkout | Customer requests a data export and downloads it |
| SLI type | Availability and latency | Freshness and correctness |
| Eligible events | `POST /checkout` requests from real users (not probes, not internal tests) | Export jobs requested by customers |
| Good events | Status other than 5xx **and** completed within 300 ms at the load balancer | Job completed within 15 minutes of request **and** output file passes validation |
| Measurement point | Load balancer metrics | Job records in the database, plus the validation step |
| Window | Rolling 30 days | Rolling 30 days |
| Exclusions | Requests rejected for invalid input (4xx), traffic from load tests | Jobs cancelled by the customer |
| Missing data | No data during a scrape gap is **unknown**, not good: alert on missing data separately | A job with no completion record after 15 minutes counts as bad |
| Objective | 99.9% good | 99% good |

A template is available in [templates/slo.md](../../templates/slo.md).

## 6. Setting SLO targets and windows

- **Start from reality**: measure the SLI for a few weeks, then set a target near current performance (slightly better if users are unhappy). An SLO you already miss constantly will be ignored.
- **Ask what users need**: product owners and support tickets tell you where users notice problems.
- **Use several thresholds for latency**: for example 90% of requests under 300 ms **and** 99% under 1 second.
- **Rolling windows** (last 28 or 30 days) reflect what users recently experienced; **calendar windows** (this month) match business reporting and reset budgets on a date. Rolling windows are the usual choice for operations.
- **Low-traffic services**: a single failure can burn a large share of the budget. Use longer windows, synthetic traffic to have enough events, or count-based objectives ("no more than 3 failed exports per month").
- **Revisit** targets quarterly: too strict wastes effort, too loose fails users.

## 7. Error budgets: the arithmetic

```text
SLI                 = good eligible events / all eligible events
Allowed bad share   = 1 - SLO
Error budget        = eligible events × allowed bad share
Budget consumed     = bad events / error budget
Burn rate           = observed bad share / allowed bad share
```

**Worked example (request-based):** 1,000,000 eligible requests in the window, SLO 99.9%.
- Allowed bad share: 0.1%, so the budget is **1,000 bad requests**.
- 1,500 bad requests happened: 150% of the budget is consumed (500 over).
- Observed bad share 0.15% ÷ allowed 0.1% = **burn rate 1.5**.

**Burn rate** tells you how fast you spend the budget: at burn rate 1 you use exactly the whole budget by the end of the window; at 10 you would use it in a tenth of the window.

| Error rate (99.9% SLO) | Burn rate | Budget lasts (30-day window) |
|---|---|---|
| 0.05% | 0.5 | 60 days (you are fine) |
| 0.1% | 1 | 30 days |
| 0.6% | 6 | 5 days |
| 1.44% | 14.4 | about 2 days |
| 5% | 50 | about 14 hours |

**Time-based versus request-based budgets.** "43.2 minutes per 30 days" is a time-based view (bad minutes). Request-based budgets count bad requests; when traffic varies, ten minutes of failure at peak costs far more budget than ten minutes at night. Use request-based SLIs for request-driven services, and do not mix the two calculations.

## 8. Measuring SLOs with Prometheus

### Recording rules for the SLI

```yaml
groups:
  - name: slo-shop-checkout
    rules:
      # Request totals and errors, recorded once as 5-minute rates
      - record: slo:checkout_requests:rate5m
        expr: sum(rate(shop_http_requests_total{route="/checkout"}[5m]))
      - record: slo:checkout_errors:rate5m
        expr: sum(rate(shop_http_requests_total{route="/checkout", status=~"5.."}[5m]))

      # Error ratios over the windows used by burn-rate alerts
      - record: slo:checkout_errors:ratio_rate5m
        expr: slo:checkout_errors:rate5m / slo:checkout_requests:rate5m
      - record: slo:checkout_errors:ratio_rate30m
        expr: |
          sum(rate(shop_http_requests_total{route="/checkout", status=~"5.."}[30m]))
          / sum(rate(shop_http_requests_total{route="/checkout"}[30m]))
      - record: slo:checkout_errors:ratio_rate1h
        expr: |
          sum(rate(shop_http_requests_total{route="/checkout", status=~"5.."}[1h]))
          / sum(rate(shop_http_requests_total{route="/checkout"}[1h]))
      - record: slo:checkout_errors:ratio_rate6h
        expr: |
          sum(rate(shop_http_requests_total{route="/checkout", status=~"5.."}[6h]))
          / sum(rate(shop_http_requests_total{route="/checkout"}[6h]))
      - record: slo:checkout_errors:ratio_rate3d
        expr: |
          sum(rate(shop_http_requests_total{route="/checkout", status=~"5.."}[3d]))
          / sum(rate(shop_http_requests_total{route="/checkout"}[3d]))

      # Latency SLI: share of requests slower than 300 ms (le="0.3" must be a bucket boundary)
      - record: slo:checkout_slow:ratio_rate5m
        expr: |
          1 - (
            sum(rate(shop_http_request_duration_seconds_bucket{route="/checkout", le="0.3"}[5m]))
            / sum(rate(shop_http_request_duration_seconds_count{route="/checkout"}[5m]))
          )
```

### Compliance and remaining budget over 30 days

```promql
# Error ratio over 30 days, weighting each 5-minute slice by its traffic (a ratio of sums, not an average of ratios)
sum_over_time(slo:checkout_errors:rate5m[30d])
/
sum_over_time(slo:checkout_requests:rate5m[30d])
```

```promql
# Share of the error budget left (1 = untouched, 0 = spent, negative = overspent) for a 99.9% SLO
1 - (
  (sum_over_time(slo:checkout_errors:rate5m[30d]) / sum_over_time(slo:checkout_requests:rate5m[30d]))
  / 0.001
)
```

Averaging ratios (`avg_over_time` of a ratio) gives quiet hours the same weight as busy ones and misstates compliance. Sum the counts, then divide.

### Tools that generate this for you

Writing these rules by hand for every service is error-prone. Tools generate recording rules, alerts, and dashboards from a short SLO definition: **Sloth** and **Pyrra** (open source, for Prometheus), the **OpenSLO** specification (vendor-neutral format), and SLO features in Grafana, Datadog, Nobl9, and Google Cloud Monitoring. A Sloth example:

```yaml
version: "prometheus/v1"
service: "shop"
labels:
  owner: "team-shop"
slos:
  - name: "checkout-availability"
    objective: 99.9
    description: "Checkout requests that do not fail with a server error."
    sli:
      events:
        error_query: sum(rate(shop_http_requests_total{route="/checkout",status=~"5.."}[{{.window}}]))
        total_query: sum(rate(shop_http_requests_total{route="/checkout"}[{{.window}}]))
    alerting:
      name: CheckoutAvailability
      labels:
        team: shop
      page_alert:
        labels:
          severity: page
      ticket_alert:
        labels:
          severity: ticket
```

## 9. Alerting on SLOs

### Why not plain thresholds?

"Error rate above 1% for 5 minutes" pages for short blips that barely touch the budget, and stays silent for a 0.5% error rate that quietly burns the whole month's budget in a week. **Burn-rate alerts** page based on how fast you are spending the budget.

### Multiwindow, multi-burn-rate alerts

The Google SRE workbook's widely used starting point for a 30-day SLO:

| Burn rate | Long window | Short window | Budget used in the long window | Action |
|---|---|---|---|---|
| 14.4 | 1 hour | 5 minutes | 2% | Page |
| 6 | 6 hours | 30 minutes | 5% | Page |
| 1 | 3 days | 6 hours | 10% | Ticket |

- The **long window** makes sure enough budget is at stake to matter (14.4 × 1 h ÷ 720 h = 2%).
- The **short window** confirms the problem is still happening, so the alert resolves quickly after recovery.
- Treat these numbers as a starting point; tune them to your traffic, response times, and business impact.

```yaml
groups:
  - name: slo-shop-checkout-alerts
    rules:
      - alert: CheckoutErrorBudgetBurnFast
        expr: |
          slo:checkout_errors:ratio_rate1h > (14.4 * 0.001)
          and
          slo:checkout_errors:ratio_rate5m > (14.4 * 0.001)
        labels:
          severity: page
          slo: checkout-availability
        annotations:
          summary: "Checkout is burning its error budget fast (2% of the monthly budget in 1 hour)"
          runbook_url: "https://runbooks.example.com/shop/checkout-slo"
      - alert: CheckoutErrorBudgetBurnMedium
        expr: |
          slo:checkout_errors:ratio_rate6h > (6 * 0.001)
          and
          slo:checkout_errors:ratio_rate30m > (6 * 0.001)
        labels:
          severity: page
          slo: checkout-availability
        annotations:
          summary: "Checkout is burning its error budget (5% of the monthly budget in 6 hours)"
          runbook_url: "https://runbooks.example.com/shop/checkout-slo"
      - alert: CheckoutErrorBudgetBurnSlow
        expr: |
          slo:checkout_errors:ratio_rate3d > (1 * 0.001)
          and
          slo:checkout_errors:ratio_rate6h > (1 * 0.001)
        labels:
          severity: ticket
          slo: checkout-availability
        annotations:
          summary: "Checkout is steadily consuming its error budget"
          runbook_url: "https://runbooks.example.com/shop/checkout-slo"
```

**Low traffic** breaks this math: with ten requests an hour, one failure is a 10% error rate. Add a minimum request count to the conditions, use synthetic traffic, or use longer windows. Alert separately on **missing data** (the SLI query returning nothing), so a broken measurement does not look like perfect reliability.

## 10. The error budget policy

An SLO only changes behavior if everyone has agreed **in advance** what happens when the budget runs out.

```text
Error budget policy: shop checkout (example)

Scope:        Checkout availability and latency SLOs (99.9%, rolling 30 days).
Owners:       Shop engineering lead and product owner. Reviewed every quarter.

While budget remains:
  - Normal release pace. Teams may spend budget on experiments and risky migrations.

When the budget is exhausted (or forecast to be within 7 days):
  - Releases are limited to reliability fixes, security fixes, and changes that reduce risk.
  - The team prioritizes the top causes of budget burn from the postmortems.
  - Exceptions need approval from the engineering lead and product owner, recorded in the ticket.

When a single incident consumes more than 20% of the budget:
  - A postmortem is required, with action items prioritized in the next sprint.

Not covered by the freeze:
  - Security patches, legal requirements, and changes needed to restore service.

Disagreements are escalated to the head of engineering.
```

**Principles:** the policy guides decisions; it is not a punishment for reporting bad news. Product owners must agree to it (it trades features for reliability). Budget can be **spent** deliberately: on faster releases, experiments, or planned maintenance, which is the point of having one.

### SLO reviews

Review each SLO monthly: compliance, budget spent and by which incidents, alert quality (pages that were not real problems, problems that did not page), and whether the target still matches what users need.

## 11. Toil

**What it is.** Operational work that is manual, repetitive, automatable, reactive, without lasting value, and growing with the service. Restarting a stuck job every morning is toil; designing a better job scheduler is not.

| Step | How |
|---|---|
| Measure | Tag tickets and on-call tasks as toil; short surveys; on-call logs |
| Budget | Keep toil under a set share of time (Google's SRE guidance: below 50%) |
| Prioritize | The most frequent and most painful tasks first |
| Eliminate | Fix the root cause, automate, offer self-service, or stop doing the work entirely |

**Automation steps:** manual → documented runbook → script → self-service tool → fully automatic (self-healing). Not every task needs the last step. Automation can also do the **wrong** thing very fast: add safety checks, dry runs, rate limits, and a stop button (chapter 05).

## 12. Production readiness reviews

Before a service launches, or before SREs take part in operating it, check that it is ready:

| Area | Questions |
|---|---|
| SLOs | Are SLIs and SLOs defined and measured? Are burn-rate alerts in place? |
| Observability | Dashboards for the user journeys, logs with trace IDs, runbooks for every page |
| Capacity | Load-tested at the expected peak plus headroom? Autoscaling limits known? (chapter 31) |
| Failure modes | What happens when each dependency is slow or down? Timeouts, retries, fallbacks? (chapter 30) |
| Deployment | Progressive rollout, automatic rollback, tested database migrations (chapter 14) |
| Data | Backups and **tested** restores, retention, encryption (chapter 47) |
| Security | Threat model, least privilege, secrets management (chapters 22–24) |
| Operations | On-call rotation, escalation paths, ownership in the service catalog |
| Documentation | Architecture, dependencies, runbooks, known risks |

A readiness review is a conversation that finds risks, not a form to file. Record accepted risks with owners.

## 13. Building an SRE function (for senior engineers)

| Topic | Guidance |
|---|---|
| Charter | Write down what SRE owns, what it does not, the engagement models, and how services enter and leave SRE support |
| Skills | Software engineering plus systems knowledge: Linux, networking, distributed systems, observability, incident leadership |
| Platform leverage | Put reliability into the platform (chapter 34): SLO templates generated from the service catalog, standard burn-rate alerts, safe deployment defaults, so every team benefits without an SRE in the room |
| Working with product | Negotiate SLOs and budget policies with product owners; present reliability as user impact and risk, in business terms |
| Metrics | SLO attainment across services, toil share, pages per on-call shift, time to detect and restore, postmortem action completion, share of services meeting readiness standards |
| On-call health | A sustainable rotation (enough people, limited pages per shift, compensation, follow-the-sun where possible) (chapter 29) |
| Reliability roadmap | Use postmortem themes, budget burn analysis, and readiness gaps to plan engineering work |
| Anti-patterns | SRE as a renamed operations team, SLOs nobody uses for decisions, error budget policies ignored under pressure, reliability work that never wins against features |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| The SLO is always 100% while users complain | SLI measures health checks or the wrong place; failures happen before the service | Measure real user requests at the edge; add synthetic and client-side signals |
| SLO looks healthy, but one feature is broken | Journeys averaged together | Separate SLOs for critical journeys |
| Burn-rate alerts are noisy | Low traffic, too-short windows, missing short-window confirmation | Minimum request counts, longer windows, multiwindow conditions |
| A missed alert during an outage | Missing data treated as good, or the metric disappeared | Alert on absent data; initialize series; monitor the monitoring |
| Teams ignore exhausted budgets | No agreed policy, or leadership overrides it every time | Write the policy with product owners; record exceptions and review them |
| Latency SLO cannot be computed exactly | Threshold not a histogram bucket boundary | Add the threshold as a bucket |
| Compliance numbers differ between tools | Different windows (rolling versus calendar) or averaging ratios | Agree on the definition; sum events, then divide |
| A single incident wipes out the budget | Large blast radius, slow detection | Improve rollout safety and detection; postmortem actions |
| Toil keeps growing | No measurement or budget; automation never prioritized | Track toil, set a cap, reserve engineering time |

## 15. Practice labs

### Lab 1: error budget arithmetic (basic)

Run the calculator from [Project 6](../../projects/06-slo-incident/README.md): `python3 projects/06-slo-incident/budget.py --total 1000000 --bad 1500 --target 0.999`, and its tests. Then calculate by hand, and check with the tool: the budget for 2.5 million requests at 99.95%, and the burn rate if 0.4% of them fail.

### Lab 2: burn rates and alert thresholds (basic)

```python
"""Error budgets and burn rates for a request-based SLO."""
SLO = 0.999                      # 99.9% of eligible requests must be good
PERIOD_HOURS = 30 * 24           # 30-day SLO window
allowed_bad = 1 - SLO            # 0.1% of requests may fail

def burn_rate(bad_fraction):
    return bad_fraction / allowed_bad

def budget_used(rate, window_hours):
    """Share of the whole period's budget consumed if this burn rate lasts for the window."""
    return rate * window_hours / PERIOD_HOURS

print("Downtime allowed by common targets (time-based view):")
for target in (0.99, 0.995, 0.999, 0.9995, 0.9999, 0.99999):
    minutes_30d = (1 - target) * PERIOD_HOURS * 60
    print(f"  {target * 100:.3f}%  {minutes_30d:8.1f} min per 30 days  {minutes_30d * 365 / 30 / 60:7.2f} h per year")

print("\nWhat an error rate means for a 99.9% SLO:")
for errors in (0.0005, 0.001, 0.006, 0.0144, 0.05):
    rate = burn_rate(errors)
    print(f"  {errors * 100:5.2f}% errors -> burn rate {rate:5.1f}; budget gone in {PERIOD_HOURS / rate / 24:6.1f} days")

print("\nMultiwindow alert thresholds (from the SRE workbook):")
for rate, long_w, short_w, action in ((14.4, 1, 5 / 60, "page"), (6, 6, 0.5, "page"), (1, 72, 6, "ticket")):
    print(f"  burn > {rate:4} over {long_w:>2} h and {short_w * 60:>3.0f} min -> {action}: "
          f"{budget_used(rate, long_w) * 100:.0f}% of the 30-day budget used in the long window")
```

Run it, then change `SLO` to 0.9995 and explain why the same error rate now pages sooner. Calculate what error rate triggers the fast-burn page for a 99.5% SLO.

### Lab 3: write two SLI specifications (intermediate)

Using the template, write complete specifications (journey, eligible and good events, measurement point, window, exclusions, missing-data behavior, target) for the sample service's `/work` endpoint and for an asynchronous "export report" job. Explain why HTTP status alone is not enough for the export.

### Lab 4: SLO rules with tests (intermediate)

Adapt the recording and alerting rules from sections 8 and 9 to the sample service in [Project 5](../../projects/05-observability/README.md) (its metric is `field_guide_requests_total` with `route` and `status` labels). Write `promtool` tests (chapter 26) with input series where 2% of requests fail for two hours, and assert that the fast-burn page fires and the slow-burn ticket does not yet. Then run the sample service with `FAIL_EVERY=50` and watch the burn-rate panels in Grafana.

### Lab 5: generate SLO rules with a tool (intermediate)

Install Sloth or Pyrra, write the SLO definition from section 8 for the sample service, generate the rules, and compare them with your hand-written ones. Which windows and burn rates did the tool choose?

### Lab 6: a toil audit (advanced)

For two weeks (or from memory of recent on-call shifts), list every operational task: what it was, how long it took, how often it happens, and whether it is toil. Rank by total time, and write an elimination plan for the top three (fix the cause, automate, self-service, or stop).

### Lab 7: a production readiness review (advanced)

Run a readiness review on the sample service (or one of yours) with the checklist in section 12. For each gap, write the risk, the owner, and whether it blocks launch. Run the 30-minute incident tabletop in Project 6 and add what you learned.

### Lab 8: an SLO and budget policy negotiation (senior)

Role-play (or write) the conversation with a product owner who wants 99.99% for a new feature with a fixed launch date. Prepare: the cost of each extra nine for this service, dependency limits, current measured reliability, a proposed SLO and error budget policy, and what you would ask for in return (engineering time, rollout constraints). Write the agreed policy.

## 16. Interview questions

<details><summary><b>1. (Basic) What is the difference between an SLI, an SLO, and an SLA?</b></summary>

An SLI is a measurement of user-visible quality, usually a ratio of good to eligible events. An SLO is the target for that SLI over a window. An SLA is a contract with consequences if a level is missed; internal SLOs should be stricter than any SLA.

</details>

<details><summary><b>2. (Basic) What is an error budget?</b></summary>

The amount of unreliability the SLO allows: eligible events multiplied by one minus the target. For one million requests at 99.9%, it is 1,000 bad requests. It turns reliability into a resource the team can spend on releases and experiments, and a signal to slow down when it runs out.

</details>

<details><summary><b>3. (Basic) Should every service target five nines?</b></summary>

No. Each nine costs much more and users often cannot tell the difference. Decide from user expectations, dependency limits, the cost of the extra reliability, measurement precision, operational capability, and the business value. Many services are well served by 99.5% to 99.9%.

</details>

<details><summary><b>4. (Basic) What is toil?</b></summary>

Manual, repetitive, automatable, reactive work without lasting value that grows with the service. SRE teams measure it, cap it (Google suggests below 50% of time), and engineer it away by fixing causes, automating, or offering self-service.

</details>

<details><summary><b>5. (Intermediate) How do you choose a good SLI?</b></summary>

Start from user journeys and what users notice: availability and latency for requests, freshness and correctness for pipelines, durability for storage. Measure as close to the user as practical, count real eligible events (not health checks), define good precisely (including correctness), and keep critical journeys separate.

</details>

<details><summary><b>6. (Intermediate) What is a burn rate?</b></summary>

The observed bad share divided by the allowed bad share. Burn rate 1 spends exactly the budget over the SLO window; 14.4 spends a 30-day budget in about two days. It is the basis of SLO alerting.

</details>

<details><summary><b>7. (Intermediate) Explain multiwindow, multi-burn-rate alerting.</b></summary>

Alerts fire when the burn rate exceeds a threshold over a long window (so enough budget is at stake) and a short window (so the problem is still happening). A common starting point for 30 days: page on 14.4 over 1 hour and 5 minutes, page on 6 over 6 hours and 30 minutes, ticket on 1 over 3 days and 6 hours.

</details>

<details><summary><b>8. (Intermediate) What should an error budget policy contain?</b></summary>

Scope and owners, what happens when budget remains, what changes when it is exhausted (for example only reliability and security changes), thresholds for mandatory postmortems, exceptions and who approves them, what is never frozen (security fixes, recovery), escalation, and a review schedule. It must be agreed with product owners in advance.

</details>

<details><summary><b>9. (Advanced) How do you handle SLOs for a low-traffic service?</b></summary>

One failure can burn a large share of the budget, so use longer windows, add synthetic traffic to get enough events, use count-based objectives, require a minimum number of requests in alert conditions, and alert on missing data separately.

</details>

<details><summary><b>10. (Advanced) The SLO dashboard is green, but customers complain. What is wrong?</b></summary>

The SLI probably measures the wrong thing or place: health checks, server-side only (missing DNS, TLS, client failures), averaged journeys hiding a failing path, status codes that hide incorrect results, or missing data treated as good. Validate the SLI against user reports and add edge, synthetic, or client-side measurements.

</details>

<details><summary><b>11. (Advanced) Why compute compliance as a ratio of sums instead of averaging ratios?</b></summary>

Averaging per-interval ratios gives quiet periods the same weight as busy ones, so a failure at peak traffic is understated. Summing good and total events over the window, then dividing, weights every request equally.

</details>

<details><summary><b>12. (Advanced) What is a production readiness review?</b></summary>

A structured review before launch (or before SRE engagement) covering SLOs and alerts, observability and runbooks, capacity and load tests, failure modes and dependencies, deployment and rollback, backups and restores, security, on-call ownership, and documentation. It finds risks and records accepted ones with owners.

</details>

<details><summary><b>13. (Senior) How would you introduce SLOs in an organization that has none?</b></summary>

Start with one or two critical user journeys, measure current performance, set achievable targets with product owners, generate rules and dashboards from templates, replace noisy threshold alerts with burn-rate alerts, agree on a lightweight budget policy, review monthly, and then scale through the platform and service catalog.

</details>

<details><summary><b>14. (Senior) How do you know whether your SRE function is working?</b></summary>

SLO attainment and budget use across services, pages per shift and on-call health, toil share, time to detect and restore, postmortem action completion, readiness coverage, and whether reliability data actually changes decisions (release pace, roadmap priorities).

</details>

## 17. Cheat sheet

| Formula | Meaning |
|---|---|
| SLI = good ÷ eligible | Measured reliability |
| Budget = eligible × (1 − SLO) | Allowed bad events |
| Burn rate = bad share ÷ (1 − SLO) | Speed of spending the budget |
| Budget used = burn rate × window ÷ SLO period | Share of budget spent if the burn continues for the window |
| Budget lasts = SLO period ÷ burn rate | Time until it is gone |

| Target | Per 30 days | Per year |
|---|---|---|
| 99.9% | 43.2 min | 8.76 h |
| 99.95% | 21.6 min | 4.38 h |
| 99.99% | 4.3 min | 52.6 min |

| Burn rate | Long / short window | Budget used | Action |
|---|---|---|---|
| 14.4 | 1 h / 5 min | 2% | Page |
| 6 | 6 h / 30 min | 5% | Page |
| 1 | 3 d / 6 h | 10% | Ticket |

| Remember | Detail |
|---|---|
| Measure users, not servers | Real requests, near the edge, journeys separate |
| Missing data is not good data | Alert on absence |
| Ratio of sums | Not an average of ratios |
| Policy first | Agreed with product before the budget runs out |
| Toil | Measured, capped, engineered away |

## References

- [Google SRE book: service level objectives](https://sre.google/sre-book/service-level-objectives/)
- [Google SRE book: embracing risk](https://sre.google/sre-book/embracing-risk/)
- [Google SRE book: eliminating toil](https://sre.google/sre-book/eliminating-toil/)
- [SRE workbook: implementing SLOs](https://sre.google/workbook/implementing-slos/)
- [SRE workbook: alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
- [SRE workbook: example error budget policy](https://sre.google/workbook/error-budget-policy/)
- [The Art of SLOs (Google)](https://sre.google/resources/practices-and-processes/art-of-slos/)
- [OpenSLO specification](https://github.com/OpenSLO/OpenSLO)
- [Sloth](https://sloth.dev/)
- [Pyrra](https://github.com/pyrra-dev/pyrra)

---

[Index](../../README.md) · [← 27 Logging, tracing, profiling](../27-logging-tracing-profiling/README.md) · [29 Incidents and on-call →](../29-incidents-oncall/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

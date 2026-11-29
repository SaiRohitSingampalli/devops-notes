# Project 6 — Define an SLO and run an incident drill

[All projects](../README.md) · [SRE chapter](../../topics/28-sre-slos-error-budgets/README.md)

**Goal:** connect a user-centered objective to alerts, response, and learning.  
**Needs:** Python 3.12; optional local service/Prometheus for live evidence. The arithmetic tests were executed during authoring; the tabletop is for you to perform.

## 1. Specify the measurement

Use the [SLO template](../../templates/slo.md). For the sample, define eligible work requests and successful status responses at a stated measurement point. Exclude probes and metrics. Explain that this toy success definition does not establish business correctness or client-observed delivery.

Choose a 99.9% request-success objective over a rolling 30-day window for the arithmetic exercise. This is a teaching target, not a recommendation for every service.

```bash
python3 projects/06-slo-incident/budget.py --total 1000000 --bad 1500 --target 0.999
python3 -m unittest discover -s projects/06-slo-incident -v
```

Expected: 1,000 allowed bad events, 150% consumed, minus 500 events remaining, and burn rate 1.5 for the supplied aggregate window. The calculator does not ingest time series or produce multiwindow alerts. A short-window burn rate and a full-window budget describe different periods.

## 2. Run a 30-minute tabletop

| Minute | Inject | Required response |
|---|---|---|
| 0 | Work failures rise; health checks are green | Confirm impact and measurement |
| 5 | A configuration change happened just before impact | Form and test a hypothesis |
| 10 | One dashboard is stale | Seek independent evidence |
| 15 | A rollback option is available | Explain compatibility and risk |
| 20 | Errors drop, but backlog remains | Verify recovery and residual impact |
| 25 | Customer asks for a cause | Separate known facts from investigation |
| 30 | Service is stable | Handoff, preserve timeline, schedule review |

Use the incident runbook and assign commander, technical lead, and communication roles; one learner can write all three perspectives. If using the sample app, set `FAIL_EVERY=5` in the lab and recover by removing the fault configuration.

## 3. Write the postmortem

Record user impact, detection delay, timeline, evidence, decisions, recovery, and contributing conditions. Add at most three high-value actions with owners, acceptance criteria, and priorities. Include one improvement to measurement or response, not only a code fix.

## 4. Explain the policy

What changes are allowed while the error budget is exhausted? Which security or recovery changes remain urgent? Who decides, and when is the policy reviewed? Avoid treating the budget as a punishment or an excuse to ignore a small but severe user cohort.

## Acceptance and cleanup

Deliver the SLI specification, calculator output, alert proposal, incident timeline, and postmortem. Explain low traffic and missing-data behavior. Stop any local service and remove any temporary monitoring silences you created.

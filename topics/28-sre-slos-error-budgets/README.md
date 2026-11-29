# SRE, SLIs, SLOs, and error budgets

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Metrics, user journeys, and basic arithmetic.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Reliability is a product decision

Site reliability engineering applies software engineering to operating dependable systems. It includes service objectives, automation, capacity, incident learning, and reducing unsustainable manual work. The purpose is to meet user needs at an acceptable cost and pace of change.

An **SLI** is a measured indicator, such as the fraction of eligible checkout requests completed correctly within a threshold. An **SLO** is its target over a defined window. An **SLA** is an agreement with specified consequences; it should not be confused with an internal engineering target.

## Write a complete SLI specification

State the user journey, eligible events, good events, measurement point, time window, exclusions, and missing-data behavior. Availability, latency, freshness, correctness, and durability answer different questions. HTTP 200 can still represent an incorrect business result.

For a request-based SLI:

```text
SLI = good eligible events / all eligible events
Allowed bad fraction = 1 - SLO
Error budget = eligible events × allowed bad fraction
Burn rate = observed bad fraction / allowed bad fraction
```

Example: with one million eligible requests and a 99.9% objective, the budget is 1,000 bad requests. At a 1% error fraction, burn rate is 10. For a time-based 99.9% objective over exactly 30 days, the budget is 43.2 minutes. That time calculation is not interchangeable with a request-based budget when traffic varies.

## Alert on actionable budget consumption

Fast burn may require paging; slow sustained burn may warrant a ticket. Combine a longer window with a shorter confirmation window to reduce stale alerts. Tune thresholds around response time, traffic volume, and business impact; low-volume services need special treatment.

For a 30-day window with roughly steady traffic, a burn rate of 14.4 over one hour consumes about 2% of the total budget: `14.4 × 1 / 720`. This is an illustrative starting calculation, not a universal alert threshold. The short-window confirmation checks whether excessive burning continues.

## Error-budget policy

Agree in advance what happens when reliability deteriorates: reduce risky changes, prioritize remediation, require additional review, or pause selected releases. Security fixes and recovery work may still be urgent. The policy should guide decisions rather than punish a team for reporting bad news.

Review objectives with product owners. A target too low fails users; a target far above need can consume effort better spent elsewhere. Separate critical user journeys instead of averaging a failing payment path into a healthy homepage.

## SRE operating model

Define production readiness, ownership, on-call expectations, escalation, toil measurement, and the engineering time needed to improve the service. SRE engagement should have scope and exit criteria. A team that only receives pages without authority to fix causes is an escalation queue, not a sustainable reliability function.

## Practice and interview

Use [Project 6](../../projects/06-slo-incident/README.md) to calculate budgets and conduct an incident exercise. Write an SLI for an asynchronous export job using completion deadline and correctness rather than HTTP availability.

**Interview:** “Should every service target five nines?” Ask about user expectations, dependency limits, cost, measurement precision, operational capability, and the business value of additional reliability.

## Official references and further study

- [Google SRE: service level objectives](https://sre.google/sre-book/service-level-objectives/)
- [SRE workbook: implementing SLOs](https://sre.google/workbook/implementing-slos/)
- [SRE workbook: alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
- [Google SRE: eliminating toil](https://sre.google/sre-book/eliminating-toil/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

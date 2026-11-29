# System design, architecture decisions, and production readiness

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Cloud, data, reliability, identity, and delivery fundamentals.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Requirements before components

Begin with users, critical journeys, traffic shape, data volume, latency, correctness, availability, recovery, privacy, and cost constraints. Ask which requirements are hard obligations and which are preferences. State assumptions explicitly and update them when evidence changes.

Estimate orders of magnitude before selecting products. A design for a hundred requests per second may differ from one for a million, but both need clear ownership and recovery. Avoid introducing distributed complexity merely because an interview diagram has room for more boxes.

## Design in layers

1. Define external contracts and data ownership.
2. Identify stateful and stateless components.
3. Trace synchronous and asynchronous dependencies.
4. Choose placement and failure boundaries.
5. Add identity, authorization, encryption, and audit.
6. Define deployment, observability, capacity, and recovery.
7. Revisit cost, complexity, and operating skill.

Prefer a modular monolith when it meets the need and allows clear internal boundaries. Microservices can support independent ownership and scaling, while adding network, consistency, testing, and operations costs. Decomposition should follow meaningful domain and team boundaries.

## Reliability reasoning

For independent serial dependencies that must all succeed, multiplying their availabilities can provide a rough model. Real failures are often correlated, dependencies may have fallbacks, and measured service behavior is more important than a simplistic formula.

Identify common-mode failures: shared identity, DNS, region, deployment pipeline, configuration, database, or operator action. Redundant instances sharing one broken dependency are not independent redundancy.

## Architecture decision records

An ADR should state context, requirements, options, decision, consequences, evidence, and conditions for revisiting. Record rejected options fairly. A decision made for a small team can be correct even if a larger organization would choose differently.

Use the [ADR template](../../templates/architecture-decision.md). Review decisions when workload, team, pricing, service limits, or risk materially changes, not merely because a new tool becomes fashionable.

## Production readiness

| Area | Evidence expected |
|---|---|
| Ownership | Team, on-call, dependencies, escalation |
| Reliability | SLOs, failure model, capacity and overload behavior |
| Delivery | Versioned artifacts, tests, migration and recovery path |
| Security | Threat model, scoped identity, secrets and audit |
| Data | Backup/restore, retention, integrity and deletion |
| Operations | Dashboards, runbooks, support and cost visibility |

Readiness is proportional to risk. A time-limited internal prototype does not need the same controls as a critical transaction platform, but its limitations should be explicit.

## Practice and interview

Design an order-processing service in forty minutes. Spend the first part clarifying requirements, then draw the data and failure paths, and finish with operations and tradeoffs. Change one requirement halfway through and explain how the design adapts.

**Interview:** “What is the best architecture?” A strong answer identifies requirements, alternatives, tradeoffs, validation, and operating cost. There is no context-free winning diagram.

## Official references and further study

- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/)
- [Azure architecture patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/)
- [Google SRE: production readiness](https://sre.google/sre-book/evolving-sre-engagement-model/)
- [C4 model](https://c4model.com/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

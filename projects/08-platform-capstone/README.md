# Project 8 — Design a production platform as a principal engineer

[All projects](../README.md) · [Platform chapter](../../topics/34-platform-engineering/README.md)

**Goal:** integrate architecture, delivery, security, reliability, cost, and organizational ownership.  
**Mode:** design-first capstone; no cloud resources are created by this repository. An optional implementation requires your own sandbox and cost controls.

## Scenario and declared assumptions

A fictional company has six application teams, thirty services, and one small platform team. Releases require manual environment setup and operational ownership is inconsistent. The business wants faster onboarding and fewer deployment incidents.

For this exercise, assume 2,000 peak HTTP requests per second across the platform, a critical checkout journey, a relational order database, asynchronous workers, and one primary region. These numbers are invented design inputs. Clarify missing requirements rather than pretending they are enough for production sizing.

## Required deliverables

1. **Requirements:** user journeys, SLOs, RTO/RPO, security/data constraints, budget assumptions, and explicit non-goals.
2. **Architecture:** compute/data/network boundaries, trust paths, failure domains, and ownership. Compare managed containers, Kubernetes, and VMs before choosing.
3. **Delivery:** source review, build identity, tests, artifact provenance, deployment, schema changes, progressive exposure, and recovery.
4. **Self-service:** one service-onboarding workflow with inputs, status, errors, quota, permissions, and cleanup.
5. **Operations:** dashboards, alert routes, incident roles, runbooks, backup/restore, capacity, and upgrade strategy.
6. **Cost:** low/expected/peak model, major uncertain inputs, allocation, and unit economics. Use current official pricing for any real estimate.
7. **Migration:** pilot team, compatibility, adoption support, exceptions, and retirement of old workflows.
8. **Decision records:** at least three ADRs with alternatives and conditions for revisiting.

## Design review challenges

| Injected change | What your design must explain |
|---|---|
| Primary zone fails at peak | Remaining capacity and shared dependencies |
| New release corrupts event schema | Detection, compatibility, replay and recovery |
| Identity provider is unavailable | Existing workload behavior and audited emergency access |
| Platform team is reduced | Operational simplification and ownership priorities |
| Cost doubles unexpectedly | Attribution, unit metrics, hypotheses and controls |
| A team needs a special runtime | Exception contract and support boundary |
| Region recovery is required | Data authority, keys, quotas, RTO/RPO evidence |

## Suggested implementation slices

Start with the local service and tests. Add a reviewed pipeline, a deployment target, a clear SLO, and a restore test. Only then add a catalog or portal if it solves a demonstrated discovery or self-service problem. Keep each slice independently useful and reversible where feasible.

## Scoring rubric

Score each area from 0 to 3: requirements, correctness, failure handling, security, delivery, observability, cost, ownership, and communication. Zero means absent; one means named; two means coherently designed; three means supported by measured evidence or a defensible experiment. A polished diagram without recovery and ownership should not score highly.

## Interview presentation

Prepare a ten-minute explanation with two minutes for requirements, four for architecture/tradeoffs, two for operations, and two for rollout/results. Clearly label proposed behavior versus tested behavior. Use this as a portfolio project, never as a fabricated production employment story.

**Cleanup:** none for the design-only exercise. For an implementation, list and remove sandbox resources after preserving needed evidence; verify billing and retained storage rather than assuming a deleted application removed everything.

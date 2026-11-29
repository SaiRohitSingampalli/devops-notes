# Release engineering, progressive delivery, and migrations

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** CI/CD, application health, and data compatibility.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Deployment and release are different decisions

Deployment changes running software. Release exposes behavior to users. Feature flags can separate the two, but flags need owners, expiry dates, tested combinations, and safe defaults. A forgotten flag becomes another compatibility branch to maintain.

Every release should identify the artifact, configuration, data/schema assumptions, audience, observation period, success criteria, and recovery path. Fast deployment without fast detection and recovery is incomplete.

## Strategy selection

| Strategy | Strength | Main risk |
|---|---|---|
| Rolling update | Gradual replacement with moderate extra capacity | Mixed-version compatibility |
| Blue/green | Distinct old/new environments and traffic switch | Shared state and doubled capacity |
| Canary | Limits initial exposure and gathers evidence | Weak statistics or unrepresentative users |
| Feature flag | Separates code deployment from exposure | Flag sprawl and unsafe combinations |
| Recreate | Simple when downtime is acceptable | Explicit service interruption |

A canary needs a control, representative traffic, minimum sample size, and metrics tied to user outcomes. Comparing an idle new replica with a busy old fleet can hide a regression. Low-traffic services may need synthetic tests and a longer observation window.

## A release decision

Example policy for a sandbox experiment: promote only after smoke tests pass, no new severe error class appears, latency stays within an agreed bound, and the SLO burn rate remains acceptable for the observation window. The exact thresholds must come from service behavior and risk, not this paragraph.

Pause or abort when evidence is missing, not only when evidence is bad. A broken telemetry pipeline should not automatically count as a healthy canary. Maintain an operator override with audit and a clear owner.

## Database changes: expand and contract

1. Add a backward-compatible schema or API capability.
2. Deploy code that tolerates old and new forms.
3. Backfill using bounded, observable batches with restartability.
4. Verify completeness and switch reads/writes deliberately.
5. Remove obsolete behavior only after old versions and rollback needs expire.

Avoid a single release that drops a column and deploys code depending on its replacement. Dual writes can diverge; define reconciliation and the source of truth. For critical data, design rollback around data semantics, not merely an application image.

## Operational mechanics

Drain connections and stop new work before termination. Budget time for load-balancer propagation, keep-alive connections, and long-running jobs. Test how clients retry during failover. Record deployment annotations in telemetry so incidents can be correlated with changes.

Use immutable release artifacts, release notes, versioned configuration, compatibility checks, and a rehearsed rollback or roll-forward. Reverting code may be unsafe after an irreversible migration; restoring a database may discard legitimate new writes.

## Practice and interview

Introduce a deliberate error in the sample service's `/work` response in a lab. Design a canary analysis that catches it even though `/healthz` remains healthy. Then describe how the analysis changes for a batch processor without HTTP traffic.

**Interview:** “Blue/green makes rollback instant.” Challenge the assumption using database changes, queued messages, cache formats, external side effects, DNS caching, and long-lived connections.

## Official references and further study

- [Argo Rollouts concepts](https://argo-rollouts.readthedocs.io/en/stable/concepts/)
- [Google SRE: release engineering](https://sre.google/sre-book/release-engineering/)
- [AWS Builders Library: safe deployments](https://aws.amazon.com/builders-library/automating-safe-hands-off-deployments/)
- [OpenFeature specifications](https://openfeature.dev/specification/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

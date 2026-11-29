# Platform engineering and internal developer platforms

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** CI/CD, cloud operations, service ownership, and product thinking.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## A platform is an internal product

A platform offers supported capabilities that help teams deliver and operate software. Its customers are developers and operators with real constraints. A portal can expose the platform, but a portal without reliable workflows, ownership, and support is a catalog UI.

Start with recurring friction: environment provisioning, deployment setup, identity, observability, or service onboarding. Choose one user journey and measure its completion time, failure rate, and support burden before building a broad platform.

## Design supported paths

A supported path might create a repository, pipeline, sandbox, workload identity, telemetry, service catalog entry, and ownership metadata. The output should be understandable and maintainable by the consuming team. Avoid generating a pile of configuration nobody knows how to upgrade.

Provide sensible defaults, versioned templates, documented interfaces, and an escape path for legitimate requirements. Exceptions should reveal unmet needs rather than automatically becoming policy violations.

## Product and technical interfaces

| Interface | Contract to define |
|---|---|
| Service template | Inputs, generated output, ownership, upgrade path |
| Environment API | Provisioning status, quota, permissions, deletion behavior |
| Deployment service | Artifact identity, policy, progress, recovery |
| Catalog | Ownership, dependencies, lifecycle, documentation |
| Support | Service hours, SLO, escalation, deprecation policy |

Backstage can provide catalog and developer-portal capabilities. Its ownership metadata is useful for discovery; do not treat a display field as an authorization system. Integrate with authoritative identity and access controls.

## Architecture

Prefer stable APIs and asynchronous status for operations that take time. Provisioning requests should have idempotency, durable state, observable progress, cancellation semantics, and cleanup. Platform controllers need the same security and recovery scrutiny as production services.

Separate tenant scopes and constrain platform credentials. A central automation identity with access to every account creates a large failure domain. Consider delegated roles, per-tenant workers, and bounded operations.

## Measure usefulness

Track successful self-service completion, time to first deployment, adoption, support tickets, change lead time, and user-reported friction. Adoption forced by policy does not establish product value. Cost per environment and reliability of platform workflows matter too.

Maintain platform SLOs and error budgets. A platform that blocks all releases during its own outage needs a recovery path proportionate to that dependence.

## Practice and interview

Design one “new HTTP service” workflow. Specify the API, user-visible stages, failure recovery, generated ownership, and how the template will be upgraded across fifty services. Use [Project 8](../../projects/08-platform-capstone/README.md).

**Interview:** “Should we build an internal developer platform?” Ask which repeated problems exist, whether existing services solve them, who will own the product, and what measurable outcome justifies ongoing maintenance.

## Official references and further study

- [CNCF platform engineering maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)
- [Backstage catalog descriptors](https://backstage.io/docs/features/software-catalog/descriptor-format/)
- [Backstage software templates](https://backstage.io/docs/features/software-templates/)
- [DORA platform engineering capability](https://dora.dev/capabilities/platform-engineering/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

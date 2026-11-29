# DevOps, delivery systems, and engineering culture

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** None.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## The model

DevOps is the practice of improving how an organization changes and operates software. A pipeline is one mechanism; ownership, feedback, architecture, and working agreements determine whether that mechanism helps. Development and operations are activities that must cooperate even when separate teams perform them.

Follow one change from a customer request to a measured outcome. Include discovery, implementation, review, tests, security checks, deployment, operation, and feedback. A five-minute build does little for a change waiting ten days for an approval. Optimize the whole path rather than the busiest team.

## Foundations to learn

- **Small batches:** fewer changes per release make failures easier to attribute and recovery easier to rehearse.
- **Continuous integration:** merge frequently into a shared, healthy branch and resolve broken builds promptly.
- **Continuous delivery:** keep a releasable artifact available. A person may still decide when to release.
- **Continuous deployment:** eligible changes automatically reach production after agreed checks.
- **Shared ownership:** an explicit service owner maintains its runtime, SLOs, dependencies, documentation, and retirement plan.
- **Toil:** repetitive operational work that scales with service growth and creates little lasting improvement. Some operations are necessary; measure before automating.
- **Feedback:** connect user outcomes and production behavior to design decisions, rather than ending responsibility at merge.

## Measurement without gaming

DORA's current delivery model contains change lead time, deployment frequency, failed deployment recovery time, change fail rate, and deployment rework rate. The recovery metric concerns failed deployments, not every kind of incident. Define the event boundaries and denominator before constructing dashboards. Compare a service with its own history and business context, not engineers against one another. [DORA metric definitions](https://dora.dev/guides/dora-metrics/).

Add operational and human measures: SLO attainment, paging load, customer success, time waiting for platform support, and cost per useful transaction. These answer different questions; a single composite score can hide deterioration.

Example: a team deploys twice a week because a shared test environment is booked solid. Buying faster runners will not remove that queue. Ephemeral environments or reducing unnecessary environment coupling may help. Establish a baseline, change one constraint, and measure the result.

## Operating agreements

| Agreement | Concrete implementation |
|---|---|
| Who owns production? | Service catalog entry, primary team, escalation contact |
| What counts as healthy? | User-centered SLI and agreed SLO |
| Who can change it? | Reviewed repository rules and deployment identity |
| What happens during an incident? | Incident commander, communication cadence, recovery authority |
| How do we improve? | Funded follow-up work with owners and due dates |

Create a definition of done that includes observability, rollback or roll-forward, capacity, data migration safety, documentation, and operational ownership. Adapt the depth to the risk of the change; editing copy does not need the same process as changing a payment ledger.

## Principal-level judgment

Team boundaries create technical boundaries. If every release requires coordination across six teams, inspect dependencies, contracts, and decision rights before adding more orchestration. A platform team should reduce recurring product-team work while preserving an understandable escape path.

Avoid turning DevOps into a ticket queue that absorbs every operational task. Avoid enforcing a tool before identifying the repeated problem it solves. A useful strategy names the constraint, the proposed intervention, the measurable outcome, and what would disprove the proposal.

## Practice and interview

Map a real or sample delivery process. Record elapsed time and active work time at every stage. Propose two changes, explain their risks, and choose one experiment lasting two weeks.

**Question:** “Our deployment frequency doubled. Did DevOps improve?”  
**Strong answer:** Ask whether customer outcomes, change failure, rework, and team load improved. More deployments alone cannot establish improvement.

## Official references and further study

- [DORA delivery metrics](https://dora.dev/guides/dora-metrics/)
- [DORA capability catalog](https://dora.dev/capabilities/)
- [Google SRE: eliminating toil](https://sre.google/sre-book/eliminating-toil/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

# CI/CD architecture and pipeline design

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Git, builds, tests, and artifact identity.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Model the pipeline as a trust boundary

A pipeline executes code from repositories, dependencies, tools, and contributors. It may also hold permission to publish artifacts or change production. Separate untrusted validation from privileged release work, and ensure an untrusted result cannot silently become a trusted deployment instruction.

A useful delivery path is: validate source, test, build once, publish immutable artifact, verify policy, deploy to a controlled environment, observe, and promote or recover. Parallelize independent work, but preserve dependencies between evidence and the artifact being released.

## Pipeline stages and evidence

| Stage | Evidence to retain |
|---|---|
| Source validation | Reviewed commit, ownership approval, syntax/static checks |
| Tests | Results, relevant coverage, known flaky tests |
| Build | Artifact digest, toolchain, dependency inventory, provenance |
| Security | Findings, policy result, time-bounded exceptions |
| Deployment | Artifact/config versions, identity, environment, timestamp |
| Verification | Smoke tests, user-impact metrics, promotion decision |

A green pipeline is only as meaningful as its checks. Test selection must cover the change's risk. A successful scanner does not establish absence of vulnerabilities, and percentage coverage does not establish behavioral correctness.

## Speed without weakening evidence

Use a dependency graph instead of serializing unrelated jobs. Cache expensive reusable inputs with trust-aware keys. Cancel obsolete validation runs when safe, but do not cancel a deployment halfway through a stateful migration merely to save minutes.

Measure queue time separately from execution time. Build-agent shortages, external approvals, flaky tests, and slow artifact downloads require different interventions. Quarantining a flaky test needs an owner and repair deadline, or it becomes permanent missing coverage.

## Deployment control

Serialize changes to a shared environment or define an explicit concurrency model. Bind approval to the artifact and plan actually executed; stale plans should be regenerated when their assumptions change. Use narrowly scoped, short-lived identities. Keep recovery permissions usable during an identity or pipeline outage through audited procedures.

Deployment gates can be automated when the evidence is objective: tests, policy, health thresholds, or change windows. Human review should focus on decisions requiring judgment, not repeatedly clicking through unchanged information.

## Failure modes

- Rebuilding per environment produces untested differences.
- Shared persistent runners leak credentials, caches, or previous workspace contents.
- A broad retry repeats a partially completed migration.
- A deployment reports success before the application is ready.
- A promotion references a mutable tag that changed after approval.
- A deleted artifact makes rollback impossible.

Design pipeline recovery too: interrupted runs, duplicate events, expired credentials, unavailable registries, and partial publication. Idempotent stages and durable artifact identity make these cases easier to reason about.

## Practice and interview

Draw a trust map of your pipeline. Mark which jobs execute pull-request code, which receive secrets, and which can publish or deploy. Find a path where low-trust input could influence high-trust execution and redesign it.

**Interview:** “How would you reduce a 45-minute pipeline?” Ask for the critical path and waiting time first. Propose selective tests only with a defensible dependency model and fallback coverage; do not delete checks blindly.

## Official references and further study

- [DORA continuous delivery](https://dora.dev/capabilities/continuous-delivery/)
- [SLSA build requirements](https://slsa.dev/spec/)
- [GitHub secure workflow use](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitLab pipeline architecture](https://docs.gitlab.com/ci/pipelines/pipeline_architectures/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

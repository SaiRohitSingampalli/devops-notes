# Testing strategy, contracts, and infrastructure validation

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Application development, CI/CD, and failure models.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Test the risk, not the implementation's shape

A test is useful when it can detect a meaningful defect and provide trustworthy feedback. An assertion that merely restates the implementation can pass while the real requirement is wrong. Choose checks from user behavior, compatibility, security boundaries, and operational failure modes.

Unit tests isolate decision logic. Integration tests exercise real boundaries. Contract tests verify producer/consumer expectations. End-to-end tests validate selected journeys. Load, resilience, and recovery tests explore behavior ordinary functional tests miss.

## A balanced test portfolio

| Risk | Useful evidence |
|---|---|
| Calculation or validation error | Focused unit tests with edge cases |
| Database/API mismatch | Integration test against a representative dependency |
| Incompatible event schema | Producer/consumer contract checks |
| Broken critical journey | Small reliable end-to-end suite |
| Resource saturation | Controlled performance test |
| Lost data | Backup/restore and integrity verification |
| Unsafe infrastructure change | Plan review, policy, targeted environment test |

The test pyramid is a cost/feedback heuristic, not a requirement to hit fixed percentages. Some systems need more integration evidence because their failures occur at boundaries.

## Test environments and data

Use deterministic synthetic data for routine validation. Maintain enough production similarity to test relevant contracts: engine version, schema, identity, network behavior, and workload shape. Identical scale is not always necessary, but omitted differences should be documented.

Avoid copying customer data into developer environments without an approved, protected process. Seeds, timestamps, timezones, randomness, and external dependencies can cause flakiness. Control them deliberately.

## Infrastructure validation

Formatting and syntax checks are cheap first steps. Schema validation checks object shape. Policy checks enforce organizational rules. A plan previews intended changes. A server-side dry run may exercise admission. An actual sandbox deployment and behavior check provide additional evidence.

Each layer has limits. Valid YAML can describe the wrong service selector. A successful Terraform plan cannot prove a database restore meets RTO. A mock cloud client cannot prove IAM configuration works.

## Quality in delivery

Run fast checks early and expensive checks where their evidence matters. Preserve results linked to the artifact. Treat flaky tests as defects with owners. Retrying every failed test until it passes can turn a real regression into a green pipeline.

Test rollback, roll-forward, schema compatibility, certificate rotation, and startup/shutdown. These are production behaviors, not administrative extras.

## Practice and interview

The local service includes HTTP behavior tests rather than only helper-function tests. Extend them with an invalid route, invalid failure configuration, and concurrency scenario. Explain which properties require a container or cluster test that the local suite cannot establish.

**Interview:** “We have 95% code coverage; are we ready?” Ask which behaviors and failure cases are exercised, whether assertions are meaningful, and what integration, security, performance, and recovery evidence exists.

## Official references and further study

- [Python unittest](https://docs.python.org/3/library/unittest.html)
- [Pact contract testing](https://docs.pact.io/)
- [Google SRE: testing reliability](https://sre.google/sre-book/testing-reliability/)
- [Terraform tests](https://developer.hashicorp.com/terraform/language/tests)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.

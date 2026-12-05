# 39 · Testing strategy, contracts, and infrastructure validation

[Index](../../README.md) · [← 38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [40 MLOps and LLMOps →](../40-mlops-llmops-gpu/README.md)

> **In short:** Tests are evidence that a system does what it should and fails safely when it must. This chapter covers risk-based test strategy, the kinds of tests and what each can prove, writing good unit and property-based tests, integration tests with real dependencies, contract and schema compatibility testing, end-to-end tests, test data and environments, flaky tests, testing in CI/CD, infrastructure testing (Terraform, Kubernetes, Helm, Ansible, images), performance and resilience testing, testing in production, and test strategy for senior engineers.

**Before you start:** Git and CI/CD basics (chapters 04 and 13). Some Python or another programming language (chapter 05).  
**Related topics:** [05 Scripting and automation](../05-scripting-automation/README.md) · [13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [14 Release engineering](../14-release-engineering/README.md) · [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [33 Distributed systems and messaging](../33-distributed-systems-messaging/README.md) · [45 Developer experience](../45-developer-experience/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Test strategy and fast feedback in pipelines |
| SRE | Useful | Testing infrastructure and failure paths |
| Platform engineer | Useful | Test tooling and environments for teams |

## Contents

- [1. Test the risk, not the code's shape](#1-test-the-risk-not-the-codes-shape)
- [2. Kinds of tests](#2-kinds-of-tests)
- [3. Unit tests that are worth having](#3-unit-tests-that-are-worth-having)
- [4. Integration tests](#4-integration-tests)
- [5. Contract tests and compatibility](#5-contract-tests-and-compatibility)
- [6. End-to-end tests](#6-end-to-end-tests)
- [7. Test data and environments](#7-test-data-and-environments)
- [8. Flaky tests](#8-flaky-tests)
- [9. Testing in CI/CD](#9-testing-in-cicd)
- [10. Testing infrastructure](#10-testing-infrastructure)
- [11. Performance and load testing](#11-performance-and-load-testing)
- [12. Resilience and recovery testing](#12-resilience-and-recovery-testing)
- [13. Testing in production](#13-testing-in-production)
- [14. Test strategy (for senior engineers)](#14-test-strategy-for-senior-engineers)
- [15. Troubleshooting guide](#15-troubleshooting-guide)
- [16. Practice labs](#16-practice-labs)
- [17. Interview questions](#17-interview-questions)
- [18. Cheat sheet](#18-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain test strategy and test types. Sections 3–7 cover unit, integration, contract, and end-to-end tests, and test data. Sections 8–9 cover flaky tests and testing in pipelines. Section 10 covers infrastructure testing. Sections 11–13 cover performance, resilience, and testing in production. Section 14 is for senior engineers. Sections 15–18 are for practice.

## 1. Test the risk, not the code's shape

**What a test is for.** A test is useful when it can detect a meaningful defect and gives trustworthy feedback quickly. A test that only restates the implementation ("the function calls the database once") passes even when the requirement is wrong, and breaks on every harmless refactor.

**Start from risks.** Ask what could go wrong and what it would cost, then choose the cheapest test that would catch it.

| Risk | Useful evidence |
|---|---|
| Wrong calculation or validation | Focused unit tests with edge cases; property-based tests |
| Database or API mismatch | Integration test against a real instance of the dependency |
| Incompatible API or event change | Contract tests and schema compatibility checks |
| Broken critical user journey | A small, reliable end-to-end suite and synthetic monitoring |
| Slow or saturated under load | Load test against a production-like environment |
| Lost or corrupted data | Restore tests and integrity checks (chapter 47) |
| Unsafe infrastructure change | Static checks, policy tests, plan review, a test environment |
| Failure handling does not work | Resilience experiments and game days (chapter 30) |
| Security weakness | Dependency and secret scanning, SAST, DAST, fuzzing (chapter 23) |

## 2. Kinds of tests

| Type | What it checks | Speed | Where |
|---|---|---|---|
| **Unit** | One piece of logic in isolation | Milliseconds | Every commit |
| **Integration** | Your code with a real dependency (database, queue, cache) | Seconds | Every pull request |
| **Contract** | That a provider and its consumers agree on an API or event format | Seconds | Every pull request on both sides |
| **End-to-end** | A full user journey through the deployed system | Minutes | Before or after deployment |
| **Smoke** | The deployed system is up and its basic paths work | Seconds | After each deployment |
| **Performance** | Latency and throughput under load | Minutes to hours | Before releases, scheduled |
| **Resilience** | Behavior during failures | Minutes | Scheduled experiments, game days |
| **Recovery** | Backups restore, failover works, rollback works | Minutes to hours | Scheduled |
| **Security** | Vulnerabilities, misconfigurations | Varies | Every pull request and scheduled |
| **Synthetic monitoring** | Real journeys work in production, continuously | Seconds | Production, always |

### Test pyramid and its alternatives

The **test pyramid** says: many fast unit tests, fewer integration tests, very few end-to-end tests, because higher tests are slower, more fragile, and harder to debug. Treat it as a cost heuristic, not a rule about percentages. Services whose risk is mostly at boundaries (a thin API over a database, a service that mostly calls others) need relatively **more integration and contract tests** (sometimes drawn as a "honeycomb" or "trophy").

## 3. Unit tests that are worth having

**Good unit tests:**

- Test **behavior** through the public interface, not private details.
- Follow **arrange, act, assert**, with one behavior per test and a name that states it (`test_rounds_down_to_whole_cents`).
- Cover **edge cases**: zero, empty, maximum, negative, invalid input, boundaries.
- Are **deterministic**: no real clock, randomness, network, or shared state (section 8).
- Run in milliseconds, so developers run them constantly.

### Property-based testing

Instead of a few hand-picked examples, state **properties** that must hold for all inputs and let a library generate hundreds of cases, including nasty edge cases. When a property fails, the library shrinks the input to a minimal failing example.

```python
"""Example-based and property-based tests for a small pricing function.
Run: python3 -m pytest test_pricing.py   (or python3 -m unittest test_pricing.py)
Requires: pip install hypothesis"""
import unittest

from hypothesis import given, strategies as st


def apply_discount(total_cents: int, percent: int) -> int:
    """Return the price after a percentage discount, rounded down to whole cents."""
    if total_cents < 0:
        raise ValueError("total must not be negative")
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return total_cents * (100 - percent) // 100


class ExampleTests(unittest.TestCase):
    def test_typical_discount(self):
        self.assertEqual(apply_discount(10_000, 15), 8_500)

    def test_rounds_down_to_whole_cents(self):
        self.assertEqual(apply_discount(999, 10), 899)

    def test_rejects_invalid_percent(self):
        with self.assertRaises(ValueError):
            apply_discount(1_000, 101)


class PropertyTests(unittest.TestCase):
    @given(st.integers(min_value=0, max_value=10**9), st.integers(min_value=0, max_value=100))
    def test_result_is_between_zero_and_total(self, total, percent):
        self.assertTrue(0 <= apply_discount(total, percent) <= total)

    @given(st.integers(min_value=0, max_value=10**9),
           st.integers(min_value=0, max_value=100), st.integers(min_value=0, max_value=100))
    def test_bigger_discount_never_costs_more(self, total, a, b):
        low, high = sorted((a, b))
        self.assertGreaterEqual(apply_discount(total, low), apply_discount(total, high))

    @given(st.integers(min_value=0, max_value=10**9))
    def test_zero_and_full_discount(self, total):
        self.assertEqual(apply_discount(total, 0), total)
        self.assertEqual(apply_discount(total, 100), 0)


if __name__ == "__main__":
    unittest.main()
```

Property-based testing shines for parsers, serializers (decode(encode(x)) == x), calculations, and state machines. Tools: Hypothesis (Python), fast-check (JavaScript), jqwik (Java), gopter and Go's built-in fuzzing.

### Code coverage and mutation testing

**Coverage** tells you which lines ran, not whether anything was checked. A test without assertions gives 100% coverage and catches nothing. Use coverage to find **untested areas**, not as a target to hit.

**Mutation testing** (for example mutmut for Python, Stryker for JavaScript and .NET, PIT for Java) changes your code in small ways ("mutants": `<` becomes `<=`, `+` becomes `-`) and checks that some test fails. Surviving mutants reveal weak assertions. It is slow, so run it on critical modules or on a schedule.

### Test doubles

| Double | What it is | Use for |
|---|---|---|
| Stub | Returns canned answers | Controlling inputs from a dependency |
| Mock | Records calls and verifies them | Checking that an interaction happened (use sparingly) |
| Fake | A working lightweight implementation (in-memory repository) | Fast tests with realistic behavior |

**Mocks lie when they drift from reality.** A mocked cloud SDK will happily "succeed" with an IAM policy that the real cloud rejects. Verify boundaries with integration and contract tests.

## 4. Integration tests

**What they are.** Tests that run your code against **real** dependencies: the actual database engine and version, a real message broker, a real cache.

**How to run them.**

- **Testcontainers** (libraries for Java, Go, Python, .NET, Node.js, and more) start throwaway containers from the test code.
- Docker Compose or service containers in CI for a fixed set of dependencies.
- Ephemeral cloud resources in a test account for managed services that cannot run locally.

**Good practice.**

- Use the **same engine and major version** as production: SQLite does not behave like PostgreSQL.
- Isolate tests: a fresh schema or transaction per test, unique queue names.
- Run migrations in the test setup, so migrations are tested too.
- Test failure paths: timeouts, connection loss, constraint violations, duplicate messages.

## 5. Contract tests and compatibility

**The problem.** Service A calls service B. Each team's own tests pass, but B renames a field and A breaks in production. End-to-end tests could catch it, but they are slow and fragile.

**Consumer-driven contract testing** (for example Pact):

```mermaid
sequenceDiagram
  participant C as Consumer tests
  participant B as Contract broker
  participant P as Provider verification
  C->>B: Publish contract: requests the consumer makes and responses it relies on
  P->>B: Fetch contracts of all consumers
  P->>P: Replay the requests against the real provider and check the responses
  P->>B: Publish verification results
  Note over C,P: Deploy only versions whose contracts are verified ("can I deploy?")
```

### Schema compatibility for APIs and events

| Format | Compatibility tooling |
|---|---|
| OpenAPI | Diff tools (for example oasdiff) that flag breaking changes in pull requests |
| Protocol Buffers and gRPC | `buf breaking`, and the rules: never reuse field numbers, never change types |
| Avro, Protobuf, JSON Schema events | Schema registries with compatibility modes (backward, forward, full) |
| GraphQL | Schema checks against operations clients actually use |

A simple rule for **backward compatibility** (old consumers can read new data): you may add optional fields; you may not remove fields, rename them, change their types, or make required fields optional.

```python
"""Check whether a new event schema is backward compatible for existing consumers.

Consumers written for the old schema must still find every field they rely on,
with the same type. Schemas here are simplified: {field: {"type": ..., "required": bool}}.
"""
import json
import sys


def breaking_changes(old, new):
    problems = []
    for field, spec in old.items():
        if field not in new:
            problems.append(f"removed field '{field}'")
            continue
        if new[field]["type"] != spec["type"]:
            problems.append(f"type of '{field}' changed from {spec['type']} to {new[field]['type']}")
        if spec["required"] and not new[field]["required"]:
            problems.append(f"'{field}' is no longer required; consumers expect it on every event")
    return problems


OLD = {
    "order_id": {"type": "string", "required": True},
    "total": {"type": "number", "required": True},
    "currency": {"type": "string", "required": True},
    "coupon": {"type": "string", "required": False},
}
NEW_COMPATIBLE = {**OLD, "channel": {"type": "string", "required": False}}
NEW_BREAKING = {
    "order_id": {"type": "string", "required": True},
    "total": {"type": "string", "required": True},
    "currency": {"type": "string", "required": False},
}

if __name__ == "__main__":
    failed = False
    for name, candidate in (("add optional field", NEW_COMPATIBLE), ("risky change", NEW_BREAKING)):
        problems = breaking_changes(OLD, candidate)
        print(f"{name}: {'compatible' if not problems else 'BREAKING'}")
        for problem in problems:
            print(f"  - {problem}")
        failed = failed or (name == "add optional field" and problems)
    print(json.dumps({"checked": 2}))
    sys.exit(1 if failed else 0)
```

The risky change reports three breaking changes: a type change, a required field made optional, and a removed field. For a real breaking change, publish a **new version** (`order.placed.v2`) alongside the old one, migrate consumers, then retire the old version (expand and contract, chapter 14).

## 6. End-to-end tests

**What they are.** Tests that drive the whole deployed system the way a user does: a browser clicking through checkout (Playwright, Cypress, Selenium) or an API client walking a journey.

**Keep them few and valuable.**

- Cover only **critical journeys**: sign in, search, checkout, the main admin action.
- Use stable selectors (`data-testid`), not CSS paths that change with styling.
- Wait for conditions, never for fixed sleeps.
- Create and clean up their own test data.
- Make failures easy to debug: screenshots, traces, logs, and request IDs in the report.

The same journeys, run continuously against production as **synthetic monitoring** (chapter 26), detect outages that internal metrics miss.

## 7. Test data and environments

| Practice | Why |
|---|---|
| Synthetic data from factories and seed scripts | Deterministic, safe to share, covers edge cases on purpose |
| No raw production data in development or CI | Privacy law and security; use approved masking or synthetic data generators if production-like data is essential |
| Each test creates what it needs | No hidden dependencies on shared data that someone else changes |
| Document differences from production | Engine versions, scale, network, identity: list them so nobody over-trusts results |
| Ephemeral environments | Per pull request or per test run, created by IaC and destroyed after (chapter 45) |
| Production-like where it matters | Same engine versions, schema, configuration shape, and identity model; scale only where you test scale |

## 8. Flaky tests

**What they are.** Tests that sometimes pass and sometimes fail without code changes. They destroy trust: people start ignoring red builds, and real failures slip through.

| Cause | Fix |
|---|---|
| Real time and dates | Inject a clock; freeze time in tests |
| Randomness | Seed random generators, or log the seed on failure |
| Test order and shared state | Isolate state; run tests in random order to find dependencies |
| Asynchronous waits with fixed sleeps | Wait for a condition with a timeout |
| Real network and external services | Fakes or contract tests; local containers |
| Resource contention in CI | Fewer parallel jobs per runner; adequate resources |
| Time zones and locales | Use UTC and fixed locales in tests |
| Port collisions | Let the OS assign ports (port 0) |

```python
"""A flaky time-dependent test and its fix: inject the clock instead of reading it."""
import unittest
from datetime import datetime, timezone


def is_business_hours(now=None):
    now = now or datetime.now(timezone.utc)
    return now.weekday() < 5 and 9 <= now.hour < 17


class BusinessHoursTests(unittest.TestCase):
    # Flaky version (do not do this): passes or fails depending on when CI runs.
    # def test_open(self):
    #     self.assertTrue(is_business_hours())

    def test_open_on_weekday_morning(self):
        self.assertTrue(is_business_hours(datetime(2026, 12, 2, 10, 0, tzinfo=timezone.utc)))

    def test_closed_on_saturday(self):
        self.assertFalse(is_business_hours(datetime(2026, 12, 5, 10, 0, tzinfo=timezone.utc)))

    def test_closed_at_five_pm(self):
        self.assertFalse(is_business_hours(datetime(2026, 12, 2, 17, 0, tzinfo=timezone.utc)))


if __name__ == "__main__":
    unittest.main()
```

**Managing flakiness:** track flaky tests (rerun statistics from CI), **quarantine** them with an owner and a deadline, and fix the cause. Blanket automatic retries of failed tests hide real regressions that only fail sometimes, such as race conditions.

## 9. Testing in CI/CD

| Practice | How |
|---|---|
| Fast feedback first | Lint and unit tests first; integration and contract tests next; slow suites in parallel or later stages (chapter 13) |
| Run what changed | Test selection by changed paths in monorepos; full suites on main and nightly |
| Parallelize and shard | Split suites across runners by historical duration |
| Publish reports | JUnit XML and coverage reports attached to the pipeline run |
| Quality gates with meaning | Fail on test failures, broken contracts, new critical vulnerabilities, missing migrations, not on arbitrary coverage numbers |
| Link evidence to artifacts | Test results recorded against the artifact digest that gets deployed (chapter 23) |
| Post-deploy checks | Smoke tests and canary analysis after each deployment (chapter 14) |

**Test the operational behaviors too:** rollback and roll-forward, schema migrations on a copy of production-size data, graceful shutdown on `SIGTERM`, startup with a missing dependency, configuration errors, and certificate rotation. These are production behaviors, not administrative extras.

## 10. Testing infrastructure

Infrastructure code deserves the same layers of evidence as application code. Each layer catches different problems, and none proves everything.

| Layer | Tools | Catches | Cannot prove |
|---|---|---|---|
| Format and syntax | `terraform fmt -check`, `terraform validate`, `yamllint`, `shellcheck`, `hadolint` | Typos, invalid syntax | That the configuration is correct |
| Linting | TFLint, ansible-lint, kube-linter | Deprecated or risky patterns | Business intent |
| Schema validation | kubeconform, `helm lint` | Wrong field names and types | That selectors match or images exist |
| Policy | Conftest/OPA, Kyverno CLI, Checkov (chapter 24) | Rule violations: public buckets, missing limits | Runtime behavior |
| Plan or dry run | `terraform plan`, `kubectl apply --dry-run=server`, `ansible-playbook --check --diff` | What would change; admission rejections | That the result works |
| Module tests | `terraform test`, Terratest, Molecule, helm-unittest | Module logic, outputs, idempotency | Integration with real systems |
| Real deployment in a test environment | Pipelines, smoke tests | That it actually works | Production scale and data |
| Recovery tests | Restore and failover exercises | That RTO and RPO are met | Every failure combination |

### Terraform native tests

`terraform test` runs `.tftest.hcl` files with `run` blocks that plan or apply and check assertions. Mock providers let tests run without cloud credentials (verify the features available in your Terraform or OpenTofu version; OpenTofu supports the same test framework).

```hcl
# tests/bucket.tftest.hcl
mock_provider "aws" {}

variables {
  name        = "reports"
  environment = "dev"
}

run "bucket_name_follows_convention" {
  command = plan

  assert {
    condition     = aws_s3_bucket.this.bucket == "acme-dev-reports"
    error_message = "Bucket name must be acme-<environment>-<name>"
  }
}

run "rejects_unknown_environment" {
  command = plan

  variables {
    environment = "qa2"
  }

  expect_failures = [var.environment]
}
```

The second test checks that a `validation` block on `var.environment` rejects bad input: testing the **guardrails**, not just the happy path.

### Kubernetes and Helm

```bash
# Render the chart for each environment and validate against Kubernetes schemas
# (set -kubernetes-version to your cluster's version)
helm lint charts/shop
for env in dev prod; do
  helm template shop charts/shop -f "charts/shop/values-${env}.yaml" \
    | kubeconform -strict -summary -kubernetes-version 1.34.0
done

# Policy tests on rendered manifests (chapter 24)
helm template shop charts/shop -f charts/shop/values-prod.yaml | conftest test -

# Ask the API server, including admission webhooks, without persisting anything
kubectl apply --dry-run=server -f rendered/
```

### Ansible and images

- **Molecule** creates a test instance (often a container), applies the role, runs it a **second time to verify idempotency** (no changes expected), and runs verification tests.
- **Container image tests** (for example container-structure-test) check that files exist, commands run, and the image runs as a non-root user.

## 11. Performance and load testing

| Type | Question | Shape |
|---|---|---|
| Load test | Does it meet latency objectives at expected peak? | Expected peak rate for a sustained period |
| Stress test | Where and how does it break? | Increase until failure; watch how it fails |
| Spike test | Does it survive a sudden burst and recover? | Sudden jump, then back to normal |
| Soak test | Does it degrade over hours (leaks, fragmentation)? | Normal load for many hours |
| Capacity test | How much load per instance at the latency target? | Step up on a fixed number of instances (chapter 31) |

**Do it right:**

- Use an **open model** (fixed arrival rate) for services exposed to many independent users; closed-loop tools that wait for each response hide latency problems (**coordinated omission**, chapter 31).
- Use realistic request mixes, payload sizes, and data volumes; warm caches deliberately or measure cold behavior deliberately.
- Watch the system under test (saturation, errors, garbage collection) and the load generator (it must not be the bottleneck).
- Compare against a **baseline** and track trends between releases; small performance tests in CI catch large regressions early.
- Never load test third-party services or production without explicit agreement and safety controls.

```javascript
// k6 load test: open model (constant arrival rate) with pass/fail thresholds.
// Run: k6 run -e BASE_URL=http://127.0.0.1:8080 load.js
import http from "k6/http";
import { check } from "k6";

export const options = {
  scenarios: {
    steady: {
      executor: "constant-arrival-rate",
      rate: 50,
      timeUnit: "1s",
      duration: "5m",
      preAllocatedVUs: 50,
      maxVUs: 200,
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<300", "p(99)<800"],
  },
};

export default function () {
  const res = http.get(`${__ENV.BASE_URL}/work`);
  check(res, { "status is 200": (r) => r.status === 200 });
}
```

## 12. Resilience and recovery testing

| Test | Proves |
|---|---|
| Kill a pod, node, or instance | Redundancy and health checks work |
| Inject latency and errors into a dependency | Timeouts, retries, circuit breakers, and fallbacks work (chapter 30) |
| Fail over a database or zone | Failover time and data loss match RTO and RPO |
| Restore from backup into a clean environment | Backups are usable and complete (chapter 47) |
| Roll back a release, including schema changes | Rollback paths exist and are fast |
| Expire or rotate certificates and credentials | Rotation does not cause outages (chapter 60) |
| Exhaust a quota or rate limit | Graceful degradation and clear errors |

Run them as planned experiments with a hypothesis, a blast radius limit, an abort condition, and observers (chapter 30). Recovery that has never been tested should be assumed not to work.

## 13. Testing in production

Pre-production testing cannot reproduce everything: real traffic mixes, data shapes, scale, and third-party behavior. Safe techniques:

| Technique | How it limits risk |
|---|---|
| Canary releases with automated analysis | Small share of traffic, automatic rollback (chapter 14) |
| Feature flags | Enable for internal users first; turn off instantly |
| Dark launches | Run new code paths without showing results to users |
| Shadow traffic (mirroring) | Copy requests to a new version and discard responses; beware of side effects |
| Synthetic monitoring | Scripted journeys from outside, continuously |
| Observability as a test | SLO burn-rate alerts detect regressions that tests missed (chapter 28) |

## 14. Test strategy (for senior engineers)

| Topic | Guidance |
|---|---|
| Strategy per system | Map the main risks to evidence types; write it down with the system's design (chapter 35) |
| Ownership | Teams own their tests, including end-to-end tests for their journeys; a platform team provides tooling, environments, and fast CI |
| Speed budget | Pull request feedback in minutes; slow suites run in parallel or later; measure and defend pipeline duration |
| Quality signals | Change failure rate and escaped defects (chapter 01), flaky test rate, time to restore, test duration trends; coverage only as a hint |
| Contracts between teams | Contract tests and schema registries instead of shared end-to-end environments that everyone breaks |
| Test environments | Ephemeral and self-service; shared long-lived staging environments become bottlenecks and drift |
| Release decisions | Combine test evidence, canary analysis, and error budgets; risk-based approval instead of fixed manual sign-offs |
| Investment | Put effort where failures are expensive: money movement, data integrity, security boundaries, and recovery |

## 15. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Tests pass locally, fail in CI | Different versions, time zone, environment variables, parallelism, missing services | Pin versions, use containers, print environment on failure, match CI locally |
| Tests fail randomly | Flakiness (section 8) | Find the cause; quarantine with an owner; fix |
| High coverage, frequent production bugs | Weak assertions; untested integration points | Mutation testing; integration and contract tests at boundaries |
| End-to-end suite takes an hour and often fails | Too many end-to-end tests; shared data; fixed sleeps | Move checks down to unit, integration, and contract tests; isolate data; wait for conditions |
| A consumer broke after a provider deployed | No contract or schema compatibility checks | Contract tests with "can I deploy" checks; schema compatibility in CI |
| Terraform plan looks fine, apply fails | Plan cannot check every provider-side rule (quotas, permissions, name uniqueness) | Apply in a test account; policy and permission checks |
| Load test results look great, production is slow | Closed-loop load, unrealistic data or caches, load generator bottleneck | Open-model load, realistic data, monitor the generator |
| Rollback failed during an incident | Rollback never tested; irreversible schema change | Test rollback in the pipeline; expand and contract migrations |

## 16. Practice labs

### Lab 1: unit and property-based tests (basic)

Run the pricing tests from section 3 (`pip install hypothesis`). Then introduce a bug, such as rounding up instead of down or allowing 101%, and see which tests catch it. Add a property for a new function `split_bill(total_cents, people)`: the parts must add up to the total and differ by at most one cent.

### Lab 2: fix a flaky test (basic)

Write a test that depends on the current time, run it at different times (or fake the system clock) to show it is flaky, then fix it by injecting the clock as in section 8. Repeat for a test that depends on test execution order.

### Lab 3: test the sample service (intermediate)

Read the existing tests in `projects/01-local-service/app/test_app.py`: they already cover unknown paths, parallel requests, and invalid fault configuration. Add three more: `LATENCY_MS` delays `/work` by at least the configured time; an invalid `PORT` is rejected; and the process stops cleanly on `SIGTERM` (start it with `subprocess`, send the signal, expect the `stopped` log line and exit code 0). Then list which properties need a container or cluster test that the local suite cannot provide.

### Lab 4: integration test with a real database (intermediate)

Write an integration test that starts PostgreSQL in a container (Testcontainers or Docker Compose), runs the migrations, and tests a repository class, including a unique constraint violation and a lost connection.

### Lab 5: schema compatibility in CI (intermediate)

Turn the compatibility checker in section 5 into a CI step that compares the schema in the pull request with the schema on the main branch and fails on breaking changes. Then try the same with a real tool for your format (oasdiff for OpenAPI or `buf breaking` for Protobuf).

### Lab 6: test a Terraform module (advanced)

Add a `validation` block to a module variable, write `terraform test` files with mock providers that check naming, tags, and the validation failure, and run them in CI without cloud credentials.

### Lab 7: a load test with thresholds (advanced)

Run the k6 script from section 11 against the sample service with `LATENCY_MS=50`, then with `LATENCY_MS=400`. Confirm the thresholds fail in the second run, and compare results with the closed-loop `load.py` from the project to see coordinated omission.

### Lab 8: a test strategy document (senior)

Write the test strategy for a payment service: risks, evidence for each, where each test runs, speed budgets, contract testing with its consumers, test data rules, resilience and recovery tests, and how release decisions are made.

## 17. Interview questions

<details><summary><b>1. (Basic) What is the difference between unit, integration, and end-to-end tests?</b></summary>

Unit tests check logic in isolation and run in milliseconds. Integration tests check your code against real dependencies such as a database. End-to-end tests drive the whole deployed system like a user. Higher-level tests catch more realistic problems but are slower and more fragile, so use few of them.

</details>

<details><summary><b>2. (Basic) We have 95% code coverage. Are we ready to release?</b></summary>

Not necessarily. Coverage shows which lines ran, not whether behavior was checked. Ask which behaviors and failure cases are exercised, whether assertions are meaningful (mutation testing helps), and what integration, contract, performance, security, and recovery evidence exists.

</details>

<details><summary><b>3. (Basic) What makes a test flaky, and how do you deal with it?</b></summary>

Dependence on time, randomness, order, shared state, fixed sleeps, real networks, or CI resource contention. Track flaky tests, quarantine them with an owner and a deadline, and fix the root cause. Blind automatic retries hide real intermittent bugs.

</details>

<details><summary><b>4. (Intermediate) What is consumer-driven contract testing?</b></summary>

Consumers record the requests they make and the parts of responses they rely on as contracts. The provider verifies all consumers' contracts against its real implementation in CI, and deployments are allowed only for verified combinations. It catches breaking API changes without slow end-to-end environments.

</details>

<details><summary><b>5. (Intermediate) Which event schema changes are backward compatible?</b></summary>

Adding optional fields is compatible. Removing or renaming fields, changing types, or making a required field optional breaks existing consumers. For breaking changes, publish a new version alongside the old one, migrate consumers, then retire the old version.

</details>

<details><summary><b>6. (Intermediate) How do you test infrastructure code?</b></summary>

In layers: formatting and validation, linting, schema validation, policy checks, plans or server-side dry runs, module tests (terraform test, Terratest, Molecule), real deployment to a test environment with smoke tests, and recovery tests. Each layer catches different problems; none proves everything.

</details>

<details><summary><b>7. (Advanced) Why can a load test give misleading results?</b></summary>

Closed-loop generators slow down when the system slows down, hiding latency (coordinated omission); unrealistic data, warm caches, or a different environment change behavior; and the load generator itself can be the bottleneck. Use open-model load, realistic data, and monitor both sides.

</details>

<details><summary><b>8. (Advanced) How do you test that rollback works?</b></summary>

Practice it: deploy a release with a schema migration in a test environment, roll back, and verify the old version runs against the migrated schema (expand and contract). Include rollback in the pipeline or game days, and time it against the recovery objective.

</details>

<details><summary><b>9. (Senior) How would you design a test strategy for a new critical service?</b></summary>

Start from risks and their costs, map each to the cheapest strong evidence (unit, integration, contract, end-to-end, performance, resilience, recovery, security), set speed budgets for pull requests, define test data rules, use contract tests with dependent teams, and combine pre-release evidence with canaries, SLO alerts, and synthetic monitoring in production.

</details>

<details><summary><b>10. (Senior) What do you do when the end-to-end suite becomes slow and unreliable?</b></summary>

Measure flakiness and duration per test, move checks down to unit, integration, and contract tests, keep only critical journeys end-to-end, isolate test data, replace sleeps with condition waits, run in parallel, and assign owners. Replace the shared staging environment with ephemeral environments where possible.

</details>

## 18. Cheat sheet

| Risk | Test |
|---|---|
| Logic | Unit + property-based |
| Dependency behavior | Integration with real engines (Testcontainers) |
| API or event change | Contract tests, schema compatibility |
| Critical journey | Few end-to-end tests + synthetic monitoring |
| Infrastructure | fmt/validate → lint → schema → policy → plan/dry run → module tests → test environment |
| Load | Open-model load test with thresholds |
| Failure handling | Resilience experiments |
| Recovery | Restore, failover, rollback exercises |

| Command | Purpose |
|---|---|
| `python3 -m unittest -v` | Run Python unit tests |
| `terraform test` | Run Terraform test files |
| `helm template ... \| kubeconform -strict` | Validate rendered manifests |
| `kubectl apply --dry-run=server -f DIR` | Server-side validation with admission |
| `conftest test FILE` | Policy tests |
| `molecule test` | Test an Ansible role, including idempotency |
| `k6 run script.js` | Load test with thresholds |

## References

- [Python unittest](https://docs.python.org/3/library/unittest.html)
- [Hypothesis documentation](https://hypothesis.readthedocs.io/)
- [Pact contract testing](https://docs.pact.io/)
- [Testcontainers](https://testcontainers.com/)
- [Terraform tests](https://developer.hashicorp.com/terraform/language/tests)
- [OpenTofu: testing](https://opentofu.org/docs/cli/commands/test/)
- [kubeconform](https://github.com/yannh/kubeconform)
- [Molecule documentation](https://docs.ansible.com/projects/molecule/)
- [Grafana k6 documentation](https://grafana.com/docs/k6/latest/)
- [Google SRE book: testing for reliability](https://sre.google/sre-book/testing-reliability/)
- [Martin Fowler: the practical test pyramid](https://martinfowler.com/articles/practical-test-pyramid.html)

---

[Index](../../README.md) · [← 38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [40 MLOps and LLMOps →](../40-mlops-llmops-gpu/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*

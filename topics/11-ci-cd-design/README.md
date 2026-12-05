# 11 · CI/CD architecture and pipeline design

[Index](../../README.md) · [← 10 Helm and Kustomize](../10-helm-kustomize/README.md) · [12 GitHub Actions →](../12-github-actions/README.md)

> **In short:** A CI/CD pipeline turns every code change into a tested, deployable artifact and moves it safely to production. This chapter explains how to design pipelines that give fast feedback, produce trustworthy evidence, deploy safely across environments, handle secrets and untrusted code, and stay fast and reliable as an organization grows.

**Before you start:** Git (chapter 04), builds and artifacts (chapter 06). Familiarity with one CI system helps; chapters 12 and 13 cover GitHub Actions, GitLab CI, and Jenkins specifically.  
**Related topics:** [01 DevOps culture](../01-devops-culture/README.md) · [06 Builds and artifacts](../06-builds-artifacts-dependencies/README.md) · [12 GitHub Actions](../12-github-actions/README.md) · [13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [14 Release engineering](../14-release-engineering/README.md) · [15 GitOps](../15-gitops/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [39 Testing](../39-testing-quality/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Pipeline architecture, stages, and quality gates |
| SRE | Useful | Deployment patterns that protect reliability |
| Platform engineer | Core | Shared pipelines and templates |

## Contents

- [1. What CI/CD is and why it matters](#1-what-cicd-is-and-why-it-matters)
- [2. Anatomy of a pipeline](#2-anatomy-of-a-pipeline)
- [3. A reference pipeline, stage by stage](#3-a-reference-pipeline-stage-by-stage)
- [4. Fast feedback: ordering and parallelism](#4-fast-feedback-ordering-and-parallelism)
- [5. Tests in the pipeline](#5-tests-in-the-pipeline)
- [6. Artifacts, caching, and promotion](#6-artifacts-caching-and-promotion)
- [7. Environments and deployments](#7-environments-and-deployments)
- [8. Push versus pull deployments](#8-push-versus-pull-deployments)
- [9. Secrets and credentials in pipelines](#9-secrets-and-credentials-in-pipelines)
- [10. Monorepos and many repositories](#10-monorepos-and-many-repositories)
- [11. Pipeline as code and reusable templates](#11-pipeline-as-code-and-reusable-templates)
- [12. Database changes in pipelines](#12-database-changes-in-pipelines)
- [13. Pipeline security](#13-pipeline-security)
- [14. Making pipelines fast (advanced)](#14-making-pipelines-fast-advanced)
- [15. Making pipelines reliable (advanced)](#15-making-pipelines-reliable-advanced)
- [16. Running CI/CD for many teams (for senior engineers)](#16-running-cicd-for-many-teams-for-senior-engineers)
- [17. Troubleshooting guide](#17-troubleshooting-guide)
- [18. Practice labs](#18-practice-labs)
- [19. Interview questions](#19-interview-questions)
- [20. Cheat sheet](#20-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–8 explain pipeline design from the ground up. Sections 9–13 cover secrets, monorepos, reuse, database changes, and security. Sections 14–15 make pipelines fast and reliable. Section 16 is for senior engineers who own CI/CD for many teams. Sections 17–20 are for practice.

## 1. What CI/CD is and why it matters

- **Continuous integration (CI):** every change is merged to the main branch frequently and automatically built and tested, so problems are found within minutes of being introduced.
- **Continuous delivery (CD):** every change that passes the pipeline produces an artifact that is ready to release; releasing is a decision and a button.
- **Continuous deployment:** passing changes go to production automatically.

**Why it matters.** The pipeline is the only route to production. A good pipeline makes the safe path the fast path: small changes get feedback in minutes, broken changes are stopped automatically, and releases become routine instead of stressful events (chapter 01).

A pipeline is also a **record of evidence**: which commit was built, which tests passed, which scans ran, who approved, and what was deployed where. Auditors, incident responders, and future you all depend on that record.

## 2. Anatomy of a pipeline

| Concept | Meaning | Example |
|---|---|---|
| **Trigger** | The event that starts a pipeline | Pull request opened, push to `main`, tag created, schedule, manual start |
| **Stage** | A group of jobs representing a phase | Validate, build, test, deploy |
| **Job** | A unit of work on one runner | "Run unit tests" |
| **Step** | One command or action inside a job | `pytest -q` |
| **Runner / agent** | The machine or container that executes jobs | A hosted VM, a Kubernetes pod, a self-hosted server |
| **Artifact** | A file a job produces and later jobs or people use | Test reports, the built image, an SBOM |
| **Cache** | Reusable files that speed up later runs | Downloaded dependencies |
| **Environment** | A deployment target with its own rules | `staging`, `production` |
| **Gate** | A condition that must hold before continuing | Tests pass, a reviewer approves, error rate is normal |

Jobs run in isolation: anything one job needs from another must be passed explicitly as an artifact or output.

## 3. A reference pipeline, stage by stage

```mermaid
flowchart LR
  subgraph PR[On every pull request]
    A[Lint and format] --> B[Unit tests]
    A --> C[Security: secrets, dependencies, code scan]
    A --> D[IaC and policy checks]
    B --> E[Build artifact for testing]
  end
  subgraph MAIN[On merge to main]
    F[Build once: image + SBOM + signature + provenance] --> G[Deploy to staging]
    G --> H[Smoke and integration tests]
    H --> I[Production: canary with automated analysis]
    I --> J[Full rollout and verification]
  end
  PR --> MAIN
```

| Stage | Goal | Evidence to keep |
|---|---|---|
| Validate | Catch cheap mistakes in seconds | Lint and format results |
| Unit tests | Check logic quickly | Test report (JUnit XML), coverage |
| Security checks | Find leaked secrets, vulnerable dependencies, risky code | Findings, exceptions with expiry |
| Policy and IaC checks | Enforce organizational rules on infrastructure and manifests | Policy results (chapter 24) |
| Build | Produce **one** artifact, identified by digest | Digest, SBOM, provenance, signature (chapters 06 and 23) |
| Deploy to staging | Exercise the real deployment process | Deployed digest, configuration version, time, deploying identity |
| Integration and smoke tests | Verify the system works with real dependencies | Results linked to the digest |
| Production rollout | Release gradually, stop automatically on bad signals | Canary analysis, approval records, rollout log |
| Verify | Confirm users are fine | SLO metrics after deploy, deployment annotations |

**A green pipeline is only as meaningful as its checks.** A scanner that passed does not prove there are no vulnerabilities, and 90% coverage does not prove the behavior is correct. Choose checks for the risks the change actually carries (chapter 39).

## 4. Fast feedback: ordering and parallelism

Developers lose focus while waiting. Rough targets that many teams use: pull-request feedback within about 10 minutes, and main-branch changes in staging within about 30 minutes. Your numbers will differ; measure them.

**Order checks by speed and likelihood of failure:** formatting and linting (seconds) before unit tests (minutes) before integration tests (longer). Fail fast.

**Run independent jobs in parallel**, and model real dependencies as a graph (a DAG) instead of rigid sequential stages:

```text
            ┌── unit tests ─────┐
lint ───────┼── security scans ─┼── build ── deploy staging
            └── policy checks ──┘
```

**Cancel superseded runs.** When a new commit is pushed to a pull request, cancel the older run for that branch. **Never** cancel a deployment or migration halfway through to save minutes.

## 5. Tests in the pipeline

| Test type | Where it runs | Typical time | Blocks merge? |
|---|---|---|---|
| Static checks, unit tests | Every pull request | Seconds to minutes | Yes |
| Component and contract tests | Every pull request | Minutes | Yes |
| Integration tests with real dependencies | Pull request or after merge | Minutes | Usually |
| End-to-end tests of critical journeys | After deploy to staging | Minutes to tens of minutes | Blocks promotion |
| Performance tests | Scheduled or before big releases | Longer | Blocks if a regression is found |
| Security scans (dynamic) | Against staging | Varies | By severity |

### Flaky tests

A **flaky test** sometimes passes and sometimes fails on the same code. Flakiness destroys trust: people learn to click "re-run" and real failures slip through.

- **Detect:** track per-test pass/fail history; a test that fails and then passes on the same commit is flaky.
- **Quarantine with an owner and a deadline:** move it out of the blocking set, file a ticket, fix or delete it. A quarantine with no deadline is just missing test coverage.
- **Fix causes:** timing assumptions (`sleep`), shared state between tests, test order dependence, real network calls, time zones and clocks, randomness without a seed.
- **Do not auto-retry every failed test.** Retrying hides real intermittent bugs; retry only known infrastructure failures (a runner lost, a registry timeout).

## 6. Artifacts, caching, and promotion

The rules from chapter 06, applied to pipelines:

1. **Build once.** The main-branch pipeline produces one artifact with a digest.
2. **Promote the same digest** through staging and production. Do not rebuild per environment.
3. **Configuration comes from the environment**, not from separate builds.
4. **Caches speed things up but never decide correctness.** Key them on lockfiles and toolchain versions; keep untrusted pull-request caches separate from release caches.
5. **Keep release artifacts** for as long as you might roll back to them.

## 7. Environments and deployments

### Environments

| Environment | Purpose | Data |
|---|---|---|
| Ephemeral (per pull request) | Test a change in isolation; preview for reviewers | Synthetic |
| Development / integration | Shared early testing | Synthetic |
| Staging (pre-production) | Production-like final check | Synthetic or masked |
| Production | Real users | Real |

Make staging as similar to production as matters for the risks you test (same deployment method, configuration structure, and versions of dependencies), and document what is different. Ephemeral environments (chapter 45) remove the queue for a shared test environment, one of the most common delivery bottlenecks.

### Deployment controls

- **One deployment per environment at a time.** Two pipelines deploying to production at once can interleave and leave a mix of versions. Use your CI system's concurrency or locking feature (concurrency groups in GitHub Actions, `resource_group` in GitLab, lockable resources in Jenkins).
- **Approvals bound to what is deployed.** An approval should cover a specific artifact digest and configuration. If either changes, approval is needed again.
- **Automate objective gates** (tests, policy, error rates, change windows) and keep human approval for decisions that need judgment.
- **Deploy gradually** (canary, blue/green, rolling, with automatic rollback, chapter 14) and **verify** with user-facing metrics after deploying, not just "the command succeeded".
- **Keep an emergency path** that still works when the normal pipeline is broken, audited and rehearsed.

## 8. Push versus pull deployments

| | Push (the pipeline deploys) | Pull (GitOps: a controller in the cluster deploys) |
|---|---|---|
| How | CI runs `kubectl apply`, `helm upgrade`, or a cloud CLI against the target | CI updates a Git repository; a controller in the cluster applies it (chapter 15) |
| Credentials | CI needs deploy credentials for every environment | Only the in-cluster controller needs cluster access |
| Drift | Not corrected after the deploy | Continuously corrected |
| Visibility | Pipeline logs | Git history plus controller status |
| Good for | Serverless, VMs, managed services, simple setups | Kubernetes fleets, many clusters |

Many organizations combine them: CI builds and publishes the artifact, then updates the desired version in a configuration repository; GitOps deploys it.

## 9. Secrets and credentials in pipelines

**Prefer short-lived, federated credentials.** Modern CI systems issue an OpenID Connect (OIDC) token for each job, which a cloud provider can exchange for temporary credentials. No long-lived cloud keys are stored in CI at all:

```mermaid
sequenceDiagram
  participant J as CI job
  participant P as CI platform OIDC issuer
  participant C as Cloud IAM
  J->>P: request identity token (audience: cloud)
  P->>J: signed token: repo, branch, environment, workflow
  J->>C: exchange token for temporary credentials
  C->>C: check trust policy: issuer, audience, repo, branch or environment
  C->>J: credentials valid for minutes
```

The trust policy must restrict **which repository, branch, or environment** may assume the role. Trusting every repository under an issuer is not least privilege just because tokens are short-lived (chapters 12 and 22).

**Other rules:**
- Give each job only the credentials it needs; build and test jobs should not hold production deploy credentials.
- Pull secrets at runtime from a secret manager instead of storing copies in the CI system where possible.
- **Log masking is cosmetic.** CI systems hide known secret values in logs, but a transformed value (base64, split, URL-encoded), a file artifact, or a network request leaks it anyway.
- Never expose secrets to pipelines that run untrusted code (section 13).

## 10. Monorepos and many repositories

**In a monorepo,** build and test only what a change affects: path filters for simple cases, a build tool with a dependency graph for complex ones (chapter 06). Run full builds on a schedule as a safety net.

**A trap with path filters and required checks.** If a required check's workflow does not run because no matching files changed, the check never reports, and the pull request can stay blocked waiting for it. A common fix is a small "gate" job that always runs, determines which checks were relevant, and reports one required status.

**Across many repositories,** consistency comes from shared, versioned templates (section 11) rather than copy-pasted pipeline files.

## 11. Pipeline as code and reusable templates

- Keep pipeline definitions in the repository, reviewed like code, with CODEOWNERS on pipeline files (they can run code with the pipeline's credentials).
- Put real build and test logic in scripts or a `Makefile` that runs locally too; let the pipeline file orchestrate. This makes failures reproducible and moving to another CI system much easier (chapter 13).
- Share common steps as reusable units: GitHub reusable workflows and composite actions, GitLab CI/CD components and `include`, Jenkins shared libraries.
- **Version shared templates** and pin consumers to a version (a tag or commit). An unpinned shared template is a way to break, or compromise, every pipeline at once.

## 12. Database changes in pipelines

Database migrations are the riskiest part of most deployments because they are hard to undo (chapters 14 and 32).

- Make each migration **backward compatible** with the version still running ("expand" first, "contract" later).
- Run migrations as a **separate, explicit step** (a pipeline job or a Kubernetes Job), not in every application pod at startup where several replicas may race.
- Make migrations **idempotent** and set **timeouts and lock timeouts**, so a migration waiting on a table lock does not block all traffic.
- Back up or snapshot before risky migrations, and know exactly what "roll back" means for the data.

## 13. Pipeline security

A pipeline runs code from many sources (your repository, contributors, dependencies, CI actions or plugins) and often holds the keys to production. Map its **trust boundaries** before adding scanners:

| Zone | Runs | Must not have |
|---|---|---|
| Untrusted | Pull requests from forks or external contributors | Secrets, write tokens, deploy credentials, privileged caches |
| Trusted build | Code that has been reviewed and merged | Production deploy rights (separate from build) |
| Release and deploy | Promotion of signed artifacts | The ability to run arbitrary unreviewed code |

**OWASP's Top 10 CI/CD Security Risks** is a useful checklist. Its themes: insufficient flow control (code reaching production without review), weak identity and access management, dependency chain abuse, **poisoned pipeline execution** (an attacker changes pipeline configuration or scripts that the pipeline runs with privileges), insufficient pipeline-based access controls, poor credential hygiene, insecure system configuration, ungoverned third-party services, improper artifact integrity validation, and insufficient logging.

**Concrete defenses:**
- Untrusted pull requests run in isolated jobs with read-only tokens and no secrets.
- Pipeline definition files and build scripts require review by owners (CODEOWNERS) before they can run with privileges.
- Third-party CI actions and plugins are pinned to reviewed versions or full commit SHAs (chapter 12).
- Runners for untrusted code are **ephemeral** (a fresh VM or container per job) and cannot reach internal networks or production.
- Artifacts are signed, and deployments verify signatures and provenance (chapter 23).
- CI audit logs are retained and monitored: who changed settings, secrets, and protections.

## 14. Making pipelines fast (advanced)

**Measure before optimizing.** Split total time into **queue time** (waiting for a runner or an approval) and **run time**, and find the **critical path**: the longest chain of dependent jobs. Optimizing a job that is not on the critical path does not make the pipeline faster.

| Bottleneck | Remedy |
|---|---|
| Waiting for runners | Autoscaling runners (for example Kubernetes-based runner controllers), more capacity at peak hours |
| Re-downloading dependencies | Dependency caches keyed on lockfiles; a nearby package proxy |
| Slow image builds | Layer ordering, BuildKit cache mounts, registry-backed build cache (chapter 07) |
| One huge test suite | **Shard** tests across parallel jobs, balanced by historical timing |
| Testing everything for every change | Test impact analysis or affected-target builds; full runs nightly |
| Setting up tools every run | Pre-built CI images with toolchains installed |
| Duplicate pipelines (branch push plus pull request) | Trigger rules that run each check once |
| Many pull requests merging at once | Merge queues that test changes together |
| Approvals waiting on people | Automate objective gates; give approvers notifications and context |

## 15. Making pipelines reliable (advanced)

Treat CI/CD as a production system whose users are your engineers.

- **Classify failures:** code (real bug), test (flaky), infrastructure (runner died, network, registry down). Track the rates of each; infrastructure failures are the platform team's bugs.
- **Retry only infrastructure failures**, automatically and with limits. Never blanket-retry test failures.
- **Make deploy steps idempotent and re-runnable.** A deploy interrupted halfway should be safe to run again, which declarative tools make much easier.
- **Handle partial failure explicitly.** If the artifact was published but the deploy failed, the next run should resume, not rebuild a different artifact.
- **Set pipeline SLOs**, for example: 99% of main-branch pipelines finish without infrastructure errors, and the slowest 10% finish within 30 minutes.
- **Observe the pipeline:** export durations, queue times, failure types, and flaky-test counts as metrics; send traces of pipeline runs to your observability stack where supported.
- **Plan for CI outages.** If the CI system is down during an incident, how do you ship a fix? Document and rehearse an audited emergency path.

## 16. Running CI/CD for many teams (for senior engineers)

| Decision | Options and guidance |
|---|---|
| Who owns pipelines? | Product teams own their pipelines; a platform team provides templates, runners, and guardrails |
| Standardization | Versioned golden pipeline templates for common stacks; teams extend rather than copy |
| Compliance | Automatically collected evidence (reviews, checks, approvals, deployed digests) instead of manual change tickets (chapter 58) |
| Separation of duties | Pull request review by someone other than the author, enforced by branch rules; deploy approvals for high-risk changes |
| Runner fleet | Ephemeral, autoscaled, isolated by trust level; cost tracked per team |
| Metrics | DORA metrics per service (chapter 01), pipeline duration and failure rates, queue time, flaky-test rate |
| Platform choice and migration | Decide on integration, operations burden, security, and exit cost (chapter 13); keep logic in scripts to stay portable |

**The most important principle:** make the paved road the fastest road. If the official pipeline is slow or painful, teams will build bypasses, and the bypasses will not have your security checks.

## 17. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Pipeline takes 45 minutes | Serialized jobs, no caching, a monolithic test suite, queue time | Measure the critical path and queue time; parallelize, cache, shard |
| Tests pass locally, fail in CI | Different versions, environment variables, time zone, CPU count, missing services, parallelism | Run the CI container image locally; pin toolchains; make tests independent |
| Random failures on re-run | Flaky tests or flaky infrastructure | Track flakiness; quarantine with an owner; fix causes |
| Cache never hits | Key includes something that always changes, or is scoped to a branch | Inspect the key; use restore-key fallbacks |
| Secrets empty in pull requests from forks | Platforms withhold secrets from untrusted forks (by design) | Run tests without secrets; run privileged steps after merge |
| Deploy "succeeded" but the app is broken | The pipeline checked only that the command ran | Wait for rollout readiness; smoke tests; SLO checks after deploy |
| Two deploys clobbered each other | No concurrency control per environment | Concurrency groups, resource groups, or locks |
| Rollback failed: artifact not found | Retention deleted it | Retain deployed artifacts and recent releases |
| Runner out of disk | Docker images and caches accumulating on persistent runners | Ephemeral runners, or scheduled cleanup |
| Required check stuck as "expected" | Its workflow was skipped by path filters | Always-run gate job that reports the required status |
| Pipeline did not trigger | Trigger rules, branch filters, a skip-CI keyword in the message, workflow file on the wrong branch | Check trigger configuration and the CI system's event log |
| Cloud credential exchange denied | Trust policy does not match the token's repository, branch, environment, or audience | Compare token claims with the trust policy conditions |

## 18. Practice labs

### Lab 1: draw your pipeline's trust map (basic)

For a real or sample pipeline, list every job and mark: does it run pull-request code? Does it have secrets? Can it publish artifacts? Can it deploy? Find one path where untrusted input could influence a privileged job, and redesign it.

### Lab 2: build a pipeline for the sample service (intermediate)

Using GitHub Actions (chapter 12) or GitLab CI (chapter 13), create a pipeline for `projects/01-local-service` that:
1. runs `python3 -m unittest discover -s projects/01-local-service/app -v` on every pull request;
2. builds the container image on `main` and records its digest as an artifact;
3. deploys to a "staging" environment only after tests pass, with one deployment at a time;
4. requires manual approval for "production".

### Lab 3: find the critical path (intermediate)

Take the timing of each job from a real pipeline run (or invent a realistic set) and draw the dependency graph. Compute the critical path. Propose two changes that shorten it, and one change that would *not* help even though the job is slow, explaining why.

### Lab 4: detect flaky tests (intermediate)

Save JUnit XML reports from several runs of the same commit in a folder, then run:

```python
"""Report tests that both passed and failed across several JUnit XML reports."""
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

outcomes = defaultdict(set)
for report in Path(sys.argv[1]).glob("*.xml"):
    for case in ET.parse(report).iter("testcase"):
        name = f"{case.get('classname')}.{case.get('name')}"
        failed = case.find("failure") is not None or case.find("error") is not None
        outcomes[name].add("fail" if failed else "pass")

flaky = sorted(name for name, seen in outcomes.items() if seen == {"pass", "fail"})
print(f"{len(flaky)} flaky test(s)")
for name in flaky:
    print(" -", name)
```

Add a test that fails about 30% of the time (`random.random() < 0.3`), run the suite ten times with a JUnit reporter, and confirm the script finds it.

### Lab 5: an always-run gate for path filters (advanced)

In a test repository, create two workflows filtered by path (`frontend/**` and `backend/**`) and make one of them a required check. Open a pull request that touches only `docs/` and observe the blocked merge. Then add a single always-run job that checks what changed, runs or skips the relevant tests, and reports one required status.

### Lab 6: write a pipeline SLO (senior)

Define two SLOs for your CI system (reliability and speed), how each is measured from pipeline data, the error budget, and what the platform team does when it is exhausted.

## 19. Interview questions

<details><summary><b>1. (Basic) What is the difference between continuous delivery and continuous deployment?</b></summary>

With continuous delivery, every change that passes the pipeline is releasable, and a person or business decision triggers the release. With continuous deployment, every passing change goes to production automatically. Both require the same automation and testing; deployment removes the manual release decision.

</details>

<details><summary><b>2. (Basic) What stages would you put in a typical pipeline?</b></summary>

On pull requests: lint, unit tests, security scans (secrets, dependencies, code), policy checks, and a test build. On merge: build one artifact with SBOM, signature, and provenance; deploy to staging; integration and smoke tests; gradual production rollout with automated analysis; post-deploy verification. Each stage keeps evidence linked to the artifact.

</details>

<details><summary><b>3. (Basic) Why "build once, deploy many"?</b></summary>

So production runs exactly the artifact that was tested. Rebuilding per environment can pick up different dependencies, base images, or code. Promote the same digest and supply environment differences as configuration.

</details>

<details><summary><b>4. (Intermediate) How would you reduce a 45-minute pipeline?</b></summary>

Measure first: queue time versus run time and the critical path. Then parallelize independent jobs, cache dependencies and image layers, shard long test suites, use pre-built CI images, run only affected tests on pull requests with full runs on a schedule, and remove duplicate triggers. Do not delete checks blindly; keep the evidence the pipeline exists to produce.

</details>

<details><summary><b>5. (Intermediate) How do you deal with flaky tests?</b></summary>

Detect them from pass/fail history on the same commit, quarantine them out of the blocking set with an owner and a deadline, and fix causes such as timing assumptions, shared state, order dependence, and network calls. Do not auto-retry all failures; retry only known infrastructure errors.

</details>

<details><summary><b>6. (Intermediate) How should a pipeline authenticate to a cloud provider?</b></summary>

With OIDC federation: the CI platform issues a short-lived token per job, and the cloud exchanges it for temporary credentials if the trust policy's conditions (issuer, audience, repository, branch or environment) match. No long-lived keys are stored, and each job's permissions stay narrow.

</details>

<details><summary><b>7. (Intermediate) How do you stop two deployments to production from running at once?</b></summary>

Use the CI system's concurrency control per environment (concurrency groups, resource groups, lockable resources) or a deployment tool that serializes changes. Queue new deployments rather than cancelling one in progress, especially if it runs migrations.

</details>

<details><summary><b>8. (Advanced) What is poisoned pipeline execution?</b></summary>

An attacker gets the pipeline to run their code with the pipeline's privileges, for example by changing a workflow file, a build script, or a configuration the pipeline executes in a pull request. Defenses: run untrusted changes without secrets or write permissions, require owner review of pipeline files before they run privileged, and separate build from deploy credentials.

</details>

<details><summary><b>9. (Advanced) Push-based or pull-based deployment?</b></summary>

Push: the pipeline deploys directly, simple and flexible but needs deploy credentials in CI and does not correct drift. Pull (GitOps): CI updates desired state in Git and an in-cluster controller applies and continuously reconciles it, keeping credentials out of CI and giving drift correction and an audit trail. Many organizations combine them.

</details>

<details><summary><b>10. (Advanced) How do you run database migrations safely in a pipeline?</b></summary>

As a separate explicit step before the application rollout, with backward-compatible (expand-then-contract) changes, idempotent scripts, statement and lock timeouts, a pre-change backup or snapshot for risky changes, and a clear definition of what rollback means for the data. Never let every pod run migrations at startup concurrently.

</details>

<details><summary><b>11. (Advanced) A deploy succeeded but users saw errors. What was missing from the pipeline?</b></summary>

Verification. The pipeline confirmed the command ran, not that the system worked. Add rollout readiness waits, smoke tests against the deployed version, canary analysis comparing error rates and latency with the baseline, automatic rollback on bad signals, and deployment annotations on dashboards.

</details>

<details><summary><b>12. (Advanced) Why can path filters block merges, and how do you fix it?</b></summary>

If a required check's workflow is skipped because no matching files changed, the check never reports a result and the merge waits forever. Fix it with an always-run gate job that decides which checks are relevant and reports one required status, or with the CI platform's built-in handling of skipped required checks where available.

</details>

<details><summary><b>13. (Senior) How would you design CI/CD for 50 teams?</b></summary>

Provide versioned golden templates and autoscaled ephemeral runners as a platform; let teams own their pipelines on top; enforce non-negotiables (review, required checks, signing, OIDC) with platform rules; collect compliance evidence automatically; measure DORA metrics, pipeline speed, and reliability per team; and treat the platform as a product with SLOs and user feedback.

</details>

<details><summary><b>14. (Senior) The CI system is down during a production incident. What should exist beforehand?</b></summary>

A documented, rehearsed, audited emergency deployment path: who may use it, how they authenticate, how they deploy a known artifact or a reviewed hotfix, and how the change is reconciled into the normal process afterward. Plus CI itself treated as a critical system with backups and monitoring.

</details>

## 20. Cheat sheet

| Principle | In practice |
|---|---|
| Fast feedback | Pull-request checks in minutes; fail fast on cheap checks |
| Build once | One artifact per commit, promoted by digest |
| Evidence | Test reports, scans, SBOM, provenance, approvals linked to the digest |
| Gradual release | Canary or blue/green with automated analysis and rollback |
| Verify | Check user-facing metrics after every deploy |
| Least privilege | Per-job permissions; OIDC instead of stored keys |
| Untrusted code | No secrets, read-only tokens, ephemeral runners |
| Serialize deploys | One deployment per environment at a time |
| Reuse | Versioned templates; logic in scripts that run locally too |
| Measure | Queue time, run time, critical path, failure classes, flaky rate |

| Failure class | Response |
|---|---|
| Code failure | Developer fixes it; the pipeline did its job |
| Flaky test | Quarantine with owner and deadline; fix the cause |
| Infrastructure failure | Automatic limited retry; platform team fixes the cause |

## References

- [DORA: continuous delivery](https://dora.dev/capabilities/continuous-delivery/)
- [DORA: continuous integration](https://dora.dev/capabilities/continuous-integration/)
- [Martin Fowler: Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html)
- [OWASP Top 10 CI/CD Security Risks](https://owasp.org/www-project-top-10-ci-cd-security-risks/)
- [SLSA specifications](https://slsa.dev/spec/)
- [GitHub Actions: secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub Actions: OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect)
- [GitLab: pipeline architecture](https://docs.gitlab.com/ci/pipelines/pipeline_architectures/)
- [Google Testing Blog: flaky tests at Google](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html)

---

[Index](../../README.md) · [← 10 Helm and Kustomize](../10-helm-kustomize/README.md) · [12 GitHub Actions →](../12-github-actions/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
